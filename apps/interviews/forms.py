from django import forms
from django.utils import timezone

from .models import Interview


class InterviewCreateForm(forms.ModelForm):
    class Meta:
        model = Interview
        fields = [
            "application",
            "title",
            "interview_type",
            "mode",
            "scheduled_at",
            "duration_minutes",
            "timezone_name",
            "meeting_link",
            "location",
            "meeting_instructions",
            "interviewers",
            "round_number",
            "candidate_notes",
        ]
        widgets = {
            "scheduled_at": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "meeting_instructions": forms.Textarea(attrs={"rows": 3}),
            "candidate_notes": forms.Textarea(attrs={"rows": 3}),
            "interviewers": forms.SelectMultiple(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["scheduled_at"].input_formats = [
            "%Y-%m-%dT%H:%M",
            "%Y-%m-%d %H:%M:%S",
        ]

    def clean_scheduled_at(self):
        scheduled_at = self.cleaned_data["scheduled_at"]

        if scheduled_at <= timezone.now():
            raise forms.ValidationError(
                "Please select a future interview date and time."
            )

        return scheduled_at


class InterviewUpdateForm(forms.ModelForm):
    class Meta:
        model = Interview
        fields = [
            "title",
            "interview_type",
            "mode",
            "scheduled_at",
            "duration_minutes",
            "timezone_name",
            "meeting_link",
            "location",
            "meeting_instructions",
            "interviewers",
            "round_number",
            "candidate_notes",
            "internal_notes",
            "status",
        ]
        widgets = {
            "scheduled_at": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "meeting_instructions": forms.Textarea(attrs={"rows": 3}),
            "candidate_notes": forms.Textarea(attrs={"rows": 3}),
            "internal_notes": forms.Textarea(attrs={"rows": 4}),
        }

    def clean_scheduled_at(self):
        scheduled_at = self.cleaned_data["scheduled_at"]

        if (
            scheduled_at <= timezone.now()
            and self.instance.status not in {
                Interview.Status.COMPLETED,
                Interview.Status.CANCELLED,
                Interview.Status.NO_SHOW,
            }
        ):
            raise forms.ValidationError(
                "An active interview must have a future date and time."
            )

        return scheduled_at


class InterviewFeedbackForm(forms.ModelForm):
    class Meta:
        model = Interview
        fields = ["feedback", "rating", "recommendation"]
        widgets = {
            "feedback": forms.Textarea(attrs={"rows": 6}),
        }

    def clean(self):
        cleaned_data = super().clean()

        if not cleaned_data.get("feedback"):
            self.add_error("feedback", "Please provide interview feedback.")

        if not cleaned_data.get("recommendation"):
            self.add_error(
                "recommendation",
                "Please select a hiring recommendation.",
            )

        return cleaned_data


class InterviewCancelForm(forms.Form):
    cancellation_reason = forms.CharField(
        required=True,
        widget=forms.Textarea(attrs={"rows": 3}),
    )