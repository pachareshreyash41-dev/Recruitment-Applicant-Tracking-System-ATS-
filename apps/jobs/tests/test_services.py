from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from apps.jobs.models import Job
from apps.jobs.services import (
    close_job,
    create_department,
    create_job,
    create_job_category,
    delete_job,
    generate_unique_slug,
    get_job,
    get_published_jobs,
    publish_job,
    search_jobs,
    update_job,
)

User = get_user_model()


class JobServiceTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="recruiter",
            email="recruiter@example.com",
            password="StrongPassword@123",
        )

        self.job = create_job(
            recruiter=self.user,
            data={
                "title": "Python Developer",
                "description": "Develop applications.",
                "requirements": "Python knowledge.",
                "min_experience": 1,
                "max_experience": 3,
                "location": "Mumbai",
            },
        )

    def test_create_job(self):
        self.assertEqual(
            self.job.title,
            "Python Developer",
        )

        self.assertEqual(
            self.job.recruiter,
            self.user,
        )

    def test_generate_unique_slug(self):
        slug = generate_unique_slug("Python Developer")

        self.assertEqual(slug, "python-developer-2")

    def test_get_job(self):
        result = get_job(self.job.pk)

        self.assertEqual(result.pk, self.job.pk)

    def test_get_missing_job(self):
        self.assertIsNone(get_job(99999))

    def test_update_job(self):
        update_job(
            self.job,
            {
                "title": "Senior Python Developer",
            },
        )

        self.job.refresh_from_db()

        self.assertEqual(
            self.job.title,
            "Senior Python Developer",
        )

        self.assertEqual(
            self.job.slug,
            "senior-python-developer",
        )

    def test_publish_job(self):
        publish_job(self.job)

        self.job.refresh_from_db()

        self.assertEqual(
            self.job.status,
            Job.Status.PUBLISHED,
        )

    def test_publish_job_without_description(self):
        self.job.description = ""

        with self.assertRaises(ValidationError):
            publish_job(self.job)

    def test_close_job(self):
        close_job(self.job)

        self.job.refresh_from_db()

        self.assertEqual(
            self.job.status,
            Job.Status.CLOSED,
        )

    def test_search_jobs(self):
        publish_job(self.job)

        results = search_jobs("Python")

        self.assertIn(self.job, results)

    def test_search_jobs_by_location(self):
        publish_job(self.job)

        results = search_jobs("Mumbai")

        self.assertIn(self.job, results)

    def test_search_empty_query(self):
        self.assertFalse(search_jobs("").exists())

    def test_get_published_jobs(self):
        publish_job(self.job)

        results = get_published_jobs()

        self.assertIn(self.job, results)

    def test_delete_job(self):
        delete_job(self.job)

        self.assertFalse(
            Job.objects.filter(pk=self.job.pk).exists()
        )

        self.assertTrue(
            Job.all_objects.filter(pk=self.job.pk).exists()
        )

    def test_create_department(self):
        department = create_department(
            name="Finance",
        )

        self.assertEqual(department.name, "Finance")

    def test_duplicate_department(self):
        create_department(name="Finance")

        with self.assertRaises(ValidationError):
            create_department(name="Finance")

    def test_create_category(self):
        category = create_job_category(
            name="Artificial Intelligence",
        )

        self.assertEqual(
            category.name,
            "Artificial Intelligence",
        )

    def test_duplicate_category(self):
        create_job_category(name="Artificial Intelligence")

        with self.assertRaises(ValidationError):
            create_job_category(name="Artificial Intelligence")