from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from apps.candidates.models import Candidate, Resume
from apps.candidates.tasks import (
    cleanup_old_candidates,
    process_resume,
)

User = get_user_model()


class CandidateTaskTests(TestCase):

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
        )

        self.resume = Resume.objects.create(
            candidate=self.candidate,
            uploaded_by=self.user,
            file=SimpleUploadedFile(
                "resume.pdf",
                b"%PDF-1.4 test content",
                content_type="application/pdf",
            ),
        )

    def test_process_resume(self):
        result = process_resume.run(self.resume.pk)

        self.resume.refresh_from_db()

        self.assertTrue(result["success"])
        self.assertEqual(
            self.resume.status,
            Resume.Status.PROCESSED,
        )

    def test_process_missing_resume(self):
        result = process_resume.run(99999)

        self.assertFalse(result["success"])
        self.assertEqual(result["message"], "Resume not found.")

    def test_process_resume_twice(self):
        process_resume.run(self.resume.pk)

        result = process_resume.run(self.resume.pk)

        self.assertTrue(result["success"])

    def test_cleanup_old_candidates(self):
        result = cleanup_old_candidates.run(days=365)

        self.assertIn("inactive_candidates", result)
        self.assertEqual(result["inactive_candidates"], 0)