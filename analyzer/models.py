from django.conf import settings
from django.db import models


class Practise(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    result = models.JSONField(null=True, blank=True)
    session_key = models.CharField(max_length=40)
    question = models.TextField()
    code = models.TextField()
    expected_answer = models.TextField()
    language = models.CharField(max_length=2, default="uz")
    created_at = models.DateTimeField(auto_now_add=True)


class AnalysisRecord(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    error_message = models.TextField()
    result = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
