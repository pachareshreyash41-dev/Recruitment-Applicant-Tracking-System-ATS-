from django.urls import path

from . import views

app_name = "analytics"

urlpatterns = [
    path("", views.dashboard_view, name="dashboard"),

    path(
        "applications/",
        views.application_report_view,
        name="applications",
    ),
    path(
        "jobs/",
        views.job_performance_view,
        name="jobs",
    ),
    path(
        "interviews/",
        views.interview_report_view,
        name="interviews",
    ),
    path(
        "evaluations/",
        views.evaluation_report_view,
        name="evaluations",
    ),

    path(
        "export/applications/",
        views.export_applications_view,
        name="export_applications",
    ),
    path(
        "export/jobs/",
        views.export_jobs_view,
        name="export_jobs",
    ),
    path(
        "export/interviews/",
        views.export_interviews_view,
        name="export_interviews",
    ),

    path(
        "saved/",
        views.saved_report_list_view,
        name="saved_reports",
    ),
    path(
        "saved/create/",
        views.saved_report_create_view,
        name="saved_report_create",
    ),
    path(
        "saved/<int:pk>/delete/",
        views.saved_report_delete_view,
        name="saved_report_delete",
    ),
]