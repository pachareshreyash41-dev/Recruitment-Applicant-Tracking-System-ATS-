from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.notifications.models import Notification

User = get_user_model()


class NotificationModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="notificationuser",
            email="notification@example.com",
            password="TestPass123!",
        )

    def test_create_notification(self):
        notification = Notification.objects.create(
            recipient=self.user,
            title="Application update",
            message="Your application has been updated.",
        )

        self.assertEqual(notification.recipient, self.user)
        self.assertFalse(notification.is_read)

    def test_mark_as_read(self):
        notification = Notification.objects.create(
            recipient=self.user,
            title="Interview scheduled",
            message="Your interview has been scheduled.",
        )

        notification.mark_as_read()

        notification.refresh_from_db()
        self.assertTrue(notification.is_read)
        self.assertIsNotNone(notification.read_at)

    def test_mark_as_unread(self):
        notification = Notification.objects.create(
            recipient=self.user,
            title="Interview scheduled",
            message="Your interview has been scheduled.",
        )

        notification.mark_as_read()
        notification.mark_as_unread()

        notification.refresh_from_db()
        self.assertFalse(notification.is_read)
        self.assertIsNone(notification.read_at)