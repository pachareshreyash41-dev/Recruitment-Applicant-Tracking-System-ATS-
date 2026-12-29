from django.conf import settings
from django.contrib.auth.models import AnonymousUser, Group
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.shortcuts import resolve_url
from django.test import RequestFactory, TestCase

from apps.core.constants import Role
from apps.core.permissions import (
    clear_role_cache,
    get_user_roles,
    has_role,
    is_admin,
    is_hiring_manager,
    is_interviewer,
    is_recruiter,
    primary_role,
    role_required,
)

from . import make_user


class GetUserRolesTests(TestCase):
    def test_anonymous_and_none_have_no_roles(self):
        self.assertEqual(get_user_roles(AnonymousUser()), frozenset())
        self.assertEqual(get_user_roles(None), frozenset())

    def test_roles_come_from_groups(self):
        user = make_user("a", Role.RECRUITER, Role.INTERVIEWER)
        self.assertEqual(get_user_roles(user), {"Recruiter", "Interviewer"})

    def test_unrelated_groups_are_ignored(self):
        user = make_user("a", Role.RECRUITER)
        user.groups.add(Group.objects.create(name="Cafeteria"))
        self.assertEqual(get_user_roles(user), {"Recruiter"})

    def test_superuser_counts_as_admin(self):
        user = make_user("root")
        user.is_superuser = True
        user.save()
        self.assertEqual(get_user_roles(user), {"Admin"})

    def test_inactive_user_has_no_roles(self):
        user = make_user("a", Role.ADMIN)
        user.is_active = False
        self.assertEqual(get_user_roles(user), frozenset())

    def test_result_is_cached_on_the_user_object(self):
        user = make_user("a", Role.ADMIN)
        with self.assertNumQueries(1):
            get_user_roles(user)
        with self.assertNumQueries(0):
            get_user_roles(user)
            has_role(user, Role.ADMIN)

        user.groups.clear()
        self.assertTrue(has_role(user, Role.ADMIN))  # still the cached answer
        clear_role_cache(user)
        self.assertFalse(has_role(user, Role.ADMIN))

    def test_clearing_an_empty_cache_is_fine(self):
        clear_role_cache(make_user("a"))


class HasRoleTests(TestCase):
    def test_any_of_the_roles_is_enough(self):
        user = make_user("a", Role.RECRUITER)
        self.assertTrue(has_role(user, Role.ADMIN, Role.RECRUITER))
        self.assertFalse(has_role(user, Role.ADMIN, Role.INTERVIEWER))

    def test_plain_strings_work_too(self):
        user = make_user("a", Role.HIRING_MANAGER)
        self.assertTrue(has_role(user, "Hiring Manager"))

    def test_no_roles_given_is_false(self):
        self.assertFalse(has_role(make_user("a", Role.ADMIN)))

    def test_anonymous_is_false(self):
        self.assertFalse(has_role(AnonymousUser(), Role.ADMIN))

    def test_shortcuts(self):
        user = make_user("a", Role.RECRUITER)
        self.assertTrue(is_recruiter(user))
        self.assertFalse(is_admin(user))
        self.assertFalse(is_hiring_manager(user))
        self.assertFalse(is_interviewer(user))


class PrimaryRoleTests(TestCase):
    def test_highest_priority_wins(self):
        user = make_user("a", Role.INTERVIEWER, Role.RECRUITER, Role.HIRING_MANAGER)
        self.assertEqual(primary_role(user), Role.RECRUITER)

    def test_superuser_is_admin(self):
        user = make_user("a", Role.RECRUITER)
        user.is_superuser = True
        self.assertEqual(primary_role(user), Role.ADMIN)

    def test_no_role_gives_none(self):
        self.assertIsNone(primary_role(make_user("a")))
        self.assertIsNone(primary_role(AnonymousUser()))


@role_required(Role.ADMIN, Role.RECRUITER)
def secret_view(request):
    return HttpResponse("secret")


class RoleRequiredDecoratorTests(TestCase):
    def get(self, user):
        request = RequestFactory().get("/secret/")
        request.user = user
        return secret_view(request)

    def test_anonymous_is_sent_to_the_login_page(self):
        response = self.get(AnonymousUser())
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(resolve_url(settings.LOGIN_URL)))
        self.assertIn("next=/secret/", response.url)

    def test_wrong_role_gets_403(self):
        with self.assertRaises(PermissionDenied):
            self.get(make_user("a", Role.INTERVIEWER))

    def test_user_without_any_role_gets_403(self):
        with self.assertRaises(PermissionDenied):
            self.get(make_user("a"))

    def test_right_role_gets_the_view(self):
        for role in (Role.ADMIN, Role.RECRUITER):
            response = self.get(make_user(f"user-{role.name}", role))
            self.assertEqual(response.content, b"secret")

    def test_keeps_the_view_name(self):
        self.assertEqual(secret_view.__name__, "secret_view")

    def test_needs_at_least_one_role(self):
        with self.assertRaises(ValueError):
            role_required()