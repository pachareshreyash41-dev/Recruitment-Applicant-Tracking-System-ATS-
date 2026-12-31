import pytest
from django.urls import reverse


@pytest.mark.django_db
class TestPermissions:

    def test_anonymous_user_cannot_access_dashboard(self, client):
        response = client.get(reverse("core:dashboard"))

        assert response.status_code in (302, 401, 403)

    def test_authenticated_user_can_access_dashboard(
        self,
        authenticated_client,
    ):
        response = authenticated_client.get(
            reverse("core:dashboard")
        )

        assert response.status_code == 200

    def test_recruiter_can_access_application_list(
        self,
        recruiter_client,
    ):
        response = recruiter_client.get(
            reverse("applications:list")
        )

        assert response.status_code == 200

    def test_admin_can_access_dashboard(self, admin_client):
        response = admin_client.get(
            reverse("core:dashboard")
        )

        assert response.status_code == 200

    def test_unauthenticated_user_cannot_access_candidates(
        self,
        client,
    ):
        response = client.get(
            reverse("candidates:list")
        )

        assert response.status_code in (302, 401, 403)

    def test_user_cannot_access_other_users_admin_area(
        self,
        authenticated_client,
    ):
        response = authenticated_client.get(
            reverse("admin:index")
        )

        assert response.status_code in (302, 403, 404)