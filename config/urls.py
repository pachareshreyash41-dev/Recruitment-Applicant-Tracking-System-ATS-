"""
Root URL configuration.

Every app's urls.py must define ``app_name`` so that URLs can be reversed as
``jobs:job_list``, ``accounts:login``, ``core:dashboard`` and so on.
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.db import transaction
from django.http import JsonResponse
from django.urls import include, path
from django.views import defaults


# ATOMIC_REQUESTS wraps every view in a database transaction. This view opts
# out so that it never touches the database: it answers "the process is up"
# even while PostgreSQL is restarting.
@transaction.non_atomic_requests
def health_check(request):
    """Used by Docker / load balancers to see that the app is up."""
    return JsonResponse({"status": "ok"})


# --- Custom error pages (templates/errors/*.html) -------------------------
# Django only looks for 404.html / 500.html in the template root by default,
# so these thin wrappers point it at the errors/ folder instead.


def bad_request(request, exception):
    return defaults.bad_request(request, exception, template_name="errors/400.html")


def permission_denied(request, exception):
    return defaults.permission_denied(
        request, exception, template_name="errors/403.html"
    )


def page_not_found(request, exception):
    return defaults.page_not_found(request, exception, template_name="errors/404.html")


def server_error(request):
    return defaults.server_error(request, template_name="errors/500.html")


handler400 = "config.urls.bad_request"
handler403 = "config.urls.permission_denied"
handler404 = "config.urls.page_not_found"
handler500 = "config.urls.server_error"


urlpatterns = [
    path("health/", health_check, name="health-check"),
    path(settings.ADMIN_URL, admin.site.urls),
    path("accounts/", include("apps.accounts.urls")),
    path("candidates/", include("apps.candidates.urls")),
    path("jobs/", include("apps.jobs.urls")),
    path("applications/", include("apps.applications.urls")),
    path("interviews/", include("apps.interviews.urls")),
    path("evaluations/", include("apps.evaluations.urls")),
    path("notifications/", include("apps.notifications.urls")),
    path("analytics/", include("apps.analytics.urls")),
    # Dashboard / home page. Keep this last because it matches "".
    path("", include("apps.core.urls")),
]

# Serve uploaded files (resumes, avatars) with runserver only.
# In production they must be served by the web server or object storage.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)