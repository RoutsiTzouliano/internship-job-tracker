"""Μοντέλα εταιρειών, αγγελιών και αιτήσεων υποψηφίων."""

from django.conf import settings
from django.db import models


class Company(models.Model):
    """Εταιρεία που μπορεί να δημοσιεύει αγγελίες μέσω συνδεδεμένου χρήστη."""

    name = models.CharField(max_length=100)

    # Κάθε χρήστης μπορεί να συνδέεται με το πολύ μία εταιρεία.
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )

    def __str__(self):
        return self.name


class JobPosting(models.Model):
    """Αγγελία εργασίας ή πρακτικής άσκησης που ανήκει σε μία εταιρεία."""

    POSITION_TYPE_CHOICES = [
        ("internship", "Praktikh askhsh"),
        ("job", "thesh ergasias"),
    ]

    # Μία εταιρεία μπορεί να δημοσιεύει πολλές αγγελίες.
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
    )

    title = models.CharField(max_length=100)
    description = models.TextField()

    position_type = models.CharField(
        max_length=20,
        choices=POSITION_TYPE_CHOICES,
        default="job",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Application(models.Model):
    """Αίτηση σε αγγελία ή χειροκίνητη καταχώριση στον προσωπικό tracker."""

    STATUS_CHOICES = [
        ("applied", "Applied"),
        ("interview", "Interview"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
    ]

    # Τα πεδία κειμένου υποστηρίζουν και αιτήσεις εκτός της πλατφόρμας.
    company = models.CharField(max_length=50)
    position = models.CharField(max_length=50)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="applied",
    )

    application_date = models.DateField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # Μία αγγελία μπορεί να δέχεται πολλές αιτήσεις.
    # Η σύνδεση είναι προαιρετική για παλιές και χειροκίνητες καταχωρίσεις.
    job_posting = models.ForeignKey(
        "JobPosting",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )

    # Ένας χρήστης μπορεί να έχει πολλές αιτήσεις.
    # Το null=True διατηρεί συμβατές τις παλιές εγγραφές χωρίς ιδιοκτήτη.
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )

    # Το αρχείο αποθηκεύεται στο MEDIA_ROOT/resumes/.
    # Η υποχρεωτική επισύναψη και ο έλεγχος κατάληξης ορίζονται στη φόρμα.
    resume = models.FileField(
        upload_to="resumes/",
        blank=True,
    )

    def __str__(self):
        return f"{self.company},{self.position}"