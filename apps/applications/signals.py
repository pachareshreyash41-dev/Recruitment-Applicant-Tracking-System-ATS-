from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.utils import timezone

from .models import Application


@receiver(
    pre_save,
    sender=Application,
    dispatch_uid="applications_track_status_timestamps",
)
def track_application_status_timestamps(sender, instance, **kwargs):
    """
    Automatically record the first time an application enters
    a particular workflow status.
    """
    if not instance.pk:
        return

    previous = (
        sender.objects.filter(pk=instance.pk)
        .only("status")
        .first()
    )

    if not previous or previous.status == instance.status:
        return

    now = timezone.now()

    timestamp_fields = {
        Application.Status.SCREENING: "reviewed_at",
        Application.Status.SHORTLISTED: "shortlisted_at",
        Application.Status.INTERVIEW: "interviewed_at",
        Application.Status.OFFERED: "offered_at",
        Application.Status.HIRED: "hired_at",
        Application.Status.REJECTED: "rejected_at",
        Application.Status.WITHDRAWN: "withdrawn_at",
    }

    field = timestamp_fields.get(instance.status)

    if field and not getattr(instance, field):
        setattr(instance, field, now)