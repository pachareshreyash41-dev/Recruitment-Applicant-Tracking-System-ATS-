"""Reusable field validators."""

import re

from django.core.exceptions import ValidationError
from django.utils import timezone
from django.utils.deconstruct import deconstructible
from django.utils.translation import gettext_lazy as _

_PHONE_SEPARATORS = re.compile(r"[\s().-]")
_PHONE_PATTERN = re.compile(r"\+?\d{7,15}")  # E.164 allows at most 15 digits


def validate_phone_number(value):
    """Accepts +91 98765 43210, (022) 1234-5678, 9876543210 and similar."""
    cleaned = _PHONE_SEPARATORS.sub("", str(value))
    if not _PHONE_PATTERN.fullmatch(cleaned):
        raise ValidationError(
            _("Enter a valid phone number, for example +91 98765 43210."),
            code="invalid_phone",
        )


def validate_future_datetime(value):
    """For interview slots and deadlines: the moment must still be ahead."""
    if timezone.is_naive(value):
        value = timezone.make_aware(value)
    if value <= timezone.now():
        raise ValidationError(_("Choose a date and time in the future."), code="past")


def validate_not_past_date(value):
    """Today or later (for closing dates, start dates)."""
    if value < timezone.localdate():
        raise ValidationError(_("The date cannot be in the past."), code="past")


@deconstructible
class MaxFileSizeValidator:
    """Rejects uploads bigger than *max_mb* megabytes.

        resume = models.FileField(validators=[MaxFileSizeValidator(5)])
    """

    code = "file_too_large"

    def __init__(self, max_mb, message=None):
        self.max_mb = max_mb
        self.message = message

    def __call__(self, value):
        size = getattr(value, "size", None)
        if size is not None and size > self.max_mb * 1024 * 1024:
            raise ValidationError(
                self.message
                or _("The file is too large. The limit is %(max_mb)s MB."),
                code=self.code,
                params={"max_mb": self.max_mb},
            )

    def __eq__(self, other):
        return (
            isinstance(other, MaxFileSizeValidator)
            and self.max_mb == other.max_mb
            and self.message == other.message
        )

    def __hash__(self):
        return hash((self.max_mb, str(self.message)))