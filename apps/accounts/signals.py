import logging

from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver

logger = logging.getLogger(__name__)

User = get_user_model()


@receiver(post_save, sender=User, dispatch_uid="accounts_user_created")
def user_created_handler(sender, instance, created, **kwargs):
    """Log account creation events."""

    if created:
        logger.info(
            "New user account created: user_id=%s username=%s",
            instance.pk,
            instance.username,
        )