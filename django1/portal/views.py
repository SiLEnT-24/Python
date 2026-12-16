import csv
import datetime

from django.db import transaction
from django.db.models import Count, Exists, OuterRef, Q
from django.db.models.functions import TruncMonth
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from django1.auth_utils import verify_user_password
from django1.models import mstuser1

from .decorators import role_required
from .forms import (
    AssignmentDetailForm,
    AssignmentForm,
    EvaluationForm,
    NotificationForm,
    PasswordChangeForm,
    ProfileForm,
    StudentCreateForm,
    StudentEditForm,
    SubmissionForm,
    validate_upload,
)
from .models import (
    ActivityLog,
    AssignmentDetail,
    Notification,
    NotificationReceipt,
    PublishedAssignment,
    Submission,
    SubmissionDetail,
    SubmissionEvaluation,
)


def audit(user, action, obj=None, details=""):
    ActivityLog.objects.create(
        actor=user,
        action=action,
        object_type=obj.__class__.__name__ if obj is not None else "",
        object_id=str(obj.pk) if obj is not None else "",
        details=details[:255],
    )


def visible_notifications(user):
    if user.role == "admin":
        audience = Q(audience="admins")
    else:
        audience = Q(audience="students")
    audience |= Q(audience="user", recipient=user)
    receipts = NotificationReceipt.objects.filter(
        notification_id=OuterRef("pk"),
        user=user,
    )
    return (
        Notification.objects.filter(audience)
        .annotate(is_read=Exists(receipts))
        .select_related("sender", "assignment")
    )


def csv_safe(value):
    text = "" if value is None else str(value)
    if text.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + text
    return text


def status_label(submission, due_date):
    if submission is None:
        return "Overdue" if due_date < timezone.localdate() else "Not Started"
    return {
        "Submitted": "Submitted",
        "Reviewing": "Under Review",
        "Approved": "Completed",
        "Rejected": "Rejected",
        "Resubmit": "Resubmission Required",
    }.get(submission.status, submission.status)


def _dashboard_assignments(user):
    assignments = list(
        PublishedAssignment.objects.filter(is_active=True).order_by("due_date", "title")
    )
    ids = [item.pk for item in assignments]
    details = {
        item.assignment_id: item
        for item in AssignmentDetail.objects.filter(assignment_id__in=ids)
    }
    latest = {}
    if user.role == "student":
        submissions = (
            Submission.objects.filter(student=user, published_assignment_id__in=ids)
            .select_related("published_assignment")
            .order_by("-submitted_at", "-pk")
        )
        for submission in submissions:
            latest.setdefault(submission.published_assignment_id, submission)

    for item in assignments:
        item.extra = details.get(item.pk)
        item.latest_submission = latest.get(item.pk)
        item.portal_status = status_label(item.latest_submission, item.due_date)
    return assignments


@role_required("admin")
def admin_dashboard(request):
    today = timezone.localdate()
    students = mstuser1.objects.filter(role="student")
    submissions = Submission.objects.select_related("published_assignment", "student")
    active_assignments = PublishedAssignment.objects.filter(is_active=True)
    month_start = today.replace(day=1)
    start = month_start - datetime.timedelta(days=155)
    start = start.replace(day=1)
    monthly = (
        PublishedAssignment.objects.filter(created_at__date__gte=start)
        .annotate(month=TruncMonth("created_at"))
        .values("month")
        .annotate(total=Count("pk"))
        .order_by("month")
    )
    counts_by_month = {row["month"].date(): row["total"] for row in monthly}
    months = []
    current = start
    while current <= month_start:
        months.append(
            {
                "label": current.strftime("%b"),
                "total": counts_by_month.get(current, 0),
            }
        )
        next_month = (current.replace(day=28) + datetime.timedelta(days=4)).replace(day=1)
        current = next_month
    max_monthly = max((row["total"] for row in months), default=0) or 1
    for row in months:
        row["width"] = round(row["total"] * 100 / max_monthly)

    context = {
        "total_students": students.count(),
        "active_students": students.filter(is_active=True).count(),
        "total_assignments": active_assignments.count(),
        "total_submissions": submissions.count(),
        "pending_submissions": submissions.filter(status__in=["Submitted", "Reviewing"]).count(),
        "completed_submissions": submissions.filter(status="Approved").count(),
        "rejected_submissions": submissions.filter(status="Rejected").count(),
        "recent_submissions": submissions.order_by("-submitted_at")[:8],
        "recent_activities": ActivityLog.objects.select_related("actor")[:8],
        "monthly": months,
        "unread_count": visible_notifications(request.portal_user).filter(is_read=False).count(),
    }
    return render(request, "portal/admin_dashboard.html", context)


