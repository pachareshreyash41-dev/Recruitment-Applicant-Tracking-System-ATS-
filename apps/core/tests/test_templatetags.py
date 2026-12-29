from types import SimpleNamespace

from django.contrib.auth.models import AnonymousUser
from django.template import Context, Template
from django.test import RequestFactory, SimpleTestCase, TestCase
from django.urls import resolve

from apps.core.constants import Role

from . import make_user


def render(source, **context):
    return Template("{% load core_tags %}" + source).render(Context(context))


class HasRoleFilterTests(TestCase):
    source = '{% if u|has_role:roles %}yes{% else %}no{% endif %}'

    def test_matches_any_of_the_comma_separated_roles(self):
        user = make_user("a", Role.RECRUITER)
        self.assertEqual(render(self.source, u=user, roles="Admin, Recruiter"), "yes")
        self.assertEqual(render(self.source, u=user, roles="Admin,Interviewer"), "no")

    def test_role_with_a_space_in_its_name(self):
        user = make_user("a", Role.HIRING_MANAGER)
        self.assertEqual(render(self.source, u=user, roles="Hiring Manager"), "yes")

    def test_anonymous_and_blank_roles(self):
        self.assertEqual(render(self.source, u=AnonymousUser(), roles="Admin"), "no")
        self.assertEqual(render(self.source, u=make_user("b", Role.ADMIN), roles=" , "), "no")


class NameFilterTests(SimpleTestCase):
    def user(self, full_name):
        return SimpleNamespace(
            is_authenticated=True,
            get_full_name=lambda: full_name,
            get_username=lambda: "jane@example.com",
        )

    def test_display_name(self):
        self.assertEqual(render("{{ u|display_name }}", u=self.user("Jane Doe")), "Jane Doe")
        self.assertEqual(render("{{ u|display_name }}", u=self.user("")), "jane@example.com")

    def test_initials_of_a_user_and_of_a_string(self):
        self.assertEqual(render("{{ u|initials }}", u=self.user("Jane Doe")), "JD")
        self.assertEqual(render("{{ u|initials }}", u=self.user("")), "J")
        self.assertEqual(render("{{ u|initials }}", u="Priya Sharma"), "PS")


class NavActiveTests(SimpleTestCase):
    def request(self, path="/"):
        request = RequestFactory().get(path)
        request.resolver_match = resolve(path)
        return request

    def test_matches_an_exact_url_name(self):
        out = render('{% nav_active "core:dashboard" %}', request=self.request())
        self.assertEqual(out, "active")

    def test_matches_a_whole_namespace(self):
        self.assertEqual(render('{% nav_active "core" %}', request=self.request()), "active")

    def test_any_of_several_names(self):
        out = render('{% nav_active "jobs" "core:dashboard" %}', request=self.request())
        self.assertEqual(out, "active")

    def test_no_match_gives_an_empty_string(self):
        self.assertEqual(render('{% nav_active "jobs" "jobs:job_list" %}', request=self.request()), "")

    def test_custom_css_class(self):
        out = render('{% nav_active "core" css_class="current" %}', request=self.request())
        self.assertEqual(out, "current")

    def test_without_a_request_it_is_empty(self):
        self.assertEqual(render('{% nav_active "core" %}'), "")


class QueryTransformTests(SimpleTestCase):
    def request(self):
        return RequestFactory().get("/", {"q": "python", "page": "2"})

    def test_changes_one_parameter_and_keeps_the_rest(self):
        out = render("{% query_transform page=3 %}", request=self.request())
        self.assertEqual(out, "q=python&amp;page=3")

    def test_adds_a_parameter(self):
        out = render('{% query_transform sort="name" %}', request=self.request())
        self.assertEqual(out, "q=python&amp;page=2&amp;sort=name")

    def test_none_or_empty_removes_a_parameter(self):
        self.assertEqual(render("{% query_transform page=None %}", request=self.request()), "q=python")
        self.assertEqual(render('{% query_transform q="" %}', request=self.request()), "page=2")

    def test_the_request_is_not_modified(self):
        request = self.request()
        render("{% query_transform page=9 %}", request=request)
        self.assertEqual(request.GET["page"], "2")