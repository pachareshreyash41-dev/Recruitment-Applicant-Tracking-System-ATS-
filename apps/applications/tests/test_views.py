from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.candidates.models import Candidate
from apps.jobs.models import Job
from apps.applications.models import Application


User = get_user_model()


class ApplicationViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.recruiter = User.objects.create_user(
            username="recruiter",
            email="recruiter@example.com",
            password="TestPass123!",
        )
        cls.other_recruiter = User.objects.create_user(
            username="other",
            email="other@example.com",
            password="TestPass123!",
        )

        cls.candidate = Candidate.objects.create(
            first_name="Aarav",
            last_name="Sharma",
            email="aarav@example.com",
            created_by=cls.recruiter,
        )

        cls.job = Job.objects.create(
            title="Python Developer",
            slug="python-developer",
            description="Python development role.",
            requirements="Django experience.",
            recruiter=cls.recruiter,
            status=Job.Status.PUBLISHED,
        )

        cls.application = Application.objects.create(
            candidate=cls.candidate,
            job=cls.job,
            created_by=cls.recruiter,
        )

    def test_application_list_requires_login(self):
        response = self.client.get(reverse("applications:list"))

        self.assertEqual(response.status_code, 302)

    def test_application_list(self):
        self.client.force_login(self.recruiter)

        response = self.client.get(reverse("applications:list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Python Developer")

    def test_application_detail(self):
        self.client.force_login(self.recruiter)

        response = self.client.get(
            reverse(
                "applications:detail",
                kwargs={"pk": self.application.pk},
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_other_recruiter_cannot_view_application(self):
        self.client.force_login(self.other_recruiter)

        response = self.client.get(
            reverse(
                "applications:detail",
                kwargs={"pk": self.application.pk},
            )
        )

        self.assertEqual(response.status_code, 403)

    def test_application_status_update(self):
        self.client.force_login(self.recruiter)

        response = self.client.post(
            reverse(
                "applications:status",
                kwargs={"pk": self.application.pk},
            ),
            {"status": Application.Status.SCREENING},
        )

        self.assertEqual(response.status_code, 302)

        self.application.refresh_from_db()

        self.assertEqual(
            self.application.status,
            Application.Status.SCREENING,
        )

    def test_application_delete_confirmation(self):
        self.client.force_login(self.recruiter)

        response = self.client.get(
            reverse(
                "applications:delete",
                kwargs={"pk": self.application.pk},
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_application_delete(self):
        self.client.force_login(self.recruiter)

        response = self.client.post(
            reverse(
                "applications:delete",
                kwargs={"pk": self.application.pk},
            )
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            Application.objects.filter(pk=self.application.pk).exists()
        )