import types
from io import StringIO
from unittest import mock

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from apps.core.constants import ALL_PERMISSIONS, ROLE_PERMISSIONS, Role
from apps.core.management.commands import seed_data
from apps.core.permissions import get_user_roles
from apps.core.utils import user_identity_kwargs

SEED_IMPORT = "apps.core.management.commands.seed_data.import_module"


def run(command, *args, **options):
    out = StringIO()
    call_command(command, *args, stdout=out, **options)
    return out.getvalue()


def find_user(email):
    user_model = get_user_model()
    field = user_model.USERNAME_FIELD
    return user_model._default_manager.get(**{field: user_identity_kwargs(email)[field]})


def allowed_permissions(role):
    spec = ROLE_PERMISSIONS[role]
    return {
        (app_label, f"{action}_{model}")
        for app_label, models in spec.items()
        for model, actions in models.items()
        for action in actions
    }


def granted_permissions(group):
    return {
        (perm.content_type.app_label, perm.codename)
        for perm in group.permissions.select_related("content_type")
    }


class RolePermissionMatrixTests(TestCase):
    def test_every_role_has_an_entry(self):
        self.assertEqual(set(ROLE_PERMISSIONS), set(Role))

    def test_actions_are_valid_and_names_are_lowercase(self):
        for role, spec in ROLE_PERMISSIONS.items():
            if spec == ALL_PERMISSIONS:
                continue
            for app_label, models in spec.items():
                self.assertEqual(app_label, app_label.lower())
                for model, actions in models.items():
                    self.assertEqual(model, model.lower(), f"{role}: {model}")
                    self.assertTrue(set(actions) <= {"view", "add", "change", "delete"})


class CreateRolesTests(TestCase):
    def test_creates_the_four_groups(self):
        run("create_roles")
        names = set(Group.objects.filter(name__in=Role.values).values_list("name", flat=True))
        self.assertEqual(names, set(Role.values))

    def test_admin_gets_every_permission(self):
        run("create_roles")
        admin = Group.objects.get(name="Admin")
        self.assertEqual(admin.permissions.count(), Permission.objects.count())

    def test_other_roles_get_only_what_the_matrix_allows(self):
        run("create_roles")
        for role in (Role.RECRUITER, Role.HIRING_MANAGER, Role.INTERVIEWER):
            group = Group.objects.get(name=role.value)
            self.assertLessEqual(granted_permissions(group), allowed_permissions(role), role)

    def test_interviewers_and_hiring_managers_can_never_delete(self):
        run("create_roles")
        for role in (Role.HIRING_MANAGER, Role.INTERVIEWER):
            group = Group.objects.get(name=role.value)
            self.assertFalse(
                [code for _, code in granted_permissions(group) if code.startswith("delete_")]
            )

    def test_running_twice_changes_nothing(self):
        run("create_roles")
        first = {g.name: granted_permissions(g) for g in Group.objects.all()}
        run("create_roles")
        second = {g.name: granted_permissions(g) for g in Group.objects.all()}
        self.assertEqual(first, second)
        self.assertEqual(Group.objects.filter(name__in=Role.values).count(), 4)

    def test_manual_permissions_survive_unless_reset(self):
        run("create_roles")
        extra = Permission.objects.get(content_type__app_label="auth", codename="delete_group")
        recruiter = Group.objects.get(name="Recruiter")
        recruiter.permissions.add(extra)

        run("create_roles")
        self.assertIn(extra, recruiter.permissions.all())

        run("create_roles", reset=True)
        self.assertNotIn(extra, recruiter.permissions.all())

    def test_reports_permissions_whose_model_does_not_exist(self):
        spec = {"nothere": {"thing": ("view", "add")}}
        with mock.patch.dict(ROLE_PERMISSIONS, {Role.RECRUITER: spec}):
            output = run("create_roles")
            verbose = run("create_roles", verbosity=2)
        self.assertIn("2 permission(s) skipped", output)
        self.assertIn("Use -v 2", output)
        self.assertIn("Recruiter: nothere.view_thing", verbose)
        self.assertIn("Recruiter: nothere.add_thing", verbose)

    def test_verbosity_zero_prints_nothing(self):
        spec = {"nothere": {"thing": ("view",)}}
        with mock.patch.dict(ROLE_PERMISSIONS, {Role.RECRUITER: spec}):
            self.assertEqual(run("create_roles", verbosity=0), "")

    def test_fails_clearly_when_migrate_has_not_run(self):
        Permission.objects.all().delete()
        with self.assertRaisesMessage(CommandError, "migrate"):
            run("create_roles")


class SeedDataTests(TestCase):
    def test_refuses_to_run_without_debug(self):
        with override_settings(DEBUG=False):
            with self.assertRaisesMessage(CommandError, "DEBUG"):
                run("seed_data")
        self.assertFalse(get_user_model()._default_manager.exists())

    def test_force_overrides_the_debug_check(self):
        with override_settings(DEBUG=False):
            run("seed_data", force=True)
        self.assertEqual(get_user_model()._default_manager.count(), 4)

    @override_settings(DEBUG=True)
    def test_creates_one_user_per_role(self):
        output = run("seed_data")
        for role, local in seed_data.DEMO_USERS:
            user = find_user(f"{local}@example.com")
            self.assertEqual(get_user_roles(user), {role.value}, local)
            self.assertTrue(user.check_password(seed_data.DEFAULT_PASSWORD), local)
            self.assertIn(f"{local}@example.com", output)

    @override_settings(DEBUG=True)
    def test_output_goes_through_the_command_streams(self):
        output = run("seed_data")  # run() captures stdout only
        self.assertIn("group 'Admin'", output)  # create_roles' summary is included

    @override_settings(DEBUG=True)
    def test_admin_can_open_the_django_admin(self):
        run("seed_data")
        self.assertTrue(find_user("admin@example.com").is_staff)
        self.assertFalse(find_user("recruiter@example.com").is_staff)

    @override_settings(DEBUG=True)
    def test_running_twice_keeps_users_and_their_passwords(self):
        run("seed_data")
        output = run("seed_data", password="Different-pass1")
        self.assertEqual(get_user_model()._default_manager.count(), 4)
        self.assertIn("already existed", output)
        self.assertTrue(find_user("admin@example.com").check_password(seed_data.DEFAULT_PASSWORD))

    @override_settings(DEBUG=True)
    def test_domain_and_password_options(self):
        run("seed_data", domain="mycompany.test", password="Another-pass1")
        user = find_user("recruiter@mycompany.test")
        self.assertTrue(user.check_password("Another-pass1"))
        self.assertEqual(get_user_roles(user), {"Recruiter"})

    @override_settings(DEBUG=True)
    def test_runs_the_seeders_of_other_apps(self):
        calls = []
        fake_module = types.SimpleNamespace(seed=calls.append)

        def fake_import(path):
            if path == "apps.jobs.seeds":
                return fake_module
            raise ModuleNotFoundError(f"No module named {path!r}", name=path)

        with mock.patch(SEED_IMPORT, side_effect=fake_import):
            run("seed_data")
        self.assertEqual(len(calls), 1)
        self.assertIsInstance(calls[0], seed_data.Command)  # seed(command)

    @override_settings(DEBUG=True)
    def test_a_broken_seeder_is_not_hidden(self):
        def broken_import(path):
            raise ModuleNotFoundError("No module named 'pandas'", name="pandas")

        with mock.patch(SEED_IMPORT, side_effect=broken_import):
            with self.assertRaises(ModuleNotFoundError):
                run("seed_data")
        self.assertFalse(get_user_model()._default_manager.exists())  # rolled back