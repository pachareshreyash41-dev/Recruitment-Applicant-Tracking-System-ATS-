from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.notifications.models import Notification
from apps.notifications.services import (
    create_notification,
    delete_notification,
    get_unread_count,
    mark_all_as_read,
    mark_notification_as_read,
    search_notifications,
)

User = get_user_model()


class NotificationServiceTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="serviceuser",
            email="service@example.com",
            password="TestPass123!",
        )

    def test_create_notification(self):
        notification = create_notification(
            recipient=self.user,
            title="New application",
            message="A new application was received.",
        )

        self.assertIsInstance(notification, Notification)

    def test_get_unread_count(self):
        Notification.objects.create(
            recipient=self.user,
            title="Notification 1",
            message="First message",
        )
        Notification.objects.create(
            recipient=self.user,
            title="Notification 2",
            message="Second message",
            is_read=True,
        )

        self.assertEqual(get_unread_count(self.user), 1)

    def test_mark_notification_as_read(self):
        notification = Notification.objects.create(
            recipient=self.user,
            title="Unread",
            message="Please read this.",
        )

        result = mark_notification_as_read(
            self.user,
            notification.pk,
        )

        self.assertTrue(result.is_read)

    def test_mark_all_as_read(self):
        for number in range(3):
            Notification.objects.create(
                recipient=self.user,
                title=f"Notification {number}",
                message="Test message",
            )

        count = mark_all_as_read(self.user)

        self.assertEqual(count, 3)
        self.assertEqual(get_unread_count(self.user), 0)

    def test_search_notifications(self):
        Notification.objects.create(
            recipient=self.user,
            title="Interview reminder",
            message="Your interview is tomorrow.",
        )

        results = search_notifications(self.user, "interview")

        self.assertEqual(results.count(), 1)

    def test_delete_notification(self):
        notification = Notification.objects.create(
            recipient=self.user,
            title="Delete me",
            message="Test message",
        )

        result = delete_notification(self.user, notification.pk)

        self.assertTrue(result)
        self.assertFalse(
            Notification.objects.filter(pk=notification.pk).exists()
        )

    def test_user_cannot_delete_another_users_notification(self):
        other_user = User.objects.create_user(
            username="otheruser",
            email="other@example.com",
            password="TestPass123!",
        )

        notification = Notification.objects.create(
            recipient=other_user,
            title="Private notification",
            message="Private message",
        )

        result = delete_notification(self.user, notification.pk)

        self.assertFalse(result)
        self.assertTrue(
            Notification.objects.filter(pk=notification.pk).exists()
        )