from django.urls import path

from .views import DailySummaryView

app_name = "dashboard"

urlpatterns = [
    path("dashboard/daily/", DailySummaryView.as_view(), name="daily"),
]
