from django.urls import path

from . import views


app_name = "portal"

urlpatterns = [
    path("admin/dashboard/", views.admin_dashboard, name="admin-dashboard"),
    path("admin/students/", views.student_list, name="student-list"),
    path("admin/students/new/", views.student_create, name="student-create"),
    path("admin/students/<int:student_id>/edit/", views.student_edit, name="student-edit"),
    path(
        "admin/students/<int:student_id>/toggle/",
        views.student_toggle_active,
        name="student-toggle",
    ),
    path("admin/students.csv", views.students_csv, name="students-csv"),
    path("admin/assignments/", views.assignment_list, name="assignment-list"),
    path("admin/assignments/new/", views.assignment_create, name="assignment-create"),
    path(
        "admin/assignments/<int:assignment_id>/edit/",
        views.assignment_edit,
        name="assignment-edit",
    ),
    path(
        "admin/assignments/<int:assignment_id>/archive/",
        views.assignment_archive,
        name="assignment-archive",
    ),
    path(
        "admin/submissions/<int:submission_id>/review/",
        views.submission_review,
        name="submission-review",
    ),
    path("student/dashboard/", views.student_dashboard, name="student-dashboard"),
    path("student/assignments/", views.student_assignments, name="student-assignments"),
    path(
        "assignments/<int:assignment_id>/",
        views.assignment_detail,
        name="assignment-detail",
    ),
    path(
        "assignments/<int:assignment_id>/file/",
        views.assignment_file,
        name="assignment-file",
    ),
    path(
        "submissions/<int:submission_id>/<str:kind>/",
        views.submission_file,
        name="submission-file",
    ),
    path("notifications/", views.notification_list, name="notifications"),
    path(
        "notifications/<int:notification_id>/read/",
        views.notification_read,
        name="notification-read",
    ),
    path("profile/", views.profile, name="profile"),
    path("profile/password/", views.change_password, name="change-password"),
    path("reports/submissions.csv", views.submissions_csv, name="submissions-csv"),
    path("activities/", views.activity_list, name="activities"),
]
