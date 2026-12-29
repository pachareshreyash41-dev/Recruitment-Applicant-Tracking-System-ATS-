from django import forms

from .models import Department, Job, JobCategory


class JobForm(forms.ModelForm):
    """Form for creating and updating job postings."""

    class Meta:
        model = Job
        exclude = [
            "slug",
            "recruiter",
            "published_at",
            "deleted_at",
        ]

        widgets = {
            "description": forms.Textarea(
                attrs={"rows": 5, "class": "form-control"}
            ),
            "responsibilities": forms.Textarea(
                attrs={"rows": 4, "class": "form-control"}
            ),
            "requirements": forms.Textarea(
                attrs={"rows": 4, "class": "form-control"}
            ),
            "qualifications": forms.Textarea(
                attrs={"rows": 3, "class": "form-control"}
            ),
            "benefits": forms.Textarea(
                attrs={"rows": 3, "class": "form-control"}
            ),
            "application_deadline": forms.DateInput(
                attrs={"type": "date", "class": "form-control"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["country"].required = False

    def clean_country(self):
        return self.cleaned_data.get("country") or "India"

    def clean(self):
        cleaned_data = super().clean()

        min_salary = cleaned_data.get("min_salary")
        max_salary = cleaned_data.get("max_salary")

        min_experience = cleaned_data.get("min_experience")
        max_experience = cleaned_data.get("max_experience")

        if (
            min_salary is not None
            and max_salary is not None
            and max_salary < min_salary
        ):
            self.add_error(
                "max_salary",
                "Maximum salary cannot be lower than minimum salary.",
            )

        if (
            max_experience is not None
            and min_experience is not None
            and max_experience < min_experience
        ):
            self.add_error(
                "max_experience",
                "Maximum experience cannot be lower than minimum experience.",
            )

        return cleaned_data

    def clean_title(self):
        title = self.cleaned_data["title"].strip()

        if not title:
            raise forms.ValidationError(
                "Job title cannot be empty."
            )

        return title


class DepartmentForm(forms.ModelForm):

    class Meta:
        model = Department
        fields = ["name", "description"]


class JobCategoryForm(forms.ModelForm):

    class Meta:
        model = JobCategory
        fields = ["name", "description"]