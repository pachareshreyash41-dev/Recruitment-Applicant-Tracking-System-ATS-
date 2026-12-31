from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.candidates.models import Candidate
from apps.jobs.models import Job

from apps.applications.models import Application
from apps.applications.services import (
    create_application,
    delete_application,
    get_application,
    get_application_statistics,
    get_candidate_applications,
    get_job_applications,
    search_applications,
    update_application,
)


User = get_user_model()


class ApplicationServiceTests(TestCase):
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
            requirements="Django experience.",
            recruiter=cls.user,
            status=Job.Status.PUBLISHED,
        )

    def create_application(self):
        return create_application(
            {
                "candidate": self.candidate,
                "job": self.job,
                "source": Application.Source.LINKEDIN,
            },
            created_by=self.user,
        )

    def test_create_application(self):
        application = self.create_application()

        self.assertIsNotNone(application.pk)
        self.assertEqual(application.created_by, self.user)

    def test_get_application(self):
        application = self.create_application()

        result = get_application(application.pk)

        self.assertEqual(result.pk, application.pk)

    def test_update_application(self):
        application = self.create_application()

        update_application(
            application,
            {
                "status": Application.Status.SCREENING,
                "recruiter_notes": "Profile looks promising.",
                "rating": 4,
            },
        )

        application.refresh_from_db()

        self.assertEqual(application.status, Application.Status.SCREENING)
        self.assertEqual(application.rating, 4)

    def test_search_applications(self):
        self.create_application()

        results = search_applications(search_term="Aarav")

        self.assertEqual(results.count(), 1)

    def test_get_candidate_applications(self):
        self.create_application()

        results = get_candidate_applications(self.candidate)

        self.assertEqual(results.count(), 1)

    def test_get_job_applications(self):
        self.create_application()

        results = get_job_applications(self.job)

        self.assertEqual(results.count(), 1)

    def test_application_statistics(self):
        self.create_application()

        stats = get_application_statistics()

        self.assertEqual(stats["total"], 1)
        self.assertEqual(stats["applied"], 1)

    def test_duplicate_application_is_rejected(self):
        self.create_application()

        with self.assertRaises(ValidationError):
            self.create_application()

    def test_delete_application(self):
        application = self.create_application()

        delete_application(application)

        self.assertFalse(
            Application.objects.filter(pk=application.pk).exists()
        )