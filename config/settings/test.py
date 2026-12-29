"""
Test settings for pytest and CI: fast, isolated, no external services.

- in-memory SQLite (set TEST_DATABASE_URL to test against PostgreSQL in CI)
- fast password hasher
- emails collected in django.core.mail.outbox
- Celery tasks run inline
- uploads go to a temp folder, never into the project's media/
"""

import tempfile
from pathlib import Path

from .base import *  # noqa: F401,F403
from .base import email_settings, env

DEBUG = False
SECRET_KEY = "test-secret-key-not-for-production"
ALLOWED_HOSTS = ["testserver", "localhost"]
SITE_URL = "http://testserver"

if env("TEST_DATABASE_URL", default=""):
    DATABASES = {"default": env.db("TEST_DATABASE_URL")}
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": ":memory:",
        }
    }

PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

globals().update(email_settings("django.core.mail.backends.locmem.EmailBackend"))

CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True
CELERY_BROKER_URL = "memory://"
CELERY_RESULT_BACKEND = "cache+memory://"

MEDIA_ROOT = Path(tempfile.gettempdir()) / "ats_test_media"