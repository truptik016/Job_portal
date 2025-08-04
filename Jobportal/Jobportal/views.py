from django.shortcuts import render

# Create your views here.
from Jobs.models import Job
from django.utils import timezone
def home(request):
    featured_jobs = Job.objects.all().order_by('-posted_at')[:6]
    context = {
        'featured_jobs': featured_jobs,
        'now': timezone.now(),
    }
    return render(request, 'index.html', context)  # Render the home page template
def services_view(request):
    return render(request, 'services.html')