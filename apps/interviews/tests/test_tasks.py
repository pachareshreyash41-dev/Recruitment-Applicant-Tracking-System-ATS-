from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from apps.applications.models import Application
from apps.candidates.models import Candidate
from apps.jobs.models import Job

from apps.interviews.models import Interview
from apps.interviews.tasks import (
    delete_old_cancelled_interviews,
    mark_overdue_interviews,
    send_interview_reminders,
)


User = get_user_model()


class InterviewTaskTests(TestCase):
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

        cls.application = Application.objects.create(
            candidate=cls.candidate,
            job=cls.job,
            created_by=cls.user,
        )

    def create_interview(self, **kwargs):
        data = {
            "application": self.application,
            "title": "Technical Interview",
            "mode": Interview.InterviewMode.ONLINE,
            "scheduled_at": timezone.now() + timedelta(minutes=30),
            "meeting_link": "https://meet.example.com/technical",
            "created_by": self.user,
        }
        data.update(kwargs)

        interview = Interview(**data)
        interview.full_clean()
        interview.save()
        return interview

    @patch("apps.interviews.tasks.send_single_interview_reminder")
    def test_send_interview_reminders(self, mock_send):
        interview = self.create_interview()

        result = send_interview_reminders()

        interview.refresh_from_db()

        self.assertEqual(result["reminders_processed"], 1)
        self.assertIsNotNone(interview.reminder_sent_at)
        mock_send.assert_called_once()

    @patch("apps.interviews.tasks.send_single_interview_reminder")
    def test_reminder_not_sent_twice(self, mock_send):
        interview = self.create_interview(
            reminder_sent_at=timezone.now(),
        )

        result = send_interview_reminders()

        self.assertEqual(result["reminders_processed"], 0)
        mock_send.assert_not_called()

    def test_mark_overdue_interviews(self):
        interview = self.create_interview()
        Interview.objects.filter(pk=interview.pk).update(
            scheduled_at=timezone.now() - timedelta(hours=2),
        )

        result = mark_overdue_interviews()

        interview.refresh_from_db()

        self.assertEqual(result["marked_no_show"], 1)
        self.assertEqual(interview.status, Interview.Status.NO_SHOW)

    def test_old_cancelled_interview_cleanup(self):
        interview = self.create_interview()
        Interview.objects.filter(pk=interview.pk).update(
            scheduled_at=timezone.now() - timedelta(days=400),
            status=Interview.Status.CANCELLED,
            cancelled_at=timezone.now() - timedelta(days=400),
        )

        result = delete_old_cancelled_interviews(days=365)

        self.assertEqual(result["deleted_count"], 1)
        self.assertFalse(
            Interview.objects.filter(pk=interview.pk).exists()
        )