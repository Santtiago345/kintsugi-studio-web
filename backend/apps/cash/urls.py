from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    CashClosingViewSet,
    DailyCashSummaryView,
    ExpenseViewSet,
    PaymentViewSet,
)

app_name = "cash"

router = DefaultRouter()
router.register("payments", PaymentViewSet, basename="payment")
router.register("expenses", ExpenseViewSet, basename="expense")

cash_closing_list = CashClosingViewSet.as_view({"get": "list", "post": "create"})
cash_closing_detail = CashClosingViewSet.as_view({"get": "retrieve"})

urlpatterns = [
    path("payments/daily/", DailyCashSummaryView.as_view(), name="daily"),
    path("cash/closings/", cash_closing_list, name="closing-list"),
    path("cash/closings/<int:pk>/", cash_closing_detail, name="closing-detail"),
    *router.urls,
]
