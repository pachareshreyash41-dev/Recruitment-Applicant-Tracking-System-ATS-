"""
Class-based view mixins. Put them before the Django view class:

    class JobListView(RoleRequiredMixin, PageTitleMixin, PaginationMixin, ListView):
        allowed_roles = (Role.ADMIN, Role.RECRUITER, Role.HIRING_MANAGER)
        page_title = "Jobs"
        model = Job
"""

from django.conf import settings
from django.contrib.auth.mixins import AccessMixin
from django.core.exceptions import ImproperlyConfigured

from .permissions import has_role


class RoleRequiredMixin(AccessMixin):
    """Only users with one of ``allowed_roles`` get in.

    Not logged in: redirected to the login page. Logged in without a role:
    403. An empty ``allowed_roles`` is a configuration error rather than
    "everyone", so a forgotten attribute can never open a page by accident.
    """

    allowed_roles = ()

    def get_allowed_roles(self):
        if not self.allowed_roles:
            raise ImproperlyConfigured(
                f"{self.__class__.__name__} is missing the allowed_roles "
                "attribute (or an override of get_allowed_roles())."
            )
        return self.allowed_roles

    def dispatch(self, request, *args, **kwargs):
        roles = self.get_allowed_roles()
        if not request.user.is_authenticated or not has_role(request.user, *roles):
            return self.handle_no_permission()
        return super().dispatch(request, *args, **kwargs)


class PageTitleMixin:
    """Adds ``page_title`` to the template context (for <title> and headings)."""

    page_title = ""

    def get_page_title(self):
        return self.page_title

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = self.get_page_title()
        return context


class PaginationMixin:
    """For ListView: page size from ``paginate_by`` or settings.DEFAULT_PAGE_SIZE.

    Visitors can choose their own with ``?per_page=50`` (capped at
    ``max_page_size``). Invalid or non-positive values are ignored.
    """

    paginate_by = None
    max_page_size = 100

    def get_paginate_by(self, queryset):
        default = self.paginate_by or settings.DEFAULT_PAGE_SIZE
        try:
            requested = int(self.request.GET.get("per_page", ""))
        except ValueError:
            return default
        if requested < 1:
            return default
        return min(requested, self.max_page_size)