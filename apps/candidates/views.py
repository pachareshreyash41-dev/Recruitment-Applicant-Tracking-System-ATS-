from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Prefetch
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render

from .filters import CandidateFilter
from .forms import CandidateForm, ResumeUploadForm
from .models import Candidate, CandidateSkill, Resume
from .services import (
    create_candidate,
    delete_candidate,
    upload_candidate_resume,
)
from .tasks import process_resume


@login_required
def candidate_list_view(request):
    """Display and filter candidates."""

    candidates = Candidate.objects.all().prefetch_related(
        "candidate_skills__skill",
        "resumes",
    )

    candidate_filter = CandidateFilter(
        request.GET,
        queryset=candidates,
    )

    paginator = Paginator(candidate_filter.qs, 20)

    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "candidates/candidate_list.html",
        {
            "filter": candidate_filter,
            "page_obj": page_obj,
            "candidates": page_obj.object_list,
        },
    )


@login_required
def candidate_create_view(request):
    """Create a new candidate."""

    if request.method == "POST":
        form = CandidateForm(request.POST)

        if form.is_valid():
            try:
                candidate = create_candidate(
                    data=form.cleaned_data,
                    created_by=request.user,
                )

                messages.success(
                    request,
                    "Candidate created successfully.",
                )

                return redirect(
                    "candidates:detail",
                    pk=candidate.pk,
                )

            except ValidationError as exc:
                form.add_error(None, exc)

    else:
        form = CandidateForm()

    return render(
        request,
        "candidates/candidate_form.html",
        {"form": form, "page_title": "Add Candidate"},
    )


@login_required
def candidate_detail_view(request, pk):
    """Display complete candidate information."""

    candidate = get_object_or_404(
        Candidate.objects.prefetch_related(
            "resumes",
            "education",
            "experiences",
            Prefetch(
                "candidate_skills",
                queryset=CandidateSkill.objects.select_related("skill"),
            ),
        ),
        pk=pk,
    )

    return render(
        request,
        "candidates/candidate_detail.html",
        {"candidate": candidate},
    )


@login_required
def candidate_update_view(request, pk):
    """Update an existing candidate."""

    candidate = get_object_or_404(
        Candidate,
        pk=pk,
    )

    if request.method == "POST":
        form = CandidateForm(
            request.POST,
            instance=candidate,
        )

        if form.is_valid():
            try:
                updated_candidate = form.save()

                messages.success(
                    request,
                    "Candidate updated successfully.",
                )

                return redirect(
                    "candidates:detail",
                    pk=updated_candidate.pk,
                )

            except ValidationError as exc:
                form.add_error(None, exc)

    else:
        form = CandidateForm(instance=candidate)

    return render(
        request,
        "candidates/candidate_form.html",
        {
            "form": form,
            "candidate": candidate,
            "page_title": "Update Candidate",
        },
    )


@login_required
def candidate_delete_view(request, pk):
    """Soft-delete a candidate."""

    candidate = get_object_or_404(
        Candidate,
        pk=pk,
    )

    if request.method == "POST":
        delete_candidate(candidate)

        messages.success(
            request,
            "Candidate deleted successfully.",
        )

        return redirect("candidates:list")

    return render(
        request,
        "candidates/candidate_confirm_delete.html",
        {"candidate": candidate},
    )


@login_required
def resume_upload_view(request, pk):
    """Upload a candidate resume."""

    candidate = get_object_or_404(
        Candidate,
        pk=pk,
    )

    if request.method == "POST":
        form = ResumeUploadForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():
            try:
                resume = upload_candidate_resume(
                    candidate=candidate,
                    uploaded_file=form.cleaned_data["file"],
                    uploaded_by=request.user,
                    is_primary=form.cleaned_data["is_primary"],
                )

                # Queue only after the row is committed, otherwise the worker
                # may not find it.
                transaction.on_commit(
                    lambda: process_resume.delay(resume.pk)
                )

                messages.success(
                    request,
                    "Resume uploaded and queued for processing.",
                )

                return redirect(
                    "candidates:detail",
                    pk=candidate.pk,
                )

            except ValidationError as exc:
                form.add_error(None, exc)

    else:
        form = ResumeUploadForm()

    return render(
        request,
        "candidates/resume_upload.html",
        {
            "form": form,
            "candidate": candidate,
        },
    )

@login_required
def resume_download_view(request, pk):
    """Serve a resume to logged-in users only (media/ is never public)."""

    resume = get_object_or_404(Resume, pk=pk, candidate__deleted_at__isnull=True)

    try:
        handle = resume.file.open("rb")
    except (FileNotFoundError, ValueError) as exc:
        raise Http404("Resume file not found.") from exc

    return FileResponse(
        handle, as_attachment=True, filename=resume.original_filename or "resume"
    )
