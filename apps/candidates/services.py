from django.core.exceptions import ValidationError
from django.db import transaction

from .models import (
    Candidate,
    CandidateSkill,
    Education,
    Experience,
    Resume,
    Skill,
)


@transaction.atomic
def create_candidate(*, data, created_by=None):
    """Create a candidate profile."""

    candidate = Candidate(
        **data,
        created_by=created_by,
    )

    candidate.full_clean()
    candidate.save()

    return candidate


@transaction.atomic
def update_candidate(candidate, data):
    """Update candidate profile information."""

    for field, value in data.items():
        if field in {
            "first_name",
            "last_name",
            "email",
            "phone_number",
            "date_of_birth",
            "gender",
            "address",
            "city",
            "state",
            "country",
            "linkedin_url",
            "portfolio_url",
            "current_company",
            "current_position",
            "years_of_experience",
            "current_ctc",
            "expected_ctc",
            "notice_period_days",
            "source",
            "notes",
        }:
            setattr(candidate, field, value)

    candidate.full_clean()
    candidate.save()

    return candidate


def get_candidate(candidate_id):
    """Retrieve an active candidate."""

    return Candidate.objects.filter(pk=candidate_id).first()


def search_candidates(query):
    """Search candidates by name, email or company."""

    if not query or not query.strip():
        return Candidate.objects.none()

    from django.db.models import Q

    query = query.strip()

    return Candidate.objects.filter(
        Q(first_name__icontains=query)
        | Q(last_name__icontains=query)
        | Q(email__icontains=query)
        | Q(current_company__icontains=query)
    ).distinct()


@transaction.atomic
def add_candidate_skill(
    *,
    candidate,
    skill_name,
    proficiency="Intermediate",
    years_of_experience=0,
):
    """Add a skill to a candidate."""

    if not skill_name or not skill_name.strip():
        raise ValidationError("Skill name is required.")

    skill, _ = Skill.all_objects.get_or_create(
        name=skill_name.strip().title()
    )
    skill.restore()  # no-op unless it was soft-deleted

    candidate_skill, created = CandidateSkill.objects.get_or_create(
        candidate=candidate,
        skill=skill,
        defaults={
            "proficiency": proficiency,
            "years_of_experience": years_of_experience,
        },
    )

    if not created:
        raise ValidationError(
            "This candidate already has this skill."
        )

    return candidate_skill


@transaction.atomic
def add_candidate_education(*, candidate, data):
    education = Education(
        candidate=candidate,
        **data,
    )

    education.full_clean()
    education.save()

    return education


@transaction.atomic
def add_candidate_experience(*, candidate, data):
    experience = Experience(
        candidate=candidate,
        **data,
    )

    experience.full_clean()
    experience.save()

    return experience


@transaction.atomic
def upload_candidate_resume(
    *,
    candidate,
    uploaded_file,
    uploaded_by=None,
    is_primary=False,
):
    """Upload a resume and optionally mark it as primary."""

    resume = Resume(
        candidate=candidate,
        file=uploaded_file,
        uploaded_by=uploaded_by,
        is_primary=is_primary,
    )

    resume.full_clean()

    if is_primary:
        Resume.objects.filter(
            candidate=candidate,
            is_primary=True,
        ).update(is_primary=False)

    resume.save()

    return resume


@transaction.atomic
def delete_candidate(candidate):
    """Soft-delete a candidate profile."""

    if not candidate or not candidate.pk:
        raise ValidationError("A saved candidate is required.")

    candidate.delete()

    return candidate