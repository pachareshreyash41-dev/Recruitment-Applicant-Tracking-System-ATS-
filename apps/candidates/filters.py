import django_filters

from .models import Candidate


class CandidateFilter(django_filters.FilterSet):

    name = django_filters.CharFilter(
        method="filter_name",
        label="Candidate Name",
    )

    email = django_filters.CharFilter(
        lookup_expr="icontains",
    )

    city = django_filters.CharFilter(
        lookup_expr="icontains",
    )

    skill = django_filters.CharFilter(
        field_name="candidate_skills__skill__name",
        lookup_expr="icontains",
        distinct=True,
    )

    source = django_filters.ChoiceFilter(
        choices=Candidate.Source.choices,
    )

    min_experience = django_filters.NumberFilter(
        field_name="years_of_experience",
        lookup_expr="gte",
    )

    max_experience = django_filters.NumberFilter(
        field_name="years_of_experience",
        lookup_expr="lte",
    )

    class Meta:
        model = Candidate
        fields = [
            "name",
            "email",
            "city",
            "skill",
            "source",
            "min_experience",
            "max_experience",
        ]

    def filter_name(self, queryset, name, value):
        return queryset.filter(
            first_name__icontains=value
        ) | queryset.filter(
            last_name__icontains=value
        )