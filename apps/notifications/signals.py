from django.apps import apps
from django.db.models.signals import post_save, pre_save
from django.urls import reverse


def get_application_recipient(application):
    candidate = getattr(application, "candidate", None)

    if candidate is None:
        return None

    for attribute in ("user", "created_by"):
        recipient = getattr(candidate, attribute, None)

        if recipient and getattr(recipient, "pk", None):
            return recipient

    return None


def application_pre_save(sender, instance, **kwargs):
    instance._previous_notification_status = None

    if not instance.pk:
        return

    previous = (
        sender.objects
        .filter(pk=instance.pk)
        .values_list("status", flat=True)
        .first()
    )

    instance._previous_notification_status = previous


def application_post_save(sender, instance, created, **kwargs):
    current_status = getattr(instance, "status", None)
    previous_status = getattr(
        instance,
        "_previous_notification_status",
        None,
    )

    if created or previous_status == current_status:
        return

    recipient = get_application_recipient(instance)

    if recipient is None:
        return

    from .services import create_notification

    job = getattr(instance, "job", None)
    job_title = getattr(job, "title", "the job")

    create_notification(
        recipient=recipient,
        title="Application status updated",
        message=(
            f"Application of {instance.candidate} for {job_title} "
            f"has been updated to: {current_status}."
        ),
        target_url=reverse("applications:detail", args=[instance.pk]),
        notification_type="application",
        metadata={
            "application_id": instance.pk,
            "status": str(current_status),
        },
    )


def connect_notification_signals():
    try:
        application_model = apps.get_model(
            "applications",
            "Application",
        )
    except LookupError:
        return

    pre_save.connect(
        application_pre_save,
        sender=application_model,
        dispatch_uid="notifications_application_pre_save",
    )

    post_save.connect(
        application_post_save,
        sender=application_model,
        dispatch_uid="notifications_application_post_save",
    )