from django.contrib import admin

from .models import (
    Candidate,
    CandidateSkill,
    Education,
    Experience,
    Resume,
    Skill,
)


class CandidateSkillInline(admin.TabularInline):
    model = CandidateSkill
    extra = 0


class EducationInline(admin.TabularInline):
    model = Education
    extra = 0


class ExperienceInline(admin.TabularInline):
    model = Experience
    extra = 0


class ResumeInline(admin.TabularInline):
    model = Resume
    extra = 0
    readonly_fields = ("status", "created_at")


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):

    list_display = (
        "first_name",
        "last_name",
        "email",
        "phone_number",
        "current_company",
        "years_of_experience",
        "source",
        "created_at",
    )

    list_filter = (
        "source",
        "gender",
        "country",
        "created_at",
    )

    search_fields = (
        "first_name",
        "last_name",
        "email",
        "phone_number",
        "current_company",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
        "deleted_at",
    )

    inlines = [
        CandidateSkillInline,
        EducationInline,
        ExperienceInline,
        ResumeInline,
    ]

    list_per_page = 25


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):

    list_display = ("name", "created_at")
    search_fields = ("name",)


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):

    list_display = (
        "candidate",
        "original_filename",
        "status",
        "is_primary",
        "created_at",
    )

    list_filter = ("status", "is_primary")
    search_fields = ("candidate__email", "original_filename")
    readonly_fields = ("created_at", "updated_at")


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):

    list_display = (
        "candidate",
        "institution",
        "degree",
        "end_date",
    )

    search_fields = (
        "candidate__email",
        "institution",
        "degree",
    )


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):

    list_display = (
        "candidate",
        "company",
        "position",
        "start_date",
        "end_date",
        "is_current",
    )

    list_filter = ("is_current", "employment_type")
    search_fields = ("candidate__email", "company", "position")