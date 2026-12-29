from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from apps.core.validators import (
    MaxFileSizeValidator,
    validate_phone_number,
)


ALLOWED_RESUME_EXTENSIONS = getattr(
    settings,
    "RESUME_ALLOWED_EXTENSIONS",
    ["pdf", "doc", "docx"],
)

MAX_RESUME_SIZE_MB = getattr(
    settings,
    "RESUME_MAX_UPLOAD_SIZE_MB",
    5,
)


def validate_resume_extension(value):
    """Allow only configured resume file extensions."""

    extension = Path(value.name).suffix.lower().lstrip(".")

    allowed = {
        ext.lower().lstrip(".")
        for ext in ALLOWED_RESUME_EXTENSIONS
    }

    if extension not in allowed:
        raise ValidationError(
            _("Only PDF, DOC and DOCX resume files are allowed."),
            code="invalid_resume_extension",
        )


def validate_resume_file(value):
    """Validate resume extension and size."""

    validate_resume_extension(value)

    MaxFileSizeValidator(MAX_RESUME_SIZE_MB)(value)


def validate_candidate_phone(value):
    """Validate candidate contact number."""

    if value:
        validate_phone_number(value)