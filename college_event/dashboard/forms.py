from django import forms

from .models import Event


class EventForm(forms.ModelForm):

    class Meta:
        model = Event
        fields = [
            "title",
            "category",
            "description",
            "venue",
            "date",
            "time",
            "image",
            "registration_deadline",
            "max_participants",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
            "date": forms.DateInput(attrs={"type": "date"}),
            "time": forms.TimeInput(attrs={"type": "time"}),
            "registration_deadline": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

