from django.contrib import admin

from .models import Evaluation


@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "application",
        "interview",
        "evaluator",
        "evaluation_type",
        "overall_score",
        "recommendation",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "evaluation_type",
        "recommendation",
        "created_at",
    )

    search_fields = (
        "application__candidate__first_name",
        "application__candidate__last_name",
        "application__candidate__email",
        "application__job__title",
        "evaluator__username",
    )

    readonly_fields = (
        "overall_score",
        "submitted_at",
        "reviewed_at",
        "created_at",
        "updated_at",
    )

    autocomplete_fields = (
        "application",
        "interview",
        "evaluator",
    )

    list_select_related = (
        "application",
        "interview",
        "evaluator",
    )

    ordering = ("-created_at",)