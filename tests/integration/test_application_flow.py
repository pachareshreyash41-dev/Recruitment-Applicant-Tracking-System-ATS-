import pytest
from django.urls import reverse

from apps.applications.models import Application
from tests.factories import ApplicationFactory


@pytest.mark.django_db
class TestApplicationFlow:

    def test_application_creation(self, candidate, job):
        application = ApplicationFactory(
            candidate=candidate,
            job=job,
        )

        assert application.pk is not None
        assert application.candidate == candidate
        assert application.job == job
        assert application.status == "Applied"

    def test_application_list_requires_login(self, client):
        response = client.get(reverse("applications:list"))

        assert response.status_code in (302, 401, 403)

    def test_application_list_for_authenticated_user(
        self,
        recruiter_client,
        application,
    ):
        response = recruiter_client.get(
            reverse("applications:list")
        )

        assert response.status_code == 200

    def test_application_detail(self, recruiter_client, application):
        response = recruiter_client.get(
            reverse(
                "applications:detail",
                kwargs={"pk": application.pk},
            )
        )

        assert response.status_code == 200

    def test_application_status_update(self, application):
        application.status = "Screening"
        application.save(update_fields=["status"])

        application.refresh_from_db()

        assert application.status == "Screening"

    def test_application_relationships(self, application):
        assert application.candidate is not None
        assert application.job is not None
        assert application.job.recruiter is not None