from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.analytics.models import SavedReport

User = get_user_model()


class SavedReportModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="analyticsuser",
            email="analytics@example.com",
            password="TestPass123!",
        )

    def test_create_saved_report(self):
        report = SavedReport.objects.create(
            created_by=self.user,
            name="Monthly Recruitment Report",
            report_type=SavedReport.ReportType.RECRUITMENT,
            description="Monthly recruitment performance.",
            filters={"year": 2026, "month": 12},
        )

        self.assertEqual(report.created_by, self.user)
        self.assertEqual(report.name, "Monthly Recruitment Report")
        self.assertEqual(
            report.report_type,
            SavedReport.ReportType.RECRUITMENT,
        )

    def test_saved_report_string_representation(self):
        report = SavedReport.objects.create(
            created_by=self.user,
            name="Application Report",
            report_type=SavedReport.ReportType.APPLICATIONS,
        )

        self.assertEqual(str(report), "Application Report")

    def test_saved_report_defaults(self):
        report = SavedReport.objects.create(
            created_by=self.user,
            name="Interview Report",
            report_type=SavedReport.ReportType.INTERVIEWS,
        )

        self.assertFalse(report.is_shared)
        self.assertEqual(report.filters, {})