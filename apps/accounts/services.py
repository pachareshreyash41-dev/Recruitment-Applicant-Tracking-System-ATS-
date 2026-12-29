from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import IntegrityError, transaction

from apps.core.constants import Role
from apps.core.permissions import clear_role_cache

User = get_user_model()


@transaction.atomic
def register_user(*, username, email, password, first_name="", last_name=""):
    """Register a new recruiter account."""

    email = email.strip().lower()

    if User.objects.filter(email__iexact=email).exists():
        raise ValueError("An account with this email already exists.")

    try:
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            role="Recruiter",
        )
    except IntegrityError as exc:
        raise ValueError(
            "Unable to create account. Username or email may already exist."
        ) from exc

    sync_role_group(user)

    return user


def sync_role_group(user):
    """Put the user in the group that matches the ``role`` field."""
    user.groups.remove(*Group.objects.filter(name__in=Role.values))
    group, _ = Group.objects.get_or_create(name=user.role)
    user.groups.add(group)
    clear_role_cache(user)


def get_user_by_email(email):
    """Retrieve an active user using their email address."""

    if not email:
        return None

    return User.objects.filter(
        email__iexact=email.strip(),
        is_active=True,
    ).first()


@transaction.atomic
def update_user_profile(user, cleaned_data):
    """Update permitted user profile fields."""

    allowed_fields = {
        "first_name",
        "last_name",
        "email",
        "phone_number",
        "job_title",
    }

    update_fields = []

    for field, value in cleaned_data.items():
        if field in allowed_fields:
            setattr(user, field, value)
            update_fields.append(field)

    if update_fields:
        user.save(update_fields=update_fields)

    return user


def deactivate_user(user):
    """Deactivate an account without deleting its records."""

    if not user or not user.pk:
        raise ValueError("A saved user instance is required.")

    user.is_active = False
    user.save(update_fields=["is_active"])

    return user


def activate_user(user):
    """Reactivate a previously deactivated account."""

    if not user or not user.pk:
        raise ValueError("A saved user instance is required.")

    user.is_active = True
    user.save(update_fields=["is_active"])

    return user