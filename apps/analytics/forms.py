from django import forms

from .models import SavedReport


class AnalyticsFilterForm(forms.Form):
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )

    def clean(self):
        cleaned_data = super().clean()

        date_from = cleaned_data.get("date_from")
        date_to = cleaned_data.get("date_to")

        if date_from and date_to and date_from > date_to:
            raise forms.ValidationError(
                "Start date cannot be after end date."
            )

        return cleaned_data


class SavedReportForm(forms.ModelForm):
    class Meta:
        model = SavedReport
        fields = [
            "name",
            "report_type",
            "description",
            "filters",
            "is_shared",
        ]

        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "filters": forms.Textarea(attrs={"rows": 4}),
        }