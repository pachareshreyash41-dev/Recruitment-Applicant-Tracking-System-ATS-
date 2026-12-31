import csv

from django.http import HttpResponse


def _safe_cell(value):
    """Stop spreadsheet apps from running user text as a formula."""
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@")):
        return f"'{value}"
    return value


def csv_response(filename, headers, rows):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = (
        f'attachment; filename="{filename}"'
    )

    # Helps spreadsheet applications recognize UTF-8 correctly.
    response.write("\ufeff")

    writer = csv.writer(response)
    writer.writerow(headers)

    for row in rows:
        writer.writerow([_safe_cell(value) for value in row])

    return response


def export_application_status_report(report_data):
    rows = [
        (item["status"], item["total"])
        for item in report_data
    ]

    return csv_response(
        "application_status_report.csv",
        ["Application Status", "Total Applications"],
        rows,
    )


def export_job_performance_report(report_data):
    rows = [
        (
            item["title"],
            item["status"],
            item["application_count"],
            item["hired_count"],
            item["rejected_count"],
        )
        for item in report_data
    ]

    return csv_response(
        "job_performance_report.csv",
        [
            "Job Title",
            "Job Status",
            "Applications",
            "Hired",
            "Rejected",
        ],
        rows,
    )


def export_interview_status_report(report_data):
    rows = [
        (item["status"], item["total"])
        for item in report_data
    ]

    return csv_response(
        "interview_status_report.csv",
        ["Interview Status", "Total Interviews"],
        rows,
    )