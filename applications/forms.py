from django import forms
from .models import Application, JobPosting
from django.core.validators import FileExtensionValidator

class ApplicationForm(forms.ModelForm):
    class Meta:

        model = Application

        fields = [
            "company",
            "position",
            "status",
            "application_date",
            "notes",
        ]

        widgets = {
            "application_date": forms.DateInput(attrs={"type": "date"}),
        }



class JobPostingForm(forms.ModelForm):
    class Meta:

        model = JobPosting

        fields = [
            "title",
            "description",
            "position_type",

        ]


class JobApplicationForm(forms.ModelForm):
    resume = forms.FileField(
        required=True,   #αν καποιος κανει υποβολη χωρις βιογραφικο θα του βγαζει error και (form.is_valid επιστρεφει false )
        validators=[FileExtensionValidator(allowed_extensions=["pdf"])],
        widget=forms.ClearableFileInput(attrs={"accept": ".pdf"}),
)
    class Meta:
        model = Application
        fields = [
            "notes",
            "resume",
        ]