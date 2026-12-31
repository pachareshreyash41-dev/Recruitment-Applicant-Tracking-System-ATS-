from decimal import Decimal, ROUND_HALF_UP

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q

from apps.core.models import BaseModel


class Evaluation(BaseModel):

    class EvaluationType(models.TextChoices):
        TECHNICAL = "Technical", "Technical"
        COMMUNICATION = "Communication", "Communication"
        PROBLEM_SOLVING = "Problem Solving", "Problem Solving"
        CULTURE_FIT = "Culture Fit", "Culture Fit"
        LEADERSHIP = "Leadership", "Leadership"
        OVERALL = "Overall", "Overall"

    class Status(models.TextChoices):
        DRAFT = "Draft", "Draft"
        SUBMITTED = "Submitted", "Submitted"
        REVIEWED = "Reviewed", "Reviewed"

    class Recommendation(models.TextChoices):
        STRONG_HIRE = "Strong Hire", "Strong Hire"
        HIRE = "Hire", "Hire"
        HOLD = "Hold", "Hold"
        REJECT = "Reject", "Reject"

    application = models.ForeignKey(
        "applications.Application",
        on_delete=models.PROTECT,
        related_name="evaluations",
    )

    interview = models.ForeignKey(
        "interviews.Interview",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="evaluations",
    )

    evaluator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="candidate_evaluations",
    )

    evaluation_type = models.CharField(
        max_length=25,
        choices=EvaluationType.choices,
        default=EvaluationType.OVERALL,
    )

    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )

    technical_score = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
    )

    communication_score = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
    )

    problem_solving_score = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
    )

    culture_fit_score = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
    )

    leadership_score = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
    )

    overall_score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        editable=False,
    )

    strengths = models.TextField(blank=True)
    weaknesses = models.TextField(blank=True)
    comments = models.TextField(blank=True)

    recommendation = models.CharField(
        max_length=20,
        choices=Recommendation.choices,
        blank=True,
    )

    submitted_at = models.DateTimeField(null=True, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["application", "status"]),
            models.Index(fields=["evaluator", "created_at"]),
            models.Index(fields=["recommendation"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["interview", "evaluator"],
                condition=Q(
                    interview__isnull=False,
                    deleted_at__isnull=True,
                ),
                name="unique_active_interview_evaluator",
            ),
            models.CheckConstraint(
                condition=(
                    Q(technical_score__gte=0, technical_score__lte=10)
                    & Q(communication_score__gte=0, communication_score__lte=10)
                    & Q(problem_solving_score__gte=0, problem_solving_score__lte=10)
                    & Q(culture_fit_score__gte=0, culture_fit_score__lte=10)
                    & Q(leadership_score__gte=0, leadership_score__lte=10)
                ),
                name="evaluation_scores_between_0_and_10",
            ),
        ]

    def __str__(self):
        return (
            f"Evaluation: {self.application} "
            f"by {self.evaluator}"
        )

    def calculate_overall_score(self):
        """
        Weighted evaluation:
        Technical       30%
        Communication   20%
        Problem Solving 25%
        Culture Fit     15%
        Leadership      10%
        """
        weighted_score = (
            self.technical_score * Decimal("0.30")
            + self.communication_score * Decimal("0.20")
            + self.problem_solving_score * Decimal("0.25")
            + self.culture_fit_score * Decimal("0.15")
            + self.leadership_score * Decimal("0.10")
        )

        return weighted_score.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

    def calculate_recommendation(self):
        score = self.overall_score

        if score >= Decimal("9.00"):
            return self.Recommendation.STRONG_HIRE

        if score >= Decimal("7.00"):
            return self.Recommendation.HIRE

        if score >= Decimal("5.00"):
            return self.Recommendation.HOLD

        return self.Recommendation.REJECT

    def clean(self):
        if self.interview_id and self.application_id:
            if self.interview.application_id != self.application_id:
                raise ValidationError({
                    "interview": (
                        "The selected interview does not belong "
                        "to this application."
                    )
                })

        if self.status in {
            self.Status.SUBMITTED,
            self.Status.REVIEWED,
        }:
            if not self.recommendation:
                raise ValidationError({
                    "recommendation": (
                        "A recommendation is required before submission."
                    )
                })

    def save(self, *args, **kwargs):
        self.overall_score = self.calculate_overall_score()
        self.full_clean()
        super().save(*args, **kwargs)

    def submit(self):
        from django.utils import timezone

        if self.status != self.Status.DRAFT:
            raise ValidationError(
                "Only draft evaluations can be submitted."
            )

        self.overall_score = self.calculate_overall_score()

        if not self.recommendation:
            self.recommendation = self.calculate_recommendation()

        self.status = self.Status.SUBMITTED
        self.submitted_at = timezone.now()
        self.save()

    def mark_reviewed(self):
        from django.utils import timezone

        if self.status != self.Status.SUBMITTED:
            raise ValidationError(
                "Only submitted evaluations can be reviewed."
            )

        self.status = self.Status.REVIEWED
        self.reviewed_at = timezone.now()
        self.save()