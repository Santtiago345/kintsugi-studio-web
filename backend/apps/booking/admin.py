from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin

from .models import Appointment, AppointmentItem


class AppointmentItemInline(admin.TabularInline):
    model = AppointmentItem
    extra = 0


@admin.register(Appointment)
class AppointmentAdmin(SimpleHistoryAdmin):
    list_display = (
        "client_name",
        "professional",
        "date",
        "start_time",
        "end_time",
        "status",
    )
    list_filter = ("professional", "status", "date")
    search_fields = ("client_name", "client_phone", "client_email")
    inlines = [AppointmentItemInline]
