from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from apps.applications.models import Application
from apps.candidates.models import Candidate
from apps.jobs.models import Job

from apps.interviews.models import Interview


User = get_user_model()


class InterviewModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.recruiter = User.objects.create_user(
            username="recruiter",
            email="recruiter@example.com",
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

    def create_interview(self, **kwargs):
        data = {
            "application": self.application,
            "title": "Technical Interview",
            "interview_type": Interview.InterviewType.TECHNICAL,
            "mode": Interview.InterviewMode.ONLINE,
            "scheduled_at": timezone.now() + timedelta(days=1),
            "meeting_link": "https://meet.example.com/technical",
            "created_by": self.recruiter,
        }
        data.update(kwargs)

        interview = Interview(**data)
        interview.full_clean()
        interview.save()
        return interview

    def test_interview_creation(self):
        interview = self.create_interview()

        self.assertEqual(interview.status, Interview.Status.SCHEDULED)
        self.assertEqual(interview.application, self.application)

    def test_interview_string_representation(self):
        interview = self.create_interview()

        self.assertIn("Technical Interview", str(interview))

    def test_interview_end_time(self):
        interview = self.create_interview(duration_minutes=60)

        self.assertEqual(
            interview.end_time,
            interview.scheduled_at + timedelta(minutes=60),
        )

    def test_interview_upcoming(self):
        interview = self.create_interview()

        self.assertTrue(interview.is_upcoming)

    def test_interview_completed(self):
        interview = self.create_interview()

        interview.mark_completed()
        interview.refresh_from_db()

        self.assertEqual(interview.status, Interview.Status.COMPLETED)
        self.assertIsNotNone(interview.completed_at)

    def test_interview_cancelled(self):
        interview = self.create_interview()

        interview.cancel("Candidate requested cancellation.")
        interview.refresh_from_db()

        self.assertEqual(interview.status, Interview.Status.CANCELLED)
        self.assertEqual(
            interview.cancellation_reason,
            "Candidate requested cancellation.",
        )

    def test_online_interview_requires_meeting_link(self):
        interview = Interview(
            application=self.application,
            title="Online Interview",
            mode=Interview.InterviewMode.ONLINE,
            scheduled_at=timezone.now() + timedelta(days=1),
        )

        with self.assertRaises(ValidationError):
            interview.full_clean()

    def test_onsite_interview_requires_location(self):
        interview = Interview(
            application=self.application,
            title="Onsite Interview",
            mode=Interview.InterviewMode.ONSITE,
            scheduled_at=timezone.now() + timedelta(days=1),
        )

        with self.assertRaises(ValidationError):
            interview.full_clean()

    def test_invalid_rating(self):
        with self.assertRaises(ValidationError):
            self.create_interview(rating=6)

    def test_interviewers_relationship(self):
        interview = self.create_interview()
        interview.interviewers.add(self.interviewer)

        self.assertIn(self.interviewer, interview.interviewers.all())

    def test_duplicate_round_rejected(self):
        self.create_interview(round_number=1)

        duplicate = Interview(
            application=self.application,
            title="Another Technical Interview",
            scheduled_at=timezone.now() + timedelta(days=2),
            meeting_link="https://meet.example.com/another",
            round_number=1,
        )

        with self.assertRaises(ValidationError):
            duplicate.full_clean()