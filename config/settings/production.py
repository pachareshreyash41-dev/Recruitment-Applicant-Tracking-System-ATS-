"""
Production settings.

Variables marked REQUIRED must be set in the environment (or .env); the app
refuses to start without them instead of silently using an unsafe default.
Run `python manage.py check --deploy` after changing anything here.
"""

from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F401,F403
from .base import (
    BASE_DIR,
    LOGGING,
    MIDDLEWARE,
    REDIS_URL,
    SMTP_BACKEND,
    email_settings,
    env,
)

DEBUG = False

# ---------------------------------------------------------------------------
# Core
# ---------------------------------------------------------------------------

SECRET_KEY = env("DJANGO_SECRET_KEY")  # REQUIRED
if SECRET_KEY.startswith("django-insecure-"):
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY still has the insecure placeholder value. Generate "
        'one with: python -c "import secrets; print(secrets.token_urlsafe(64))"'
    )

ALLOWED_HOSTS = [host for host in env.list("DJANGO_ALLOWED_HOSTS") if host]  # REQUIRED
if not ALLOWED_HOSTS:
    raise ImproperlyConfigured(
        "DJANGO_ALLOWED_HOSTS must list at least one host name, "
        "e.g. ats.example.com"
    )
# Must include the scheme, e.g. https://ats.example.com
CSRF_TRUSTED_ORIGINS = [
    origin for origin in env.list("DJANGO_CSRF_TRUSTED_ORIGINS", default=[]) if origin
]

# Absolute links in emails (interview invitations, offers, ...)
SITE_URL = env("SITE_URL").rstrip("/")  # REQUIRED, e.g. https://ats.example.com

# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------

DATABASES = {"default": env.db("DATABASE_URL")}  # REQUIRED
DATABASES["default"]["ATOMIC_REQUESTS"] = True
DATABASES["default"]["CONN_MAX_AGE"] = env.int("DB_CONN_MAX_AGE", default=60)
DATABASES["default"]["CONN_HEALTH_CHECKS"] = True

# ---------------------------------------------------------------------------
# Cache (Redis database 2)
# ---------------------------------------------------------------------------

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": f"{REDIS_URL}/2",
    }
}

# ---------------------------------------------------------------------------
# Static files: served by WhiteNoise (run `collectstatic` on deploy)
# ---------------------------------------------------------------------------

MIDDLEWARE = [
    MIDDLEWARE[0],  # SecurityMiddleware must stay first
    "whitenoise.middleware.WhiteNoiseMiddleware",
    *MIDDLEWARE[1:],
]

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"
    },
}

# NOTE: WhiteNoise serves static files only, never MEDIA_ROOT. Resumes and
# offer letters are personal data, so do not expose media/ publicly. Serve
# them through a login-protected view (or private object storage with
# signed URLs) when you build the download feature.

# ---------------------------------------------------------------------------
# HTTPS and cookies
# ---------------------------------------------------------------------------

SECURE_SSL_REDIRECT = env.bool("DJANGO_SECURE_SSL_REDIRECT", default=True)
# Let load balancers probe /health/ over plain HTTP without being redirected.
SECURE_REDIRECT_EXEMPT = [r"^health/$"]
# Your reverse proxy (nginx, ALB, ...) must set X-Forwarded-Proto and strip
# any value sent by clients.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# Start with 30 days; raise to a year (31536000) once HTTPS works everywhere.
SECURE_HSTS_SECONDS = env.int("DJANGO_SECURE_HSTS_SECONDS", default=60 * 60 * 24 * 30)
SECURE_HSTS_INCLUDE_SUBDOMAINS = env.bool(
    "DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS", default=True
)
# Preload is hard to undo, so it is opt-in.
SECURE_HSTS_PRELOAD = env.bool("DJANGO_SECURE_HSTS_PRELOAD", default=False)

SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

# ---------------------------------------------------------------------------
# Email (all real values must come from the environment)
# ---------------------------------------------------------------------------

# EMAIL_HOST is REQUIRED while the SMTP backend (the default) is in use.
globals().update(
    email_settings(
        env("EMAIL_BACKEND", default=SMTP_BACKEND),
        default_port=587,
        default_use_tls=True,
        require_host=True,
    )
)
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL")  # REQUIRED
SERVER_EMAIL = DEFAULT_FROM_EMAIL

# ---------------------------------------------------------------------------
# Logging: console only by default (collected by Docker / systemd).
# Set DJANGO_LOG_TO_FILE=True to also write a rotating logs/ats.log.
# ---------------------------------------------------------------------------

if env.bool("DJANGO_LOG_TO_FILE", default=False):
    _log_dir = BASE_DIR / "logs"
    _log_dir.mkdir(exist_ok=True)
    LOGGING["handlers"]["file"] = {
        "class": "logging.handlers.RotatingFileHandler",
        "filename": str(_log_dir / "ats.log"),
        "maxBytes": 10 * 1024 * 1024,
        "backupCount": 5,
        "formatter": "verbose",
    }
    LOGGING["root"]["handlers"].append("file")
    for _logger in LOGGING["loggers"].values():
        _logger["handlers"].append("file")