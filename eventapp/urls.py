from django.urls import path
from . import views


urlpatterns = [
    path('', views.home3, name='home3'),
    path('admin-calendar/', views.admin_events, name='admin_calendar'),
    path('add-event/', views.add_event, name='add_event'),
    path('delete-event/<int:event_id>/', views.delete_event, name='delete_event'),
      
]