from django.db import models

class mstuser1(models.Model):
    name = models.CharField(max_length=30)
    mobile = models.BigIntegerField()
    email = models.EmailField()
    pwd = models.CharField(max_length=15)
    role = models.CharField(max_length=15)