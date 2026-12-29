from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone

from apps.core.models import BaseModel


class Department(BaseModel):
    """Company departments."""

    name = models.CharField(max_length=150, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class JobCategory(BaseModel):
    """Categories used to classify job openings."""

    name = models.CharField(max_length=150, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Job(BaseModel):
    """Main job posting model."""

    class EmploymentType(models.TextChoices):
        FULL_TIME = "Full Time", "Full Time"
        PART_TIME = "Part Time", "Part Time"
        CONTRACT = "Contract", "Contract"
        INTERNSHIP = "Internship", "Internship"
        TEMPORARY = "Temporary", "Temporary"

    class WorkMode(models.TextChoices):
        ONSITE = "Onsite", "Onsite"
        REMOTE = "Remote", "Remote"
        HYBRID = "Hybrid", "Hybrid"

    class ExperienceLevel(models.TextChoices):
        ENTRY = "Entry", "Entry Level"
        JUNIOR = "Junior", "Junior"
        MID = "Mid", "Mid Level"
        SENIOR = "Senior", "Senior"
        LEAD = "Lead", "Lead"

    class Status(models.TextChoices):
        DRAFT = "Draft", "Draft"
        PUBLISHED = "Published", "Published"
        PAUSED = "Paused", "Paused"
        CLOSED = "Closed", "Closed"

    title = models.CharField(max_length=200, db_index=True)

    slug = models.SlugField(
        max_length=220,
        unique=True,
        blank=True,
    )

    description = models.TextField()

    responsibilities = models.TextField(blank=True)

    requirements = models.TextField()

    qualifications = models.TextField(blank=True)

    benefits = models.TextField(blank=True)

    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="jobs",
    )

    category = models.ForeignKey(
        JobCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="jobs",
    )

    recruiter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="managed_jobs",
    )

    employment_type = models.CharField(
        max_length=30,
        choices=EmploymentType.choices,
        default=EmploymentType.FULL_TIME,
    )

    work_mode = models.CharField(
        max_length=20,
        choices=WorkMode.choices,
        default=WorkMode.ONSITE,
    )

    experience_level = models.CharField(
        max_length=20,
        choices=ExperienceLevel.choices,
        default=ExperienceLevel.ENTRY,
    )

    min_experience = models.PositiveSmallIntegerField(
        default=0,
    )

    max_experience = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    min_salary = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )

    max_salary = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )

    salary_currency = models.CharField(
        max_length=10,
        default="INR",
    )

    openings = models.PositiveIntegerField(default=1)

    location = models.CharField(max_length=200, blank=True)

    country = models.CharField(max_length=100, default="India")

    skills_required = models.TextField(
        blank=True,
        help_text="Comma-separated required skills.",
    )

    application_deadline = models.DateField(
        null=True,
        blank=True,
    )

    published_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )

    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "published_at"]),
            models.Index(fields=["employment_type", "work_mode"]),
            models.Index(fields=["location"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(max_experience__isnull=True)
                    | Q(max_experience__gte=models.F("min_experience"))
                ),
                name="job_max_experience_gte_min",
            ),
            models.CheckConstraint(
                condition=(
                    Q(min_salary__isnull=True)
                    | Q(max_salary__isnull=True)
                    | Q(max_salary__gte=models.F("min_salary"))
                ),
                name="job_max_salary_gte_min",
            ),
        ]

    def __str__(self):
        return self.title

    @property
    def is_open(self):
        return (
            self.status == self.Status.PUBLISHED
            and (
                self.application_deadline is None
                or self.application_deadline >= timezone.localdate()
            )
        )

    @property
    def skills_list(self):
        return [
            skill.strip()
            for skill in self.skills_required.split(",")
            if skill.strip()
        ]

    def publish(self):
        if self.application_deadline:
            if self.application_deadline < timezone.localdate():
                raise ValueError(
                    "Cannot publish a job with an expired deadline."
                )

        self.status = self.Status.PUBLISHED

        if not self.published_at:
            self.published_at = timezone.now()

        self.save(update_fields=["status", "published_at"])

        return self

    def close(self):
        self.status = self.Status.CLOSED
        self.save(update_fields=["status"])

        return self