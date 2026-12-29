"""
Base settings shared by every environment.

development.py, production.py and test.py all start with
``from .base import *`` and then override what they need.

Configuration is read from real environment variables first and from a
``.env`` file in the project root second (copy ``.env.example`` to ``.env``).
"""

from pathlib import Path

import django
import environ

# config/settings/base.py -> settings/ -> config/ -> project root
BASE_DIR = Path(__file__).resolve().parent.parent.parent

env = environ.Env()

_env_file = BASE_DIR / ".env"
if _env_file.is_file():
    # Variables already present in the real environment are NOT overwritten,
    # so Docker / CI / systemd values always win over the .env file.
    environ.Env.read_env(str(_env_file))

SMTP_BACKEND = "django.core.mail.backends.smtp.EmailBackend"


def email_settings(
    backend, *, default_port=25, default_use_tls=False, require_host=False
):
    """
    Build the email settings for the installed Django version.

    Django 6.1 replaced EMAIL_BACKEND / EMAIL_HOST / EMAIL_PORT / ... with a
    single MAILERS setting, deprecated the old names and refuses to start when
    both styles are present. Each settings module therefore applies
    ``globals().update(email_settings(...))`` instead of setting the old names
    directly. That keeps the project warning-free on Django 6.1+ and working
    on Django 5.2 LTS.

    The SMTP details come from EMAIL_HOST, EMAIL_PORT, EMAIL_HOST_USER,
    EMAIL_HOST_PASSWORD and EMAIL_USE_TLS.
    """
    is_smtp = backend == SMTP_BACKEND
    if require_host and is_smtp:
        host = env("EMAIL_HOST")  # REQUIRED
    else:
        host = env("EMAIL_HOST", default="localhost")
    port = env.int("EMAIL_PORT", default=default_port)
    username = env("EMAIL_HOST_USER", default="")
    password = env("EMAIL_HOST_PASSWORD", default="")
    use_tls = env.bool("EMAIL_USE_TLS", default=default_use_tls)
    timeout = 10

    if django.VERSION >= (6, 1):
        # Only the SMTP backend takes options; console / locmem take none.
        options = {}
        if is_smtp:
            options = {
                "host": host,
                "port": port,
                "username": username,
                "password": password,
                "use_tls": use_tls,
                "timeout": timeout,
            }
        return {"MAILERS": {"default": {"BACKEND": backend, "OPTIONS": options}}}

    return {
        "EMAIL_BACKEND": backend,
        "EMAIL_HOST": host,
        "EMAIL_PORT": port,
        "EMAIL_HOST_USER": username,
        "EMAIL_HOST_PASSWORD": password,
        "EMAIL_USE_TLS": use_tls,
        "EMAIL_TIMEOUT": timeout,
    }


# ---------------------------------------------------------------------------
# Core
# ---------------------------------------------------------------------------

# Placeholder so development works without a .env file.
# production.py replaces it with a required variable and rejects this value.
SECRET_KEY = env("DJANGO_SECRET_KEY", default="django-insecure-dev-only-change-me")
DEBUG = env.bool("DJANGO_DEBUG", default=False)
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=[])

# Admin lives at /admin/ by default; change it in production (must end in "/").
ADMIN_URL = env("DJANGO_ADMIN_URL", default="admin/")

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# ---------------------------------------------------------------------------
# Applications
# ---------------------------------------------------------------------------

DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
]

THIRD_PARTY_APPS = [
    "django_filters",
]

LOCAL_APPS = [
    "apps.core",
    "apps.accounts",
    "apps.candidates",
    "apps.jobs",
    "apps.applications",
    "apps.interviews",
    "apps.evaluations",
    "apps.notifications",
    "apps.analytics",
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS


# ---------------------------------------------------------------------------
# Middleware
# ---------------------------------------------------------------------------

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "apps.core.middleware.NoCacheForAuthenticatedMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# ---------------------------------------------------------------------------
# Templates
# ---------------------------------------------------------------------------

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.notifications.context_processors.notification_context",
            ],
        },
    },
]


# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------
# Set DATABASE_URL (e.g. postgres://user:pass@localhost:5432/ats) to use
# PostgreSQL. Without it, a local SQLite file is used.

