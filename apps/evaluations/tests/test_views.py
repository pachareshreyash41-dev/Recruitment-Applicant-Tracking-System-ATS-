from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.applications.models import Application
from apps.candidates.models import Candidate
from apps.jobs.models import Job
from apps.evaluations.models import Evaluation


User = get_user_model()


class EvaluationViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.recruiter = User.objects.create_user(
            username="recruiter",
            email="recruiter@example.com",
            password="TestPass123!",
        )
        cls.other_user = User.objects.create_user(
            username="other",
            email="other@example.com",
            password="TestPass123!",
        )

        cls.candidate = Candidate.objects.create(
            first_name="Aarav",
            last_name="Sharma",
            email="aarav@example.com",
            created_by=cls.recruiter,
        )

        cls.job = Job.objects.create(
            title="Python Developer",
            slug="python-developer",
            description="Python development role.",
            requirements="Django experience.",
            recruiter=cls.recruiter,
            status=Job.Status.PUBLISHED,
        )

        cls.application = Application.objects.create(
            candidate=cls.candidate,
            job=cls.job,
            created_by=cls.recruiter,
        )

        cls.evaluation = Evaluation.objects.create(
            application=cls.application,
            evaluator=cls.recruiter,
            technical_score=Decimal("8.00"),
            communication_score=Decimal("8.00"),
            problem_solving_score=Decimal("8.00"),
            culture_fit_score=Decimal("8.00"),
            leadership_score=Decimal("8.00"),
        )

    def test_evaluation_list_requires_login(self):
        response = self.client.get(reverse("evaluations:list"))

        self.assertEqual(response.status_code, 302)

    def test_evaluation_list(self):
        self.client.force_login(self.recruiter)

        response = self.client.get(reverse("evaluations:list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Aarav")

    def test_evaluation_detail(self):
        self.client.force_login(self.recruiter)

        response = self.client.get(
            reverse(
                "evaluations:detail",
                kwargs={"pk": self.evaluation.pk},
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_other_user_cannot_view_evaluation(self):
        self.client.force_login(self.other_user)

        response = self.client.get(
            reverse(
                "evaluations:detail",
                kwargs={"pk": self.evaluation.pk},
            )
        )

        self.assertEqual(response.status_code, 403)

    def test_evaluation_update(self):
        self.client.force_login(self.recruiter)

        response = self.client.post(
            reverse(
                "evaluations:update",
                kwargs={"pk": self.evaluation.pk},
            ),
            {
                "evaluation_type": Evaluation.EvaluationType.TECHNICAL,
                "technical_score": "9.00",
                "communication_score": "8.00",
                "problem_solving_score": "8.00",
                "culture_fit_score": "8.00",
                "leadership_score": "8.00",
                "strengths": "Strong Python knowledge.",
                "weaknesses": "Needs more system design practice.",
                "comments": "Good candidate.",
                "recommendation": Evaluation.Recommendation.HIRE,
            },
        )

        self.assertEqual(response.status_code, 302)

        self.evaluation.refresh_from_db()

        self.assertEqual(
            self.evaluation.technical_score,
            Decimal("9.00"),
        )

    def test_evaluation_submit(self):
        self.client.force_login(self.recruiter)

        response = self.client.post(
            reverse(
                "evaluations:submit",
                kwargs={"pk": self.evaluation.pk},
            )
        )

        self.assertEqual(response.status_code, 302)

        self.evaluation.refresh_from_db()

        self.assertEqual(
            self.evaluation.status,
            Evaluation.Status.SUBMITTED,
        )

    def test_evaluation_delete_confirmation(self):
        self.client.force_login(self.recruiter)

        response = self.client.get(
            reverse(
                "evaluations:delete",
                kwargs={"pk": self.evaluation.pk},
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_evaluation_delete(self):
        self.client.force_login(self.recruiter)

        response = self.client.post(
            reverse(
                "evaluations:delete",
                kwargs={"pk": self.evaluation.pk},
            )
        )

        self.assertEqual(response.status_code, 302)

        self.assertFalse(
            Evaluation.objects.filter(pk=self.evaluation.pk).exists()
        )