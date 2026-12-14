from pathlib import Path

from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.core.files.storage import FileSystemStorage
from django.http import FileResponse, Http404
from django.shortcuts import redirect, render
from django.utils.dateparse import parse_date

from . import models


ALLOWED_UPLOAD_EXTENSIONS = {".pdf", ".doc", ".docx", ".txt", ".jpg", ".jpeg", ".png"}
MAX_UPLOAD_SIZE = 5 * 1024 * 1024


def home(request):
    return render(request, "masterpage.html")


def about(request):
    return render(request, "about.html")


def contact(request):
    return render(request, "contact.html")


def register(request):
    if request.method == "GET":
        return render(request, "register.html")

    name = request.POST.get("name", "").strip()
    mobile = request.POST.get("mobile", "").strip()
    email = request.POST.get("email", "").strip().lower()
    pwd = request.POST.get("pwd", "")

    if not all((name, mobile, email, pwd)):
        return render(request, "register.html", {"msg": "Please complete all fields."})
    if not mobile.isdigit() or len(mobile) != 10:
        return render(request, "register.html", {"msg": "Enter a valid 10-digit mobile number."})
    if len(pwd) < 8:
        return render(request, "register.html", {"msg": "Password must contain at least 8 characters."})
    if models.mstuser1.objects.filter(email__iexact=email).exists():
        return render(request, "register.html", {"msg": "An account with this email already exists."})

    models.mstuser1.objects.create(
        name=name,
        mobile=mobile,
        email=email,
        pwd=make_password(pwd),
        role="student",
    )
    return render(request, "register.html", {"msg": "Registration successful. Please login."})


def login(request):
    if request.method == "GET":
        return render(request, "login.html")

    email = request.POST.get("email", "").strip().lower()
    pwd = request.POST.get("pwd", "")
    result = models.mstuser1.objects.filter(email__iexact=email).first()
    password_matches = bool(result and pwd and check_password(pwd, result.pwd))

    if result and not password_matches and result.pwd == pwd:
        result.pwd = make_password(pwd)
        result.save(update_fields=["pwd"])
        password_matches = True

    if result and password_matches:
        role = (result.role or "student").strip().lower()
        if role in ("user", "student"):
            role = "student"
            if result.role != "student":
                result.role = "student"
                result.save(update_fields=["role"])

        request.session["email"] = result.email
        request.session["role"] = role
        request.session["name"] = result.name

        if role == "admin":
            return redirect("admin_dashboard")
        if role == "student":
            return redirect("student_dashboard")
        return redirect("home")

    return render(request, "login.html", {"msg": "Login Failed"})


def admin(request):
    role = request.session.get("role")
    if role != "admin":
        return redirect("login")
    stats = {
        "students": models.mstuser1.objects.filter(role__iexact="student").count(),
        "pending": models.assignment.objects.filter(
            status1__iexact=models.assignment.Status.PENDING
        ).count(),
        "total": models.assignment.objects.count(),
    }
    return render(request, "admin.html", {"role": role.capitalize(), "stats": stats})


def logout1(request):
    request.session.flush()
    return redirect("home")


def studentList(request):
    if request.session.get("role") != "admin":
        return redirect("login")
    result = models.mstuser1.objects.filter(role__iexact="student")
    return render(request, "studentlist.html", {"result": result})


def student(request):
    if request.session.get("role") != "student":
        return redirect("login")
    email = request.session.get("email")
    user = models.mstuser1.objects.filter(email__iexact=email).first()
    if user is None:
        request.session.flush()
        return redirect("login")
    assignments = models.assignment.objects.filter(
        email__iexact=user.email
    ).order_by("submitdate")
    return render(request, "student.html", {"user": user, "assignments": assignments})


