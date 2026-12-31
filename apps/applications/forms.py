from django import forms

from .models import Application


class ApplicationCreateForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = [
            "candidate",
            "job",
            "source",
            "cover_letter",
            "expected_salary",
            "notice_period_days",
        ]
        widgets = {
            "cover_letter": forms.Textarea(attrs={"rows": 4}),
            "expected_salary": forms.NumberInput(attrs={"step": "0.01"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["candidate"].queryset = (
            self.fields["candidate"].queryset.filter(deleted_at__isnull=True)
        )
        self.fields["job"].queryset = (
            self.fields["job"].queryset.filter(
                status="Published",
                deleted_at__isnull=True,
            )
        )


class ApplicationUpdateForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = [
            "status",
            "source",
            "cover_letter",
            "expected_salary",
            "notice_period_days",
            "recruiter_notes",
            "rating",
            "assigned_to",
        ]
        widgets = {
            "cover_letter": forms.Textarea(attrs={"rows": 4}),
            "recruiter_notes": forms.Textarea(attrs={"rows": 4}),
            "expected_salary": forms.NumberInput(attrs={"step": "0.01"}),
        }


class ApplicationStatusForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ["status"]