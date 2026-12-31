from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from apps.applications.models import Application
from apps.candidates.models import Candidate
from apps.jobs.models import Job
from apps.interviews.models import Interview

from apps.evaluations.models import Evaluation


User = get_user_model()


class EvaluationModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="recruiter",
            email="recruiter@example.com",
            password="TestPass123!",
        )

        cls.candidate = Candidate.objects.create(
            first_name="Aarav",
            last_name="Sharma",
            email="aarav@example.com",
            created_by=cls.user,
        )

        cls.job = Job.objects.create(
            title="Python Developer",
            slug="python-developer",
            description="Python development role.",
            requirements="Django experience.",
            recruiter=cls.user,
            status=Job.Status.PUBLISHED,
        )

        cls.application = Application.objects.create(
            candidate=cls.candidate,
            job=cls.job,
            created_by=cls.user,
        )

        cls.interview = Interview.objects.create(
            application=cls.application,
            title="Technical Interview",
            mode=Interview.InterviewMode.ONLINE,
            scheduled_at=timezone.now() + timedelta(days=1),
            meeting_link="https://meet.example.com/technical",
            created_by=cls.user,
        )

    def create_evaluation(self, **kwargs):
        data = {
            "application": self.application,
            "evaluator": self.user,
            "technical_score": Decimal("8.00"),
            "communication_score": Decimal("8.00"),
            "problem_solving_score": Decimal("8.00"),
            "culture_fit_score": Decimal("8.00"),
            "leadership_score": Decimal("8.00"),
        }
        data.update(kwargs)

        evaluation = Evaluation(**data)
        evaluation.full_clean()
        evaluation.save()
        return evaluation

    def test_evaluation_creation(self):
        evaluation = self.create_evaluation()

        self.assertEqual(evaluation.status, Evaluation.Status.DRAFT)
        self.assertEqual(evaluation.application, self.application)

    def test_evaluation_string(self):
        evaluation = self.create_evaluation()

        self.assertIn("Aarav", str(evaluation))

    def test_calculate_overall_score(self):
        evaluation = self.create_evaluation(
            technical_score=Decimal("10.00"),
            communication_score=Decimal("8.00"),
            problem_solving_score=Decimal("8.00"),
            culture_fit_score=Decimal("8.00"),
            leadership_score=Decimal("8.00"),
        )

        self.assertEqual(
            evaluation.overall_score,
            Decimal("8.60"),
        )

    def test_calculate_strong_hire_recommendation(self):
        evaluation = self.create_evaluation(
            technical_score=Decimal("10.00"),
            communication_score=Decimal("10.00"),
            problem_solving_score=Decimal("10.00"),
            culture_fit_score=Decimal("10.00"),
            leadership_score=Decimal("10.00"),
        )

        self.assertEqual(
            evaluation.calculate_recommendation(),
            Evaluation.Recommendation.STRONG_HIRE,
        )

    def test_calculate_reject_recommendation(self):
        evaluation = self.create_evaluation(
            technical_score=Decimal("2.00"),
            communication_score=Decimal("2.00"),
            problem_solving_score=Decimal("2.00"),
            culture_fit_score=Decimal("2.00"),
            leadership_score=Decimal("2.00"),
        )

        self.assertEqual(
            evaluation.calculate_recommendation(),
            Evaluation.Recommendation.REJECT,
        )

    def test_submit_evaluation(self):
        evaluation = self.create_evaluation()

        evaluation.submit()
        evaluation.refresh_from_db()

        self.assertEqual(evaluation.status, Evaluation.Status.SUBMITTED)
        self.assertIsNotNone(evaluation.submitted_at)
        self.assertTrue(evaluation.recommendation)

    def test_mark_evaluation_reviewed(self):
        evaluation = self.create_evaluation()
        evaluation.submit()

        evaluation.mark_reviewed()
        evaluation.refresh_from_db()

        self.assertEqual(evaluation.status, Evaluation.Status.REVIEWED)
        self.assertIsNotNone(evaluation.reviewed_at)

    def test_invalid_score(self):
        evaluation = Evaluation(
            application=self.application,
            evaluator=self.user,
            technical_score=Decimal("11.00"),
        )

        with self.assertRaises(ValidationError):
            evaluation.full_clean()

    def test_interview_must_belong_to_application(self):
        another_candidate = Candidate.objects.create(
            first_name="Riya",
            last_name="Patel",
            email="riya@example.com",
            created_by=self.user,
        )

        another_job = Job.objects.create(
            title="Django Developer",
            slug="django-developer",
            description="Django role.",
            requirements="Django experience.",
            recruiter=self.user,
            status=Job.Status.PUBLISHED,
        )

        another_application = Application.objects.create(
            candidate=another_candidate,
            job=another_job,
            created_by=self.user,
        )

        evaluation = Evaluation(
            application=another_application,
            interview=self.interview,
            evaluator=self.user,
        )

        with self.assertRaises(ValidationError):
            evaluation.full_clean()

    def test_duplicate_interview_evaluator_rejected(self):
        self.create_evaluation(interview=self.interview)

        duplicate = Evaluation(
            application=self.application,
            interview=self.interview,
            evaluator=self.user,
        )

        with self.assertRaises(ValidationError):
            duplicate.full_clean()