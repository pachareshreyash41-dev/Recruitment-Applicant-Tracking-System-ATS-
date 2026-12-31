from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from apps.applications.models import Application
from apps.candidates.models import Candidate
from apps.jobs.models import Job

from apps.interviews.models import Interview
from apps.interviews.services import (
    cancel_interview,
    complete_interview,
    create_interview,
    delete_interview,
    get_application_interviews,
    get_interview,
    get_interview_statistics,
    get_interviewer_interviews,
    get_upcoming_interviews,
    mark_interview_no_show,
    reschedule_interview,
    search_interviews,
    update_interview,
)


User = get_user_model()


class InterviewServiceTests(TestCase):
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

    def create_interview(self, **overrides):
        data = {
            "application": self.application,
            "title": "Technical Interview",
            "interview_type": Interview.InterviewType.TECHNICAL,
            "mode": Interview.InterviewMode.ONLINE,
            "scheduled_at": timezone.now() + timedelta(days=1),
            "meeting_link": "https://meet.example.com/technical",
        }
        data.update(overrides)

        return create_interview(
            data,
            created_by=self.recruiter,
        )

    def test_create_interview(self):
        interview = self.create_interview()

        self.assertIsNotNone(interview.pk)
        self.assertEqual(interview.created_by, self.recruiter)

    def test_create_interview_with_interviewer(self):
        interview = self.create_interview(
            interviewers=[self.interviewer],
        )

        self.assertIn(self.interviewer, interview.interviewers.all())

    def test_get_interview(self):
        interview = self.create_interview()

        result = get_interview(interview.pk)

        self.assertEqual(result.pk, interview.pk)

    def test_update_interview(self):
        interview = self.create_interview()

        update_interview(
            interview,
            {
                "title": "Updated Technical Interview",
                "internal_notes": "Prepare coding questions.",
            },
        )

        interview.refresh_from_db()

        self.assertEqual(
            interview.title,
            "Updated Technical Interview",
        )

    def test_reschedule_interview(self):
        interview = self.create_interview()
        new_time = timezone.now() + timedelta(days=3)

        reschedule_interview(
            interview,
            new_time,
            reason="Interviewer unavailable.",
        )

        interview.refresh_from_db()

        self.assertEqual(interview.scheduled_at, new_time)
        self.assertEqual(
            interview.status,
            Interview.Status.RESCHEDULED,
        )

    def test_reschedule_to_past_is_rejected(self):
        interview = self.create_interview()

        with self.assertRaises(ValidationError):
            reschedule_interview(
                interview,
                timezone.now() - timedelta(days=1),
            )

    def test_complete_interview(self):
        interview = self.create_interview()

        complete_interview(
            interview,
            feedback="Good technical knowledge.",
            rating=4,
            recommendation=Interview.Recommendation.HIRE,
        )

        interview.refresh_from_db()

        self.assertEqual(interview.status, Interview.Status.COMPLETED)
        self.assertEqual(interview.rating, 4)

    def test_cancel_interview(self):
        interview = self.create_interview()

        cancel_interview(interview, "Candidate unavailable.")

        interview.refresh_from_db()

        self.assertEqual(interview.status, Interview.Status.CANCELLED)

    def test_completed_interview_cannot_be_cancelled(self):
        interview = self.create_interview()
        complete_interview(interview, "Good interview.", 4, "Hire")

        with self.assertRaises(ValidationError):
            cancel_interview(interview, "Cancellation requested.")

    def test_mark_interview_no_show(self):
        interview = self.create_interview()

        mark_interview_no_show(interview)
        interview.refresh_from_db()

        self.assertEqual(interview.status, Interview.Status.NO_SHOW)

    def test_get_application_interviews(self):
        self.create_interview()

        result = get_application_interviews(self.application)

        self.assertEqual(result.count(), 1)

    def test_get_interviewer_interviews(self):
        self.create_interview(interviewers=[self.interviewer])

        result = get_interviewer_interviews(self.interviewer)

        self.assertEqual(result.count(), 1)

    def test_get_upcoming_interviews(self):
        self.create_interview()

        self.assertEqual(get_upcoming_interviews().count(), 1)

    def test_search_interviews(self):
        self.create_interview()

        result = search_interviews(search_term="Technical")

        self.assertEqual(result.count(), 1)

    def test_interview_statistics(self):
        self.create_interview()

        statistics = get_interview_statistics()

        self.assertEqual(statistics["total"], 1)
        self.assertEqual(statistics["scheduled"], 1)

    def test_delete_interview(self):
        interview = self.create_interview()

        delete_interview(interview)

        self.assertFalse(
            Interview.objects.filter(pk=interview.pk).exists()
        )