"""URL configuration for the Kintsugi Studio API."""

from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

# Aplica 2FA (OTP) al admin antes de exponer sus URLs.
import config.admin  # noqa: F401,E402

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/v1/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path(
        "api/v1/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),
    path("api/v1/", include("apps.core.urls")),
    path("api/v1/", include("apps.accounts.urls")),
    path("api/v1/", include("apps.catalog.urls")),
    path("api/v1/", include("apps.clients.urls")),
    path("api/v1/", include("apps.booking.urls")),
    path("api/v1/", include("apps.cash.urls")),
    path("api/v1/", include("apps.crm.urls")),
    path("api/v1/", include("apps.inventory.urls")),
    path("api/v1/", include("apps.dashboard.urls")),
]
