import uuid
from datetime import timedelta

import factory
from django.contrib.auth import get_user_model
from django.utils import timezone

from apps.candidates.models import Candidate
from apps.jobs.models import Department, Job
from apps.applications.models import Application
from apps.interviews.models import Interview

User = get_user_model()


def unique_email():
    return f"user_{uuid.uuid4().hex[:12]}@example.com"


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User
        skip_postgeneration_save = True

    username = factory.Sequence(lambda n: f"ats_user_{n}")
    email = factory.LazyFunction(unique_email)
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    role = "Recruiter"
    is_active = True

    @factory.post_generation
    def password(self, create, extracted, **kwargs):
        if create:
            self.set_password(extracted or "TestPassword@123")
            self.save(update_fields=["password"])


class CandidateFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Candidate

    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    email = factory.LazyFunction(unique_email)
    phone_number = factory.Sequence(lambda n: f"900000{n:04d}")
    years_of_experience = 2
    city = factory.Faker("city")


class DepartmentFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Department

    name = factory.Sequence(lambda n: f"Department {n}")
    description = factory.Faker("sentence")


class JobFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Job

    title = factory.Sequence(lambda n: f"Python Developer {n}")
    slug = factory.Sequence(lambda n: f"python-developer-{n}")
    description = factory.Faker("paragraph")
    requirements = factory.Faker("sentence")
    department = factory.SubFactory(DepartmentFactory)
    recruiter = factory.SubFactory(UserFactory)
    location = factory.Faker("city")
    employment_type = "Full Time"
    status = "Published"
    openings = 2


class ApplicationFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Application

    candidate = factory.SubFactory(CandidateFactory)
    job = factory.SubFactory(JobFactory)
    status = "Applied"
    source = "Website"
    cover_letter = factory.Faker("paragraph")


class InterviewFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Interview

    application = factory.SubFactory(ApplicationFactory)
    created_by = factory.SubFactory(UserFactory)
    title = "Technical Interview"
    mode = "Onsite"
    interview_type = "Technical"
    scheduled_at = factory.LazyFunction(
        lambda: timezone.now() + timedelta(days=2)
    )
    duration_minutes = 60
    status = "Scheduled"
    location = "Head Office"