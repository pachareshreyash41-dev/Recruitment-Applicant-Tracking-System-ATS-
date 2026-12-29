from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from apps.candidates.models import Candidate, Resume

User = get_user_model()


class CandidateViewTests(TestCase):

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

        self.client.force_login(self.user)

    def test_candidate_list(self):
        response = self.client.get(
            reverse("candidates:list")
        )

        self.assertEqual(response.status_code, 200)

    def test_candidate_create_page(self):
        response = self.client.get(
            reverse("candidates:create")
        )

        self.assertEqual(response.status_code, 200)

    def test_candidate_create(self):
        response = self.client.post(
            reverse("candidates:create"),
            {
                "first_name": "Alex",
                "last_name": "Johnson",
                "email": "alex@example.com",
                "phone_number": "9876543210",
                "source": "Website",
                "years_of_experience": "2.0",
            },
        )

        self.assertTrue(
            Candidate.objects.filter(
                email="alex@example.com"
            ).exists()
        )

        candidate = Candidate.objects.get(
            email="alex@example.com"
        )

        self.assertRedirects(
            response,
            reverse("candidates:detail", args=[candidate.pk]),
        )

    def test_candidate_detail(self):
        response = self.client.get(
            reverse(
                "candidates:detail",
                args=[self.candidate.pk],
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context["candidate"],
            self.candidate,
        )

    def test_candidate_update(self):
        response = self.client.post(
            reverse(
                "candidates:update",
                args=[self.candidate.pk],
            ),
            {
                "first_name": "Updated",
                "last_name": "Candidate",
                "email": "john@example.com",
                "phone_number": "",
                "years_of_experience": "3.0",
                "source": "Website",
            },
        )

        self.candidate.refresh_from_db()

        self.assertEqual(self.candidate.first_name, "Updated")
        self.assertEqual(response.status_code, 302)

    def test_candidate_delete_confirmation(self):
        response = self.client.get(
            reverse(
                "candidates:delete",
                args=[self.candidate.pk],
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_candidate_delete(self):
        response = self.client.post(
            reverse(
                "candidates:delete",
                args=[self.candidate.pk],
            )
        )

        self.assertRedirects(
            response,
            reverse("candidates:list"),
        )

        self.assertFalse(
            Candidate.objects.filter(
                pk=self.candidate.pk
            ).exists()
        )

    def test_resume_upload_page(self):
        response = self.client.get(
            reverse(
                "candidates:resume_upload",
                args=[self.candidate.pk],
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_resume_upload(self):
        from unittest.mock import patch

        uploaded_file = SimpleUploadedFile(
            "resume.pdf",
            b"%PDF-1.4 test resume",
            content_type="application/pdf",
        )

        with patch(
            "apps.candidates.views.process_resume.delay"
        ) as mocked_task, self.captureOnCommitCallbacks(execute=True):

            response = self.client.post(
                reverse(
                    "candidates:resume_upload",
                    args=[self.candidate.pk],
                ),
                {
                    "file": uploaded_file,
                    "is_primary": "on",
                },
            )

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            Resume.objects.filter(
                candidate=self.candidate
            ).exists()
        )

        mocked_task.assert_called_once()