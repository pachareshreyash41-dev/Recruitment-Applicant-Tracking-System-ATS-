from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .filters import ApplicationFilter
from .forms import (
    ApplicationCreateForm,
    ApplicationStatusForm,
    ApplicationUpdateForm,
)
from .models import Application
from .services import (
    create_application,
    delete_application,
    get_application,
    get_application_statistics,
    get_application_queryset,
    update_application,
)


def _can_manage_application(user, application):
    return (
        user.is_staff
        or application.job.recruiter_id == user.pk
        or application.assigned_to_id == user.pk
    )


def _get_visible_applications(user):
    queryset = get_application_queryset()

    if user.is_staff or user.is_superuser:
        return queryset

    return queryset.filter(
        Q(job__recruiter=user) | Q(assigned_to=user)
    ).distinct()


@login_required
def application_list_view(request):
    queryset = _get_visible_applications(request.user)

    application_filter = ApplicationFilter(
        request.GET,
        queryset=queryset,
    )

    applications = application_filter.qs

    context = {
        "filter": application_filter,
        "applications": applications,
        "statistics": get_application_statistics(queryset),
    }

    return render(
        request,
        "applications/application_list.html",
        context,
    )


@login_required
def application_create_view(request):
    if request.method == "POST":
        form = ApplicationCreateForm(request.POST)

        if form.is_valid():
            try:
                application = create_application(
                    form.cleaned_data,
                    created_by=request.user,
                )
                messages.success(request, "Application created successfully.")
                return redirect(
                    "applications:detail",
                    pk=application.pk,
                )
            except (ValidationError, ValueError) as exc:
                form.add_error(None, exc)
    else:
        form = ApplicationCreateForm()

    return render(
        request,
        "applications/application_form.html",
        {"form": form, "page_title": "Create Application"},
    )


@login_required
def application_detail_view(request, pk):
    application = get_application(pk)

    if not _can_manage_application(request.user, application):
        raise PermissionDenied

    return render(
        request,
        "applications/application_detail.html",
        {"application": application},
    )


@login_required
def application_update_view(request, pk):
    application = get_application(pk)

    if not _can_manage_application(request.user, application):
        raise PermissionDenied

    if request.method == "POST":
        form = ApplicationUpdateForm(
            request.POST,
            instance=application,
        )

        if form.is_valid():
            try:
                update_application(
                    application,
                    form.cleaned_data,
                )
                messages.success(request, "Application updated successfully.")
                return redirect(
                    "applications:detail",
                    pk=application.pk,
                )
            except ValidationError as exc:
                form.add_error(None, exc)
    else:
        form = ApplicationUpdateForm(instance=application)

    return render(
        request,
        "applications/application_form.html",
        {
            "form": form,
            "application": application,
            "page_title": "Update Application",
        },
    )


@login_required
def application_status_view(request, pk):
    application = get_application(pk)

    if not _can_manage_application(request.user, application):
        raise PermissionDenied

    if request.method == "POST":
        form = ApplicationStatusForm(
            request.POST,
            instance=application,
        )

        if form.is_valid():
            try:
                application.change_status(
                    form.cleaned_data["status"]
                )
                messages.success(request, "Application status updated.")
            except (ValidationError, ValueError) as exc:
                messages.error(request, str(exc))
    else:
        messages.info(request, "Submit the status form to update this application.")

    return redirect(
        "applications:detail",
        pk=application.pk,
    )


@login_required
def application_delete_view(request, pk):
    application = get_application(pk)

    if not _can_manage_application(request.user, application):
        raise PermissionDenied

    if request.method == "POST":
        delete_application(application)
        messages.success(request, "Application deleted successfully.")
        return redirect("applications:list")

    return render(
        request,
        "applications/application_confirm_delete.html",
        {"application": application},
    )