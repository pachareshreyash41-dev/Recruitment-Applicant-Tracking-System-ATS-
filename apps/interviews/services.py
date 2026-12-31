from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone

from .models import Interview


def get_interview_queryset():
    return (
        Interview.objects
        .select_related(
            "application",
            "application__candidate",
            "application__job",
            "created_by",
        )
        .prefetch_related("interviewers")
        .filter(deleted_at__isnull=True)
    )


def get_interview(interview_id):
    return get_object_or_404(
        get_interview_queryset(),
        pk=interview_id,
    )


@transaction.atomic
def create_interview(data, created_by=None):
    data = data.copy()
    interviewers = data.pop("interviewers", [])

    interview = Interview(
        created_by=created_by,
        **data,
    )
    interview.full_clean()
    interview.save()

    if interviewers:
        interview.interviewers.set(interviewers)

    return interview


@transaction.atomic
def update_interview(interview, data):
    data = data.copy()
    interviewers = data.pop("interviewers", None)

    for field, value in data.items():
        setattr(interview, field, value)

    interview.full_clean()
    interview.save()

    if interviewers is not None:
        interview.interviewers.set(interviewers)

    return interview


def get_application_interviews(application):
    return get_interview_queryset().filter(
        application=application
    )


def get_interviewer_interviews(interviewer):
    return (
        get_interview_queryset()
        .filter(interviewers=interviewer)
        .distinct()
    )


def get_upcoming_interviews():
    return get_interview_queryset().filter(
        scheduled_at__gte=timezone.now(),
        status__in=[
            Interview.Status.SCHEDULED,
            Interview.Status.CONFIRMED,
            Interview.Status.RESCHEDULED,
        ],
    )


def get_past_interviews():
    return get_interview_queryset().filter(
        scheduled_at__lt=timezone.now()
    )


def search_interviews(queryset=None, search_term=""):
    queryset = queryset if queryset is not None else get_interview_queryset()

    if search_term:
        queryset = queryset.filter(
            Q(title__icontains=search_term)
            | Q(application__candidate__first_name__icontains=search_term)
            | Q(application__candidate__last_name__icontains=search_term)
            | Q(application__candidate__email__icontains=search_term)
            | Q(application__job__title__icontains=search_term)
        )

    return queryset.distinct()


@transaction.atomic
def reschedule_interview(interview, new_datetime, reason=""):
    if interview.status in {
        Interview.Status.COMPLETED,
        Interview.Status.CANCELLED,
        Interview.Status.NO_SHOW,
    }:
        raise ValidationError(
            "A completed, cancelled, or missed interview cannot be rescheduled."
        )

    if new_datetime <= timezone.now():
        raise ValidationError("The new interview time must be in the future.")

    interview.scheduled_at = new_datetime
    interview.status = Interview.Status.RESCHEDULED

    if reason:
        interview.internal_notes = (
            f"{interview.internal_notes}\nReschedule reason: {reason}"
        ).strip()

    interview.reminder_sent_at = None
    interview.full_clean()
    interview.save()

    return interview


@transaction.atomic
def complete_interview(interview, feedback="", rating=None, recommendation=""):
    if interview.status in {
        Interview.Status.CANCELLED,
        Interview.Status.NO_SHOW,
    }:
        raise ValidationError(
            "Cancelled or missed interviews cannot be completed."
        )

    interview.feedback = feedback
    interview.rating = rating
    interview.recommendation = recommendation
    interview.status = Interview.Status.COMPLETED
    interview.completed_at = timezone.now()

    interview.full_clean()
    interview.save()

    return interview


def cancel_interview(interview, reason):
    if interview.status == Interview.Status.COMPLETED:
        raise ValidationError("Completed interviews cannot be cancelled.")

    if interview.status == Interview.Status.CANCELLED:
        raise ValidationError("This interview is already cancelled.")

    interview.cancel(reason)
    return interview


def mark_interview_no_show(interview):
    if interview.status == Interview.Status.COMPLETED:
        raise ValidationError("A completed interview cannot be marked as no-show.")

    interview.status = Interview.Status.NO_SHOW
    interview.save()
    return interview


def delete_interview(interview):
    interview.delete()
    return True


def get_interview_statistics(queryset=None):
    queryset = queryset if queryset is not None else get_interview_queryset()

    return {
        "total": queryset.count(),
        "scheduled": queryset.filter(
            status=Interview.Status.SCHEDULED
        ).count(),
        "confirmed": queryset.filter(
            status=Interview.Status.CONFIRMED
        ).count(),
        "completed": queryset.filter(
            status=Interview.Status.COMPLETED
        ).count(),
        "cancelled": queryset.filter(
            status=Interview.Status.CANCELLED
        ).count(),
        "no_show": queryset.filter(
            status=Interview.Status.NO_SHOW
        ).count(),
        "upcoming": get_upcoming_interviews().filter(
            pk__in=queryset.values("pk")
        ).count(),
    }


def get_interviews_needing_reminder(minutes=60):
    now = timezone.now()
    start = now + timedelta(minutes=minutes)

    return get_interview_queryset().filter(
        scheduled_at__gte=now,
        scheduled_at__lte=start,
        reminder_sent_at__isnull=True,
        status__in=[
            Interview.Status.SCHEDULED,
            Interview.Status.CONFIRMED,
            Interview.Status.RESCHEDULED,
        ],
    )