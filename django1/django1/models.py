#models.py file for create table sturcture in django
from django.db import models

class mstuser1(models.Model):
    name=models.CharField(max_length=30)
    mobile=models.BigIntegerField()
    email=models.CharField(max_length=50)
    pwd=models.CharField(max_length=15)
    role=models.CharField(max_length=15, default="User")

class assignment(models.Model):
    assignment_name=models.AutoField(primary_key=True)
    assignment_title=models.CharField(max_length=50)
    submitdate=models.DateField()
    email=models.CharField(max_length=50)
    filename=models.CharField(max_length=50)
    status1=models.CharField(max_length=15)

#c:\django1\django1\python manage.py makemigrations django1
#c:\django1\django1\python manage.py migrate django1