from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.core.constants import Role

from .managers import CustomUserManager


class User(AbstractUser):
    """Custom user model for the Recruitment ATS."""

    email = models.EmailField(
        unique=True,
        db_index=True,
    )

    phone_number = models.CharField(
        max_length=20,
        blank=True,
    )

    role = models.CharField(
        max_length=30,
        choices=Role.choices,
        default=Role.RECRUITER,
        db_index=True,
    )

    job_title = models.CharField(
        max_length=100,
        blank=True,
    )

    is_email_verified = models.BooleanField(
        default=False,
    )

    objects = CustomUserManager()

    class Meta:
        ordering = ["username"]
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self):
        return f"{self.username} ({self.email})"

    @property
    def full_name(self):
        return self.get_full_name() or self.username