@role_required("student")
def student_dashboard(request):
    user = request.portal_user
    assignments = _dashboard_assignments(user)
    states = [item.portal_status for item in assignments]
    upcoming = [
        item
        for item in assignments
        if item.due_date >= timezone.localdate()
        and item.portal_status not in {"Completed", "Rejected"}
    ][:5]
    state_rows = [
        ("Not Started", states.count("Not Started")),
        ("Submitted", states.count("Submitted")),
        ("Under Review", states.count("Under Review")),
        ("Completed", states.count("Completed")),
        ("Rejected", states.count("Rejected")),
        ("Resubmission Required", states.count("Resubmission Required")),
        ("Overdue", states.count("Overdue")),
    ]
    max_state = max((row[1] for row in state_rows), default=0) or 1
    chart = [
        {"label": label, "total": total, "width": round(total * 100 / max_state)}
        for label, total in state_rows
    ]
    context = {
        "student": user,
        "assignments": assignments[:6],
        "upcoming": upcoming,
        "total_assignments": len(assignments),
        "submitted_assignments": sum(state not in {"Not Started", "Overdue"} for state in states),
        "pending_assignments": sum(state in {"Not Started", "Submitted", "Under Review", "Resubmission Required"} for state in states),
        "completed_assignments": states.count("Completed"),
        "rejected_assignments": states.count("Rejected"),
        "chart": chart,
        "notifications": visible_notifications(user)[:5],
        "unread_count": visible_notifications(user).filter(is_read=False).count(),
        "recent_activities": ActivityLog.objects.filter(actor=user)[:6],
    }
    return render(request, "portal/student_dashboard.html", context)


@role_required("admin")
def student_list(request):
    students = mstuser1.objects.filter(role="student")
    query = request.GET.get("q", "").strip()
    active = request.GET.get("active", "")
    if query:
        filters = Q(name__icontains=query) | Q(emailid__icontains=query)
        if query.isdigit():
            filters |= Q(pk=int(query))
        students = students.filter(filters)
    if active in {"yes", "no"}:
        students = students.filter(is_active=(active == "yes"))
    return render(
        request,
        "portal/student_list.html",
        {
            "students": students.order_by("name"),
            "q": query,
            "active": active,
        },
    )


@role_required("admin")
def student_create(request):
    form = StudentCreateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        student = form.save()
        audit(request.portal_user, "Created student account", student)
        return redirect("portal:student-edit", student_id=student.pk)
    return render(
        request,
        "portal/student_form.html",
        {"form": form, "heading": "Add student"},
    )


@role_required("admin")
def student_edit(request, student_id):
    student = get_object_or_404(mstuser1, pk=student_id, role="student")
    form = StudentEditForm(request.POST or None, instance=student)
    if request.method == "POST" and form.is_valid():
        student = form.save()
        audit(request.portal_user, "Updated student profile", student)
        return redirect("portal:student-edit", student_id=student.pk)
    history = (
        Submission.objects.filter(student=student)
        .select_related("published_assignment")
        .order_by("-submitted_at")
    )
    return render(
        request,
        "portal/student_form.html",
        {
            "form": form,
            "heading": "Edit student",
            "student": student,
            "history": history,
        },
    )


@role_required("admin")
@require_POST
def student_toggle_active(request, student_id):
    student = get_object_or_404(mstuser1, pk=student_id, role="student")
    student.is_active = not student.is_active
    student.save(update_fields=["is_active"])
    audit(
        request.portal_user,
        "Activated student account" if student.is_active else "Deactivated student account",
        student,
    )
    return redirect("portal:student-list")


