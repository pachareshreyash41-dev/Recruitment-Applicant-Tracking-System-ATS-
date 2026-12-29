from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from apps.candidates.models import Candidate, Skill
from apps.candidates.services import (
    add_candidate_skill,
    create_candidate,
    delete_candidate,
    get_candidate,
    search_candidates,
    update_candidate,
)

User = get_user_model()


class CandidateServiceTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="recruiter",
            email="recruiter@example.com",
            password="StrongPassword@123",
        )

        self.candidate = create_candidate(
            data={
                "first_name": "John",
                "last_name": "Smith",
                "email": "john@example.com",
            },
            created_by=self.user,
        )

    def test_create_candidate(self):
        self.assertEqual(self.candidate.first_name, "John")
        self.assertEqual(self.candidate.created_by, self.user)

    def test_update_candidate(self):
        update_candidate(
            self.candidate,
            {"first_name": "Alex"},
        )

        self.candidate.refresh_from_db()

        self.assertEqual(self.candidate.first_name, "Alex")

    def test_get_candidate(self):
        result = get_candidate(self.candidate.pk)

        self.assertEqual(result.pk, self.candidate.pk)

    def test_get_missing_candidate(self):
        self.assertIsNone(get_candidate(99999))

    def test_search_candidate(self):
        results = search_candidates("John")

        self.assertIn(self.candidate, results)

    def test_search_by_email(self):
        results = search_candidates("john@example.com")

        self.assertIn(self.candidate, results)

    def test_empty_search(self):
        self.assertFalse(search_candidates("").exists())

    def test_add_candidate_skill(self):
        result = add_candidate_skill(
            candidate=self.candidate,
            skill_name="Python",
        )

        self.assertEqual(result.skill.name, "Python")

    def test_duplicate_candidate_skill(self):
        add_candidate_skill(
            candidate=self.candidate,
            skill_name="Python",
        )

        with self.assertRaises(ValidationError):
            add_candidate_skill(
                candidate=self.candidate,
                skill_name="Python",
            )

    def test_create_duplicate_candidate_email(self):
        with self.assertRaises(ValidationError):
            create_candidate(
                data={
                    "first_name": "Another",
                    "last_name": "Person",
                    "email": "john@example.com",
                },
            )

    def test_delete_candidate(self):
        delete_candidate(self.candidate)

        self.assertFalse(
            Candidate.objects.filter(
                pk=self.candidate.pk
            ).exists()
        )

        self.assertTrue(
            Candidate.all_objects.filter(
                pk=self.candidate.pk
            ).exists()
        )