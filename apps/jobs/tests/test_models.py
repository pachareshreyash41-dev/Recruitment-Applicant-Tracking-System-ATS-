from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from apps.jobs.models import Department, Job, JobCategory

User = get_user_model()


class JobModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="recruiter",
            email="recruiter@example.com",
            password="StrongPassword@123",
        )

        self.department = Department.objects.create(
            name="Engineering",
        )

        self.category = JobCategory.objects.create(
            name="Software Development",
        )

        self.job = Job.objects.create(
            title="Python Developer",
            description="Develop Python applications.",
            requirements="Python and Django knowledge.",
            recruiter=self.user,
            department=self.department,
            category=self.category,
            min_experience=1,
            max_experience=3,
        )

    def test_job_creation(self):
        self.assertEqual(
            self.job.title,
            "Python Developer",
        )

    def test_job_string(self):
        self.assertEqual(
            str(self.job),
            "Python Developer",
        )

    def test_default_status(self):
        self.assertEqual(
            self.job.status,
            Job.Status.DRAFT,
        )

    def test_job_department(self):
        self.assertEqual(
            self.job.department.name,
            "Engineering",
        )

    def test_job_category(self):
        self.assertEqual(
            self.job.category.name,
            "Software Development",
        )

    def test_job_skills_list(self):
        self.job.skills_required = "Python, Django, SQL"
        self.job.save()

        self.assertEqual(
            self.job.skills_list,
            ["Python", "Django", "SQL"],
        )

    def test_publish_job(self):
        self.job.publish()

        self.assertEqual(
            self.job.status,
            Job.Status.PUBLISHED,
        )

        self.assertIsNotNone(self.job.published_at)

    def test_close_job(self):
        self.job.close()

        self.assertEqual(
            self.job.status,
            Job.Status.CLOSED,
        )

    def test_is_open(self):
        self.job.publish()

        self.assertTrue(self.job.is_open)

    def test_expired_job_is_not_open(self):
        self.job.application_deadline = (
            timezone.localdate() - timedelta(days=1)
        )

        self.job.status = Job.Status.PUBLISHED
        self.job.save()

        self.assertFalse(self.job.is_open)

    def test_expired_job_cannot_be_published(self):
        self.job.application_deadline = (
            timezone.localdate() - timedelta(days=1)
        )
        self.job.save()

        with self.assertRaises(ValueError):
            self.job.publish()

    def test_department_creation(self):
        department = Department.objects.create(
            name="Human Resources",
        )

        self.assertEqual(str(department), "Human Resources")

    def test_category_creation(self):
        category = JobCategory.objects.create(
            name="Data Science",
        )

        self.assertEqual(str(category), "Data Science")

    def test_invalid_salary_range(self):
        self.job.min_salary = Decimal("50000")
        self.job.max_salary = Decimal("30000")

        from django.core.exceptions import ValidationError

        with self.assertRaises(ValidationError):
            self.job.full_clean()

    def test_invalid_experience_range(self):
        self.job.min_experience = 5
        self.job.max_experience = 2

        from django.core.exceptions import ValidationError

        with self.assertRaises(ValidationError):
            self.job.full_clean()