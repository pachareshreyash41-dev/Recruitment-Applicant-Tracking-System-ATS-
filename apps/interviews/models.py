from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from apps.core.models import BaseModel


class Interview(BaseModel):

    class InterviewType(models.TextChoices):
        TECHNICAL = "Technical", "Technical"
        HR = "HR", "HR"
        MANAGERIAL = "Managerial", "Managerial"
        CULTURE_FIT = "Culture Fit", "Culture Fit"
        FINAL = "Final", "Final"
        OTHER = "Other", "Other"

    class InterviewMode(models.TextChoices):
        ONLINE = "Online", "Online"
        ONSITE = "Onsite", "Onsite"
        PHONE = "Phone", "Phone"

    class Status(models.TextChoices):
        SCHEDULED = "Scheduled", "Scheduled"
        CONFIRMED = "Confirmed", "Confirmed"
        IN_PROGRESS = "In Progress", "In Progress"
        COMPLETED = "Completed", "Completed"
        CANCELLED = "Cancelled", "Cancelled"
        RESCHEDULED = "Rescheduled", "Rescheduled"
        NO_SHOW = "No Show", "No Show"

    class Recommendation(models.TextChoices):
        STRONG_HIRE = "Strong Hire", "Strong Hire"
        HIRE = "Hire", "Hire"
        HOLD = "Hold", "Hold"
        REJECT = "Reject", "Reject"

    application = models.ForeignKey(
        "applications.Application",
        on_delete=models.PROTECT,
        related_name="interviews",
    )

    title = models.CharField(max_length=200)
    interview_type = models.CharField(
        max_length=20,
        choices=InterviewType.choices,
        default=InterviewType.TECHNICAL,
    )
    mode = models.CharField(
        max_length=20,
        choices=InterviewMode.choices,
        default=InterviewMode.ONLINE,
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SCHEDULED,
        db_index=True,
    )

    scheduled_at = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(
        default=60,
        validators=[MinValueValidator(15), MaxValueValidator(480)],
    )
    timezone_name = models.CharField(max_length=64, default="Asia/Kolkata")

    meeting_link = models.URLField(blank=True)
    location = models.CharField(max_length=255, blank=True)
    meeting_instructions = models.TextField(blank=True)

    interviewers = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="conducted_interviews",
        blank=True,
    )

    round_number = models.PositiveSmallIntegerField(default=1)
    candidate_notes = models.TextField(blank=True)
    internal_notes = models.TextField(blank=True)

    feedback = models.TextField(blank=True)
    rating = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    recommendation = models.CharField(
        max_length=20,
        choices=Recommendation.choices,
        blank=True,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_interviews",
    )

    completed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancellation_reason = models.TextField(blank=True)

    reminder_sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["scheduled_at"]
        indexes = [
            models.Index(fields=["status", "scheduled_at"]),
            models.Index(fields=["application", "round_number"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["application", "round_number"],
                condition=models.Q(deleted_at__isnull=True),
                name="unique_active_interview_round",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(rating__isnull=True)
                    | models.Q(rating__gte=1, rating__lte=5)
                ),
                name="interview_rating_between_1_and_5",
            ),
        ]

    def __str__(self):
        return f"{self.title} - {self.application}"

    @property
    def is_upcoming(self):
        return (
            self.scheduled_at > timezone.now()
            and self.status in {
                self.Status.SCHEDULED,
                self.Status.CONFIRMED,
                self.Status.RESCHEDULED,
            }
        )

    @property
    def is_past(self):
        return self.scheduled_at < timezone.now()

    @property
    def end_time(self):
        from datetime import timedelta

        return self.scheduled_at + timedelta(
            minutes=self.duration_minutes
        )

    def clean(self):
        if self.scheduled_at and self.scheduled_at <= timezone.now():
            if self._state.adding:
                raise ValidationError({
                    "scheduled_at": "Interview must be scheduled in the future."
                })

        if self.mode == self.InterviewMode.ONLINE and not self.meeting_link:
            raise ValidationError({
                "meeting_link": "Meeting link is required for online interviews."
            })

        if self.mode == self.InterviewMode.ONSITE and not self.location:
            raise ValidationError({
                "location": "Location is required for onsite interviews."
            })

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def mark_completed(self):
        self.status = self.Status.COMPLETED
        self.completed_at = timezone.now()
        self.save()

    def cancel(self, reason=""):
        self.status = self.Status.CANCELLED
        self.cancelled_at = timezone.now()
        self.cancellation_reason = reason
        self.save()