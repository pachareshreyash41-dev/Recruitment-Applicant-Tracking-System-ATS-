from django.contrib import admin

from .models import Application


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "candidate",
        "job",
        "status",
        "source",
        "assigned_to",
        "applied_at",
    )
    list_filter = (
        "status",
        "source",
        "applied_at",
    )
    search_fields = (
        "candidate__first_name",
        "candidate__last_name",
        "candidate__email",
        "job__title",
    )
    readonly_fields = (
        "applied_at",
        "reviewed_at",
        "shortlisted_at",
        "interviewed_at",
        "offered_at",
        "hired_at",
        "rejected_at",
        "withdrawn_at",
        "created_at",
        "updated_at",
    )
    autocomplete_fields = (
        "candidate",
        "job",
        "created_by",
        "assigned_to",
    )
    list_select_related = (
        "candidate",
        "job",
        "assigned_to",
    )
    ordering = ("-applied_at",)