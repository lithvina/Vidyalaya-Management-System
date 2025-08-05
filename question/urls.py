from django.urls import path
from question import views

from .views import dashboard


urlpatterns = [
    path("", views.question_home, name="question_home"),  # ✅ Avoids conflicts

    path('dashboard/', views.dashboard, name='dashboard'),
    path('view-papers/', views.view_papers, name='view_papers'),
    path('upload-paper/', views.upload_paper, name='upload_paper'),
    path('delete-paper/<int:paper_id>/', views.delete_paper, name='delete_paper'),
    path('edit/<int:paper_id>/', views.edit_paper, name='edit_paper'),

]