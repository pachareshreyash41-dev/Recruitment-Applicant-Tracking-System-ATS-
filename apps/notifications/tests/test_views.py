from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.notifications.models import Notification

User = get_user_model()


class NotificationViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="viewuser",
            email="view@example.com",
            password="TestPass123!",
        )

        self.other_user = User.objects.create_user(
            username="anotheruser",
            email="another@example.com",
            password="TestPass123!",
        )

        self.notification = Notification.objects.create(
            recipient=self.user,
            title="Interview notification",
            message="Your interview is scheduled.",
        )

        self.client.login(
            username="viewuser",
            password="TestPass123!",
        )

    def test_notification_list_requires_login(self):
        self.client.logout()

        response = self.client.get(reverse("notifications:list"))

        self.assertEqual(response.status_code, 302)

    def test_notification_list(self):
        response = self.client.get(reverse("notifications:list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Interview notification")

    def test_notification_detail_marks_as_read(self):
        response = self.client.get(
            reverse(
                "notifications:detail",
                kwargs={"pk": self.notification.pk},
            )
        )

        self.assertEqual(response.status_code, 200)

        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)

    def test_mark_notification_as_read(self):
        response = self.client.post(
            reverse(
                "notifications:mark_read",
                kwargs={"pk": self.notification.pk},
            )
        )

        self.assertEqual(response.status_code, 302)

        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)

    def test_mark_all_as_read(self):
        Notification.objects.create(
            recipient=self.user,
            title="Second notification",
            message="Another notification.",
        )

        response = self.client.post(
            reverse("notifications:mark_all_read")
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            Notification.objects.filter(
                recipient=self.user,
                is_read=False,
            ).exists()
        )

    def test_delete_notification(self):
        response = self.client.post(
            reverse(
                "notifications:delete",
                kwargs={"pk": self.notification.pk},
            )
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            Notification.objects.filter(
                pk=self.notification.pk
            ).exists()
        )

    def test_user_cannot_view_another_users_notification(self):
        private_notification = Notification.objects.create(
            recipient=self.other_user,
            title="Private notification",
            message="This notification belongs to another user.",
        )

        response = self.client.get(
            reverse(
                "notifications:detail",
                kwargs={"pk": private_notification.pk},
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_user_cannot_delete_another_users_notification(self):
        private_notification = Notification.objects.create(
            recipient=self.other_user,
            title="Private notification",
            message="This notification belongs to another user.",
        )

        response = self.client.post(
            reverse(
                "notifications:delete",
                kwargs={"pk": private_notification.pk},
            )
        )

        self.assertEqual(response.status_code, 404)