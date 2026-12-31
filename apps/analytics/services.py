from datetime import datetime, time, timedelta

from django.db.models import Avg, Count, Max, Q
from django.db.models.functions import TruncMonth
from django.utils import timezone

from apps.jobs.models import Job
from apps.applications.models import Application
from apps.interviews.models import Interview
from apps.evaluations.models import Evaluation


def _date_range(queryset, field_name, date_from=None, date_to=None):
    if date_from:
        queryset = queryset.filter(
            **{f"{field_name}__date__gte": date_from}
        )

    if date_to:
        queryset = queryset.filter(
            **{f"{field_name}__date__lte": date_to}
        )

    return queryset


def _user_jobs(user):
    queryset = Job.objects.all()

    if not user.is_staff:
        queryset = queryset.filter(recruiter=user)

    return queryset


def _user_applications(user):
    queryset = Application.objects.select_related("job", "candidate")

    if not user.is_staff:
        queryset = queryset.filter(job__recruiter=user)

    return queryset


def _user_interviews(user):
    queryset = Interview.objects.select_related(
        "application",
        "application__job",
    )

    if not user.is_staff:
        queryset = queryset.filter(
            application__job__recruiter=user
        )

    return queryset


def _user_evaluations(user):
    queryset = Evaluation.objects.select_related(
        "application",
        "application__job",
    )

    if not user.is_staff:
        queryset = queryset.filter(
            application__job__recruiter=user
        )

    return queryset


def get_dashboard_statistics(user, date_from=None, date_to=None):
    jobs = _date_range(
        _user_jobs(user),
        "created_at",
        date_from,
        date_to,
    )

    applications = _date_range(
        _user_applications(user),
        "applied_at",
        date_from,
        date_to,
    )

    interviews = _date_range(
        _user_interviews(user),
        "scheduled_at",
        date_from,
        date_to,
    )

    evaluations = _date_range(
        _user_evaluations(user),
        "created_at",
        date_from,
        date_to,
    )

    application_stats = applications.aggregate(
        total=Count("id"),
        hired=Count("id", filter=Q(status=Application.Status.HIRED)),
        rejected=Count("id", filter=Q(status=Application.Status.REJECTED)),
        shortlisted=Count("id", filter=Q(status=Application.Status.SHORTLISTED)),
        pending=Count(
            "id",
            filter=~Q(status__in=["Hired", "Rejected", "Withdrawn"]),
        ),
    )

    interview_stats = interviews.aggregate(
        total=Count("id"),
        completed=Count("id", filter=Q(status=Interview.Status.COMPLETED)),
        scheduled=Count(
            "id",
            filter=Q(status__in=["Scheduled", "Confirmed"]),
        ),
        cancelled=Count("id", filter=Q(status=Interview.Status.CANCELLED)),
        no_show=Count("id", filter=Q(status=Interview.Status.NO_SHOW)),
    )

    evaluation_stats = evaluations.aggregate(
        total=Count("id"),
        average_score=Avg("overall_score"),
    )

    return {
        "total_jobs": jobs.count(),
        "open_jobs": jobs.filter(status=Job.Status.PUBLISHED).count(),
        "total_applications": application_stats["total"] or 0,
        "hired_applications": application_stats["hired"] or 0,
        "rejected_applications": application_stats["rejected"] or 0,
        "shortlisted_applications": application_stats["shortlisted"] or 0,
        "pending_applications": application_stats["pending"] or 0,
        "total_interviews": interview_stats["total"] or 0,
        "completed_interviews": interview_stats["completed"] or 0,
        "scheduled_interviews": interview_stats["scheduled"] or 0,
        "cancelled_interviews": interview_stats["cancelled"] or 0,
        "no_show_interviews": interview_stats["no_show"] or 0,
        "total_evaluations": evaluation_stats["total"] or 0,
        "average_evaluation_score": evaluation_stats["average_score"] or 0,
    }


def get_application_status_report(user, date_from=None, date_to=None):
    queryset = _date_range(
        _user_applications(user),
        "applied_at",
        date_from,
        date_to,
    )

    return list(
        queryset.values("status")
        .annotate(total=Count("id"))
        .order_by("status")
    )


def get_application_trends(user, date_from=None, date_to=None):
    queryset = _user_applications(user)

    queryset = _date_range(
        queryset,
        "applied_at",
        date_from,
        date_to,
    )

    return list(
        queryset.annotate(
            month=TruncMonth("applied_at")
        )
        .values("month")
        .annotate(total=Count("id"))
        .order_by("month")
    )


def get_job_performance_report(user, date_from=None, date_to=None):
    jobs = _date_range(
        _user_jobs(user),
        "created_at",
        date_from,
        date_to,
    )

    return list(
        jobs.annotate(
            application_count=Count(
                "applications",
                filter=Q(
                    applications__deleted_at__isnull=True
                ),
                distinct=True,
            ),
            hired_count=Count(
                "applications",
                filter=Q(
                    applications__status=Application.Status.HIRED,
                    applications__deleted_at__isnull=True,
                ),
                distinct=True,
            ),
            rejected_count=Count(
                "applications",
                filter=Q(
                    applications__status=Application.Status.REJECTED,
                    applications__deleted_at__isnull=True,
                ),
                distinct=True,
            ),
        )
        .values(
            "id",
            "title",
            "status",
            "application_count",
            "hired_count",
            "rejected_count",
        )
        .order_by("-application_count", "title")
    )


def get_interview_status_report(user, date_from=None, date_to=None):
    queryset = _date_range(
        _user_interviews(user),
        "scheduled_at",
        date_from,
        date_to,
    )

    return list(
        queryset.values("status")
        .annotate(total=Count("id"))
        .order_by("status")
    )


def get_evaluation_report(user, date_from=None, date_to=None):
    queryset = _date_range(
        _user_evaluations(user),
        "created_at",
        date_from,
        date_to,
    )

    return queryset.aggregate(
        total=Count("id"),
        average_score=Avg("overall_score"),
        highest_score=Max("overall_score"),
    )


def get_recent_applications(user, limit=10):
    return (
        _user_applications(user)
        .select_related("candidate", "job")
        .order_by("-applied_at")[:limit]
    )


def get_saved_reports(user):
    from .models import SavedReport

    return SavedReport.objects.filter(
        Q(created_by=user) | Q(is_shared=True)
    ).distinct()


def create_saved_report(user, cleaned_data):
    from .models import SavedReport

    return SavedReport.objects.create(
        created_by=user,
        **{**cleaned_data, "filters": cleaned_data.get("filters") or {}},
    )


def delete_saved_report(user, report_id):
    from .models import SavedReport

    report = SavedReport.objects.filter(
        pk=report_id,
        created_by=user,
    ).first()

    if not report:
        return False

    report.delete()
    return True