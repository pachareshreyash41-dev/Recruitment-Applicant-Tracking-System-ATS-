"""
Create demo data for development.

    python manage.py seed_data
    python manage.py seed_data --password "Another-pass1" --domain mycompany.test

Creates the role groups and one demo user per role (admin@, recruiter@,
hiring.manager@, interviewer@). Existing users are kept; only their group is
made sure. Then it runs the optional seeder of every app: create
``apps/<app>/seeds.py`` with a function

    def seed(command):
        command.stdout.write("Seeding jobs...")
        ...

and `seed_data` calls it (apps run in INSTALLED_APPS order, so jobs come before
applications).

The demo users share a well-known password, so this refuses to run unless
DEBUG is True. Use --force only on a throwaway database.
"""

from importlib import import_module

from django.apps import apps as django_apps
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.core.constants import Role
from apps.core.utils import model_has_field, user_identity_kwargs

DEFAULT_PASSWORD = "ChangeMe123!"

# (role, local part of the email address)
DEMO_USERS = (
    (Role.ADMIN, "admin"),
    (Role.RECRUITER, "recruiter"),
    (Role.HIRING_MANAGER, "hiring.manager"),
    (Role.INTERVIEWER, "interviewer"),
)


class Command(BaseCommand):
    help = "Create demo users (one per role) and run each app's optional seed()."

    def add_arguments(self, parser):
        parser.add_argument(
            "--password",
            default=DEFAULT_PASSWORD,
            help=f"Password for newly created demo users (default: {DEFAULT_PASSWORD}).",
        )
        parser.add_argument(
            "--domain",
            default="example.com",
            help="Email domain of the demo users (default: example.com).",
        )
        parser.add_argument(
            "--force",
            action="store_true",
            help="Run even though DEBUG is False.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG and not options["force"]:
            raise CommandError(
                "seed_data creates users with a known password, so it only runs "
                "when DEBUG is True. Pass --force to run it anyway."
            )

        call_command("create_roles", stdout=self.stdout, stderr=self.stderr)
        rows = [
            self._ensure_user(role, local, options["domain"], options["password"])
            for role, local in DEMO_USERS
        ]
        self._run_app_seeders()

        self.stdout.write(self.style.SUCCESS("Demo users:"))
        for role, email, created in rows:
            state = "created" if created else "already existed"
            self.stdout.write(f"  {role.value:<15} {email}  ({state})")
        self.stdout.write(
            f"New users have the password {options['password']!r}. "
            "Users that already existed keep their old one."
        )

    def _ensure_user(self, role, local_part, domain, password):
        user_model = get_user_model()
        email = f"{local_part}@{domain}"
        identity = user_identity_kwargs(email)

        # Look the user up by the login field only (an email may be shared).
        login_field = user_model.USERNAME_FIELD
        user = user_model._default_manager.filter(
            **{login_field: identity[login_field]}
        ).first()
        created = user is None

        if created:
            extra = {}
            if model_has_field(user_model, "first_name"):
                extra["first_name"] = "Demo"
            if model_has_field(user_model, "last_name"):
                extra["last_name"] = role.label
            user = user_model._default_manager.create_user(
                password=password, **identity, **extra
            )

        # Admins may open /admin/; what they see there is decided by groups.
        if role is Role.ADMIN and model_has_field(user_model, "is_staff"):
            if not user.is_staff:
                user.is_staff = True
                user.save(update_fields=["is_staff"])

        if model_has_field(user_model, "role") and user.role != role.value:
            user.role = role.value
            user.save(update_fields=["role"])

        user.groups.add(Group.objects.get(name=role.value))
        return role, email, created

    def _run_app_seeders(self):
        for config in django_apps.get_app_configs():
            if config.name == "apps.core" or not config.name.startswith("apps."):
                continue
            module_path = f"{config.name}.seeds"
            try:
                module = import_module(module_path)
            except ModuleNotFoundError as error:
                if error.name == module_path:  # the app simply has no seeds.py
                    continue
                raise
            seed = getattr(module, "seed", None)
            if callable(seed):
                seed(self)