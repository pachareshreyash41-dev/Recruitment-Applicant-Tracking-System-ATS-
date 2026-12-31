from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from .models import Notification


def get_notification_queryset(user):
    return Notification.objects.filter(recipient=user)


def get_notification(user, notification_id):
    return get_notification_queryset(user).filter(pk=notification_id).first()


@transaction.atomic
def create_notification(
    recipient,
    title,
    message,
    notification_type="general",
    target_url="",
    metadata=None,
    send_email=False,
):
    if not recipient or not getattr(recipient, "pk", None):
        raise ValueError("A valid notification recipient is required.")

    notification = Notification.objects.create(
        recipient=recipient,
        title=title,
        message=message,
        notification_type=notification_type,
        target_url=target_url,
        metadata=metadata or {},
    )

    if send_email:
        from .tasks import send_notification_email

        transaction.on_commit(
            lambda: send_notification_email.delay(notification.pk)
        )

    return notification


def get_unread_count(user):
    return get_notification_queryset(user).filter(is_read=False).count()


def mark_notification_as_read(user, notification_id):
    notification = get_notification(user, notification_id)

    if notification:
        notification.mark_as_read()

    return notification


def mark_all_as_read(user):
    return get_notification_queryset(user).filter(is_read=False).update(
        is_read=True,
        read_at=timezone.now(),
        updated_at=timezone.now(),
    )


def delete_notification(user, notification_id):
    notification = get_notification(user, notification_id)

    if not notification:
        return False

    notification.delete()
    return True


def search_notifications(user, query):
    queryset = get_notification_queryset(user)

    if query:
        queryset = queryset.filter(
            Q(title__icontains=query) | Q(message__icontains=query)
        )

    return queryset


def filter_notifications(user, notification_type=None, status=None):
    queryset = get_notification_queryset(user)

    if notification_type:
        queryset = queryset.filter(notification_type=notification_type)

    if status == "unread":
        queryset = queryset.filter(is_read=False)
    elif status == "read":
        queryset = queryset.filter(is_read=True)

    return queryset


def create_bulk_notifications(
    recipients,
    title,
    message,
    notification_type="general",
    target_url="",
):
    notifications = [
        Notification(
            recipient=recipient,
            title=title,
            message=message,
            notification_type=notification_type,
            target_url=target_url,
        )
        for recipient in recipients
        if getattr(recipient, "pk", None)
    ]

    return Notification.objects.bulk_create(notifications)