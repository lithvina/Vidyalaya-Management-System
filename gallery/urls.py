from django.urls import path
from . import views
from django.urls import path
from .views import upload_image, view_gallery, delete_image

urlpatterns = [

    path('upload/', upload_image, name='upload_gallery'),  # Ensure this name matches
    path('', views.gallery_home, name='gallery_home'),
    path('delete/<int:image_id>/', delete_image, name='delete_image'),
    path('view/', views.view_gallery, name='view_gallery'),


]