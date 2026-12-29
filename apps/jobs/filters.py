import django_filters

from .models import Job


class JobFilter(django_filters.FilterSet):

    title = django_filters.CharFilter(
        lookup_expr="icontains",
    )

    location = django_filters.CharFilter(
        lookup_expr="icontains",
    )

    employment_type = django_filters.ChoiceFilter(
        choices=Job.EmploymentType.choices,
    )

    work_mode = django_filters.ChoiceFilter(
        choices=Job.WorkMode.choices,
    )

    experience_level = django_filters.ChoiceFilter(
        choices=Job.ExperienceLevel.choices,
    )

    status = django_filters.ChoiceFilter(
        choices=Job.Status.choices,
    )

    min_salary = django_filters.NumberFilter(
        field_name="min_salary",
        lookup_expr="gte",
    )

    max_salary = django_filters.NumberFilter(
        field_name="max_salary",
        lookup_expr="lte",
    )

    class Meta:
        model = Job
        fields = [
            "title",
            "location",
            "employment_type",
            "work_mode",
            "experience_level",
            "status",
            "department",
            "category",
            "min_salary",
            "max_salary",
        ]

    @property
    def qs(self):
        queryset = super().qs

        # Public job listings must not expose drafts or closed jobs.
        if not getattr(self.request, "user", None) or not self.request.user.is_authenticated:
            queryset = queryset.filter(
                status=Job.Status.PUBLISHED
            )

        return queryset