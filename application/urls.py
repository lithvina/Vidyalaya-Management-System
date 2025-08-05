from django.urls import path
from . import views
from .views import (
    view_applications,
    manage_applications,
    edit_application,
    application_preview,
    export_filtered_applications_csv,
    export_all_applications_csv,
)

urlpatterns = [
    path('', views.home, name='home'),  # Home page
    path('application/', views.view_applications, name='view_applications'),  
    path('manage-applications/<int:application_id>/<str:status>/', views.manage_applications, name='manage_applications'),
    path('application/edit/<int:application_id>/', views.edit_application, name='edit_application'),
    path('application/<int:application_id>/preview/', views.application_preview, name='application_preview'),
    path('application/<int:application_id>/admin-preview/', views.admin_preview, name='admin_preview'),
    path('application-form/', views.application_form, name='application_form'),
    path('submit-form/', views.submit_form, name='submit_form'),
    path("preview/", views.preview_form, name="preview_form"),
    path("final-submit/", views.final_submit, name="final_submit"),
    path("generate_pdf/", views.generate_pdf, name="generate_pdf"),
    path('export/<str:status>/csv/', export_filtered_applications_csv, name='export_applications_csv'),
    path('export-applications/all/csv/', views.export_all_applications_csv, name='export_all_applications_csv'),
    path("delete-applications/", views.delete_applications, name="delete_applications"),

]