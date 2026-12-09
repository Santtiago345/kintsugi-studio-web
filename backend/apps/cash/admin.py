from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin

from .models import CashClosing, Expense, Payment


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
        "amount",
        "payment_method",
        "created_by",
    )
    list_filter = ("category", "payment_method")
    date_hierarchy = "occurred_on"
    raw_id_fields = ("created_by",)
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
