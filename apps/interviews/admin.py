from django.contrib import admin

from .models import Interview


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "application",
        "interview_type",
        "mode",
        "scheduled_at",
        "status",
        "rating",
    )

    list_filter = (
        "status",
        "interview_type",
        "mode",
        "scheduled_at",
    )

    search_fields = (
        "title",
        "application__candidate__first_name",
        "application__candidate__last_name",
        "application__candidate__email",
        "application__job__title",
    )

    autocomplete_fields = (
        "application",
        "created_by",
        "interviewers",
    )

    readonly_fields = (
        "completed_at",
        "cancelled_at",
        "reminder_sent_at",
        "created_at",
        "updated_at",
    )

    list_select_related = (
        "application",
        "application__candidate",
        "application__job",
        "created_by",
    )

    ordering = ("-scheduled_at",)