from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from assets.views import home

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
]

# This allows Django to serve uploaded images during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)