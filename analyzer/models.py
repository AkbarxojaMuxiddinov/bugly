from django.db import models


class Practise(models.Model):
    session_key = models.CharField(max_length=40)
    question = models.TextField()
    code = models.TextField()
    expected_answer = models.TextField()
    language = models.CharField(max_length=2, default="uz")
    created_at = models.DateTimeField(auto_now_add=True)
