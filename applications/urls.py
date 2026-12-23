"""Διαδρομές για προσωπικές αιτήσεις και αγγελίες."""

from django.urls import path

from . import views


urlpatterns = [
    # Προσωπική λίστα και διαχείριση αιτήσεων.
    path("", views.application_list, name="application_list"),
    path("add/", views.application_create, name="application_create"),
    path(
        "update/<int:pk>/",
        views.application_update,
        name="application_update",
    ),
    path(
        "delete/<int:pk>/",
        views.application_delete,
        name="application_delete",
    ),

    # Προβολή, δημοσίευση και υποβολή αίτησης σε αγγελίες.
    path("jobs/", views.job_list, name="job_list"),
    path("jobs/create/", views.job_posting_create, name="job_posting_create"),
    path("jobs/<int:pk>/", views.job_detail, name="job_detail"),
    path(
        "jobs/<int:pk>/apply/",
        views.job_application_create,
        name="job_application_create",
    ),
]