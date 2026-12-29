from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.candidates.models import (
    Candidate,
    CandidateSkill,
    Education,
    Experience,
    Resume,
    Skill,
)

User = get_user_model()


class CandidateModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="recruiter",
            email="recruiter@example.com",
            password="StrongPassword@123",
        )

        self.candidate = Candidate.objects.create(
            first_name="John",
            last_name="Smith",
            email="john@example.com",
            created_by=self.user,
        )

    def test_candidate_creation(self):
        self.assertEqual(
            self.candidate.full_name,
            "John Smith",
        )

    def test_candidate_string(self):
        self.assertEqual(str(self.candidate), "John Smith")

    def test_candidate_default_source(self):
        self.assertEqual(
            self.candidate.source,
            Candidate.Source.WEBSITE,
        )

    def test_candidate_soft_delete(self):
        self.candidate.delete()

        self.assertFalse(
            Candidate.objects.filter(pk=self.candidate.pk).exists()
        )

        self.assertTrue(
            Candidate.all_objects.filter(pk=self.candidate.pk).exists()
        )

    def test_candidate_restore(self):
        self.candidate.delete()
        self.candidate.restore()

        self.assertTrue(
            Candidate.objects.filter(pk=self.candidate.pk).exists()
        )

    def test_skill_creation(self):
        skill = Skill.objects.create(name="Python")

        self.assertEqual(str(skill), "Python")

    def test_candidate_skill_creation(self):
        skill = Skill.objects.create(name="Python")

        candidate_skill = CandidateSkill.objects.create(
            candidate=self.candidate,
            skill=skill,
        )

        self.assertEqual(
            candidate_skill.proficiency,
            CandidateSkill.Proficiency.INTERMEDIATE,
        )

    def test_education_creation(self):
        education = Education.objects.create(
            candidate=self.candidate,
            institution="ABC University",
            degree="Bachelor",
        )

        self.assertEqual(education.institution, "ABC University")

    def test_experience_creation(self):
        from datetime import date

        experience = Experience.objects.create(
            candidate=self.candidate,
            company="ABC Technologies",
            position="Python Developer",
            start_date=date(2022, 1, 1),
            is_current=True,
        )

        self.assertEqual(
            experience.company,
            "ABC Technologies",
        )

    def test_invalid_experience_dates(self):
        from datetime import date

        experience = Experience(
            candidate=self.candidate,
            company="ABC Technologies",
            position="Developer",
            start_date=date(2024, 1, 1),
            end_date=date(2023, 1, 1),
        )

        with self.assertRaises(ValidationError):
            experience.full_clean()

    def test_resume_upload_path(self):
        self.assertEqual(
            Resume._meta.get_field("file").upload_to,
            "resumes/%Y/%m/",
        )