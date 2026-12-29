from unittest import mock

from django.conf import settings
from django.contrib.auth.models import AnonymousUser
from django.http import HttpResponse
from django.shortcuts import resolve_url
from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse

from apps.core.constants import Role
from apps.core.middleware import NoCacheForAuthenticatedMiddleware

from . import make_user

# The real dashboard templates live in templates/dashboard/. These in-memory
# stand-ins keep the tests independent of them.
STUB_TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "OPTIONS": {
            "loaders": [
                (
                    "django.template.loaders.locmem.Loader",
                    {
                        "dashboard/admin_dashboard.html": "ADMIN-DASHBOARD",
                        "dashboard/recruiter_dashboard.html": "RECRUITER-DASHBOARD",
                        "dashboard/hiring_manager_dashboard.html": "MANAGER-DASHBOARD",
                        "dashboard/index.html": "PLAIN-DASHBOARD {{ page_title }}",
                    },
                )
            ],
        },
    }
]


@override_settings(TEMPLATES=STUB_TEMPLATES)
class DashboardViewTests(TestCase):
    def open_dashboard(self, user=None):
        if user is not None:
            self.client.force_login(user)
        return self.client.get(reverse("core:dashboard"))

    def test_url(self):
        self.assertEqual(reverse("core:dashboard"), "/")

    def test_anonymous_is_sent_to_the_login_page(self):
        response = self.open_dashboard()
        self.assertRedirects(
            response,
            f"{resolve_url(settings.LOGIN_URL)}?next=/",
            fetch_redirect_response=False,
        )

    def test_each_role_gets_its_own_dashboard(self):
        expected = {
            Role.ADMIN: "ADMIN-DASHBOARD",
            Role.RECRUITER: "RECRUITER-DASHBOARD",
            Role.HIRING_MANAGER: "MANAGER-DASHBOARD",
            Role.INTERVIEWER: "PLAIN-DASHBOARD",
        }
        for role, marker in expected.items():
            response = self.open_dashboard(make_user(f"user-{role.name}", role))
            self.assertContains(response, marker)

    def test_user_without_a_role_gets_the_plain_dashboard(self):
        self.assertContains(self.open_dashboard(make_user("nobody")), "PLAIN-DASHBOARD")

    def test_superuser_gets_the_admin_dashboard(self):
        user = make_user("root")
        user.is_superuser = True
        user.save()
        self.assertContains(self.open_dashboard(user), "ADMIN-DASHBOARD")

    def test_highest_role_decides_for_users_with_several(self):
        user = make_user("both", Role.INTERVIEWER, Role.RECRUITER)
        self.assertContains(self.open_dashboard(user), "RECRUITER-DASHBOARD")

    def test_context(self):
        response = self.open_dashboard(make_user("a", Role.HIRING_MANAGER))
        self.assertEqual(response.context["role"], Role.HIRING_MANAGER)
        self.assertEqual(response.context["page_title"], "Dashboard")

    def test_page_title_is_available_to_the_template(self):
        self.assertContains(self.open_dashboard(make_user("a", Role.INTERVIEWER)), "Dashboard")

    def test_stats_only_list_models_that_exist(self):
        counts = {"Candidate": 5, "Job": None, "Application": 2, "Interview": 0}
        with mock.patch("apps.core.views.get_model_count", side_effect=lambda app, model: counts[model]):
            response = self.open_dashboard(make_user("a", Role.ADMIN))
        self.assertEqual(
            response.context["stats"],
            [
                {"key": "candidates", "label": "Candidates", "count": 5},
                {"key": "applications", "label": "Applications", "count": 2},
                {"key": "interviews", "label": "Interviews", "count": 0},
            ],
        )

    def test_stats_with_the_real_models_are_integers(self):
        response = self.open_dashboard(make_user("a", Role.ADMIN))
        for item in response.context["stats"]:
            self.assertIsInstance(item["count"], int)

    def test_pages_of_logged_in_users_are_not_cached(self):
        response = self.open_dashboard(make_user("a", Role.ADMIN))
        self.assertIn("no-store", response["Cache-Control"])


class NoCacheMiddlewareTests(TestCase):
    def run_middleware(self, user, response=None):
        request = RequestFactory().get("/")
        request.user = user
        middleware = NoCacheForAuthenticatedMiddleware(lambda r: response or HttpResponse("ok"))
        return middleware(request)

    def test_logged_in_users_get_no_store(self):
        response = self.run_middleware(make_user("a"))
        for directive in ("no-store", "no-cache", "private", "must-revalidate"):
            self.assertIn(directive, response["Cache-Control"])

    def test_anonymous_responses_are_left_alone(self):
        response = self.run_middleware(AnonymousUser())
        self.assertNotIn("Cache-Control", response.headers)

    def test_an_existing_cache_control_is_kept(self):
        original = HttpResponse("ok", headers={"Cache-Control": "public, max-age=60"})
        response = self.run_middleware(make_user("a"), original)
        self.assertEqual(response["Cache-Control"], "public, max-age=60")

    def test_it_is_registered_after_authentication(self):
        middleware = settings.MIDDLEWARE
        name = "apps.core.middleware.NoCacheForAuthenticatedMiddleware"
        auth = "django.contrib.auth.middleware.AuthenticationMiddleware"
        self.assertIn(name, middleware)
        self.assertLess(middleware.index(auth), middleware.index(name))
        