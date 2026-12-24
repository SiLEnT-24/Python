#models.py file for create table sturcture in django
import re

from django.db import models

from django.core.exceptions import ValidationError


def normalize_indian_mobile(value):
    mobile = str(value or "").strip()
    mobile = re.sub(r"[\s-]", "", mobile)

    if mobile.startswith("+91"):
        mobile = mobile[3:]
    elif mobile.startswith("91") and len(mobile) == 12:
        mobile = mobile[2:]

    if not re.fullmatch(r"[6-9][0-9]{9}", mobile):
        raise ValidationError(
            "Enter a valid Indian mobile number (10 digits, with or without +91)."
        )

    return mobile

class mstuser1(models.Model):
    name=models.CharField(max_length=30)
    mobile=models.CharField(max_length=10, validators=[normalize_indian_mobile])
    emailid=models.EmailField(max_length=50, unique=True, db_column="email")
    pwd=models.CharField(max_length=128)
    role=models.CharField(max_length=15, default="student")
    is_active=models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        self.mobile = normalize_indian_mobile(self.mobile)
        super().save(*args, **kwargs)

class assignment(models.Model):
    assignmentno=models.AutoField(primary_key=True, db_column="assignment_name")
    assigntitle=models.CharField(max_length=50, db_column="assignment_title")
    submitdate=models.DateField()
    emailid=models.EmailField(max_length=50, db_column="email")
    filename=models.CharField(max_length=255)
    status1=models.CharField(max_length=15)
    admin_comment=models.TextField(blank=True, default="")
    solution_filename=models.CharField(max_length=255, blank=True, default="")

class trnassignment(models.Model):
    trnno=models.AutoField(primary_key=True)
    assignmentno=models.IntegerField()
    emailid=models.EmailField(max_length=50)
    solutiondate=models.DateField()
    solutionfile=models.CharField(max_length=255)

