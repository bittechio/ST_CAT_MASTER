from django.db import models
from django.contrib.auth.models import User
from django.contrib.postgres.fields import ArrayField


class Project(models.Model):
    
    projectID = models.AutoField(primary_key=True)
    owner = models.ForeignKey(User, verbose_name='User', on_delete=models.CASCADE)
    name = models.TextField(unique=True)
    description = models.TextField(null=True, blank=True)
    timestamp_created = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "project"


class Logbook(models.Model):

    id = models.AutoField(primary_key=True)
    projectID = models.ForeignKey(Project, db_column="projectID", on_delete=models.CASCADE)
    service_location = models.TextField(blank=True, null=True)
    entry_date = models.DateTimeField(blank=True, null=True)
    subject = models.TextField(blank=True, null=True)
    entry = models.TextField(blank=True, null=True)
    author = models.TextField(blank=True, null=True)
    private = models.TextField(null=True, blank=True)
    
    keywords_found = ArrayField(models.CharField(max_length=200), blank=True, null=True)
    category = models.TextField(blank=True, null=True)
    severity = models.TextField(blank=True, null=True)

    class Meta:
        db_table = "logbook"


class CustomRule(models.Model):

    id = models.AutoField(primary_key=True)
    category = models.TextField()
    severity = models.TextField(blank=True, null=True)
    phrases = ArrayField(models.CharField(max_length=200))

    class Meta:
        db_table = "custom_rule"