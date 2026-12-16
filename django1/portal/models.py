from django.db import models
from django1.models import mstuser1


class PublishedAssignment(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    due_date = models.DateField()
    resource_file = models.FileField(upload_to="assignments/")
    created_at = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        mstuser1,
        db_column="created_by_id",
        related_name="published_assignments",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )

    class Meta:
        managed = False
        db_table = "django1_publishedassignment"
        ordering = ["due_date", "title"]

    def __str__(self):
        return self.title


class Submission(models.Model):
    filename = models.FileField(upload_to="submissions/")
    submitted_at = models.DateTimeField()
    status = models.CharField(max_length=15, default="Submitted")
    feedback = models.TextField(blank=True, default="")
    solution_filename = models.FileField(upload_to="solutions/", blank=True, default="")
    published_assignment = models.ForeignKey(
        PublishedAssignment,
        db_column="published_assignment_id",
        related_name="submissions",
        on_delete=models.PROTECT,
    )
    student = models.ForeignKey(
        mstuser1,
        db_column="student_id",
        related_name="portal_submissions",
        on_delete=models.PROTECT,
    )

    class Meta:
        managed = False
        db_table = "django1_submission"
        ordering = ["-submitted_at"]


class SubmissionDetail(models.Model):
    submission = models.OneToOneField(
        Submission,
        primary_key=True,
        related_name="portal_detail",
        on_delete=models.CASCADE,
    )
    description = models.TextField(blank=True)


class AssignmentDetail(models.Model):
    PRIORITIES = [
        ("Low", "Low"),
        ("Medium", "Medium"),
        ("High", "High"),
    ]

    assignment = models.OneToOneField(
        PublishedAssignment,
        primary_key=True,
        related_name="portal_detail",
        on_delete=models.CASCADE,
    )
    subject = models.CharField(max_length=100, blank=True)
    category = models.CharField(max_length=100, blank=True)
    priority = models.CharField(max_length=6, choices=PRIORITIES, default="Medium")
    instructions = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["subject", "category"]


class SubmissionEvaluation(models.Model):
    STATUSES = [
        ("Reviewing", "Under review"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
        ("Resubmit", "Resubmission requested"),
    ]

    submission = models.ForeignKey(
        Submission,
        related_name="evaluations",
        on_delete=models.CASCADE,
    )
    evaluator = models.ForeignKey(
        mstuser1,
        related_name="evaluations_made",
        on_delete=models.PROTECT,
    )
    status = models.CharField(max_length=15, choices=STATUSES)
    marks = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    feedback = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class Notification(models.Model):
    AUDIENCES = [
        ("students", "All active students"),
        ("admins", "All administrators"),
        ("user", "One student"),
    ]

    title = models.CharField(max_length=120)
    message = models.TextField(max_length=2000)
    audience = models.CharField(max_length=10, choices=AUDIENCES)
    recipient = models.ForeignKey(
        mstuser1,
        related_name="portal_notifications",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
    )
    sender = models.ForeignKey(
        mstuser1,
        related_name="sent_portal_notifications",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    assignment = models.ForeignKey(
        PublishedAssignment,
        related_name="portal_notifications",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class NotificationReceipt(models.Model):
    notification = models.ForeignKey(
        Notification,
        related_name="receipts",
        on_delete=models.CASCADE,
    )
    user = models.ForeignKey(
        mstuser1,
        related_name="notification_receipts",
        on_delete=models.CASCADE,
    )
    read_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["notification", "user"],
                name="portal_notification_user_read_once",
            )
        ]


class ActivityLog(models.Model):
    actor = models.ForeignKey(
        mstuser1,
        related_name="portal_activity",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    action = models.CharField(max_length=80)
    object_type = models.CharField(max_length=80, blank=True)
    object_id = models.CharField(max_length=40, blank=True)
    details = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
