from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import BaseModel


class NotificationType(models.TextChoices):
    GENERAL = "general", "General"
    APPLICATION = "application", "Application"
    JOB = "job", "Job"
    INTERVIEW = "interview", "Interview"
    EVALUATION = "evaluation", "Evaluation"
    SYSTEM = "system", "System"
    REMINDER = "reminder", "Reminder"


class Notification(BaseModel):
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(
        max_length=20,
        choices=NotificationType.choices,
        default=NotificationType.GENERAL,
        db_index=True,
    )
    target_url = models.CharField(max_length=500, blank=True)
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    email_sent = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["recipient", "is_read", "-created_at"],
                name="notif_rec_read_created_idx",
            ),
        ]

    def __str__(self):
        return f"{self.title} - {self.recipient}"

    def mark_as_read(self, save=True):
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()

            if save:
                self.save(update_fields=["is_read", "read_at", "updated_at"])

    def mark_as_unread(self, save=True):
        if self.is_read:
            self.is_read = False
            self.read_at = None

            if save:
                self.save(update_fields=["is_read", "read_at", "updated_at"])