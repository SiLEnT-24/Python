#models.py file for create table sturcture in django
from django.db import models

class mstuser1(models.Model):
    name=models.CharField(max_length=30)
    mobile=models.CharField(max_length=10)
    emailid=models.EmailField(max_length=50, unique=True, db_column="email")
    pwd=models.CharField(max_length=128)
    role=models.CharField(max_length=15, default="student")
    is_active=models.BooleanField(default=True)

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

