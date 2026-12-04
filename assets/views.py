from django.shortcuts import render
from .models import Asset

def home(request):
    # Fetch featured properties from the database
    featured_properties = Asset.objects.filter(is_featured=True).order_by('-created_at')[:3]
    
    return render(request, 'home.html', {'featured_properties': featured_properties})