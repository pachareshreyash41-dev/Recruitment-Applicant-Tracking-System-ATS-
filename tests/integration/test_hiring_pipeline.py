import pytest

from apps.applications.models import Application
from tests.factories import ApplicationFactory


@pytest.mark.django_db
class TestHiringPipeline:

    def test_new_application_starts_as_applied(self, candidate, job):
        application = ApplicationFactory(
            candidate=candidate,
            job=job,
        )

        assert application.status == "Applied"

    def test_move_application_to_screening(self, application):
        application.status = "Screening"
        application.save(update_fields=["status"])

        application.refresh_from_db()

        assert application.status == "Screening"

    def test_move_application_to_shortlisted(self, application):
        application.status = "Shortlisted"
        application.save(update_fields=["status"])

        application.refresh_from_db()

        assert application.status == "Shortlisted"

    def test_move_application_to_interview(self, application):
        application.status = "Interview"
        application.save(update_fields=["status"])

        application.refresh_from_db()

        assert application.status == "Interview"

    def test_hire_application(self, application):
        application.status = "Hired"
        application.save(update_fields=["status"])

        application.refresh_from_db()

        assert application.status == "Hired"

    def test_reject_application(self, application):
        application.status = "Rejected"
        application.save(update_fields=["status"])

        application.refresh_from_db()

        assert application.status == "Rejected"

    def test_application_count(self, job):
        ApplicationFactory.create_batch(3, job=job)

        assert Application.objects.filter(job=job).count() == 3