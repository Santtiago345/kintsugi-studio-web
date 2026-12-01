"""URL configuration for the Kintsugi Studio API."""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include("apps.core.urls")),
    path("api/v1/", include("apps.accounts.urls")),
    path("api/v1/", include("apps.catalog.urls")),
    path("api/v1/", include("apps.clients.urls")),
    path("api/v1/", include("apps.booking.urls")),
    path("api/v1/", include("apps.inventory.urls")),
    path("api/v1/", include("apps.dashboard.urls")),
]
