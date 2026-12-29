from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from .models import Department, Job, JobCategory


def generate_unique_slug(title, instance=None):
    """Generate a unique slug for a job."""

    base_slug = slugify(title)

    if not base_slug:
        raise ValidationError("Job title must contain valid characters.")

    slug = base_slug
    counter = 1

    # all_objects: soft-deleted jobs still occupy their unique slug.
    queryset = Job.all_objects.all()

    if instance and instance.pk:
        queryset = queryset.exclude(pk=instance.pk)

    # "create" is taken by the /jobs/create/ URL.
    while slug == "create" or queryset.filter(slug=slug).exists():
        counter += 1
        slug = f"{base_slug}-{counter}"

    return slug


def _stamp_published(job):
    """Jobs published through the form also need a publish date."""
    if job.status == Job.Status.PUBLISHED and not job.published_at:
        job.published_at = timezone.now()


@transaction.atomic
def create_job(*, data, recruiter):
    """Create a new job posting."""

    job = Job(
        **data,
        recruiter=recruiter,
    )

    job.slug = generate_unique_slug(job.title)
    _stamp_published(job)

    job.full_clean()
    job.save()

    return job


@transaction.atomic
def update_job(job, data):
    """Update an existing job."""

    old_title = job.title

    for field, value in data.items():
        setattr(job, field, value)

    if job.title != old_title:
        job.slug = generate_unique_slug(
            job.title,
            instance=job,
        )

    _stamp_published(job)
    job.full_clean()
    job.save()

    return job


def get_job(job_id):
    """Get a job by its primary key."""

    return Job.objects.filter(pk=job_id).first()


def get_published_jobs():
    """Return currently published and open jobs."""

    return Job.objects.filter(
        status=Job.Status.PUBLISHED,
    ).filter(
        application_deadline__isnull=True
    ) | Job.objects.filter(
        status=Job.Status.PUBLISHED,
        application_deadline__gte=timezone.localdate(),
    )


def search_jobs(query):
    """Search jobs by title, description or location."""

    from django.db.models import Q

    if not query or not query.strip():
        return Job.objects.none()

    query = query.strip()

    return get_published_jobs().filter(
        Q(title__icontains=query)
        | Q(description__icontains=query)
        | Q(location__icontains=query)
        | Q(skills_required__icontains=query)
    ).distinct()


@transaction.atomic
def publish_job(job):
    """Publish a job after validating its information."""

    if not job.title.strip():
        raise ValidationError("Job title is required.")

    if not job.description.strip():
        raise ValidationError("Job description is required.")

    if not job.requirements.strip():
        raise ValidationError("Job requirements are required.")

    job.publish()

    return job


@transaction.atomic
def close_job(job):
    """Close an existing job."""

    job.close()

    return job


@transaction.atomic
def delete_job(job):
    """Soft-delete a job posting."""

    if not job or not job.pk:
        raise ValidationError("A saved job is required.")

    job.delete()

    return job


@transaction.atomic
def create_department(*, name, description=""):
    """Create a department."""

    department, created = Department.objects.get_or_create(
        name=name.strip(),
        defaults={"description": description},
    )

    if not created:
        raise ValidationError("Department already exists.")

    return department


@transaction.atomic
def create_job_category(*, name, description=""):
    """Create a job category."""

    category, created = JobCategory.objects.get_or_create(
        name=name.strip(),
        defaults={"description": description},
    )

    if not created:
        raise ValidationError("Job category already exists.")

    return category