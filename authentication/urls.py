from django.urls import path
from .views import reset_password
from .views import custom_login, custom_logout, admin_dashboard, change_password, keep_alive

urlpatterns = [
    path("login/", custom_login, name="login"),
    path("logout/", custom_logout, name="logout"),
    path("dashboard/", admin_dashboard, name="admin_dashboard"),
    path("reset-password/", reset_password, name="reset_password"),
    path("change_password/", change_password, name="change_password"),
    path("keep-alive/", keep_alive, name="keep_alive"), 

]