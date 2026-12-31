from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404

from .models import Evaluation


def get_evaluation_queryset():
    return (
        Evaluation.objects
        .select_related(
            "application",
            "application__candidate",
            "application__job",
            "interview",
            "evaluator",
        )
        .filter(deleted_at__isnull=True)
    )


def get_evaluation(evaluation_id):
    return get_object_or_404(
        get_evaluation_queryset(),
        pk=evaluation_id,
    )


@transaction.atomic
def create_evaluation(data, evaluator):
    data = data.copy()

    evaluation = Evaluation(
        evaluator=evaluator,
        **data,
    )
    evaluation.full_clean()
    evaluation.save()

    return evaluation


@transaction.atomic
def update_evaluation(evaluation, data, user=None):
    if evaluation.status != Evaluation.Status.DRAFT:
        raise ValidationError(
            "Only draft evaluations can be updated."
        )

    if user and evaluation.evaluator_id != user.pk and not user.is_staff:
        raise PermissionDenied(
            "You cannot edit another evaluator's evaluation."
        )

    allowed_fields = {
        "evaluation_type",
        "technical_score",
        "communication_score",
        "problem_solving_score",
        "culture_fit_score",
        "leadership_score",
        "strengths",
        "weaknesses",
        "comments",
        "recommendation",
    }

    for field, value in data.items():
        if field in allowed_fields:
            setattr(evaluation, field, value)

    evaluation.overall_score = evaluation.calculate_overall_score()
    evaluation.full_clean()
    evaluation.save()

    return evaluation


@transaction.atomic
def submit_evaluation(evaluation, user=None):
    if user and evaluation.evaluator_id != user.pk and not user.is_staff:
        raise PermissionDenied(
            "You cannot submit another evaluator's evaluation."
        )

    evaluation.submit()
    return evaluation


@transaction.atomic
def review_evaluation(evaluation):
    evaluation.mark_reviewed()
    return evaluation


def get_application_evaluations(application):
    return get_evaluation_queryset().filter(
        application=application
    )


def get_interview_evaluations(interview):
    return get_evaluation_queryset().filter(
        interview=interview
    )


def get_evaluator_evaluations(evaluator):
    return get_evaluation_queryset().filter(
        evaluator=evaluator
    )


def search_evaluations(queryset=None, search_term=""):
    queryset = (
        queryset
        if queryset is not None
        else get_evaluation_queryset()
    )

    if search_term:
        queryset = queryset.filter(
            Q(application__candidate__first_name__icontains=search_term)
            | Q(application__candidate__last_name__icontains=search_term)
            | Q(application__candidate__email__icontains=search_term)
            | Q(application__job__title__icontains=search_term)
            | Q(evaluator__username__icontains=search_term)
        )

    return queryset.distinct()


def get_evaluation_statistics(queryset=None):
    queryset = (
        queryset
        if queryset is not None
        else get_evaluation_queryset()
    )

    aggregate = queryset.aggregate(
        average_score=Avg("overall_score"),
    )

    return {
        "total": queryset.count(),
        "draft": queryset.filter(
            status=Evaluation.Status.DRAFT
        ).count(),
        "submitted": queryset.filter(
            status=Evaluation.Status.SUBMITTED
        ).count(),
        "reviewed": queryset.filter(
            status=Evaluation.Status.REVIEWED
        ).count(),
        "strong_hire": queryset.filter(
            recommendation=Evaluation.Recommendation.STRONG_HIRE
        ).count(),
        "hire": queryset.filter(
            recommendation=Evaluation.Recommendation.HIRE
        ).count(),
        "hold": queryset.filter(
            recommendation=Evaluation.Recommendation.HOLD
        ).count(),
        "reject": queryset.filter(
            recommendation=Evaluation.Recommendation.REJECT
        ).count(),
        "average_score": aggregate["average_score"] or 0,
    }


def get_application_evaluation_summary(application):
    evaluations = get_application_evaluations(application)

    return {
        "total": evaluations.count(),
        "average_score": (
            evaluations.aggregate(value=Avg("overall_score"))["value"] or 0
        ),
        "recommendations": evaluations.values(
            "recommendation"
        ).annotate(total=Count("id")),
    }


def delete_evaluation(evaluation, user=None):
    if user and evaluation.evaluator_id != user.pk and not user.is_staff:
        raise PermissionDenied(
            "You cannot delete another evaluator's evaluation."
        )

    if evaluation.status != Evaluation.Status.DRAFT and not (
        user and user.is_staff
    ):
        raise ValidationError(
            "Only draft evaluations can be deleted."
        )

    evaluation.delete()
    return True