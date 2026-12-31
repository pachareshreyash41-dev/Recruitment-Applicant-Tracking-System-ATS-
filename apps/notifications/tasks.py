from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from .models import Notification


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=3,
)
def send_notification_email(self, notification_id):
    notification = (
        Notification.objects
        .select_related("recipient")
        .filter(pk=notification_id)
        .first()
    )

    if not notification or notification.email_sent:
        return False

    recipient_email = getattr(notification.recipient, "email", "")

    if not recipient_email:
        return False

    send_mail(
        subject=notification.title,
        message=notification.message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient_email],
        fail_silently=False,
    )

    notification.email_sent = True
    notification.save(update_fields=["email_sent", "updated_at"])

    return True


@shared_task
def delete_old_read_notifications(days=90):
    from django.utils import timezone
    from datetime import timedelta

    cutoff = timezone.now() - timedelta(days=days)

    queryset = Notification.objects.filter(
        is_read=True,
        read_at__lt=cutoff,
    )

    deleted_count, _ = queryset.delete()
    return deleted_count


@shared_task
def send_unread_notification_reminders():
    """
    Send reminder emails for unread notifications.

    This task only sends reminders for notifications that have not
    already been emailed.
    """
    notification_ids = list(
        Notification.objects.filter(
            is_read=False,
            email_sent=False,
        ).values_list("pk", flat=True)[:500]
    )

    for notification_id in notification_ids:
        send_notification_email.delay(notification_id)

    return len(notification_ids)