@role_required("admin")
def assignment_list(request):
    assignments = (
        PublishedAssignment.objects.all()
        .select_related("created_by")
        .prefetch_related("portal_detail")
    )
    query = request.GET.get("q", "").strip()
    active = request.GET.get("active", "yes")
    if query:
        assignments = assignments.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if active in {"yes", "no"}:
        assignments = assignments.filter(is_active=(active == "yes"))
    assignments = assignments.annotate(submission_count=Count("submissions")).order_by("due_date")
    return render(
        request,
        "portal/assignment_list.html",
        {"assignments": assignments, "q": query, "active": active},
    )


@role_required("admin")
def assignment_create(request):
    assignment_form = AssignmentForm(request.POST or None, request.FILES or None)
    detail_form = AssignmentDetailForm(request.POST or None)
    if request.method == "POST" and assignment_form.is_valid() and detail_form.is_valid():
        with transaction.atomic():
            assignment = assignment_form.save(commit=False)
            assignment.created_by = request.portal_user
            assignment.created_at = timezone.now()
            assignment.save()
            detail = detail_form.save(commit=False)
            detail.assignment = assignment
            detail.save()
            Notification.objects.create(
                title="New assignment",
                message=f"{assignment.title} is now available. Due {assignment.due_date}.",
                audience="students",
                sender=request.portal_user,
                assignment=assignment,
            )
            audit(request.portal_user, "Created assignment", assignment)
        return redirect("portal:assignment-detail", assignment_id=assignment.pk)
    return render(
        request,
        "portal/assignment_form.html",
        {
            "assignment_form": assignment_form,
            "detail_form": detail_form,
            "heading": "Create assignment",
        },
    )


@role_required("admin")
def assignment_edit(request, assignment_id):
    assignment = get_object_or_404(PublishedAssignment, pk=assignment_id)
    detail = AssignmentDetail.objects.filter(assignment=assignment).first()
    if detail is None:
        detail = AssignmentDetail(assignment=assignment)
    assignment_form = AssignmentForm(
        request.POST or None,
        request.FILES or None,
        instance=assignment,
    )
    detail_form = AssignmentDetailForm(
        request.POST or None,
        instance=detail,
    )
    if request.method == "POST" and assignment_form.is_valid() and detail_form.is_valid():
        with transaction.atomic():
            assignment_form.save()
            detail = detail_form.save(commit=False)
            detail.assignment = assignment
            detail.save()
            audit(request.portal_user, "Updated assignment", assignment)
        return redirect("portal:assignment-detail", assignment_id=assignment.pk)
    return render(
        request,
        "portal/assignment_form.html",
        {
            "assignment_form": assignment_form,
            "detail_form": detail_form,
            "heading": "Edit assignment",
            "assignment": assignment,
        },
    )


@role_required("admin")
@require_POST
def assignment_archive(request, assignment_id):
    assignment = get_object_or_404(PublishedAssignment, pk=assignment_id)
    assignment.is_active = False
    assignment.save(update_fields=["is_active"])
    audit(request.portal_user, "Archived assignment", assignment)
    return redirect("portal:assignment-list")


