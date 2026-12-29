"""
Constants shared across apps: the user roles and what each role may do.

Roles are plain Django auth Groups, one per Role below, so any user model
that includes PermissionsMixin (AbstractUser does) works with them. Create
the groups and their permissions with:

    python manage.py create_roles
"""

from django.db import models


class Role(models.TextChoices):
    """The group name is the value, e.g. Group(name="Hiring Manager")."""

    ADMIN = "Admin", "Admin"
    RECRUITER = "Recruiter", "Recruiter"
    HIRING_MANAGER = "Hiring Manager", "Hiring Manager"
    INTERVIEWER = "Interviewer", "Interviewer"


# Highest first. Decides which dashboard a user with several roles sees.
ROLE_PRIORITY = (
    Role.ADMIN,
    Role.RECRUITER,
    Role.HIRING_MANAGER,
    Role.INTERVIEWER,
)

DEFAULT_DASHBOARD_TEMPLATE = "dashboard/index.html"
ROLE_DASHBOARD_TEMPLATES = {
    Role.ADMIN: "dashboard/admin_dashboard.html",
    Role.RECRUITER: "dashboard/recruiter_dashboard.html",
    Role.HIRING_MANAGER: "dashboard/hiring_manager_dashboard.html",
}


# ---------------------------------------------------------------------------
# Role -> permissions
# ---------------------------------------------------------------------------
# Format: {role: {app_label: {model_name_lowercase: (actions, ...)}}}
# Django permission codenames are "<action>_<model_name_lowercase>".
#
# `create_roles` skips (and reports) any permission whose model does not
# exist yet, so this can list models before you have written them. If you name
# a model differently, change the key here. Object-level rules such as "an
# interviewer may only edit their own scorecard" belong in the views.

ALL_PERMISSIONS = "__all__"

VIEW = ("view",)
VIEW_CHANGE = ("view", "change")
VIEW_ADD = ("view", "add")
VIEW_ADD_CHANGE = ("view", "add", "change")
FULL = ("view", "add", "change", "delete")

_CANDIDATE_MODELS = (
    "candidate",
    "candidateskill",
    "resume",
    "skill",
    "education",
    "experience",
)

ROLE_PERMISSIONS = {
    Role.ADMIN: ALL_PERMISSIONS,
    Role.RECRUITER: {
        "candidates": {model: FULL for model in _CANDIDATE_MODELS},
        "jobs": {"job": VIEW_ADD_CHANGE, "department": VIEW, "jobcategory": VIEW},
        "applications": {
            "application": VIEW_ADD_CHANGE,
        },
        "interviews": {
            "interview": FULL,
        },
        "evaluations": {
            "evaluation": VIEW,
        },
        "notifications": {"notification": VIEW_CHANGE},
        "analytics": {"savedreport": VIEW_ADD},
    },
    Role.HIRING_MANAGER: {
        "candidates": {model: VIEW for model in _CANDIDATE_MODELS},
        "jobs": {"job": VIEW_ADD_CHANGE, "department": VIEW, "jobcategory": VIEW},
        "applications": {
            "application": VIEW_CHANGE,
        },
        "interviews": {
            "interview": VIEW_ADD_CHANGE,
        },
        "evaluations": {
            "evaluation": VIEW_ADD_CHANGE,
        },
        "notifications": {"notification": VIEW_CHANGE},
        "analytics": {"savedreport": VIEW_ADD},
    },
    Role.INTERVIEWER: {
        "candidates": {model: VIEW for model in _CANDIDATE_MODELS},
        "jobs": {"job": VIEW},
        "applications": {"application": VIEW},
        "interviews": {
            "interview": VIEW,
        },
        "evaluations": {
            "evaluation": VIEW_ADD_CHANGE,
        },
        "notifications": {"notification": VIEW_CHANGE},
    },
}