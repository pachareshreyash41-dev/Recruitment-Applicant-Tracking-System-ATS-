from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from apps.core.models import BaseModel


class Application(BaseModel):
    class Status(models.TextChoices):
        APPLIED = "Applied", "Applied"
        SCREENING = "Screening", "Screening"
        SHORTLISTED = "Shortlisted", "Shortlisted"
        INTERVIEW = "Interview", "Interview"
        OFFERED = "Offered", "Offered"
        HIRED = "Hired", "Hired"
        REJECTED = "Rejected", "Rejected"
        WITHDRAWN = "Withdrawn", "Withdrawn"

    class Source(models.TextChoices):
        WEBSITE = "Website", "Company Website"
        LINKEDIN = "LinkedIn", "LinkedIn"
        REFERRAL = "Referral", "Employee Referral"
        JOB_PORTAL = "Job Portal", "Job Portal"
        RECRUITER = "Recruiter", "Recruiter"
        OTHER = "Other", "Other"

    candidate = models.ForeignKey(
        "candidates.Candidate",
        on_delete=models.PROTECT,
        related_name="applications",
    )
    job = models.ForeignKey(
        "jobs.Job",
        on_delete=models.PROTECT,
        related_name="applications",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.APPLIED,
        db_index=True,
    )
    source = models.CharField(
        max_length=20,
        choices=Source.choices,
        default=Source.WEBSITE,
    )
    cover_letter = models.TextField(blank=True)
    expected_salary = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )
    notice_period_days = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )
    recruiter_notes = models.TextField(blank=True)
    rating = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )

    applied_at = models.DateTimeField(default=timezone.now, editable=False)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    shortlisted_at = models.DateTimeField(null=True, blank=True)
    interviewed_at = models.DateTimeField(null=True, blank=True)
    offered_at = models.DateTimeField(null=True, blank=True)
    hired_at = models.DateTimeField(null=True, blank=True)
    rejected_at = models.DateTimeField(null=True, blank=True)
    withdrawn_at = models.DateTimeField(null=True, blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_applications",
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_applications",
    )

    class Meta:
        ordering = ["-applied_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["candidate", "job"],
                condition=models.Q(deleted_at__isnull=True),
                name="unique_active_candidate_job_application",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(rating__isnull=True)
                    | models.Q(rating__gte=1, rating__lte=5)
                ),
                name="application_rating_between_1_and_5",
            ),
        ]
        indexes = [
            models.Index(fields=["status", "applied_at"]),
            models.Index(fields=["job", "status"]),
            models.Index(fields=["candidate", "applied_at"]),
            models.Index(fields=["assigned_to", "status"]),
        ]

    def __str__(self):
        return f"{self.candidate} - {self.job}"

    @property
    def is_active(self):
        return self.status not in {
            self.Status.HIRED,
            self.Status.REJECTED,
            self.Status.WITHDRAWN,
        }

    @property
    def is_terminal(self):
        return not self.is_active

    def change_status(self, new_status):
        valid_statuses = self.Status.values

        if new_status not in valid_statuses:
            raise ValueError("Invalid application status.")

        self.status = new_status
        now = timezone.now()

        if new_status == self.Status.SCREENING and not self.reviewed_at:
            self.reviewed_at = now
        elif new_status == self.Status.SHORTLISTED and not self.shortlisted_at:
            self.shortlisted_at = now
        elif new_status == self.Status.INTERVIEW and not self.interviewed_at:
            self.interviewed_at = now
        elif new_status == self.Status.OFFERED and not self.offered_at:
            self.offered_at = now
        elif new_status == self.Status.HIRED and not self.hired_at:
            self.hired_at = now
        elif new_status == self.Status.REJECTED and not self.rejected_at:
            self.rejected_at = now
        elif new_status == self.Status.WITHDRAWN and not self.withdrawn_at:
            self.withdrawn_at = now

        self.save()

    def clean(self):
        from django.core.exceptions import ValidationError

        # Only when applying. Existing applications must stay editable after
        # the job is closed or its deadline has passed.
        if self._state.adding and self.candidate_id and self.job_id:
            if self.job.status != "Published":
                raise ValidationError(
                    {"job": "Applications can only be submitted to published jobs."}
                )

            if (
                self.job.application_deadline
                and self.job.application_deadline < timezone.localdate()
            ):
                raise ValidationError(
                    {"job": "The application deadline for this job has passed."}
                )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)