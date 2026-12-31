from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.analytics.models import SavedReport
from apps.analytics.services import (
    create_saved_report,
    delete_saved_report,
    get_dashboard_statistics,
    get_saved_reports,
)

User = get_user_model()


class AnalyticsServiceTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="analyticsservice",
            email="service@example.com",
            password="TestPass123!",
        )

        self.other_user = User.objects.create_user(
            username="otheranalytics",
            email="other@example.com",
            password="TestPass123!",
        )

    def test_create_saved_report(self):
        report = create_saved_report(
            self.user,
            {
                "name": "Recruitment Summary",
                "report_type": SavedReport.ReportType.RECRUITMENT,
                "description": "Recruitment summary report.",
                "filters": {"year": 2026},
                "is_shared": False,
            },
        )

        self.assertEqual(report.created_by, self.user)
        self.assertEqual(report.name, "Recruitment Summary")

    def test_get_saved_reports_returns_owned_reports(self):
        SavedReport.objects.create(
            created_by=self.user,
            name="My Report",
            report_type=SavedReport.ReportType.RECRUITMENT,
        )

        SavedReport.objects.create(
            created_by=self.other_user,
            name="Other Private Report",
            report_type=SavedReport.ReportType.RECRUITMENT,
        )

        reports = get_saved_reports(self.user)

        self.assertEqual(reports.count(), 1)
        self.assertEqual(reports.first().name, "My Report")

    def test_get_saved_reports_includes_shared_reports(self):
        SavedReport.objects.create(
            created_by=self.other_user,
            name="Shared Report",
            report_type=SavedReport.ReportType.RECRUITMENT,
            is_shared=True,
        )

        reports = get_saved_reports(self.user)

        self.assertTrue(
            reports.filter(name="Shared Report").exists()
        )

    def test_delete_owned_saved_report(self):
        report = SavedReport.objects.create(
            created_by=self.user,
            name="Delete Report",
            report_type=SavedReport.ReportType.RECRUITMENT,
        )

        result = delete_saved_report(self.user, report.pk)

        self.assertTrue(result)
        self.assertFalse(
            SavedReport.objects.filter(pk=report.pk).exists()
        )

    def test_user_cannot_delete_another_users_report(self):
        report = SavedReport.objects.create(
            created_by=self.other_user,
            name="Private Report",
            report_type=SavedReport.ReportType.RECRUITMENT,
        )

        result = delete_saved_report(self.user, report.pk)

        self.assertFalse(result)
        self.assertTrue(
            SavedReport.objects.filter(pk=report.pk).exists()
        )

    def test_dashboard_statistics_returns_expected_keys(self):
        statistics = get_dashboard_statistics(self.user)

        expected_keys = [
            "total_jobs",
            "open_jobs",
            "total_applications",
            "hired_applications",
            "rejected_applications",
            "shortlisted_applications",
            "pending_applications",
            "total_interviews",
            "completed_interviews",
            "scheduled_interviews",
            "cancelled_interviews",
            "no_show_interviews",
            "total_evaluations",
            "average_evaluation_score",
        ]

        for key in expected_keys:
            self.assertIn(key, statistics)

        self.assertEqual(statistics["total_jobs"], 0)
        self.assertEqual(statistics["total_applications"], 0)