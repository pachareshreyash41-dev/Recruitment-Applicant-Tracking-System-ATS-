"""The dashboard (home page)."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView

from .constants import DEFAULT_DASHBOARD_TEMPLATE, ROLE_DASHBOARD_TEMPLATES
from .mixins import PageTitleMixin
from .permissions import primary_role
from .utils import get_model_count

# (app_label, model_name, label shown on the dashboard)
DASHBOARD_STATS = (
    ("candidates", "Candidate", "Candidates"),
    ("jobs", "Job", "Jobs"),
    ("applications", "Application", "Applications"),
    ("interviews", "Interview", "Interviews"),
)


class DashboardView(LoginRequiredMixin, PageTitleMixin, TemplateView):
    """Shows a different template depending on the user's highest role.

    Admin, Recruiter and Hiring Manager have their own template; everyone
    else (Interviewer, or a user with no role yet) gets dashboard/index.html.

    Context: ``role`` (a Role or None), ``stats`` (a list of
    ``{"key", "label", "count"}`` dicts) and ``page_title``.
    """

    page_title = "Dashboard"

    def get_template_names(self):
        role = primary_role(self.request.user)
        return [ROLE_DASHBOARD_TEMPLATES.get(role, DEFAULT_DASHBOARD_TEMPLATE)]

    def get_stats(self):
        """Row counts for the models that exist; others are skipped."""
        stats = []
        for app_label, model_name, label in DASHBOARD_STATS:
            count = get_model_count(app_label, model_name)
            if count is not None:
                stats.append({"key": app_label, "label": label, "count": count})
        return stats

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["role"] = primary_role(self.request.user)
        context["stats"] = self.get_stats()
        return context