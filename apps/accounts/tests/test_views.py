from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AccountViewTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="StrongPassword@123",
        )

    def test_registration_page(self):
        response = self.client.get(
            reverse("accounts:register")
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("form", response.context)

    def test_registration_success(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "newrecruiter",
                "first_name": "John",
                "last_name": "Smith",
                "email": "new@example.com",
                "password1": "StrongPassword@123",
                "password2": "StrongPassword@123",
            },
        )

        self.assertTrue(
            User.objects.filter(
                username="newrecruiter"
            ).exists()
        )

        self.assertRedirects(
            response,
            reverse("core:dashboard"),
        )

    def test_registration_duplicate_email(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "anotheruser",
                "first_name": "Alex",
                "last_name": "Smith",
                "email": "test@example.com",
                "password1": "StrongPassword@123",
                "password2": "StrongPassword@123",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            User.objects.filter(username="anotheruser").exists()
        )

    def test_login_page(self):
        response = self.client.get(
            reverse("accounts:login")
        )

        self.assertEqual(response.status_code, 200)

    def test_login_success(self):
        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": "testuser",
                "password": "StrongPassword@123",
            },
        )

        self.assertRedirects(
            response,
            reverse("core:dashboard"),
        )

    def test_login_invalid_credentials(self):
        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": "testuser",
                "password": "WrongPassword",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_profile_requires_login(self):
        response = self.client.get(
            reverse("accounts:profile")
        )

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('accounts:profile')}",
        )

    def test_profile_page(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse("accounts:profile")
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("form", response.context)

    def test_profile_update(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("accounts:profile"),
            {
                "first_name": "Updated",
                "last_name": "User",
                "email": "updated@example.com",
                "phone_number": "9876543210",
                "job_title": "Senior Recruiter",
            },
        )

        self.user.refresh_from_db()

        self.assertEqual(self.user.first_name, "Updated")
        self.assertEqual(
            self.user.email,
            "updated@example.com",
        )

        self.assertRedirects(
            response,
            reverse("accounts:profile"),
        )

    def test_logout_requires_post(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse("accounts:logout")
        )

        self.assertEqual(response.status_code, 405)

    def test_logout_success(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("accounts:logout")
        )

        self.assertRedirects(
            response,
            reverse("accounts:login"),
        )