"""Small helpers shared by several apps."""

import re
import secrets
import uuid
from pathlib import Path

from django.apps import apps as django_apps
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import FieldDoesNotExist
from django.shortcuts import resolve_url
from django.urls import reverse
from django.utils import timezone
from django.utils.deconstruct import deconstructible
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.text import slugify

# No I, L, O, 0 or 1, so a code read out over the phone is not ambiguous.
_REFERENCE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"


def generate_reference_code(prefix="", length=8):
    """Random human-friendly code such as ``APP-7F3K9Q2X``.

    Random, so uniqueness is not guaranteed. Put ``unique=True`` on the field
    and retry on IntegrityError.
    """
    code = "".join(secrets.choice(_REFERENCE_ALPHABET) for _ in range(length))
    return f"{prefix}-{code}" if prefix else code


def unique_slugify(instance, value, slug_field="slug", max_length=None, fallback="item"):
    """Return a slug for *value* that no other row of the model uses.

    "Senior Python Developer" gives ``senior-python-developer``, then
    ``senior-python-developer-2`` and so on. Soft-deleted rows count as taken.
    Two simultaneous saves can still collide, so keep ``unique=True`` on the
    field as the final guard.
    """
    model = instance.__class__
    if max_length is None:
        max_length = model._meta.get_field(slug_field).max_length or 50

    base = slugify(value)[:max_length].strip("-") or fallback
    queryset = model._base_manager.all()  # unfiltered: includes soft-deleted rows
    if instance.pk is not None:
        queryset = queryset.exclude(pk=instance.pk)

    slug, counter = base, 1
    while queryset.filter(**{slug_field: slug}).exists():
        counter += 1
        suffix = f"-{counter}"
        slug = f"{base[: max_length - len(suffix)].rstrip('-')}{suffix}"
    return slug


def absolute_url(target="/", *args, **kwargs):
    """Full URL for emails and background tasks, which have no request.

    absolute_url("/jobs/")                     -> https://ats.example.com/jobs/
    absolute_url("jobs:job_detail", pk=3)      -> https://ats.example.com/jobs/3/
    """
    if target.startswith("/"):
        path = target
    else:
        path = reverse(target, args=args or None, kwargs=kwargs or None)
    return f"{settings.SITE_URL}{path}"


def get_safe_next_url(request, default="core:dashboard"):
    """The ``next`` parameter if it points at this site, else *default*.

    Protects login and "go back" redirects from open-redirect attacks.
    """
    target = request.POST.get("next") or request.GET.get("next")
    if target and url_has_allowed_host_and_scheme(
        target,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return target
    return resolve_url(default)


def display_name(user):
    """Full name if the user has one, otherwise their login (email/username)."""
    if user is None or not getattr(user, "is_authenticated", False):
        return ""
    get_full_name = getattr(user, "get_full_name", None)
    full_name = get_full_name().strip() if callable(get_full_name) else ""
    return full_name or user.get_username()


def initials(name, max_chars=2):
    """"Jane Doe" -> "JD", "jane.doe@example.com" -> "JD", "" -> "?"."""
    local_part = (name or "").split("@")[0]
    words = [word for word in re.split(r"[\s._-]+", local_part) if word]
    return "".join(word[0] for word in words[:max_chars]).upper() or "?"


def safe_percentage(part, whole, ndigits=1):
    """part / whole as a percentage, 0.0 instead of ZeroDivisionError."""
    if not whole:
        return 0.0
    return round(part * 100 / whole, ndigits)


def model_has_field(model, field_name):
    try:
        model._meta.get_field(field_name)
    except FieldDoesNotExist:
        return False
    return True


def get_model_count(app_label, model_name):
    """Row count of a model, or None if that model does not exist (yet).

    Lets the dashboard work while apps are still being written.
    """
    try:
        model = django_apps.get_model(app_label, model_name)
    except LookupError:
        return None
    return model._default_manager.count()


def user_identity_kwargs(email):
    """Keyword arguments that identify a user by *email* for create_user().

    Works whether the user model logs in with its email (USERNAME_FIELD =
    "email") or with a username that sits next to an email field.
    """
    user_model = get_user_model()
    username_field = user_model.USERNAME_FIELD
    email_field = user_model.get_email_field_name()
    if username_field == email_field:
        return {username_field: email}
    kwargs = {username_field: email.split("@")[0]}
    if model_has_field(user_model, email_field):
        kwargs[email_field] = email
    return kwargs


@deconstructible
class UploadTo:
    """``upload_to`` that stores files under a random name.

        resume = models.FileField(upload_to=UploadTo("resumes"))

    A file called "Jane Doe CV final.pdf" is saved as
    ``resumes/2026/12/3f9c...e1.pdf``. That avoids name clashes and keeps
    personal data out of file names. Keep the original name in a model field
    if you want to show it. Deconstructible, so migrations can store it.
    """

    def __init__(self, folder):
        self.folder = folder.strip("/")

    def __call__(self, instance, filename):
        extension = re.sub(r"[^a-z0-9.]", "", Path(filename).suffix.lower())[:10]
        today = timezone.localdate()
        return f"{self.folder}/{today:%Y/%m}/{uuid.uuid4().hex}{extension}"

    def __eq__(self, other):
        return isinstance(other, UploadTo) and self.folder == other.folder

    def __hash__(self):
        return hash(self.folder)