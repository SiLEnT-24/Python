#models.py file for create table sturcture in django
from django.db import models


class mstuser1(models.Model):
    name = models.CharField(max_length=30)
    mobile = models.CharField(max_length=10)
    email = models.EmailField(max_length=50, unique=True)
    pwd = models.CharField(max_length=128)
    role = models.CharField(max_length=15, default="student")

    def __str__(self):
        return self.name


class assignment(models.Model):
    class Status(models.TextChoices):
        PENDING = "Pending", "Pending"
        SUBMITTED = "Submitted", "Submitted"
        REVIEWED = "Reviewed", "Reviewed"

    assignment_name = models.AutoField(primary_key=True)
    assignment_title = models.CharField(max_length=50)
    submitdate = models.DateField()
    email = models.EmailField(max_length=50)
    filename = models.CharField(max_length=255)
    status1 = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.PENDING,
    )
    admin_comment = models.TextField(blank=True)
    solution_filename = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return self.assignment_title

#c:\django1\django1\python manage.py makemigrations django1
#c:\django1\django1\python manage.py migrate django1