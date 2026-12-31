from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models import Q
from django.shortcuts import redirect, render

from apps.applications.models import Application

from .forms import (
    InterviewCancelForm,
    InterviewCreateForm,
    InterviewFeedbackForm,
    InterviewUpdateForm,
)
from .models import Interview
from .services import (
    cancel_interview,
    complete_interview,
    create_interview,
    delete_interview,
    get_interview,
    get_interview_queryset,
    get_interview_statistics,
    update_interview,
)


def _can_manage_interview(user, interview):
    return (
        user.is_staff
        or user.is_superuser
        or interview.application.job.recruiter_id == user.pk
        or interview.created_by_id == user.pk
        or interview.interviewers.filter(pk=user.pk).exists()
    )


def _limit_applications(form, user):
    if not user.is_staff:
        form.fields["application"].queryset = Application.objects.filter(
            Q(job__recruiter=user) | Q(assigned_to=user)
        ).distinct()
    return form


def _visible_interviews(user):
    queryset = get_interview_queryset()

    if user.is_staff or user.is_superuser:
        return queryset

    return queryset.filter(
        Q(application__job__recruiter=user)
        | Q(created_by=user)
        | Q(interviewers=user)
    ).distinct()


@login_required
def interview_list_view(request):
    queryset = _visible_interviews(request.user)

    status = request.GET.get("status", "")
    search = request.GET.get("q", "")

    if status:
        queryset = queryset.filter(status=status)

    if search:
        queryset = queryset.filter(
            Q(title__icontains=search)
            | Q(application__candidate__first_name__icontains=search)
            | Q(application__candidate__last_name__icontains=search)
            | Q(application__job__title__icontains=search)
        ).distinct()

    context = {
        "interviews": queryset,
        "statistics": get_interview_statistics(
            _visible_interviews(request.user)
        ),
        "selected_status": status,
        "search_query": search,
        "status_choices": Interview.Status.choices,
    }

    return render(request, "interviews/interview_list.html", context)


@login_required
def interview_create_view(request):
    if request.method == "POST":
        form = _limit_applications(
            InterviewCreateForm(request.POST), request.user
        )

        if form.is_valid():
            try:
                interview = create_interview(
                    form.cleaned_data,
                    created_by=request.user,
                )
                messages.success(request, "Interview scheduled successfully.")
                return redirect(
                    "interviews:detail",
                    pk=interview.pk,
                )
            except (ValidationError, ValueError) as exc:
                form.add_error(None, exc)
    else:
        form = _limit_applications(InterviewCreateForm(), request.user)

    return render(
        request,
        "interviews/interview_form.html",
        {"form": form, "page_title": "Schedule Interview"},
    )


@login_required
def interview_detail_view(request, pk):
    interview = get_interview(pk)

    if not _can_manage_interview(request.user, interview):
        raise PermissionDenied

    return render(
        request,
        "interviews/interview_detail.html",
        {"interview": interview},
    )


@login_required
def interview_update_view(request, pk):
    interview = get_interview(pk)

    if not _can_manage_interview(request.user, interview):
        raise PermissionDenied

    if request.method == "POST":
        form = InterviewUpdateForm(
            request.POST,
            instance=interview,
        )

        if form.is_valid():
            try:
                update_interview(interview, form.cleaned_data)
                messages.success(request, "Interview updated successfully.")
                return redirect(
                    "interviews:detail",
                    pk=interview.pk,
                )
            except ValidationError as exc:
                form.add_error(None, exc)
    else:
        form = InterviewUpdateForm(instance=interview)

    return render(
        request,
        "interviews/interview_form.html",
        {
            "form": form,
            "interview": interview,
            "page_title": "Update Interview",
        },
    )


@login_required
def interview_feedback_view(request, pk):
    interview = get_interview(pk)

    if not _can_manage_interview(request.user, interview):
        raise PermissionDenied

    if request.method == "POST":
        form = InterviewFeedbackForm(
            request.POST,
            instance=interview,
        )

        if form.is_valid():
            try:
                complete_interview(
                    interview,
                    feedback=form.cleaned_data["feedback"],
                    rating=form.cleaned_data["rating"],
                    recommendation=form.cleaned_data["recommendation"],
                )
                messages.success(request, "Interview feedback saved.")
                return redirect(
                    "interviews:detail",
                    pk=interview.pk,
                )
            except ValidationError as exc:
                form.add_error(None, exc)
    else:
        form = InterviewFeedbackForm(instance=interview)

    return render(
        request,
        "interviews/interview_feedback.html",
        {"form": form, "interview": interview},
    )


@login_required
def interview_cancel_view(request, pk):
    interview = get_interview(pk)

    if not _can_manage_interview(request.user, interview):
        raise PermissionDenied

    if request.method == "POST":
        form = InterviewCancelForm(request.POST)

        if form.is_valid():
            try:
                cancel_interview(
                    interview,
                    form.cleaned_data["cancellation_reason"],
                )
                messages.success(request, "Interview cancelled.")
                return redirect(
                    "interviews:detail",
                    pk=interview.pk,
                )
            except ValidationError as exc:
                form.add_error(None, exc)
    else:
        form = InterviewCancelForm()

    return render(
        request,
        "interviews/interview_cancel.html",
        {"form": form, "interview": interview},
    )


@login_required
def interview_delete_view(request, pk):
    interview = get_interview(pk)

    if not _can_manage_interview(request.user, interview):
        raise PermissionDenied

    if request.method == "POST":
        delete_interview(interview)
        messages.success(request, "Interview deleted successfully.")
        return redirect("interviews:list")

    return render(
        request,
        "interviews/interview_confirm_delete.html",
        {"interview": interview},
    )