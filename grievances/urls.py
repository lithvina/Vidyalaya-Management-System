from django.urls import path
from . import views  # ✅ Import views properly


urlpatterns = [
    path("", views.home, name="home"),  # Home Page
    path("submit/", views.submit_grievance, name="submit_grievance"),
    path("grievances/update_status/<int:grievance_id>/", views.update_grievance_status, name="update_grievance_status"),

    # ✅ Viewing grievances
    path("grievances/", views.view_grievances, name="view_grievances"),
     path("all/", views.get_all_grievances, name="get_all_grievances"),

  # ✅ Moved inside grievances
    path("grievances/<int:grievance_id>/", views.grievance_detail, name="grievance_detail"),
    path("grievances/delete/<int:grievance_id>/", views.delete_grievance, name="delete_grievance"),
]