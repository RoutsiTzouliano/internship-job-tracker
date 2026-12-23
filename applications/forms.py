"""Φόρμες δημοσίευσης αγγελιών και διαχείρισης αιτήσεων."""

from django import forms
from django.core.validators import FileExtensionValidator

from .models import Application, JobPosting


class JobPostingForm(forms.ModelForm):
    """Συλλέγει τα στοιχεία αγγελίας που συμπληρώνει η εταιρεία."""

    class Meta:
        model = JobPosting

        # Η εταιρεία ορίζεται στο view από τον συνδεδεμένο λογαριασμό.
        fields = [
            "title",
            "description",
            "position_type",
        ]


class JobApplicationForm(forms.ModelForm):
    """Συλλέγει μήνυμα και υποχρεωτικό βιογραφικό για αίτηση σε αγγελία."""

    # Το μοντέλο επιτρέπει κενό αρχείο για παλιές και χειροκίνητες αιτήσεις.
    # Η συγκεκριμένη φόρμα απαιτεί επισύναψη σε κάθε νέα υποβολή.
    resume = forms.FileField(
        required=True,
        # Ελέγχει την κατάληξη του ονόματος, όχι το περιεχόμενο του αρχείου.
        validators=[
            FileExtensionValidator(allowed_extensions=["pdf"]),
        ],
        # Καθοδηγεί τον επιλογέα αρχείων του browser προς αρχεία PDF.
        widget=forms.ClearableFileInput(attrs={"accept": ".pdf"}),
    )

    class Meta:
        model = Application

        # Ο χρήστης, η αγγελία και η ημερομηνία συμπληρώνονται στο view.
        fields = [
            "notes",
            "resume",
        ]


class ApplicationForm(forms.ModelForm):
    """Χρησιμοποιείται στη χειροκίνητη καταχώριση και επεξεργασία αιτήσεων."""

    class Meta:
        model = Application

        # Ο ιδιοκτήτης της αίτησης ορίζεται ή ελέγχεται στο αντίστοιχο view.
        fields = [
            "company",
            "position",
            "status",
            "application_date",
            "notes",
        ]

        # Το HTML input τύπου date εμφανίζει τον επιλογέα ημερομηνίας του browser.
        widgets = {
            "application_date": forms.DateInput(attrs={"type": "date"}),
        }