from django.conf import settings
from django.db import models

from apps.core.models import BaseModel


class SavedReport(BaseModel):
    class ReportType(models.TextChoices):
        RECRUITMENT = "recruitment", "Recruitment"
        JOB_PERFORMANCE = "job_performance", "Job Performance"
        APPLICATIONS = "applications", "Applications"
        INTERVIEWS = "interviews", "Interviews"
        EVALUATIONS = "evaluations", "Evaluations"

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="saved_analytics_reports",
    )
    name = models.CharField(max_length=150)
    report_type = models.CharField(
        max_length=30,
        choices=ReportType.choices,
    )
    description = models.TextField(blank=True)
    filters = models.JSONField(default=dict, blank=True)
    is_shared = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["created_by", "report_type"]),
        ]

    def __str__(self):
        return self.name