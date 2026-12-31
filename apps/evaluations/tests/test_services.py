from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase
from django.utils import timezone

from apps.applications.models import Application
from apps.candidates.models import Candidate
from apps.jobs.models import Job
from apps.interviews.models import Interview

from apps.evaluations.models import Evaluation
from apps.evaluations.services import (
    create_evaluation,
    delete_evaluation,
    get_application_evaluations,
    get_evaluation,
    get_evaluation_statistics,
    get_evaluator_evaluations,
    review_evaluation,
    search_evaluations,
    submit_evaluation,
    update_evaluation,
)


User = get_user_model()


class EvaluationServiceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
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
            "technical_score": Decimal("8.00"),
            "communication_score": Decimal("8.00"),
            "problem_solving_score": Decimal("8.00"),
            "culture_fit_score": Decimal("8.00"),
            "leadership_score": Decimal("8.00"),
        }
        data.update(kwargs)

        return create_evaluation(data, evaluator=self.user)

    def test_create_evaluation(self):
        evaluation = self.create_evaluation()

        self.assertIsNotNone(evaluation.pk)
        self.assertEqual(evaluation.evaluator, self.user)

    def test_get_evaluation(self):
        evaluation = self.create_evaluation()

        result = get_evaluation(evaluation.pk)

        self.assertEqual(result.pk, evaluation.pk)

    def test_update_evaluation(self):
        evaluation = self.create_evaluation()

        update_evaluation(
            evaluation,
            {"technical_score": Decimal("9.00")},
            user=self.user,
        )

        evaluation.refresh_from_db()

        self.assertEqual(
            evaluation.technical_score,
            Decimal("9.00"),
        )

    def test_other_user_cannot_update_evaluation(self):
        evaluation = self.create_evaluation()

        with self.assertRaises(PermissionDenied):
            update_evaluation(
                evaluation,
                {"technical_score": Decimal("9.00")},
                user=self.other_user,
            )

    def test_submit_evaluation(self):
        evaluation = self.create_evaluation()

        submit_evaluation(evaluation, user=self.user)

        evaluation.refresh_from_db()

        self.assertEqual(
            evaluation.status,
            Evaluation.Status.SUBMITTED,
        )

    def test_review_evaluation(self):
        evaluation = self.create_evaluation()
        evaluation.submit()

        review_evaluation(evaluation)
        evaluation.refresh_from_db()

        self.assertEqual(
            evaluation.status,
            Evaluation.Status.REVIEWED,
        )

    def test_application_evaluations(self):
        self.create_evaluation()

        self.assertEqual(
            get_application_evaluations(self.application).count(),
            1,
        )

    def test_evaluator_evaluations(self):
        self.create_evaluation()

        self.assertEqual(
            get_evaluator_evaluations(self.user).count(),
            1,
        )

    def test_search_evaluations(self):
        self.create_evaluation()

        self.assertEqual(
            search_evaluations(search_term="Aarav").count(),
            1,
        )

    def test_evaluation_statistics(self):
        self.create_evaluation()

        stats = get_evaluation_statistics()

        self.assertEqual(stats["total"], 1)
        self.assertEqual(stats["draft"], 1)

    def test_delete_draft_evaluation(self):
        evaluation = self.create_evaluation()

        delete_evaluation(evaluation, user=self.user)

        self.assertFalse(
            Evaluation.objects.filter(pk=evaluation.pk).exists()
        )

    def test_submitted_evaluation_cannot_be_deleted_by_evaluator(self):
        evaluation = self.create_evaluation()
        evaluation.submit()

        with self.assertRaises(ValidationError):
            delete_evaluation(evaluation, user=self.user)