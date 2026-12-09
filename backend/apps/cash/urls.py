from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    CashClosingViewSet,
    CommissionAdjustmentViewSet,
    DailyCashSummaryView,
    ExpenseViewSet,
    PayableSummaryView,
    PayableViewSet,
    PaymentViewSet,
    SettlementPreviewView,
    SettlementViewSet,
    SupplierPaymentViewSet,
    SupplierViewSet,
)

app_name = "cash"

router = DefaultRouter()
router.register("payments", PaymentViewSet, basename="payment")
router.register("expenses", ExpenseViewSet, basename="expense")

cash_closing_list = CashClosingViewSet.as_view({"get": "list", "post": "create"})
cash_closing_detail = CashClosingViewSet.as_view({"get": "retrieve"})

adjustment_list = CommissionAdjustmentViewSet.as_view(
    {"get": "list", "post": "create"}
)
adjustment_detail = CommissionAdjustmentViewSet.as_view(
    {"get": "retrieve", "delete": "destroy"}
)

settlement_list = SettlementViewSet.as_view({"get": "list", "post": "create"})
settlement_detail = SettlementViewSet.as_view({"get": "retrieve"})
settlement_pay = SettlementViewSet.as_view({"post": "pay"})

supplier_list = SupplierViewSet.as_view({"get": "list", "post": "create"})
supplier_detail = SupplierViewSet.as_view(
    {"get": "retrieve", "put": "update", "patch": "partial_update"}
)

payable_list = PayableViewSet.as_view({"get": "list", "post": "create"})
payable_detail = PayableViewSet.as_view(
    {"get": "retrieve", "put": "update", "patch": "partial_update"}
)

supplier_payment_list = SupplierPaymentViewSet.as_view(
    {"get": "list", "post": "create"}
)
supplier_payment_detail = SupplierPaymentViewSet.as_view({"get": "retrieve"})

urlpatterns = [
    path("payments/daily/", DailyCashSummaryView.as_view(), name="daily"),
    path("cash/closings/", cash_closing_list, name="closing-list"),
    path("cash/closings/<int:pk>/", cash_closing_detail, name="closing-detail"),
    path(
        "commissions/adjustments/",
        adjustment_list,
        name="commission-adjustment-list",
    ),
    path(
        "commissions/adjustments/<int:pk>/",
        adjustment_detail,
        name="commission-adjustment-detail",
    ),
    path(
        "commissions/settlements/preview/",
        SettlementPreviewView.as_view(),
        name="settlement-preview",
    ),
    path("commissions/settlements/", settlement_list, name="settlement-list"),
    path(
        "commissions/settlements/<int:pk>/",
        settlement_detail,
        name="settlement-detail",
    ),
    path(
        "commissions/settlements/<int:pk>/pay/",
        settlement_pay,
        name="settlement-pay",
    ),
    path("suppliers/", supplier_list, name="supplier-list"),
    path("suppliers/<int:pk>/", supplier_detail, name="supplier-detail"),
    path("payables/summary/", PayableSummaryView.as_view(), name="payable-summary"),
    path("payables/", payable_list, name="payable-list"),
    path("payables/<int:pk>/", payable_detail, name="payable-detail"),
    path(
        "supplier-payments/",
        supplier_payment_list,
        name="supplier-payment-list",
    ),
    path(
        "supplier-payments/<int:pk>/",
        supplier_payment_detail,
        name="supplier-payment-detail",
    ),
    *router.urls,
]
