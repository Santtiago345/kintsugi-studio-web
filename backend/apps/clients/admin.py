from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin

from .models import Client


@admin.register(Client)
class ClientAdmin(SimpleHistoryAdmin):
    list_display = ("name", "phone", "email", "document", "user", "is_active")
    list_filter = ("is_active",)
    raw_id_fields = ("user",)
    search_fields = ("name", "phone", "phone_normalized", "email", "email_normalized", "document")
