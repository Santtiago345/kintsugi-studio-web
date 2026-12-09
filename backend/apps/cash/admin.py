from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin

from .models import (
    CashClosing,
    CommissionAdjustment,
    Expense,
    Payment,
    Settlement,
)


@admin.register(Payment)
class PaymentAdmin(SimpleHistoryAdmin):
    list_display = ("paid_at", "client", "amount", "method", "appointment", "created_by")
    list_filter = ("method",)
    date_hierarchy = "paid_at"
    raw_id_fields = ("appointment", "client", "created_by")
    search_fields = ("client__name", "notes")


@admin.register(Expense)
class ExpenseAdmin(SimpleHistoryAdmin):
    list_display = (
        "occurred_on",
        "category",
        "description",
        "professional",
        "amount",
        "payment_method",
        "created_by",
    )
    list_filter = ("category", "payment_method", "professional")
    date_hierarchy = "occurred_on"
    raw_id_fields = ("professional", "created_by")
    search_fields = ("description", "notes")


@admin.register(CashClosing)
class CashClosingAdmin(SimpleHistoryAdmin):
    list_display = (
        "date",
        "total_income",
        "total_expenses",
        "expected_cash",
        "counted_cash",
        "difference",
        "closed_by",
    )
    date_hierarchy = "date"
    raw_id_fields = ("closed_by",)
    search_fields = ("notes",)


@admin.register(CommissionAdjustment)
class CommissionAdjustmentAdmin(SimpleHistoryAdmin):
    list_display = (
        "date",
        "professional",
        "kind",
        "amount",
        "concept",
        "created_by",
    )
    list_filter = ("kind", "professional")
    date_hierarchy = "date"
    raw_id_fields = ("professional", "created_by")
    search_fields = ("concept", "notes")


@admin.register(Settlement)
class SettlementAdmin(SimpleHistoryAdmin):
    list_display = (
        "week_start",
        "week_end",
        "professional",
        "sales_total",
        "commission_amount",
        "transport_total",
        "net_total",
        "status",
    )
    list_filter = ("status", "professional")
    date_hierarchy = "week_start"
    raw_id_fields = ("professional", "created_by")
    search_fields = ("notes",)
