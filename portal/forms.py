from django import forms

from .models import Course, Department, StudentNote


THEME_CHOICES = [
    ("classic", "Classic"),
    ("sage", "Sage"),
    ("clay", "Clay"),
]

STUDY_MODE_CHOICES = [
    ("solo-review", "Solo Review"),
    ("pair-programming", "Pair Programming"),
    ("lab-practice", "Lab Practice"),
]


class PreferenceForm(forms.Form):
    favorite_department = forms.ModelChoiceField(
        queryset=Department.objects.none(),
        required=False,
        empty_label="All departments",
        label="Focus Department",
    )
    theme = forms.ChoiceField(choices=THEME_CHOICES, label="Interface Theme")
    dashboard_name = forms.CharField(
        max_length=50,
        required=False,
        label="Display Name",
        help_text="Saved in session so the dashboard greets the same user across requests.",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["favorite_department"].queryset = Department.objects.order_by("name")


class CourseForm(forms.ModelForm):
    tags_csv = forms.CharField(
        required=False,
        label="Flexible Tags",
        help_text="Comma separated values stored in JSONField to demonstrate NoSQL-style metadata.",
    )

    class Meta:
        model = Course
        fields = ["department", "title", "code", "description", "credits"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["tags_csv"].initial = ", ".join(self.instance.tags)

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.tags = [tag.strip() for tag in self.cleaned_data["tags_csv"].split(",") if tag.strip()]
        if commit:
            instance.save()
        return instance


class StudentNoteForm(forms.ModelForm):
    study_mode = forms.ChoiceField(
        choices=STUDY_MODE_CHOICES,
        required=False,
        help_text="This extra preference is saved inside JSONField metadata rather than a fixed column.",
    )

    class Meta:
        model = StudentNote
        fields = ["course", "title", "content", "priority"]
        widgets = {
            "content": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["study_mode"].initial = self.instance.extra_data.get("study_mode", "solo-review")
        else:
            self.fields["study_mode"].initial = "solo-review"

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.extra_data = {
            **(instance.extra_data or {}),
            "study_mode": self.cleaned_data["study_mode"] or "solo-review",
            "saved_from": "student_note_form",
        }
        if commit:
            instance.save()
        return instance
