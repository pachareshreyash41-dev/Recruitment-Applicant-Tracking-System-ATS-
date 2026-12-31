from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from apps.candidates.models import Candidate
from apps.jobs.models import Job
from apps.applications.models import Application


User = get_user_model()


class ApplicationModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="recruiter",
            email="recruiter@example.com",
            password="TestPass123!",
        )

        cls.candidate = Candidate.objects.create(
            first_name="Aarav",
            last_name="Sharma",
            email="aarav@example.com",
            created_by=cls.user,
        )

        cls.job = Job.objects.create(
            title="Python Developer",
            slug="python-developer",
            description="Python development role.",
            requirements="Django and Python experience.",
            recruiter=cls.user,
            status=Job.Status.PUBLISHED,
        )

    def create_application(self, **kwargs):
        data = {
            "candidate": self.candidate,
            "job": self.job,
            "created_by": self.user,
        }
        data.update(kwargs)
        application = Application(**data)
        application.full_clean()
        application.save()
        return application

    def test_application_creation(self):
        application = self.create_application()

        self.assertEqual(application.status, Application.Status.APPLIED)
        self.assertEqual(application.candidate, self.candidate)
        self.assertEqual(application.job, self.job)

    def test_application_string_representation(self):
        application = self.create_application()

        self.assertIn("Aarav", str(application))
        self.assertIn("Python Developer", str(application))

    def test_application_default_source(self):
        application = self.create_application()

        self.assertEqual(
            application.source,
            Application.Source.WEBSITE,
        )

    def test_application_status_change(self):
        application = self.create_application()

        application.change_status(Application.Status.SCREENING)

        application.refresh_from_db()

        self.assertEqual(
            application.status,
            Application.Status.SCREENING,
        )
        self.assertIsNotNone(application.reviewed_at)

    def test_application_shortlisted_timestamp(self):
        application = self.create_application()

        application.change_status(Application.Status.SHORTLISTED)

        application.refresh_from_db()

        self.assertIsNotNone(application.shortlisted_at)

    def test_application_terminal_status(self):
        application = self.create_application()

        application.change_status(Application.Status.HIRED)

        self.assertTrue(application.is_terminal)
        self.assertFalse(application.is_active)

    def test_invalid_rating(self):
        application = Application(
            candidate=self.candidate,
            job=self.job,
            rating=6,
        )

        with self.assertRaises(ValidationError):
            application.full_clean()

    def test_duplicate_active_application(self):
        self.create_application()

        duplicate = Application(
            candidate=self.candidate,
            job=self.job,
            created_by=self.user,
        )

        with self.assertRaises(ValidationError):
            duplicate.full_clean()

    def test_application_rejects_unpublished_job(self):
        self.job.status = Job.Status.DRAFT
        self.job.save()

        application = Application(
            candidate=self.candidate,
            job=self.job,
            created_by=self.user,
        )

        with self.assertRaises(ValidationError):
            application.full_clean()