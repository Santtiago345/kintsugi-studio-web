from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin

from .models import (
    Professional,
    ProfessionalService,
    Schedule,
    ScheduleException,
    Service,
    ServiceCategory,
)


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "order")
    prepopulated_fields = {"slug": ("name",)}
    ordering = ("order", "name")


@admin.register(Service)
class ServiceAdmin(SimpleHistoryAdmin):
    list_display = ("name", "category", "price_type", "price", "duration_min", "duration_max", "is_active")
    list_filter = ("category", "price_type", "is_active")
    search_fields = ("name", "notes")
    list_editable = ("price", "duration_min", "is_active")


@admin.register(Professional)
class ProfessionalAdmin(SimpleHistoryAdmin):
    list_display = (
        "name",
        "role",
        "commission_rate",
        "transport_daily_rate",
        "color",
        "user",
        "is_active",
    )
    list_editable = ("commission_rate", "transport_daily_rate", "color", "is_active")
    raw_id_fields = ("user",)
    search_fields = ("name", "role")


@admin.register(ProfessionalService)
class ProfessionalServiceAdmin(admin.ModelAdmin):
    list_display = ("professional", "service", "service_category")
    list_filter = ("professional",)
    search_fields = ("service__name",)

    @admin.display(description="Categoría")
    def service_category(self, obj):
        return obj.service.category.name


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ("professional", "weekday_display", "start_time", "end_time")
    list_filter = ("professional", "weekday")

    @admin.display(description="Día")
    def weekday_display(self, obj):
        return obj.get_weekday_display()


@admin.register(ScheduleException)
class ScheduleExceptionAdmin(admin.ModelAdmin):
    list_display = ("professional", "date", "reason", "start_time", "end_time")
    list_filter = ("professional", "reason")
