import logging
from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from .models import Interview


logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=3,
)
def send_interview_reminders(self):
    now = timezone.now()
    reminder_window = now + timedelta(hours=1)

    interviews = Interview.objects.filter(
        scheduled_at__gte=now,
        scheduled_at__lte=reminder_window,
        reminder_sent_at__isnull=True,
        status__in=[
            Interview.Status.SCHEDULED,
            Interview.Status.CONFIRMED,
            Interview.Status.RESCHEDULED,
        ],
        deleted_at__isnull=True,
    ).select_related(
        "application",
        "application__candidate",
        "application__job",
    ).prefetch_related("interviewers")

    sent_count = 0

    for interview in interviews:
        try:
            send_single_interview_reminder(interview)

            interview.reminder_sent_at = timezone.now()
            interview.save(update_fields=["reminder_sent_at", "updated_at"])

            sent_count += 1

        except Exception:
            logger.exception(
                "Failed to process reminder for interview %s",
                interview.pk,
            )
            raise

    return {
        "status": "completed",
        "reminders_processed": sent_count,
    }


def send_single_interview_reminder(interview):
    """
    Notification integration point.

    Replace this log statement with your email/notification service.
    Do not mark the reminder as sent until the notification service
    confirms successful delivery.
    """
    logger.info(
        "Interview reminder: interview_id=%s candidate=%s scheduled_at=%s",
        interview.pk,
        interview.application.candidate,
        interview.scheduled_at,
    )


@shared_task
def mark_overdue_interviews():
    updated = Interview.objects.filter(
        scheduled_at__lt=timezone.now(),
        status__in=[
            Interview.Status.SCHEDULED,
            Interview.Status.CONFIRMED,
            Interview.Status.RESCHEDULED,
        ],
        deleted_at__isnull=True,
    ).update(status=Interview.Status.NO_SHOW)

    return {
        "status": "completed",
        "marked_no_show": updated,
    }


@shared_task
def delete_old_cancelled_interviews(days=365):
    cutoff = timezone.now() - timedelta(days=days)

    old_interviews = Interview.objects.filter(
        status=Interview.Status.CANCELLED,
        cancelled_at__lt=cutoff,
        deleted_at__isnull=True,
    )

    count = old_interviews.count()

    for interview in old_interviews.iterator():
        interview.delete()

    return {
        "status": "completed",
        "deleted_count": count,
    }