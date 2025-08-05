from django.urls import path
from . import views
from .views import edit_announcement


urlpatterns = [
    path("", views.homepage, name="homepage"),
    path("admin/announcements/", views.admin_announcements, name="admin_announcements"),
    path("delete/<int:announcement_id>/", views.delete_announcement, name="delete_announcement"),
    path("", views.view_announcements, name="view_announcements"),  
    path("get-announcements/", views.get_announcements, name="get_announcements"),
    path('edit/<int:announcement_id>/', edit_announcement, name='edit_announcement'),

]