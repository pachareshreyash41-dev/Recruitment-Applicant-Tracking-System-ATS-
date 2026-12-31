from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models import Q
from django.shortcuts import redirect, render

from .forms import (
    EvaluationCreateForm,
    EvaluationReviewForm,
    EvaluationUpdateForm,
)
from .models import Evaluation
from .services import (
    create_evaluation,
    delete_evaluation,
    get_evaluation,
    get_evaluation_queryset,
    get_evaluation_statistics,
    review_evaluation,
    submit_evaluation,
    update_evaluation,
)


def _can_view_evaluation(user, evaluation):
    return (
        user.is_staff
        or user.is_superuser
        or evaluation.evaluator_id == user.pk
        or evaluation.application.job.recruiter_id == user.pk
        or evaluation.application.assigned_to_id == user.pk
    )


def _visible_evaluations(user):
    queryset = get_evaluation_queryset()

    if user.is_staff or user.is_superuser:
        return queryset

    return queryset.filter(
        Q(evaluator=user)
        | Q(application__job__recruiter=user)
        | Q(application__assigned_to=user)
    ).distinct()


@login_required
def evaluation_list_view(request):
    queryset = _visible_evaluations(request.user)

    status = request.GET.get("status", "")
    search = request.GET.get("q", "")

    if status:
        queryset = queryset.filter(status=status)

    if search:
        queryset = queryset.filter(
            Q(application__candidate__first_name__icontains=search)
            | Q(application__candidate__last_name__icontains=search)
            | Q(application__candidate__email__icontains=search)
            | Q(application__job__title__icontains=search)
        ).distinct()

    context = {
        "evaluations": queryset,
        "statistics": get_evaluation_statistics(
            _visible_evaluations(request.user)
        ),
        "selected_status": status,
        "search_query": search,
        "status_choices": Evaluation.Status.choices,
    }

    return render(
        request,
        "evaluations/evaluation_list.html",
        context,
    )


@login_required
def evaluation_create_view(request):
    if request.method == "POST":
        form = EvaluationCreateForm(
            request.POST,
            evaluator=request.user,
        )

        if form.is_valid():
            try:
                evaluation = create_evaluation(
                    form.cleaned_data,
                    evaluator=request.user,
                )
                messages.success(
                    request,
                    "Evaluation created successfully.",
                )
                return redirect(
                    "evaluations:detail",
                    pk=evaluation.pk,
                )
            except (ValidationError, PermissionDenied) as exc:
                form.add_error(None, exc)
    else:
        form = EvaluationCreateForm(evaluator=request.user)

    return render(
        request,
        "evaluations/evaluation_form.html",
        {"form": form, "page_title": "Create Evaluation"},
    )


@login_required
def evaluation_detail_view(request, pk):
    evaluation = get_evaluation(pk)

    if not _can_view_evaluation(request.user, evaluation):
        raise PermissionDenied

    return render(
        request,
        "evaluations/evaluation_detail.html",
        {"evaluation": evaluation},
    )


@login_required
def evaluation_update_view(request, pk):
    evaluation = get_evaluation(pk)

    if not _can_view_evaluation(request.user, evaluation):
        raise PermissionDenied

    if (
        evaluation.evaluator_id != request.user.pk
        and not request.user.is_staff
    ):
        raise PermissionDenied

    if request.method == "POST":
        form = EvaluationUpdateForm(
            request.POST,
            instance=evaluation,
        )

        if form.is_valid():
            try:
                update_evaluation(
                    evaluation,
                    form.cleaned_data,
                    user=request.user,
                )
                messages.success(
                    request,
                    "Evaluation updated successfully.",
                )
                return redirect(
                    "evaluations:detail",
                    pk=evaluation.pk,
                )
            except (ValidationError, PermissionDenied) as exc:
                form.add_error(None, exc)
    else:
        form = EvaluationUpdateForm(instance=evaluation)

    return render(
        request,
        "evaluations/evaluation_form.html",
        {
            "form": form,
            "evaluation": evaluation,
            "page_title": "Update Evaluation",
        },
    )


@login_required
def evaluation_submit_view(request, pk):
    evaluation = get_evaluation(pk)

    if request.method != "POST":
        return redirect(
            "evaluations:detail",
            pk=evaluation.pk,
        )

    if not _can_view_evaluation(request.user, evaluation):
        raise PermissionDenied

    try:
        submit_evaluation(evaluation, user=request.user)
        messages.success(request, "Evaluation submitted successfully.")
    except (ValidationError, PermissionDenied) as exc:
        messages.error(request, str(exc))

    return redirect(
        "evaluations:detail",
        pk=evaluation.pk,
    )


@login_required
def evaluation_review_view(request, pk):
    evaluation = get_evaluation(pk)

    if not request.user.is_staff and (
        evaluation.application.job.recruiter_id != request.user.pk
    ):
        raise PermissionDenied

    if request.method == "POST":
        form = EvaluationReviewForm(request.POST)

        if form.is_valid():
            try:
                review_evaluation(evaluation)
                messages.success(request, "Evaluation marked as reviewed.")
                return redirect(
                    "evaluations:detail",
                    pk=evaluation.pk,
                )
            except ValidationError as exc:
                form.add_error(None, exc)
    else:
        form = EvaluationReviewForm()

    return render(
        request,
        "evaluations/evaluation_review.html",
        {"form": form, "evaluation": evaluation},
    )


@login_required
def evaluation_delete_view(request, pk):
    evaluation = get_evaluation(pk)

    if not _can_view_evaluation(request.user, evaluation):
        raise PermissionDenied

    if request.method == "POST":
        try:
            delete_evaluation(evaluation, user=request.user)
            messages.success(request, "Evaluation deleted successfully.")
            return redirect("evaluations:list")
        except (ValidationError, PermissionDenied) as exc:
            messages.error(request, str(exc))

    return render(
        request,
        "evaluations/evaluation_confirm_delete.html",
        {"evaluation": evaluation},
    )