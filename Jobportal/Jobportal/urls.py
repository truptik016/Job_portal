# Jobportal/urls.py
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView
from Jobs import views as job_views
from .import views # This imports views from your project's root, not 'jobs' app

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'), # View from project's views.py
    path('jobs/', include('Jobs.urls')), # This looks for 'Jobs/urls.py'
    path('services/', RedirectView.as_view(pattern_name='jobs:job_seeker_packs', permanent=True), name='services_page'), # View from project's views.py
    path('dashboard/', job_views.user_dashboard, name='dashboard'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)