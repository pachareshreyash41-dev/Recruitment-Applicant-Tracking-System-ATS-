from datetime import timedelta

import pytest
from django.utils import timezone

from apps.interviews.models import Interview
from tests.factories import InterviewFactory


@pytest.mark.django_db
class TestInterviewScheduling:

    def test_create_interview(self, application, recruiter):
        interview = InterviewFactory(
            application=application,
            created_by=recruiter,
        )

        assert interview.pk is not None
        assert interview.application == application

    def test_interview_scheduled_in_future(self, interview):
        assert interview.scheduled_at > timezone.now()

    def test_interview_default_status(self, application):
        interview = InterviewFactory(application=application)

        assert interview.status == "Scheduled"

    def test_interview_duration(self, interview):
        assert interview.duration_minutes == 60

    def test_interview_rescheduling(self, interview):
        new_date = timezone.now() + timedelta(days=5)

        interview.scheduled_at = new_date
        interview.status = "Rescheduled"
        interview.save(
            update_fields=["scheduled_at", "status"]
        )

        interview.refresh_from_db()

        assert interview.status == "Rescheduled"
        assert interview.scheduled_at == new_date

    def test_cancel_interview(self, interview):
        interview.status = "Cancelled"
        interview.save(update_fields=["status"])

        interview.refresh_from_db()

        assert interview.status == "Cancelled"

    def test_interview_belongs_to_application(
        self,
        interview,
        application,
    ):
        assert interview.application == application