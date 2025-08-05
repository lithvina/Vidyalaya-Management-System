from django.urls import path
from . import views

urlpatterns = [
    path('', views.student_home, name='student_home'),
    path('upload/', views.upload_details, name='upload_details'),
    path('view-details/', views.view_details, name='view_details'),
     path('edit/<int:record_id>/', views.edit_record, name='edit_record'),  # Correct pattern
    path('delete/<int:record_id>/', views.delete_record, name='delete_record'),
    path('view_document/<int:pk>/<str:doc_type>/', views.view_document, name='view_document'),

]