if env("DATABASE_URL", default=""):
    DATABASES = {"default": env.db("DATABASE_URL")}
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

DATABASES["default"]["ATOMIC_REQUESTS"] = True


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------

# Must be set before the first `migrate`; changing it later is painful.
AUTH_USER_MODEL = "accounts.User"

LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "core:dashboard"
LOGOUT_REDIRECT_URL = "accounts:login"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Log recruiters out after a working day.
SESSION_COOKIE_AGE = env.int("SESSION_COOKIE_AGE", default=60 * 60 * 8)


# ---------------------------------------------------------------------------
# Internationalisation
# ---------------------------------------------------------------------------

LANGUAGE_CODE = "en-us"
TIME_ZONE = env("DJANGO_TIME_ZONE", default="UTC")  # e.g. Asia/Kolkata
USE_I18N = True
USE_TZ = True


# ---------------------------------------------------------------------------
# Static and media files
# ---------------------------------------------------------------------------

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"  # collectstatic output
STATICFILES_DIRS = [BASE_DIR / "static"]

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"  # uploaded resumes, avatars, offer letters

# Project-specific upload rules (used by apps/candidates/validators.py)
RESUME_MAX_UPLOAD_SIZE_MB = env.int("RESUME_MAX_UPLOAD_SIZE_MB", default=5)
RESUME_ALLOWED_EXTENSIONS = ["pdf", "doc", "docx"]


# ---------------------------------------------------------------------------
# Email
# ---------------------------------------------------------------------------

# Sets MAILERS on Django 6.1+, or the classic EMAIL_* names on older versions.
globals().update(email_settings(env("EMAIL_BACKEND", default=SMTP_BACKEND)))

DEFAULT_FROM_EMAIL = env(
    "DEFAULT_FROM_EMAIL", default="Recruitment ATS <no-reply@example.com>"
)
SERVER_EMAIL = DEFAULT_FROM_EMAIL


# ---------------------------------------------------------------------------
# Project settings
# ---------------------------------------------------------------------------

SITE_NAME = "Recruitment ATS"
# Used to build absolute links in emails sent from Celery tasks, where there
# is no request object to take the domain from.
SITE_URL = env("SITE_URL", default="http://localhost:8000").rstrip("/")

DEFAULT_PAGE_SIZE = 20


# ---------------------------------------------------------------------------
# Redis / Celery
# ---------------------------------------------------------------------------
# REDIS_URL is the server only, with no database number. The broker uses
# database 0, task results 1, and (in production) the cache 2.

REDIS_URL = env("REDIS_URL", default="redis://localhost:6379").rstrip("/")

CELERY_BROKER_URL = env("CELERY_BROKER_URL", default=f"{REDIS_URL}/0")
CELERY_RESULT_BACKEND = env("CELERY_RESULT_BACKEND", default=f"{REDIS_URL}/1")
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = 30 * 60  # hard kill after 30 minutes
CELERY_TASK_SOFT_TIME_LIMIT = 25 * 60  # raises SoftTimeLimitExceeded first
CELERY_RESULT_EXPIRES = 60 * 60 * 24
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

# Run tasks inline instead of sending them to a worker (no Redis needed).
CELERY_TASK_ALWAYS_EAGER = env.bool("CELERY_TASK_ALWAYS_EAGER", default=False)
CELERY_TASK_EAGER_PROPAGATES = True

# Periodic tasks (run with `celery -A config beat`). Example:
#
# from celery.schedules import crontab
#
# CELERY_BEAT_SCHEDULE = {
#     "send-interview-reminders": {
#         "task": "apps.interviews.tasks.send_interview_reminders",
#         "schedule": crontab(minute="*/30"),
#     },
# }


# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

LOG_LEVEL = env("DJANGO_LOG_LEVEL", default="INFO")

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "{asctime} {levelname} {name} [{process:d}] {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
    },
    "root": {"handlers": ["console"], "level": LOG_LEVEL},
    "loggers": {
        "django": {"handlers": ["console"], "level": LOG_LEVEL, "propagate": False},
        # Every module under apps/ that does logging.getLogger(__name__)
        "apps": {"handlers": ["console"], "level": LOG_LEVEL, "propagate": False},
    },
}