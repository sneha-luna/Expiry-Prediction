from django.db import models
from django.conf import settings


class Notification(models.Model):
    NOTIFICATION_TYPES = (
        ("expiry_alert", "Expiry Alert"),
        ("payment", "Payment"),
        ("system", "System"),
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    message = models.TextField()
    type = models.CharField(max_length=30, choices=NOTIFICATION_TYPES, default="expiry_alert")
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
