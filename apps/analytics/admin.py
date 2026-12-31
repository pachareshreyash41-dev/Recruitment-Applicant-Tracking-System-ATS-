from django.contrib import admin

from .models import SavedReport


@admin.register(SavedReport)
class SavedReportAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "report_type",
        "created_by",
        "is_shared",
        "created_at",
    )
    list_filter = (
        "report_type",
        "is_shared",
        "created_at",
    )
    search_fields = (
        "name",
        "description",
        "created_by__username",
        "created_by__email",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    autocomplete_fields = ("created_by",)
    list_per_page = 25