@role_required()
def assignment_detail(request, assignment_id):
    user = request.portal_user
    assignment = get_object_or_404(PublishedAssignment, pk=assignment_id)
    if user.role == "student" and not assignment.is_active:
        raise Http404

    detail = AssignmentDetail.objects.filter(assignment=assignment).first()
    latest = None
    history = Submission.objects.none()
    evaluations = []
    submission_detail = None
    form = None
    if user.role == "student":
        history = Submission.objects.filter(
            published_assignment=assignment,
            student=user,
        ).order_by("-submitted_at", "-pk")
        latest = history.first()
        if latest:
            evaluations = (
                SubmissionEvaluation.objects.filter(submission__in=history)
                .select_related("evaluator", "submission")
                .order_by("-created_at")
            )
            submission_detail = SubmissionDetail.objects.filter(submission=latest).first()
        if request.method == "POST":
            form = SubmissionForm(request.POST, request.FILES)
            if latest and latest.status != "Resubmit":
                form.add_error(None, "A new upload is only allowed when resubmission is requested.")
            if form.is_valid():
                submission = Submission(
                    published_assignment=assignment,
                    student=user,
                    filename=form.cleaned_data["file"],
                    submitted_at=timezone.now(),
                    status="Submitted",
                    feedback="",
                )
                with transaction.atomic():
                    submission.save()
                    SubmissionDetail.objects.create(
                        submission=submission,
                        description=form.cleaned_data["description"],
                    )
                    Notification.objects.create(
                        title="Submission received",
                        message=f"Your work for {assignment.title} was submitted.",
                        audience="user",
                        recipient=user,
                        sender=user,
                        assignment=assignment,
                    )
                    Notification.objects.create(
                        title="New submission",
                        message=f"{user.name} submitted {assignment.title}.",
                        audience="admins",
                        sender=user,
                        assignment=assignment,
                    )
                    audit(user, "Submitted assignment", submission)
                return redirect("portal:assignment-detail", assignment_id=assignment.pk)
        else:
            form = SubmissionForm()
    else:
        history = (
            Submission.objects.filter(published_assignment=assignment)
            .select_related("student")
            .order_by("-submitted_at")
        )
    return render(
        request,
        "portal/assignment_detail.html",
        {
            "assignment": assignment,
            "detail": detail,
            "latest": latest,
            "history": history,
            "form": form,
            "is_admin": user.role == "admin",
            "evaluations": evaluations,
            "submission_detail": submission_detail,
        },
    )


@role_required("admin")
def submission_review(request, submission_id):
    submission = get_object_or_404(
        Submission.objects.select_related("published_assignment", "student"),
        pk=submission_id,
    )
    previous = submission.evaluations.first()
    form = EvaluationForm(
        request.POST or None,
        instance=None,
        initial={
            "status": submission.status if submission.status in {"Reviewing", "Approved", "Rejected", "Resubmit"} else "Reviewing",
            "marks": previous.marks if previous else None,
            "feedback": submission.feedback,
        },
    )
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            evaluation = form.save(commit=False)
            evaluation.submission = submission
            evaluation.evaluator = request.portal_user
            evaluation.save()
            submission.status = evaluation.status
            submission.feedback = evaluation.feedback
            solution_file = form.cleaned_data.get("solution_file")
            if solution_file:
                submission.solution_filename = solution_file
                submission.save(update_fields=["status", "feedback", "solution_filename"])
            else:
                submission.save(update_fields=["status", "feedback"])
            Notification.objects.create(
                title="Assignment update",
                message=f"{submission.published_assignment.title}: {evaluation.get_status_display()}",
                audience="user",
                recipient=submission.student,
                sender=request.portal_user,
                assignment=submission.published_assignment,
            )
            audit(request.portal_user, "Evaluated submission", submission)
        return redirect("portal:assignment-detail", assignment_id=submission.published_assignment_id)
    return render(
        request,
        "portal/submission_review.html",
        {
            "submission": submission,
            "form": form,
            "evaluations": submission.evaluations.select_related("evaluator"),
        },
    )


@role_required()
def assignment_file(request, assignment_id):
    assignment = get_object_or_404(PublishedAssignment, pk=assignment_id)
    if request.portal_user.role == "student" and not assignment.is_active:
        raise Http404
    if not assignment.resource_file:
        raise Http404
    try:
        stream = assignment.resource_file.open("rb")
    except FileNotFoundError as exc:
        raise Http404("Assignment file not found.") from exc
    return FileResponse(
        stream,
        as_attachment=True,
        filename=assignment.resource_file.name.rsplit("/", 1)[-1],
    )


@role_required()
def submission_file(request, submission_id, kind):
    submission = get_object_or_404(Submission, pk=submission_id)
    if request.portal_user.role == "student" and submission.student_id != request.portal_user.pk:
        raise Http404
    file_field = submission.solution_filename if kind == "solution" else submission.filename
    if not file_field:
        raise Http404
    try:
        stream = file_field.open("rb")
    except FileNotFoundError as exc:
        raise Http404("Submission file not found.") from exc
    return FileResponse(
        stream,
        as_attachment=True,
        filename=file_field.name.rsplit("/", 1)[-1],
    )


