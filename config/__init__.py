"""Project configuration package."""

# Load the Celery app whenever Django starts, so that @shared_task
# decorators in the apps always bind to it.
from .celery import app as celery_app

__all__ = ("celery_app",)