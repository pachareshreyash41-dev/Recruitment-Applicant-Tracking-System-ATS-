"""
Celery application for the Recruitment ATS.

Run a worker:     celery -A config worker -l info
Run the scheduler: celery -A config beat -l info

All options live in the Django settings and start with ``CELERY_``.
"""

import os

from celery import Celery

# Same default as manage.py. In Docker / systemd, set DJANGO_SETTINGS_MODULE
# explicitly (config.settings.production) for the worker and beat processes.
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

app = Celery("config")

# Read every Django setting whose name starts with CELERY_.
app.config_from_object("django.conf:settings", namespace="CELERY")

# Find tasks.py in every installed app (apps.candidates.tasks, ...).
app.autodiscover_tasks()


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    """Smoke test: ``debug_task.delay()`` should print in the worker log."""
    print(f"Request: {self.request!r}")