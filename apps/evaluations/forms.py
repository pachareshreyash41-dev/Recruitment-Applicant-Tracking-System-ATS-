from django import forms
from django.db.models import Q

from .models import Evaluation


class EvaluationCreateForm(forms.ModelForm):
    class Meta:
        model = Evaluation
        fields = [
            "application",
            "interview",
            "evaluation_type",
            "technical_score",
            "communication_score",
            "problem_solving_score",
            "culture_fit_score",
            "leadership_score",
            "strengths",
            "weaknesses",
            "comments",
            "recommendation",
        ]
        widgets = {
            "strengths": forms.Textarea(attrs={"rows": 3}),
            "weaknesses": forms.Textarea(attrs={"rows": 3}),
            "comments": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, evaluator=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.evaluator = evaluator

        if evaluator is not None and not evaluator.is_staff:
            interviews = self.fields["interview"].queryset.filter(
                Q(application__job__recruiter=evaluator)
                | Q(application__assigned_to=evaluator)
                | Q(interviewers=evaluator)
            ).distinct()
            self.fields["interview"].queryset = interviews

            applications = self.fields["application"].queryset
            self.fields["application"].queryset = applications.filter(
                Q(job__recruiter=evaluator)
                | Q(assigned_to=evaluator)
                | Q(interviews__interviewers=evaluator)
            ).distinct()

    def clean(self):
        cleaned_data = super().clean()
        application = cleaned_data.get("application")
        interview = cleaned_data.get("interview")

        if interview and application:
            if interview.application_id != application.pk:
                self.add_error(
                    "interview",
                    "The interview does not belong to this application.",
                )

        return cleaned_data


class EvaluationUpdateForm(forms.ModelForm):
    class Meta:
        model = Evaluation
        fields = [
            "evaluation_type",
            "technical_score",
            "communication_score",
            "problem_solving_score",
            "culture_fit_score",
            "leadership_score",
            "strengths",
            "weaknesses",
            "comments",
            "recommendation",
        ]
        widgets = {
            "strengths": forms.Textarea(attrs={"rows": 3}),
            "weaknesses": forms.Textarea(attrs={"rows": 3}),
            "comments": forms.Textarea(attrs={"rows": 4}),
        }

    def clean(self):
        cleaned_data = super().clean()

        if self.instance.status != Evaluation.Status.DRAFT:
            raise forms.ValidationError(
                "Only draft evaluations can be edited."
            )

        return cleaned_data


class EvaluationReviewForm(forms.Form):
    confirm_review = forms.BooleanField(
        required=True,
        label="I have reviewed this evaluation.",
    )