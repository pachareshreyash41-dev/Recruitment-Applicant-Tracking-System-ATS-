from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.applications.models import Application
from apps.candidates.models import Candidate
from apps.jobs.models import Job

from apps.interviews.models import Interview


User = get_user_model()


class InterviewViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.recruiter = User.objects.create_user(
            username="recruiter",
            email="recruiter@example.com",
            password="TestPass123!",
        )

        cls.other_user = User.objects.create_user(
            username="other",
            email="other@example.com",
            password="TestPass123!",
        )

        cls.interviewer = User.objects.create_user(
            username="interviewer",
            email="interviewer@example.com",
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

        cls.interview = Interview.objects.create(
            application=cls.application,
            title="Technical Interview",
            mode=Interview.InterviewMode.ONLINE,
            scheduled_at=timezone.now() + timedelta(days=1),
            meeting_link="https://meet.example.com/technical",
            created_by=cls.recruiter,
        )

    def test_interview_list_requires_login(self):
        response = self.client.get(reverse("interviews:list"))

        self.assertEqual(response.status_code, 302)

    def test_interview_list(self):
        self.client.force_login(self.recruiter)

        response = self.client.get(reverse("interviews:list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Technical Interview")

    def test_interview_detail(self):
        self.client.force_login(self.recruiter)

        response = self.client.get(
            reverse(
                "interviews:detail",
                kwargs={"pk": self.interview.pk},
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_other_user_cannot_view_interview(self):
        self.client.force_login(self.other_user)

        response = self.client.get(
            reverse(
                "interviews:detail",
                kwargs={"pk": self.interview.pk},
            )
        )

        self.assertEqual(response.status_code, 403)

    def test_interviewer_can_view_interview(self):
        self.interview.interviewers.add(self.interviewer)
        self.client.force_login(self.interviewer)

        response = self.client.get(
            reverse(
                "interviews:detail",
                kwargs={"pk": self.interview.pk},
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_interview_delete_confirmation(self):
        self.client.force_login(self.recruiter)

        response = self.client.get(
            reverse(
                "interviews:delete",
                kwargs={"pk": self.interview.pk},
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_interview_delete(self):
        self.client.force_login(self.recruiter)

        response = self.client.post(
            reverse(
                "interviews:delete",
                kwargs={"pk": self.interview.pk},
            )
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            Interview.objects.filter(pk=self.interview.pk).exists()
        )

    def test_interview_cancel(self):
        self.client.force_login(self.recruiter)

        response = self.client.post(
            reverse(
                "interviews:cancel",
                kwargs={"pk": self.interview.pk},
            ),
            {"cancellation_reason": "Candidate unavailable."},
        )

        self.assertEqual(response.status_code, 302)

        self.interview.refresh_from_db()

        self.assertEqual(
            self.interview.status,
            Interview.Status.CANCELLED,
        )