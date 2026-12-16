import datetime
import tempfile

from django.contrib.auth.hashers import check_password, make_password
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import connection
from django.test import Client, TransactionTestCase, override_settings
from django.utils import timezone
from django1.models import mstuser1

from .models import (
    AssignmentDetail,
    Notification,
    PublishedAssignment,
    Submission,
    SubmissionDetail,
    SubmissionEvaluation,
)


class PortalWorkflowTests(TransactionTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        tables = set(connection.introspection.table_names())
        with connection.schema_editor() as schema_editor:
            if PublishedAssignment._meta.db_table not in tables:
                schema_editor.create_model(PublishedAssignment)
            if Submission._meta.db_table not in tables:
                schema_editor.create_model(Submission)

    def setUp(self):
        self.media_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.media_dir.cleanup)
        media_override = override_settings(MEDIA_ROOT=self.media_dir.name)
        media_override.enable()
        self.addCleanup(media_override.disable)
        self.admin = mstuser1.objects.create(
            name="Portal Admin",
            mobile="9876543210",
            emailid="admin@example.test",
            pwd=make_password("Admin-Example-123"),
            role="admin",
            is_active=True,
        )
        self.student = mstuser1.objects.create(
            name="Portal Student",
            mobile="9123456780",
            emailid="student@example.test",
            pwd="LegacyPass-123",
            role="student",
            is_active=True,
        )

    def tearDown(self):
        SubmissionDetail.objects.all().delete()
        SubmissionEvaluation.objects.all().delete()
        Submission.objects.all().delete()
        AssignmentDetail.objects.all().delete()
        PublishedAssignment.objects.all().delete()
        super().tearDown()

    def test_role_boundaries_and_full_submission_review_flow(self):
        student_client = Client()
        response = student_client.post(
            "/login/",
            {"emailid": self.student.emailid, "pwd": "LegacyPass-123"},
        )
        self.assertRedirects(response, "/portal/student/dashboard/", fetch_redirect_response=False)
        self.student.refresh_from_db()
        self.assertTrue(check_password("LegacyPass-123", self.student.pwd))
        self.assertNotEqual(self.student.pwd, "LegacyPass-123")
        self.assertEqual(student_client.get("/portal/admin/dashboard/").status_code, 403)

        admin_client = Client()
        response = admin_client.post(
            "/login/",
            {"emailid": self.admin.emailid, "pwd": "Admin-Example-123"},
        )
        self.assertRedirects(response, "/portal/admin/dashboard/", fetch_redirect_response=False)
        self.assertEqual(admin_client.get("/portal/student/dashboard/").status_code, 403)
        for path in (
            "/portal/admin/dashboard/",
            "/portal/admin/students/",
            "/portal/admin/students/new/",
            "/portal/admin/assignments/",
            "/portal/notifications/",
            "/portal/activities/",
            "/portal/profile/",
        ):
            self.assertEqual(admin_client.get(path).status_code, 200, path)
        student_csv = admin_client.get("/portal/admin/students.csv")
        self.assertEqual(student_csv.status_code, 200)
        self.assertIn(b"Enrollment,Name,Email", student_csv.content)

        new_student_response = admin_client.post(
            "/portal/admin/students/new/",
            {
                "name": "New Student",
                "mobile": "9988776655",
                "emailid": "newstudent@example.test",
                "password": "New-Student-123",
            },
        )
        self.assertEqual(new_student_response.status_code, 302)
        new_student = mstuser1.objects.get(emailid="newstudent@example.test")
        self.assertTrue(check_password("New-Student-123", new_student.pwd))

        notification_response = admin_client.post(
            "/portal/notifications/",
            {
                "title": "Deadline reminder",
                "message": "Your assignment is due soon.",
                "audience": "user",
                "recipient": self.student.pk,
            },
        )
        self.assertEqual(notification_response.status_code, 302)

        due_date = timezone.localdate() + datetime.timedelta(days=7)
        self.assertEqual(admin_client.get("/portal/admin/assignments/new/").status_code, 200)
        response = admin_client.post(
            "/portal/admin/assignments/new/",
            {
                "title": "Science project",
                "description": "Complete the project.",
                "due_date": due_date.isoformat(),
                "is_active": "on",
                "subject": "Science",
                "category": "Project",
                "priority": "High",
                "instructions": "Submit a PDF report.",
                "resource_file": SimpleUploadedFile("project.pdf", b"%PDF-1.4 assignment"),
            },
        )
        self.assertEqual(response.status_code, 302)
        assignment = PublishedAssignment.objects.get(title="Science project")
        self.assertTrue(AssignmentDetail.objects.filter(assignment=assignment, subject="Science").exists())
        self.assertEqual(admin_client.get("/portal/admin/assignments/").status_code, 200)
        self.assertEqual(
            admin_client.get(f"/portal/assignments/{assignment.pk}/").status_code,
            200,
        )

        self.assertEqual(student_client.get("/portal/student/dashboard/").status_code, 200)
        self.assertEqual(student_client.get("/portal/student/assignments/").status_code, 200)
        self.assertEqual(student_client.get("/portal/notifications/").status_code, 200)
        self.assertEqual(student_client.get("/portal/profile/").status_code, 200)
        notice = Notification.objects.get(title="Deadline reminder")
        self.assertEqual(
            student_client.post(f"/portal/notifications/{notice.pk}/read/").status_code,
            302,
        )
        response = student_client.post(
            f"/portal/assignments/{assignment.pk}/",
            {
                "description": "My first submission.",
                "file": SimpleUploadedFile("work.pdf", b"%PDF-1.4 submission"),
            },
        )
        self.assertEqual(response.status_code, 302)
        submission = Submission.objects.get(student=self.student, published_assignment=assignment)
        self.assertEqual(submission.status, "Submitted")
        self.assertEqual(SubmissionDetail.objects.get(submission=submission).description, "My first submission.")
        self.assertEqual(
            student_client.get(f"/portal/assignments/{assignment.pk}/").status_code,
            200,
        )
        self.assertEqual(
            admin_client.get(f"/portal/admin/submissions/{submission.pk}/review/").status_code,
            200,
        )

        response = admin_client.post(
            f"/portal/admin/submissions/{submission.pk}/review/",
            {
                "status": "Resubmit",
                "marks": "72.50",
                "feedback": "Please add the requested references.",
            },
        )
        self.assertEqual(response.status_code, 302)
        submission.refresh_from_db()
        self.assertEqual(submission.status, "Resubmit")
        self.assertEqual(submission.evaluations.count(), 1)
        self.assertEqual(
            student_client.get(f"/portal/assignments/{assignment.pk}/").status_code,
            200,
        )

        password_response = student_client.post(
            "/portal/profile/password/",
            {
                "current_password": "LegacyPass-123",
                "new_password": "Zebra-River-82!Tea",
                "confirm_password": "Zebra-River-82!Tea",
            },
        )
        self.assertEqual(password_response.status_code, 302)
        self.student.refresh_from_db()
        self.assertTrue(check_password("Zebra-River-82!Tea", self.student.pwd))

        response = student_client.post(
            f"/portal/assignments/{assignment.pk}/",
            {
                "description": "Updated submission.",
                "file": SimpleUploadedFile("work-final.docx", b"updated document"),
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            Submission.objects.filter(student=self.student, published_assignment=assignment).count(),
            2,
        )
        self.assertGreaterEqual(
            Notification.objects.filter(audience="user", recipient=self.student).count(),
            2,
        )
        self.assertEqual(admin_client.get("/portal/reports/submissions.csv").status_code, 200)

        response = admin_client.post(f"/portal/admin/students/{self.student.pk}/toggle/")
        self.assertEqual(response.status_code, 302)
        self.student.refresh_from_db()
        self.assertFalse(self.student.is_active)
        self.assertEqual(student_client.get("/portal/student/dashboard/").status_code, 302)
