"""Views για τις αγγελίες, τις αιτήσεις και τη δημοσίευση από εταιρείες."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import ApplicationForm, JobApplicationForm, JobPostingForm
from .models import Application, Company, JobPosting


# Δημόσια προβολή και αναζήτηση αγγελιών.


def job_list(request):
    """Εμφανίζει τις αγγελίες με αναζήτηση τίτλου και φίλτρο τύπου θέσης."""

    jobs = JobPosting.objects.all()

    search = request.GET.get("search", "").strip()
    position_type = request.GET.get("position_type", "").strip()

    # Τα φίλτρα εφαρμόζονται στο ίδιο queryset και λειτουργούν συνδυαστικά.
    if search:
        jobs = jobs.filter(title__icontains=search)

    if position_type:
        jobs = jobs.filter(position_type=position_type)

    return render(
        request,
        "applications/job_list.html",
        {
            "jobs": jobs,
            "search": search,
            "selected_position_type": position_type,
        },
    )


def job_detail(request, pk):
    """Εμφανίζει μία αγγελία ή επιστρέφει 404 αν δεν υπάρχει."""

    job = get_object_or_404(JobPosting, pk=pk)

    return render(
        request,
        "applications/job_detail.html",
        {"job": job},
    )


# Δημοσίευση αγγελιών από λογαριασμούς εταιρειών.


@login_required(login_url="candidate_login")
def job_posting_create(request):
    """Επιτρέπει τη δημοσίευση αγγελίας σε χρήστη με συνδεδεμένη εταιρεία."""

    company = Company.objects.filter(user=request.user).first()

    if company is None:
        raise PermissionDenied

    if request.method == "POST":
        form = JobPostingForm(request.POST)

        if form.is_valid():
            # Συμπληρώνουμε την εταιρεία από τον λογαριασμό πριν την αποθήκευση.
            job_posting = form.save(commit=False)
            job_posting.company = company
            job_posting.save()

            return redirect("job_list")
    else:
        form = JobPostingForm()

    # Σε μη έγκυρο POST επιστρέφεται η συμπληρωμένη φόρμα με τα σφάλματά της.
    return render(
        request,
        "applications/job_posting_form.html",
        {"form": form},
    )


# Υποβολή αίτησης σε δημοσιευμένη αγγελία.


@login_required(login_url="candidate_login")
def job_application_create(request, pk):
    """Υποβάλλει αίτηση με βιογραφικό για τη συγκεκριμένη αγγελία."""

    job = get_object_or_404(JobPosting, pk=pk)

    # Οι λογαριασμοί εταιρειών δεν επιτρέπεται να υποβάλλουν αιτήσεις.
    if Company.objects.filter(user=request.user).exists():
        raise PermissionDenied

    already_applied = Application.objects.filter(
        user=request.user,
        job_posting=job,
    ).exists()

    # Ο έλεγχος γίνεται πριν από τη φόρμα, τόσο για GET όσο και για POST.
    if already_applied:
        messages.info(
            request,
            "Έχεις ήδη υποβάλει αίτηση σε αυτή την αγγελία.",
        )
        return redirect("job_detail", pk=job.pk)

    if request.method == "POST":
        # Τα αρχεία μεταφέρονται στο request.FILES, χωριστά από τα πεδία κειμένου.
        form = JobApplicationForm(request.POST, request.FILES)

        if form.is_valid():
            application = form.save(commit=False)

            # Διατηρούμε τα πεδία κειμένου που χρησιμοποιεί ο αρχικός tracker.
            application.company = job.company.name
            application.position = job.title

            # Η ημερομηνία, η αγγελία και ο χρήστης ορίζονται από το view.
            application.application_date = timezone.localdate()
            application.job_posting = job
            application.user = request.user
            application.save()

            return redirect("job_list")
    else:
        form = JobApplicationForm()

    return render(
        request,
        "applications/job_application_form.html",
        {
            "form": form,
            "job": job,
        },
    )


# Προσωπική λίστα και διαχείριση αιτήσεων.


@login_required(login_url="candidate_login")
def application_list(request):
    """Εμφανίζει τις αιτήσεις και τους μετρητές του συνδεδεμένου χρήστη."""

    applications = Application.objects.filter(
        user=request.user,
    ).order_by("-application_date")

    # Οι μετρητές αφορούν όλες τις αιτήσεις του χρήστη, πριν από τα φίλτρα.
    total_applications = applications.count()
    applied_count = applications.filter(status="applied").count()
    interview_count = applications.filter(status="interview").count()
    accepted_count = applications.filter(status="accepted").count()
    rejected_count = applications.filter(status="rejected").count()

    search = request.GET.get("search", "").strip()
    status = request.GET.get("status")

    if search:
        applications = applications.filter(company__icontains=search)

    if status:
        applications = applications.filter(status=status)

    return render(
        request,
        "applications/application_list.html",
        {
            "applications": applications,
            "total_applications": total_applications,
            "applied_count": applied_count,
            "interview_count": interview_count,
            "accepted_count": accepted_count,
            "rejected_count": rejected_count,
            "search": search,
            "selected_status": status,
        },
    )


@login_required(login_url="candidate_login")
def application_create(request):
    """Καταχωρίζει χειροκίνητα μία αίτηση στον προσωπικό tracker του χρήστη."""

    if request.method == "POST":
        form = ApplicationForm(request.POST)

        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.save()

            return redirect("application_list")
    else:
        form = ApplicationForm()

    return render(
        request,
        "applications/application_form.html",
        {"form": form},
    )


@login_required(login_url="candidate_login")
def application_update(request, pk):
    """Επεξεργάζεται αίτηση που ανήκει στον συνδεδεμένο χρήστη."""

    # Το φίλτρο χρήστη προστατεύει και την απευθείας πρόσβαση μέσω URL.
    application = get_object_or_404(
        Application,
        pk=pk,
        user=request.user,
    )

    if request.method == "POST":
        form = ApplicationForm(request.POST, instance=application)

        if form.is_valid():
            form.save()
            return redirect("application_list")
    else:
        form = ApplicationForm(instance=application)

    return render(
        request,
        "applications/application_update.html",
        {"form": form},
    )


@login_required(login_url="candidate_login")
def application_delete(request, pk):
    """Εμφανίζει επιβεβαίωση και διαγράφει αίτηση του συνδεδεμένου χρήστη."""

    application = get_object_or_404(
        Application,
        pk=pk,
        user=request.user,
    )

    # Η διαγραφή πραγματοποιείται μόνο μετά την υποβολή της επιβεβαίωσης.
    if request.method == "POST":
        application.delete()
        return redirect("application_list")

    return render(
        request,
        "applications/application_confirm_delete.html",
        {"application": application},
    )