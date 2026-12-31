from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404

from apps.candidates.models import Candidate
from apps.jobs.models import Job

from .models import Application


def get_application_queryset():
    return (
        Application.objects
        .select_related("candidate", "job", "created_by", "assigned_to")
        .filter(deleted_at__isnull=True)
    )


def get_application(application_id):
    return get_object_or_404(
        get_application_queryset(),
        pk=application_id,
    )


@transaction.atomic
def create_application(data, created_by=None):
    data = data.copy()

    candidate_id = data.pop("candidate").pk
    job_id = data.pop("job").pk

    candidate = Candidate.objects.get(
        pk=candidate_id,
        deleted_at__isnull=True,
    )
    job = Job.objects.get(
        pk=job_id,
        deleted_at__isnull=True,
    )

    application = Application(
        candidate=candidate,
        job=job,
        created_by=created_by,
        **data,
    )

    try:
        application.full_clean()
        application.save()
    except IntegrityError as exc:
        raise ValidationError(
            "This candidate has already applied for this job."
        ) from exc

    return application


@transaction.atomic
def update_application(application, data):
    allowed_fields = {
        "status",
        "source",
        "cover_letter",
        "expected_salary",
        "notice_period_days",
        "recruiter_notes",
        "rating",
        "assigned_to",
    }

    for field, value in data.items():
        if field in allowed_fields:
            setattr(application, field, value)

    application.full_clean()
    application.save()
    return application


def change_application_status(application, status):
    application.change_status(status)
    return application


def search_applications(queryset=None, search_term=""):
    queryset = queryset if queryset is not None else get_application_queryset()

    if search_term:
        queryset = queryset.filter(
            Q(candidate__first_name__icontains=search_term)
            | Q(candidate__last_name__icontains=search_term)
            | Q(candidate__email__icontains=search_term)
            | Q(job__title__icontains=search_term)
        )

    return queryset.distinct()


def get_candidate_applications(candidate):
    return get_application_queryset().filter(candidate=candidate)


def get_job_applications(job):
    return get_application_queryset().filter(job=job)


def get_recruiter_applications(recruiter):
    return get_application_queryset().filter(job__recruiter=recruiter)


def assign_application(application, recruiter):
    application.assigned_to = recruiter
    application.save(update_fields=["assigned_to", "updated_at"])
    return application


def delete_application(application):
    application.delete()
    return True


def get_application_statistics(queryset=None):
    queryset = queryset if queryset is not None else get_application_queryset()

    return {
        "total": queryset.count(),
        "applied": queryset.filter(status=Application.Status.APPLIED).count(),
        "screening": queryset.filter(status=Application.Status.SCREENING).count(),
        "shortlisted": queryset.filter(status=Application.Status.SHORTLISTED).count(),
        "interview": queryset.filter(status=Application.Status.INTERVIEW).count(),
        "offered": queryset.filter(status=Application.Status.OFFERED).count(),
        "hired": queryset.filter(status=Application.Status.HIRED).count(),
        "rejected": queryset.filter(status=Application.Status.REJECTED).count(),
        "withdrawn": queryset.filter(status=Application.Status.WITHDRAWN).count(),
    }