# Workshop portal

The default Django project now provides separate role-based admin and student
panels.

## Run locally

Start MySQL in XAMPP, then from the `django1` project folder run:

    pip install -r requirements.txt
    python manage.py migrate
    python manage.py runserver

The default database is `workshopdb1` on `localhost:3306` using XAMPP's
`root` account with an empty password. Update `django1/settings.py` if your
local MySQL credentials differ.

Use the existing account records in `django1_mstuser1`. Accounts with role
`admin` open `/portal/admin/dashboard/`; active accounts with role `student`
open `/portal/student/dashboard/`. New student registration and passwords
created through the admin panel are stored as password hashes. Existing
plaintext passwords are upgraded to hashes the next time the account signs in.

## Included core workflows

- Admin metrics, recent activity, monthly assignment counts, and submission review.
- Student search, profile editing, account deactivation, and CSV export.
- Assignment creation/editing/archiving, due dates, subject/category/priority,
  instructions, and document uploads.
- Student submissions, resubmission attempts, marks, feedback, solution files,
  and evaluation history.
- Broadcast or individual notifications with per-user read status.
- Role checks, one-hour browser sessions, and PDF/DOC/DOCX/ZIP uploads up to
  10 MB.

The existing `django1_publishedassignment` and `django1_submission` tables are
reused. Portal metadata, notification, activity, and evaluation history are
stored in new tables; assignments are archived and student accounts are
deactivated rather than deleting related records.

Course catalogs, advanced PDF reports, and broader system settings are not part
of this core milestone.

## Legacy `plus/` prototype

`plus/` remains a separate optional prototype and is not required for the
default portal. Its AI helper requires `ANTHROPIC_API_KEY`; do not use
`plus.settings` to run the core panels.
