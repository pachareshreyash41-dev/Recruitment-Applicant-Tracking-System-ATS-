from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from .filters import JobFilter
from .forms import JobForm
from .models import Job
from .services import (
    close_job,
    create_job,
    delete_job,
    publish_job,
    update_job,
)


def job_list_view(request):
    """Display available jobs with filtering."""

    jobs = Job.objects.select_related(
        "department",
        "category",
        "recruiter",
    )

    if not request.user.is_authenticated:
        jobs = jobs.filter(status=Job.Status.PUBLISHED)

    job_filter = JobFilter(
        request.GET,
        queryset=jobs,
        request=request,
    )

    paginator = Paginator(job_filter.qs, 12)

    page_obj = paginator.get_page(
        request.GET.get("page")
    )

    return render(
        request,
        "jobs/job_list.html",
        {
            "filter": job_filter,
            "jobs": page_obj.object_list,
            "page_obj": page_obj,
        },
    )


def job_detail_view(request, slug):
    """Display job details."""

    job = get_object_or_404(
        Job.objects.select_related(
            "department",
            "category",
            "recruiter",
        ),
        slug=slug,
    )

    if job.status != Job.Status.PUBLISHED:
        if (
            not request.user.is_authenticated
            or (
                request.user.pk != job.recruiter_id
                and not request.user.is_staff
            )
        ):
            from django.http import Http404
            raise Http404("Job not found.")

    return render(
        request,
        "jobs/job_detail.html",
        {"job": job},
    )


@login_required
def job_create_view(request):
    """Create a new job."""

    if request.method == "POST":
        form = JobForm(request.POST)

        if form.is_valid():
            try:
                job = create_job(
                    data=form.cleaned_data,
                    recruiter=request.user,
                )

                messages.success(
                    request,
                    "Job created successfully.",
                )

                return redirect(
                    "jobs:detail",
                    slug=job.slug,
                )

            except ValidationError as exc:
                form.add_error(None, exc)

    else:
        form = JobForm()

    return render(
        request,
        "jobs/job_form.html",
        {"form": form, "page_title": "Create Job"},
    )


@login_required
def job_update_view(request, slug):
    """Update an existing job."""

    job = get_object_or_404(Job, slug=slug)

    if job.recruiter_id != request.user.pk and not request.user.is_staff:
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied

    if request.method == "POST":
        form = JobForm(request.POST, instance=job)

        if form.is_valid():
            try:
                updated_job = update_job(
                    job,
                    form.cleaned_data,
                )

                messages.success(
                    request,
                    "Job updated successfully.",
                )

                return redirect(
                    "jobs:detail",
                    slug=updated_job.slug,
                )

            except ValidationError as exc:
                form.add_error(None, exc)

    else:
        form = JobForm(instance=job)

    return render(
        request,
        "jobs/job_form.html",
        {
            "form": form,
            "job": job,
            "page_title": "Update Job",
        },
    )


@login_required
def job_delete_view(request, slug):
    """Delete a job posting."""

    job = get_object_or_404(Job, slug=slug)

    if job.recruiter_id != request.user.pk and not request.user.is_staff:
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied

    if request.method == "POST":
        delete_job(job)

        messages.success(
            request,
            "Job deleted successfully.",
        )

        return redirect("jobs:list")

    return render(
        request,
        "jobs/job_confirm_delete.html",
        {"job": job},
    )


@login_required
def job_publish_view(request, slug):
    """Publish a draft job."""

    job = get_object_or_404(Job, slug=slug)

    if job.recruiter_id != request.user.pk and not request.user.is_staff:
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied

    if request.method == "POST":
        try:
            publish_job(job)

            messages.success(
                request,
                "Job published successfully.",
            )

        except (ValidationError, ValueError) as exc:
            messages.error(request, str(exc))

    return redirect("jobs:detail", slug=job.slug)


@login_required
def job_close_view(request, slug):
    """Close an active job."""

    job = get_object_or_404(Job, slug=slug)

    if job.recruiter_id != request.user.pk and not request.user.is_staff:
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied

    if request.method == "POST":
        close_job(job)

        messages.success(
            request,
            "Job closed successfully.",
        )

    return redirect("jobs:detail", slug=job.slug)