def addassignment(request):
    if request.session.get("role") != "student":
        return redirect("login")

    if request.method == "GET":
        return render(request, "Addassignment.html")

    assignment_title = request.POST.get("assignment_title", "").strip()
    submitdate = parse_date(request.POST.get("submitdate", ""))
    uploaded_file = request.FILES.get("filename")
    if not assignment_title or submitdate is None or uploaded_file is None:
        return render(request, "Addassignment.html", {
            "msg": "Enter a title and valid due date, and choose a file."
        })

    extension = Path(uploaded_file.name).suffix.lower()
    if extension not in ALLOWED_UPLOAD_EXTENSIONS:
        return render(request, "Addassignment.html", {
            "msg": "Only PDF, DOC, DOCX, TXT, JPG, JPEG, and PNG files are allowed."
        })
    if uploaded_file.size > MAX_UPLOAD_SIZE:
        return render(request, "Addassignment.html", {"msg": "File size must be under 5 MB."})

    fs = FileSystemStorage(location=settings.MEDIA_ROOT)
    filename = fs.save(uploaded_file.name, uploaded_file)
    models.assignment.objects.create(
        assignment_title=assignment_title,
        submitdate=submitdate,
        email=request.session["email"],
        filename=filename,
        status1=models.assignment.Status.PENDING,
    )
    return render(request, "Addassignment.html", {
        "msg": "Assignment uploaded successfully."
    })


def pendinglist(request):
    if request.session.get("role") != "admin":
        return redirect("login")

    result = models.assignment.objects.filter(
        status1__iexact=models.assignment.Status.PENDING
    ).order_by("submitdate")
    return render(request, "pendinglist.html", {"result": result})


def solution(request, assignment_name):
    if request.session.get("role") != "admin":
        return redirect("login")

    assignment = models.assignment.objects.filter(
        assignment_name=assignment_name
    ).first()
    if assignment is None:
        raise Http404("Assignment not found.")

    if request.method == "POST":
        comment = request.POST.get("admin_comment", "").strip()
        status = request.POST.get("status1", assignment.status1)
        uploaded_file = request.FILES.get("solution_filename")

        if status not in models.assignment.Status.values:
            status = assignment.status1

        if uploaded_file:
            extension = Path(uploaded_file.name).suffix.lower()
            if extension not in ALLOWED_UPLOAD_EXTENSIONS:
                return render(request, "Solution.html", {
                    "assignment": assignment,
                    "msg": "Only PDF, DOC, DOCX, TXT, JPG, JPEG, and PNG solution files are allowed.",
                })
            if uploaded_file.size > MAX_UPLOAD_SIZE:
                return render(request, "Solution.html", {
                    "assignment": assignment,
                    "msg": "Solution file size must be under 5 MB.",
                })
            fs = FileSystemStorage(location=settings.MEDIA_ROOT)
            assignment.solution_filename = fs.save(uploaded_file.name, uploaded_file)

        assignment.admin_comment = comment
        assignment.status1 = status
        assignment.save(update_fields=["admin_comment", "status1", "solution_filename"])
        return render(request, "Solution.html", {
            "assignment": assignment,
            "msg": "Assignment updated successfully.",
        })

    return render(request, "Solution.html", {"assignment": assignment})


def download_file(request, filename):
    if not request.session.get("email"):
        return redirect("login")

    safe_name = Path(filename).name
    file_path = Path(settings.MEDIA_ROOT) / safe_name
    assignment = models.assignment.objects.filter(filename=safe_name).first()
    if assignment is None:
        assignment = models.assignment.objects.filter(solution_filename=safe_name).first()
    if assignment is None:
        raise Http404("File not found.")

    role = request.session.get("role")
    email = request.session.get("email", "").lower()
    if role != "admin" and assignment.email.lower() != email:
        raise Http404("File not found.")
    if not file_path.is_file():
        raise Http404("File not found.")

    return FileResponse(
        file_path.open("rb"),
        as_attachment=True,
        filename=safe_name,
    )

def viewsolution(request):
    email=request.session.get("email")
    result=models.assignment.objects.filter(email__iexact=email).order_by("submitdate")
    return render(request,"viewsolution.html",{"result":result})