import pytest
from django.contrib.auth import get_user_model
from django.test import Client

from tests.factories import (
    UserFactory,
    CandidateFactory,
    DepartmentFactory,
    JobFactory,
    ApplicationFactory,
    InterviewFactory,
)

User = get_user_model()


@pytest.fixture
def user(db):
    return UserFactory()


@pytest.fixture
def recruiter(db):
    return UserFactory(role="Recruiter")


@pytest.fixture
def hiring_manager(db):
    return UserFactory(role="Hiring Manager")


@pytest.fixture
def admin_user(db):
    return UserFactory(role="Admin", is_staff=True, is_superuser=True)


@pytest.fixture
def candidate(db):
    return CandidateFactory()


@pytest.fixture
def department(db):
    return DepartmentFactory()


@pytest.fixture
def job(db, recruiter, department):
    return JobFactory(
        recruiter=recruiter,
        department=department,
    )


@pytest.fixture
def application(db, candidate, job):
    return ApplicationFactory(
        candidate=candidate,
        job=job,
    )


@pytest.fixture
def interview(db, application, recruiter):
    return InterviewFactory(
        application=application,
        created_by=recruiter,
    )


@pytest.fixture
def client():
    return Client()


@pytest.fixture
def authenticated_client(client, user):
    client.force_login(user)
    return client


@pytest.fixture
def recruiter_client(client, recruiter):
    client.force_login(recruiter)
    return client


@pytest.fixture
def admin_client(client, admin_user):
    client.force_login(admin_user)
    return client