@role_required()
def notification_list(request):
    user = request.portal_user
    form = None
    if user.role == "admin":
        form = NotificationForm(request.POST or None)
        if request.method == "POST" and form.is_valid():
            notification = form.save(commit=False)
            notification.sender = user
            notification.save()
            audit(user, "Sent notification", notification)
            return redirect("portal:notifications")
    notifications = visible_notifications(user).order_by("-created_at")
    return render(
        request,
        "portal/notifications.html",
        {"notifications": notifications, "form": form, "is_admin": user.role == "admin"},
    )


@role_required()
@require_POST
def notification_read(request, notification_id):
    notification = visible_notifications(request.portal_user).filter(pk=notification_id).first()
    if notification is None:
        raise Http404
    NotificationReceipt.objects.get_or_create(
        notification=notification,
        user=request.portal_user,
    )
    return redirect("portal:notifications")


@role_required()
def profile(request):
    user = request.portal_user
    form = ProfileForm(request.POST or None, instance=user)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        request.session["emailid"] = user.emailid
        request.session["name"] = user.name
        audit(user, "Updated profile", user)
        return redirect("portal:profile")
    password_form = PasswordChangeForm(user=user)
    return render(
        request,
        "portal/profile.html",
        {"form": form, "password_form": password_form, "student": user},
    )


@role_required()
@require_POST
def change_password(request):
    user = request.portal_user
    form = PasswordChangeForm(request.POST, user=user)
    if form.is_valid():
        form.save()
        request.session.cycle_key()
        audit(user, "Changed password", user)
        return redirect("portal:profile")
    return render(
        request,
        "portal/profile.html",
        {
            "form": ProfileForm(instance=user),
            "password_form": form,
            "student": user,
        },
    )


@role_required("admin")
def students_csv(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="students.csv"'
    writer = csv.writer(response)
    writer.writerow(["Enrollment", "Name", "Email", "Mobile", "Active"])
    for student in mstuser1.objects.filter(role="student").order_by("name"):
        writer.writerow(
            [
                student.pk,
                csv_safe(student.name),
                csv_safe(student.emailid),
                csv_safe(student.mobile),
                student.is_active,
            ]
        )
    audit(request.portal_user, "Exported student CSV")
    return response


@role_required("admin")
def submissions_csv(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="submissions.csv"'
    writer = csv.writer(response)
    writer.writerow(["Assignment", "Student", "Email", "Submitted", "Status", "Marks", "Feedback"])
    rows = Submission.objects.select_related("published_assignment", "student").order_by("-submitted_at")
    for submission in rows:
        evaluation = submission.evaluations.first()
        writer.writerow(
            [
                csv_safe(submission.published_assignment.title),
                csv_safe(submission.student.name),
                csv_safe(submission.student.emailid),
                submission.submitted_at.isoformat(),
                submission.status,
                evaluation.marks if evaluation else "",
                csv_safe(submission.feedback),
            ]
        )
    audit(request.portal_user, "Exported submission CSV")
    return response


@role_required("admin")
def activity_list(request):
    activities = ActivityLog.objects.select_related("actor")[:200]
    return render(request, "portal/activity_list.html", {"activities": activities})


@role_required("student")
def student_assignments(request):
    user = request.portal_user
    assignments = _dashboard_assignments(user)
    query = request.GET.get("q", "").strip().lower()
    subject = request.GET.get("subject", "").strip()
    sort = request.GET.get("sort", "due_date")
    if query:
        assignments = [
            item
            for item in assignments
            if query in f"{item.title} {item.description} {item.extra.subject if item.extra else ''} {item.extra.category if item.extra else ''}".lower()
        ]
    if subject:
        assignments = [
            item
            for item in assignments
            if item.extra and item.extra.subject == subject
        ]
    if sort == "-due_date":
        assignments.sort(key=lambda item: item.due_date, reverse=True)
    elif sort == "title":
        assignments.sort(key=lambda item: item.title.lower())
    else:
        assignments.sort(key=lambda item: item.due_date)
    subjects = (
        AssignmentDetail.objects.exclude(subject="")
        .values_list("subject", flat=True)
        .distinct()
        .order_by("subject")
    )
    return render(
        request,
        "portal/student_assignments.html",
        {"assignments": assignments, "q": query, "subject": subject, "subjects": subjects, "sort": sort},
    )
