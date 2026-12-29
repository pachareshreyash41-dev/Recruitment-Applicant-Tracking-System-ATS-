"""
Create the role groups and give each its permissions (see
apps/core/constants.py, ROLE_PERMISSIONS).

    python manage.py create_roles            add missing permissions
    python manage.py create_roles --reset    make each group match the defaults

Run it after `migrate` (permissions are created by migrate), and again after
adding new apps or models: the Admin group gets every permission that exists
at the time. Safe to run repeatedly.
"""

from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.core.constants import ALL_PERMISSIONS, ROLE_PERMISSIONS, ROLE_PRIORITY


class Command(BaseCommand):
    help = (
        "Create the role groups (Admin, Recruiter, Hiring Manager, "
        "Interviewer) and assign their permissions."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help=(
                "Replace each group's permissions with the defaults, removing "
                "any that were added by hand."
            ),
        )

    @transaction.atomic
    def handle(self, *args, **options):
        available = {
            (perm.content_type.app_label, perm.codename): perm
            for perm in Permission.objects.select_related("content_type")
        }
        if not available:
            raise CommandError(
                "No permissions exist yet. Run 'python manage.py migrate' first."
            )

        all_missing = []
        for role in ROLE_PRIORITY:
            group, created = Group.objects.get_or_create(name=role.value)
            spec = ROLE_PERMISSIONS[role]
            if spec == ALL_PERMISSIONS:
                wanted, missing = list(available.values()), []
            else:
                wanted, missing = self._resolve(spec, available)

            if options["reset"]:
                group.permissions.set(wanted)
            else:
                group.permissions.add(*wanted)

            all_missing.extend(f"{role.value}: {name}" for name in missing)
            if options["verbosity"] >= 1:
                self.stdout.write(
                    f"{'Created' if created else 'Updated'} group "
                    f"{role.value!r} with {group.permissions.count()} permissions."
                )

        if all_missing and options["verbosity"] >= 1:
            self.stdout.write(
                self.style.WARNING(
                    f"{len(all_missing)} permission(s) skipped because their "
                    "model does not exist yet. Re-run this command after "
                    "creating those models."
                )
            )
            if options["verbosity"] >= 2:
                for entry in all_missing:
                    self.stdout.write(f"  - {entry}")
            else:
                self.stdout.write("Use -v 2 to list them.")

    @staticmethod
    def _resolve(spec, available):
        """Turn {app: {model: actions}} into (Permission objects, missing names)."""
        wanted, missing = [], []
        for app_label, models in spec.items():
            for model_name, actions in models.items():
                for action in actions:
                    codename = f"{action}_{model_name}"
                    permission = available.get((app_label, codename))
                    if permission is None:
                        missing.append(f"{app_label}.{codename}")
                    else:
                        wanted.append(permission)
        return wanted, missing