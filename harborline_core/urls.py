
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from assets.views import home, category_list, asset_detail


urlpatterns = [
    path("admin/", admin.site.urls),

    path("", home, name="home"),

    path("accounts/", include("accounts.urls")),

    path(
        "category/<slug:slug>/",
        category_list,
        name="category",
    ),

    path(
        "listing/<int:pk>/",
        asset_detail,
        name="asset_detail",
    ),
]


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )
