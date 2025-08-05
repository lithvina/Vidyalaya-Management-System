from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from application import views as application_views  # Import application views
from authentication.views import admin_dashboard
from django.contrib import admin 
# ✅ Ensure the home function is correctly imported or defined
from .views import home  

urlpatterns = [
    path("", home, name="home"),  # ✅ Keep only this home route
    path("admin/", admin.site.urls),
    path("grievances/", include("grievances.urls")),
    path("", include("application.urls")),
    path("generate_pdf/", application_views.generate_pdf, name="generate_pdf"),
    path('', include('authentication.urls')),# ✅ Authentication routes
    path("gallery/", include("gallery.urls")),
    path("dashboard/", admin_dashboard, name="dashboard"),  # ✅ Admin dashboard
    path("student_details/", include("student_details.urls")),
    path("question/", include("question.urls")),
    path("announcements/", include("announcements.urls")),
      path('', include('eventapp.urls')), 
]

# ✅ Serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)