from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import DailyCashSummaryView, PaymentViewSet

app_name = "cash"

router = DefaultRouter()
router.register("payments", PaymentViewSet, basename="payment")

urlpatterns = [
    path("payments/daily/", DailyCashSummaryView.as_view(), name="daily"),
    *router.urls,
]
