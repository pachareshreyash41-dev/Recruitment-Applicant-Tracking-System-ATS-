import django_filters

from .models import Application


class ApplicationFilter(django_filters.FilterSet):
    candidate_name = django_filters.CharFilter(
        method="filter_candidate_name",
        label="Candidate",
    )
    job_title = django_filters.CharFilter(
        field_name="job__title",
        lookup_expr="icontains",
        label="Job title",
    )
    applied_after = django_filters.DateFilter(
        field_name="applied_at",
        lookup_expr="date__gte",
    )
    applied_before = django_filters.DateFilter(
        field_name="applied_at",
        lookup_expr="date__lte",
    )

    class Meta:
        model = Application
        fields = [
            "status",
            "source",
            "job",
            "assigned_to",
        ]

    def filter_candidate_name(self, queryset, name, value):
        return queryset.filter(
            models_candidate_name_query(value)
        ).distinct()


def models_candidate_name_query(value):
    from django.db.models import Q

    return (
        Q(candidate__first_name__icontains=value)
        | Q(candidate__last_name__icontains=value)
        | Q(candidate__email__icontains=value)
    )