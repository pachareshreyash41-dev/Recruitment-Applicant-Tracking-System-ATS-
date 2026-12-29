from django.contrib.auth import get_user_model
from django.test import TestCase

User = get_user_model()


class UserModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testrecruiter",
            email="recruiter@example.com",
            password="StrongPassword@123",
        )

    def test_user_creation(self):
        self.assertEqual(self.user.username, "testrecruiter")
        self.assertEqual(
            self.user.email,
            "recruiter@example.com",
        )

    def test_password_is_hashed(self):
        self.assertNotEqual(
            self.user.password,
            "StrongPassword@123",
        )
        self.assertTrue(
            self.user.check_password("StrongPassword@123")
        )

    def test_default_role(self):
        self.assertEqual(self.user.role, "Recruiter")

    def test_default_user_is_active(self):
        self.assertTrue(self.user.is_active)

    def test_user_string_representation(self):
        self.assertEqual(
            str(self.user),
            "testrecruiter (recruiter@example.com)",
        )

    def test_full_name(self):
        self.user.first_name = "John"
        self.user.last_name = "Smith"
        self.user.save()

        self.assertEqual(self.user.full_name, "John Smith")

    def test_full_name_fallback(self):
        self.assertEqual(self.user.full_name, "testrecruiter")

    def test_email_must_be_unique(self):
        with self.assertRaises(Exception):
            User.objects.create_user(
                username="anotheruser",
                email="recruiter@example.com",
                password="StrongPassword@123",
            )

    def test_superuser_creation(self):
        admin = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="AdminPassword@123",
        )

        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)