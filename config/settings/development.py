"""
Development settings: DEBUG on, console emails, tasks run inline.

Works out of the box with SQLite and no Redis. Used by manage.py by default.
"""

from .base import *  # noqa: F401,F403
from .base import email_settings, env

DEBUG = env.bool("DJANGO_DEBUG", default=True)

ALLOWED_HOSTS = env.list(
    "DJANGO_ALLOWED_HOSTS",
    default=["localhost", "127.0.0.1", "[::1]", "0.0.0.0"],
)
INTERNAL_IPS = ["127.0.0.1"]

# Print emails in the terminal instead of sending them.
globals().update(
    email_settings(
        env("EMAIL_BACKEND", default="django.core.mail.backends.console.EmailBackend")
    )
)

# Run Celery tasks immediately in the same process, so you do not need Redis
# or a worker while developing. Set CELERY_TASK_ALWAYS_EAGER=False in .env to
# test real background processing.
CELERY_TASK_ALWAYS_EAGER = env.bool("CELERY_TASK_ALWAYS_EAGER", default=True)
CELERY_TASK_EAGER_PROPAGATES = True