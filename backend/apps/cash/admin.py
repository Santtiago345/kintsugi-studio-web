from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin

from .models import Payment


@admin.register(Payment)
class PaymentAdmin(SimpleHistoryAdmin):
    list_display = ("paid_at", "client", "amount", "method", "appointment", "created_by")
    list_filter = ("method",)
    date_hierarchy = "paid_at"
    raw_id_fields = ("appointment", "client", "created_by")
    search_fields = ("client__name", "notes")
