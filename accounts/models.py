from django.conf import settings
from django.db import models


class RecoveryEmail(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    address = models.EmailField(unique=True)
    last_requested_at = models.DateTimeField(null=True, blank=True)
