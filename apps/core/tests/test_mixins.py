from django.contrib.auth.models import AnonymousUser, Group
from django.core.exceptions import ImproperlyConfigured, PermissionDenied
from django.http import HttpResponse
from django.test import RequestFactory, TestCase, override_settings
from django.views import View
from django.views.generic import ListView, TemplateView

from apps.core.constants import Role
from apps.core.mixins import PageTitleMixin, PaginationMixin, RoleRequiredMixin

from . import make_user


class SecretView(RoleRequiredMixin, View):
    allowed_roles = (Role.ADMIN, Role.RECRUITER)

    def get(self, request):
        return HttpResponse("secret")


class RoleRequiredMixinTests(TestCase):
    def get(self, user, view=SecretView):
        request = RequestFactory().get("/secret/")
        request.user = user
        return view.as_view()(request)

    def test_anonymous_is_redirected_to_login(self):
        response = self.get(AnonymousUser())
        self.assertEqual(response.status_code, 302)
        self.assertIn("next=/secret/", response.url)

    def test_logged_in_user_without_the_role_gets_403(self):
        with self.assertRaises(PermissionDenied):
            self.get(make_user("a", Role.INTERVIEWER))
        with self.assertRaises(PermissionDenied):
            self.get(make_user("b"))

    def test_any_allowed_role_gets_in(self):
        for role in (Role.ADMIN, Role.RECRUITER):
            response = self.get(make_user(f"user-{role.name}", role))
            self.assertEqual(response.status_code, 200)

    def test_superuser_gets_in_as_admin(self):
        user = make_user("root")
        user.is_superuser = True
        self.assertEqual(self.get(user).status_code, 200)

    def test_missing_allowed_roles_is_an_error_not_open_access(self):
        class Forgotten(RoleRequiredMixin, View):
            def get(self, request):
                return HttpResponse("x")

        for user in (AnonymousUser(), make_user("a", Role.ADMIN)):
            with self.assertRaises(ImproperlyConfigured):
                self.get(user, Forgotten)

    def test_roles_can_be_computed_per_request(self):
        class Dynamic(RoleRequiredMixin, View):
            def get_allowed_roles(self):
                return (Role.INTERVIEWER,)

            def get(self, request):
                return HttpResponse("x")

        self.assertEqual(self.get(make_user("a", Role.INTERVIEWER), Dynamic).status_code, 200)
        with self.assertRaises(PermissionDenied):
            self.get(make_user("b", Role.ADMIN), Dynamic)


class PageTitleMixinTests(TestCase):
    def context(self, view_class):
        view = view_class()
        view.setup(RequestFactory().get("/"))
        return view.get_context_data()

    def test_title_is_in_the_context(self):
        class Page(PageTitleMixin, TemplateView):
            page_title = "Jobs"

        self.assertEqual(self.context(Page)["page_title"], "Jobs")

    def test_title_can_be_computed(self):
        class Page(PageTitleMixin, TemplateView):
            def get_page_title(self):
                return "Computed"

        self.assertEqual(self.context(Page)["page_title"], "Computed")

    def test_defaults_to_an_empty_title(self):
        class Page(PageTitleMixin, TemplateView):
            pass

        self.assertEqual(self.context(Page)["page_title"], "")


@override_settings(DEFAULT_PAGE_SIZE=7)
class PaginationMixinTests(TestCase):
    def page_size(self, query=None, **attrs):
        view_class = type("Lister", (PaginationMixin, ListView), {"queryset": Group.objects.all(), **attrs})
        view = view_class()
        view.setup(RequestFactory().get("/", query or {}))
        return view.get_paginate_by(view.queryset)

    def test_default_comes_from_settings(self):
        self.assertEqual(self.page_size(), 7)

    def test_view_can_set_its_own_default(self):
        self.assertEqual(self.page_size(paginate_by=15), 15)

    def test_visitor_can_choose_a_size(self):
        self.assertEqual(self.page_size({"per_page": "3"}), 3)

    def test_size_is_capped(self):
        self.assertEqual(self.page_size({"per_page": "999"}), 100)
        self.assertEqual(self.page_size({"per_page": "999"}, max_page_size=50), 50)

    def test_invalid_values_are_ignored(self):
        for bad in ("abc", "", "0", "-5", "2.5"):
            self.assertEqual(self.page_size({"per_page": bad}), 7, bad)