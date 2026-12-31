from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.analytics.models import SavedReport

User = get_user_model()


class AnalyticsViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="analyticsviewer",
            email="viewer@example.com",
            password="TestPass123!",
        )

        self.client.login(
            username="analyticsviewer",
            password="TestPass123!",
        )

    def test_dashboard_requires_login(self):
        self.client.logout()

        response = self.client.get(
            reverse("analytics:dashboard")
        )

        self.assertEqual(response.status_code, 302)

    def test_dashboard_view(self):
        response = self.client.get(
            reverse("analytics:dashboard")
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("statistics", response.context)

    def test_application_report_view(self):
        response = self.client.get(
            reverse("analytics:applications")
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("report", response.context)

    def test_job_performance_view(self):
        response = self.client.get(
            reverse("analytics:jobs")
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("report", response.context)

    def test_interview_report_view(self):
        response = self.client.get(
            reverse("analytics:interviews")
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("report", response.context)

    def test_evaluation_report_view(self):
        response = self.client.get(
            reverse("analytics:evaluations")
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("report", response.context)

    def test_create_saved_report(self):
        response = self.client.post(
            reverse("analytics:saved_report_create"),
            {
                "name": "My Recruitment Report",
                "report_type": "recruitment",
                "description": "Test report",
                "filters": '{"year": 2026}',
                "is_shared": "",
            },
        )

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            SavedReport.objects.filter(
                created_by=self.user,
                name="My Recruitment Report",
            ).exists()
        )

    def test_saved_report_list(self):
        SavedReport.objects.create(
            created_by=self.user,
            name="My Saved Report",
            report_type=SavedReport.ReportType.RECRUITMENT,
        )

        response = self.client.get(
            reverse("analytics:saved_reports")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "My Saved Report")

    def test_delete_saved_report(self):
        report = SavedReport.objects.create(
            created_by=self.user,
            name="Report to Delete",
            report_type=SavedReport.ReportType.RECRUITMENT,
        )

        response = self.client.post(
            reverse(
                "analytics:saved_report_delete",
                kwargs={"pk": report.pk},
            )
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            SavedReport.objects.filter(pk=report.pk).exists()
        )

    def test_cannot_delete_another_users_report(self):
        another_user = User.objects.create_user(
            username="reportowner",
            email="owner@example.com",
            password="TestPass123!",
        )

        report = SavedReport.objects.create(
            created_by=another_user,
            name="Private Report",
            report_type=SavedReport.ReportType.RECRUITMENT,
        )

        response = self.client.post(
            reverse(
                "analytics:saved_report_delete",
                kwargs={"pk": report.pk},
            )
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            SavedReport.objects.filter(pk=report.pk).exists()
        )

    def test_export_applications_csv(self):
        response = self.client.get(
            reverse("analytics:export_applications")
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response["Content-Type"],
            "text/csv; charset=utf-8",
        )