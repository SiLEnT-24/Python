from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django1.models import assignment, trnassignment

class Detail(models.Model):
    assignmentno = models.IntegerField(unique=True)
    subject = models.CharField(max_length=50, blank=True)
    category = models.CharField(max_length=50, blank=True)
    priority = models.CharField(max_length=6, default='Medium', choices=[(x, x) for x in ('Low', 'Medium', 'High')])
    due = models.DateField(null=True, blank=True)

class Feedback(models.Model):  # one row per review, so history is kept
    assignmentno = models.IntegerField()
    marks = models.PositiveSmallIntegerField()
    text = models.TextField(max_length=2000)
    created = models.DateTimeField(auto_now_add=True)

class Message(models.Model):
    assignmentno = models.IntegerField()
    sender = models.CharField(max_length=50)
    recipient = models.CharField(max_length=50)  # student email or 'admin'
    text = models.TextField(max_length=2000)
    read = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

class Notice(models.Model):
    to = models.CharField(max_length=50, blank=True)  # blank = all students
    text = models.CharField(max_length=300)
    created = models.DateTimeField(auto_now_add=True)

@receiver(post_save, sender=assignment)
def uploaded(sender, instance, created, **kw):
    if created:
        Notice.objects.create(to='admin', text=f'New assignment #{instance.pk}: {instance.assigntitle}')
        Notice.objects.create(to=instance.emailid, text=f'Upload confirmed: {instance.assigntitle}')

@receiver(post_save, sender=trnassignment)
def solved(sender, instance, created, **kw):
    if created:
        Notice.objects.create(to=instance.emailid, text=f'Solution available for assignment #{instance.assignmentno}')
