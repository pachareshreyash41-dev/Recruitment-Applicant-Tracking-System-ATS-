from django.conf import settings
from django.core.validators import (
    MaxValueValidator,
    MinValueValidator,
)
from django.db import models
from django.db.models import Q
from django.utils import timezone

from apps.core.models import BaseModel

from .validators import (
    validate_candidate_phone,
    validate_resume_file,
)


class Candidate(BaseModel):
    """Stores candidate personal and professional information."""

    class Gender(models.TextChoices):
        MALE = "Male", "Male"
        FEMALE = "Female", "Female"
        OTHER = "Other", "Other"
        PREFER_NOT_TO_SAY = "Prefer not to say", "Prefer not to say"

    class Source(models.TextChoices):
        WEBSITE = "Website", "Website"
        LINKEDIN = "LinkedIn", "LinkedIn"
        REFERRAL = "Referral", "Referral"
        JOB_PORTAL = "Job Portal", "Job Portal"
        DIRECT = "Direct", "Direct"
        OTHER = "Other", "Other"

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    email = models.EmailField(max_length=254)

    phone_number = models.CharField(
        max_length=20,
        blank=True,
        validators=[validate_candidate_phone],
    )

    date_of_birth = models.DateField(
        null=True,
        blank=True,
    )

    gender = models.CharField(
        max_length=30,
        choices=Gender.choices,
        blank=True,
    )

    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)

    linkedin_url = models.URLField(blank=True)
    portfolio_url = models.URLField(blank=True)

    current_company = models.CharField(
        max_length=200,
        blank=True,
    )

    current_position = models.CharField(
        max_length=200,
        blank=True,
    )

    years_of_experience = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        default=0,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(60),
        ],
    )

    current_ctc = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )

    expected_ctc = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )

    notice_period_days = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    source = models.CharField(
        max_length=30,
        choices=Source.choices,
        default=Source.WEBSITE,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_candidates",
    )

    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["email"]),
            models.Index(fields=["first_name", "last_name"]),
            models.Index(fields=["source"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["email"],
                condition=Q(deleted_at__isnull=True),
                name="unique_active_candidate_email",
            ),
        ]

    def __str__(self):
        return self.full_name

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def latest_resume(self):
        return self.resumes.order_by("-created_at").first()


class Skill(BaseModel):
    """Master list of candidate skills."""

    name = models.CharField(
        max_length=100,
        unique=True,
    )

    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class CandidateSkill(BaseModel):
    """Connects candidates with their skills."""

    class Proficiency(models.TextChoices):
        BEGINNER = "Beginner", "Beginner"
        INTERMEDIATE = "Intermediate", "Intermediate"
        ADVANCED = "Advanced", "Advanced"
        EXPERT = "Expert", "Expert"

    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name="candidate_skills",
    )

    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name="candidate_skills",
    )

    proficiency = models.CharField(
        max_length=20,
        choices=Proficiency.choices,
        default=Proficiency.INTERMEDIATE,
    )

    years_of_experience = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        default=0,
        validators=[MinValueValidator(0)],
    )

    class Meta:
        ordering = ["skill__name"]
        constraints = [
            models.UniqueConstraint(
                fields=["candidate", "skill"],
                condition=Q(deleted_at__isnull=True),
                name="unique_active_candidate_skill",
            ),
        ]

    def __str__(self):
        return f"{self.candidate.full_name} - {self.skill.name}"


class Resume(BaseModel):
    """Stores candidate resume documents."""

    class Status(models.TextChoices):
        UPLOADED = "Uploaded", "Uploaded"
        PROCESSING = "Processing", "Processing"
        PROCESSED = "Processed", "Processed"
        FAILED = "Failed", "Failed"

    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name="resumes",
    )

    file = models.FileField(
        upload_to="resumes/%Y/%m/",
        validators=[validate_resume_file],
    )

    original_filename = models.CharField(
        max_length=255,
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.UPLOADED,
        db_index=True,
    )

    extracted_text = models.TextField(blank=True)

    processing_error = models.TextField(blank=True)

    is_primary = models.BooleanField(default=False)

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="uploaded_resumes",
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["candidate", "status"]),
        ]

    def __str__(self):
        return f"Resume - {self.candidate.full_name}"

    def save(self, *args, **kwargs):
        if self.file and not self.original_filename:
            self.original_filename = self.file.name.split("/")[-1]

        super().save(*args, **kwargs)


class Education(BaseModel):
    """Stores candidate educational qualifications."""

    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name="education",
    )

    institution = models.CharField(max_length=200)

    degree = models.CharField(max_length=150)

    field_of_study = models.CharField(
        max_length=150,
        blank=True,
    )

    start_date = models.DateField(
        null=True,
        blank=True,
    )

    end_date = models.DateField(
        null=True,
        blank=True,
    )

    grade = models.CharField(max_length=50, blank=True)

    description = models.TextField(blank=True)

    class Meta:
        ordering = ["-end_date", "-created_at"]

    def __str__(self):
        return f"{self.degree} - {self.institution}"


class Experience(BaseModel):
    """Stores candidate employment history."""

    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name="experiences",
    )

    company = models.CharField(max_length=200)

    position = models.CharField(max_length=200)

    employment_type = models.CharField(
        max_length=50,
        blank=True,
    )

    start_date = models.DateField()

    end_date = models.DateField(
        null=True,
        blank=True,
    )

    is_current = models.BooleanField(default=False)

    description = models.TextField(blank=True)

    class Meta:
        ordering = ["-start_date"]

    def __str__(self):
        return f"{self.position} at {self.company}"

    def clean(self):
        from django.core.exceptions import ValidationError

        super().clean()

        if self.end_date and self.end_date < self.start_date:
            raise ValidationError({
                "end_date": "End date cannot be before start date."
            })

        if self.is_current and self.end_date:
            raise ValidationError({
                "end_date": "Current employment cannot have an end date."
            })