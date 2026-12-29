from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.jobs.models import Job
from apps.jobs.services import create_job

User = get_user_model()


class JobViewTests(TestCase):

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
                "description": "Develop Python applications.",
                "requirements": "Python and Django knowledge.",
                "location": "Mumbai",
                "min_experience": 1,
                "max_experience": 3,
            },
        )

        self.client.force_login(self.user)

    def test_job_list(self):
        response = self.client.get(
            reverse("jobs:list")
        )

        self.assertEqual(response.status_code, 200)

    def test_job_create_page(self):
        response = self.client.get(
            reverse("jobs:create")
        )

        self.assertEqual(response.status_code, 200)

    def test_job_create(self):
        response = self.client.post(
            reverse("jobs:create"),
            {
                "title": "Django Developer",
                "description": "Build Django applications.",
                "requirements": "Python and Django.",
                "location": "Thane",
                "employment_type": "Full Time",
                "work_mode": "Hybrid",
                "experience_level": "Junior",
                "min_experience": 0,
                "max_experience": 2,
                "openings": 2,
                "salary_currency": "INR",
                "status": "Draft",
                "is_featured": False,
            },
        )

        self.assertTrue(
            Job.objects.filter(
                title="Django Developer"
            ).exists()
        )

        job = Job.objects.get(title="Django Developer")

        self.assertRedirects(
            response,
            reverse("jobs:detail", args=[job.slug]),
        )

    def test_job_detail(self):
        self.job.publish()

        response = self.client.get(
            reverse(
                "jobs:detail",
                args=[self.job.slug],
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_draft_job_hidden_from_other_users(self):
        another_user = User.objects.create_user(
            username="another",
            email="another@example.com",
            password="StrongPassword@123",
        )

        self.client.force_login(another_user)

        response = self.client.get(
            reverse(
                "jobs:detail",
                args=[self.job.slug],
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_job_update(self):
        response = self.client.post(
            reverse(
                "jobs:update",
                args=[self.job.slug],
            ),
            {
                "title": "Senior Python Developer",
                "description": "Develop enterprise applications.",
                "requirements": "Python and Django.",
                "location": "Mumbai",
                "employment_type": "Full Time",
                "work_mode": "Onsite",
                "experience_level": "Senior",
                "min_experience": 3,
                "max_experience": 6,
                "openings": 1,
                "salary_currency": "INR",
                "status": "Draft",
            },
        )

        self.job.refresh_from_db()

        self.assertEqual(
            self.job.title,
            "Senior Python Developer",
        )

        self.assertEqual(response.status_code, 302)

    def test_job_delete_confirmation(self):
        response = self.client.get(
            reverse(
                "jobs:delete",
                args=[self.job.slug],
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_job_delete(self):
        response = self.client.post(
            reverse(
                "jobs:delete",
                args=[self.job.slug],
            )
        )

        self.assertRedirects(
            response,
            reverse("jobs:list"),
        )

        self.assertFalse(
            Job.objects.filter(
                pk=self.job.pk
            ).exists()
        )

    def test_job_publish(self):
        response = self.client.post(
            reverse(
                "jobs:publish",
                args=[self.job.slug],
            )
        )

        self.job.refresh_from_db()

        self.assertEqual(
            self.job.status,
            Job.Status.PUBLISHED,
        )

        self.assertEqual(response.status_code, 302)

    def test_job_close(self):
        self.job.publish()

        response = self.client.post(
            reverse(
                "jobs:close",
                args=[self.job.slug],
            )
        )

        self.job.refresh_from_db()

        self.assertEqual(
            self.job.status,
            Job.Status.CLOSED,
        )

        self.assertEqual(response.status_code, 302)

    def test_unauthenticated_user_cannot_create_job(self):
        self.client.logout()

        response = self.client.get(
            reverse("jobs:create")
        )

        self.assertEqual(response.status_code, 302)

    def test_other_recruiter_cannot_update_job(self):
        another_user = User.objects.create_user(
            username="another",
            email="another@example.com",
            password="StrongPassword@123",
        )

        self.client.force_login(another_user)

        response = self.client.get(
            reverse(
                "jobs:update",
                args=[self.job.slug],
            )
        )

        self.assertEqual(response.status_code, 403)