from django import forms

from .models import Notification


class NotificationFilterForm(forms.Form):
    notification_type = forms.ChoiceField(
        required=False,
        choices=[("", "All types")] + list(Notification._meta.get_field(
            "notification_type"
        ).choices),
    )

    status = forms.ChoiceField(
        required=False,
        choices=[
            ("", "All notifications"),
            ("unread", "Unread"),
            ("read", "Read"),
        ],
    )


class NotificationCreateForm(forms.ModelForm):
    class Meta:
        model = Notification
        fields = [
            "recipient",
            "title",
            "message",
            "notification_type",
            "target_url",
            "metadata",
        ]
        widgets = {
            "message": forms.Textarea(attrs={"rows": 4}),
            "metadata": forms.Textarea(attrs={"rows": 3}),
        }