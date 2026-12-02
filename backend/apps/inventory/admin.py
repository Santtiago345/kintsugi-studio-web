from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin

from .models import Product, StockMovement


class StockMovementInline(admin.TabularInline):
    model = StockMovement
    extra = 0
    readonly_fields = ("movement_type", "quantity", "notes", "created_at")


@admin.register(Product)
class ProductAdmin(SimpleHistoryAdmin):
    list_display = ("name", "sku", "unit", "cost", "price", "stock", "minimum_stock", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "sku")
    list_editable = ("stock", "minimum_stock", "is_active")
    inlines = [StockMovementInline]


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ("product", "movement_type", "quantity", "notes", "created_at")
    list_filter = ("movement_type", "product")
