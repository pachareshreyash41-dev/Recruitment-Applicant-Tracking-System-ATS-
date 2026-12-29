from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.accounts.services import (
    activate_user,
    deactivate_user,
    get_user_by_email,
    register_user,
    update_user_profile,
)

User = get_user_model()


class AccountServiceTests(TestCase):

    def setUp(self):
        self.user = register_user(
            username="recruiter01",
            email="recruiter@example.com",
            password="StrongPassword@123",
            first_name="John",
            last_name="Smith",
        )

    def test_register_user(self):
        self.assertEqual(self.user.username, "recruiter01")
        self.assertEqual(
            self.user.email,
            "recruiter@example.com",
        )
        self.assertTrue(
            self.user.check_password("StrongPassword@123")
        )

    def test_register_user_normalizes_email(self):
        user = register_user(
            username="recruiter02",
            email="  RECRUITER2@EXAMPLE.COM ",
            password="StrongPassword@123",
        )

        self.assertEqual(
            user.email,
            "recruiter2@example.com",
        )

    def test_duplicate_email_rejected(self):
        with self.assertRaises(ValueError):
            register_user(
                username="recruiter03",
                email="RECRUITER@example.com",
                password="StrongPassword@123",
            )

    def test_get_user_by_email(self):
        user = get_user_by_email("RECRUITER@EXAMPLE.COM")

        self.assertEqual(user.pk, self.user.pk)

    def test_get_nonexistent_user(self):
        self.assertIsNone(
            get_user_by_email("missing@example.com")
        )

    def test_get_user_with_empty_email(self):
        self.assertIsNone(get_user_by_email(""))

    def test_update_user_profile(self):
        update_user_profile(
            self.user,
            {
                "first_name": "Alex",
                "last_name": "Johnson",
                "phone_number": "9876543210",
            },
        )

        self.user.refresh_from_db()

        self.assertEqual(self.user.first_name, "Alex")
        self.assertEqual(self.user.last_name, "Johnson")
        self.assertEqual(self.user.phone_number, "9876543210")

    def test_update_profile_ignores_disallowed_fields(self):
        update_user_profile(
            self.user,
            {
                "first_name": "Alex",
                "is_superuser": True,
                "role": "Admin",
            },
        )

        self.user.refresh_from_db()

        self.assertEqual(self.user.first_name, "Alex")
        self.assertFalse(self.user.is_superuser)
        self.assertEqual(self.user.role, "Recruiter")

    def test_deactivate_user(self):
        deactivate_user(self.user)

        self.user.refresh_from_db()

        self.assertFalse(self.user.is_active)

    def test_activate_user(self):
        self.user.is_active = False
        self.user.save()

        activate_user(self.user)

        self.user.refresh_from_db()

        self.assertTrue(self.user.is_active)

    def test_deactivate_unsaved_user(self):
        unsaved_user = User(username="unsaved")

        with self.assertRaises(ValueError):
            deactivate_user(unsaved_user)

    def test_activate_unsaved_user(self):
        unsaved_user = User(username="unsaved")

        with self.assertRaises(ValueError):
            activate_user(unsaved_user)