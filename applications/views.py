from django.core.checks import messages
from django.shortcuts import render,redirect,get_object_or_404
from .models import Application, JobPosting, Company
from .forms import ApplicationForm, JobPostingForm, JobApplicationForm
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.utils import timezone 
from django.contrib import messages


@login_required(login_url="candidate_login")
def application_list(request):

    applications=Application.objects.filter(user=request.user).order_by("-application_date")
    total_applications = applications.count()
    applied_count = applications.filter(status="applied").count()
    interview_count = applications.filter(status="interview").count()
    accepted_count = applications.filter(status="accepted").count()
    rejected_count = applications.filter(status="rejected").count()

    ## φίλτρα, searchbar (λειτουργούν  συνδιαστικα η και ανεξαρτητα μεταξυ τους  )
    search = request.GET.get("search","").strip()
    status = request.GET.get("status")

    if search:
        applications = applications.filter(company__icontains=search)

    if status:
        applications = applications.filter(status=status)


    return render(
        request,
        "applications/application_list.html",
        {
            "applications": applications , 
            "total_applications": total_applications,
            "applied_count":applied_count,
            "interview_count":interview_count,
            "accepted_count":accepted_count,
            "rejected_count":rejected_count,
            "search": search,
            "selected_status": status, 
        }
        )

@login_required(login_url="candidate_login")
def application_create(request):
    if request.method == "POST":
        form=ApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user            
            application.save()

            return redirect("application_list")
        else: print(form.errors)
    else :
        form=ApplicationForm()  
    return render(request,"applications/application_form.html",{"form":form})

@login_required(login_url="candidate_login")
def application_update(request,pk):
    application = get_object_or_404(
        Application,
        pk=pk,
        user=request.user,
)

    if request.method== "POST":
        form=ApplicationForm(request.POST,instance=application)
        if form.is_valid():
            form.save()
            return redirect("application_list")
    else:
        form=ApplicationForm(instance=application)
    return render(request,"applications/application_update.html",{"form":form})

@login_required(login_url="candidate_login")
def application_delete(request,pk):
    application = get_object_or_404(
        Application,
        pk=pk,
        user=request.user,
)

    if request.method == "POST":
        application.delete()
        return redirect("application_list")
    
    return render(
    request,
    "applications/application_confirm_delete.html",
    {"application": application})

def job_list(request):
    jobs = JobPosting.objects.all()


    position_type = request.GET.get("position_type", "").strip()
    search = request.GET.get("search", "").strip()
    
    if search:
        jobs = jobs.filter(title__icontains=search)
    
    if position_type:
        jobs = jobs.filter(position_type=position_type)

    return render(
        request,
        "applications/job_list.html",
        {"jobs": jobs, "search": search, "selected_position_type": position_type}
    )
@login_required(login_url="candidate_login")
def job_posting_create(request):
    company = Company.objects.filter(user=request.user).first()

    if company is None:
        raise PermissionDenied

    if request.method == "POST":
        form = JobPostingForm(request.POST)

        if form.is_valid():
            job_posting = form.save(commit=False)
            job_posting.company = company
            job_posting.save()
            return redirect("job_list")
    else:
        form = JobPostingForm()

    return render(request, "applications/job_posting_form.html", {"form": form})

def job_detail(request, pk):
    job = get_object_or_404(JobPosting, pk=pk)
    return render(request, "applications/job_detail.html", {"job": job})

@login_required(login_url="candidate_login")
def job_application_create(request, pk):
    job = get_object_or_404(JobPosting, pk=pk)

    if Company.objects.filter(user=request.user).exists():
        raise PermissionDenied
    
    already_applied = Application.objects.filter(
    user=request.user,
    job_posting=job,
    ).exists()

    if already_applied:
        messages.info(request, "Έχεις ήδη υποβάλει αίτηση σε αυτή την αγγελία.")
        return redirect("job_detail", pk=job.pk)

    if request.method == "POST":
        form = JobApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)

            application.company = job.company.name
            application.position = job.title
            application.application_date = timezone.localdate()
            application.job_posting = job
            application.user = request.user

            application.save()
            return redirect("job_list")
    else:
        form = JobApplicationForm()

    return render(request, "applications/job_application_form.html", {"form": form, "job": job})

