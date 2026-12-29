"""
Tests for apps.core.

Notes:
- test_models.py and test_utils.py declare small throw-away models so the
  abstract base models can be exercised. core has no migrations, so Django
  creates their tables straight from the model classes when the test database
  is built. If core ever gets migrations, move those models to a test-only app.
- make_user() works with any user model that has PermissionsMixin, whether it
  logs in with a username or an email. If your accounts.User has extra
  required fields, pass them as keyword arguments.
"""

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

from apps.core.constants import Role
from apps.core.utils import user_identity_kwargs

TEST_PASSWORD = "S3cret-pass!"


def make_user(name="user", *roles, password=TEST_PASSWORD, **extra):
    """Create a user ``<name>@example.com`` that belongs to the given roles."""
    user_model = get_user_model()
    user = user_model._default_manager.create_user(
        password=password, **user_identity_kwargs(f"{name}@example.com"), **extra
    )
    for role in roles:
        group, _ = Group.objects.get_or_create(name=Role(role).value)
        user.groups.add(group)
    return user