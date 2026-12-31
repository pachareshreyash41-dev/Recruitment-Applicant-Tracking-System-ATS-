from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import AnalyticsFilterForm, SavedReportForm
from .models import SavedReport
from .reports import (
    export_application_status_report,
    export_interview_status_report,
    export_job_performance_report,
)
from .services import (
    create_saved_report,
    delete_saved_report,
    get_application_status_report,
    get_application_trends,
    get_dashboard_statistics,
    get_evaluation_report,
    get_interview_status_report,
    get_job_performance_report,
    get_recent_applications,
    get_saved_reports,
)


def _get_date_filters(request):
    form = AnalyticsFilterForm(request.GET or None)

    if form.is_valid():
        return (
            form,
            form.cleaned_data.get("date_from"),
            form.cleaned_data.get("date_to"),
        )

    return form, None, None


@login_required
def dashboard_view(request):
    form, date_from, date_to = _get_date_filters(request)

    context = {
        "form": form,
        "statistics": get_dashboard_statistics(
            request.user,
            date_from,
            date_to,
        ),
        "application_status_report": get_application_status_report(
            request.user,
            date_from,
            date_to,
        ),
        "application_trends": get_application_trends(
            request.user,
            date_from,
            date_to,
        ),
        "recent_applications": get_recent_applications(request.user),
        "saved_reports": get_saved_reports(request.user)[:5],
    }

    return render(
        request,
        "analytics/dashboard.html",
        context,
    )


@login_required
def application_report_view(request):
    form, date_from, date_to = _get_date_filters(request)

    context = {
        "form": form,
        "report": get_application_status_report(
            request.user,
            date_from,
            date_to,
        ),
        "trends": get_application_trends(
            request.user,
            date_from,
            date_to,
        ),
    }

    return render(
        request,
        "analytics/application_report.html",
        context,
    )


@login_required
def job_performance_view(request):
    form, date_from, date_to = _get_date_filters(request)

    report = get_job_performance_report(
        request.user,
        date_from,
        date_to,
    )

    return render(
        request,
        "analytics/job_performance.html",
        {
            "form": form,
            "report": report,
        },
    )


@login_required
def interview_report_view(request):
    form, date_from, date_to = _get_date_filters(request)

    return render(
        request,
        "analytics/interview_report.html",
        {
            "form": form,
            "report": get_interview_status_report(
                request.user,
                date_from,
                date_to,
            ),
        },
    )


@login_required
def evaluation_report_view(request):
    form, date_from, date_to = _get_date_filters(request)

    return render(
        request,
        "analytics/evaluation_report.html",
        {
            "form": form,
            "report": get_evaluation_report(
                request.user,
                date_from,
                date_to,
            ),
        },
    )


@login_required
def saved_report_list_view(request):
    return render(
        request,
        "analytics/saved_report_list.html",
        {
            "reports": get_saved_reports(request.user),
        },
    )


@login_required
def saved_report_create_view(request):
    if request.method == "POST":
        form = SavedReportForm(request.POST)

        if form.is_valid():
            create_saved_report(
                request.user,
                form.cleaned_data,
            )
            messages.success(request, "Report saved successfully.")
            return redirect("analytics:saved_reports")
    else:
        form = SavedReportForm()

    return render(
        request,
        "analytics/saved_report_form.html",
        {"form": form},
    )


@login_required
@require_POST
def saved_report_delete_view(request, pk):
    deleted = delete_saved_report(request.user, pk)

    if deleted:
        messages.success(request, "Saved report deleted.")
    else:
        messages.error(request, "Report not found or access denied.")

    return redirect("analytics:saved_reports")


@login_required
def export_applications_view(request):
    form, date_from, date_to = _get_date_filters(request)

    if form.is_bound and not form.is_valid():
        messages.error(request, "Please provide a valid date range.")
        return redirect("analytics:applications")

    report = get_application_status_report(
        request.user,
        date_from,
        date_to,
    )

    return export_application_status_report(report)


@login_required
def export_jobs_view(request):
    form, date_from, date_to = _get_date_filters(request)

    if form.is_bound and not form.is_valid():
        messages.error(request, "Please provide a valid date range.")
        return redirect("analytics:jobs")

    report = get_job_performance_report(
        request.user,
        date_from,
        date_to,
    )

    return export_job_performance_report(report)


@login_required
def export_interviews_view(request):
    form, date_from, date_to = _get_date_filters(request)

    if form.is_bound and not form.is_valid():
        messages.error(request, "Please provide a valid date range.")
        return redirect("analytics:interviews")

    report = get_interview_status_report(
        request.user,
        date_from,
        date_to,
    )

    return export_interview_status_report(report)