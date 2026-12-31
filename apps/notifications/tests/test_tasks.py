from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings

from apps.notifications.models import Notification
from apps.notifications.tasks import (
    delete_old_read_notifications,
    send_notification_email,
)

User = get_user_model()


@override_settings(DEFAULT_FROM_EMAIL="noreply@example.com")
class NotificationTaskTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="taskuser",
            email="task@example.com",
            password="TestPass123!",
        )

        self.notification = Notification.objects.create(
            recipient=self.user,
            title="Task notification",
            message="Notification email test.",
        )

    @patch("apps.notifications.tasks.send_mail")
    def test_send_notification_email(self, mock_send_mail):
        mock_send_mail.return_value = 1

        result = send_notification_email.run(self.notification.pk)

        self.assertTrue(result)
        mock_send_mail.assert_called_once()

        self.notification.refresh_from_db()
        self.assertTrue(self.notification.email_sent)

    @patch("apps.notifications.tasks.send_mail")
    def test_email_is_not_sent_twice(self, mock_send_mail):
        self.notification.email_sent = True
        self.notification.save()

        result = send_notification_email.run(self.notification.pk)

        self.assertFalse(result)
        mock_send_mail.assert_not_called()

    def test_missing_notification_returns_false(self):
        result = send_notification_email.run(999999)
        self.assertFalse(result)

    def test_delete_old_read_notifications(self):
        from django.utils import timezone
        from datetime import timedelta

        old_notification = Notification.objects.create(
            recipient=self.user,
            title="Old notification",
            message="Old message",
            is_read=True,
            read_at=timezone.now() - timedelta(days=120),
        )

        deleted_count = delete_old_read_notifications.run(days=90)

        self.assertGreaterEqual(deleted_count, 1)
        self.assertFalse(
            Notification.objects.filter(pk=old_notification.pk).exists()
        )