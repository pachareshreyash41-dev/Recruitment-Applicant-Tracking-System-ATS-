from django import forms

from .models import Candidate, Education, Experience, Resume, Skill


class CandidateForm(forms.ModelForm):
    class Meta:
        model = Candidate
        exclude = ["created_by", "deleted_at"]
        widgets = {
            "date_of_birth": forms.DateInput(
                attrs={"type": "date", "class": "form-control"}
            ),
            "notes": forms.Textarea(
                attrs={"rows": 4, "class": "form-control"}
            ),
        }

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        queryset = Candidate.objects.filter(email__iexact=email)

        if self.instance.pk:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise forms.ValidationError(
                "A candidate with this email already exists."
            )

        return email


class ResumeUploadForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ["file", "is_primary"]

    def clean_file(self):
        uploaded_file = self.cleaned_data["file"]

        from .validators import validate_resume_file

        validate_resume_file(uploaded_file)

        return uploaded_file


class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ["name", "description"]


class EducationForm(forms.ModelForm):
    class Meta:
        model = Education
        exclude = ["candidate", "deleted_at"]
        widgets = {
            "start_date": forms.DateInput(
                attrs={"type": "date", "class": "form-control"}
            ),
            "end_date": forms.DateInput(
                attrs={"type": "date", "class": "form-control"}
            ),
        }

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get("start_date")
        end = cleaned_data.get("end_date")

        if start and end and end < start:
            self.add_error(
                "end_date",
                "End date cannot be before start date.",
            )

        return cleaned_data


class ExperienceForm(forms.ModelForm):
    class Meta:
        model = Experience
        exclude = ["candidate", "deleted_at"]
        widgets = {
            "start_date": forms.DateInput(
                attrs={"type": "date", "class": "form-control"}
            ),
            "end_date": forms.DateInput(
                attrs={"type": "date", "class": "form-control"}
            ),
        }

    def clean(self):
        cleaned_data = super().clean()

        start = cleaned_data.get("start_date")
        end = cleaned_data.get("end_date")
        current = cleaned_data.get("is_current")

        if start and end and end < start:
            self.add_error(
                "end_date",
                "End date cannot be before start date.",
            )

        if current and end:
            self.add_error(
                "end_date",
                "Current employment cannot have an end date.",
            )

        return cleaned_data