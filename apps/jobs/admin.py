from django.contrib import admin

from .models import Department, Job, JobCategory


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):

    list_display = ("name", "created_at")
    search_fields = ("name",)


@admin.register(JobCategory)
class JobCategoryAdmin(admin.ModelAdmin):

    list_display = ("name", "created_at")
    search_fields = ("name",)


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "recruiter",
        "department",
        "employment_type",
        "work_mode",
        "status",
        "application_deadline",
        "is_featured",
    )

    list_filter = (
        "status",
        "employment_type",
        "work_mode",
        "experience_level",
        "department",
        "category",
        "is_featured",
    )

    search_fields = (
        "title",
        "description",
        "location",
        "skills_required",
        "recruiter__username",
    )

    readonly_fields = (
        "slug",
        "published_at",
        "created_at",
        "updated_at",
        "deleted_at",
    )

    autocomplete_fields = (
        "department",
        "category",
        "recruiter",
    )

    list_per_page = 25

    date_hierarchy = "created_at"