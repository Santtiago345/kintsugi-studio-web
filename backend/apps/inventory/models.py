from django.db import models
from simple_history.models import HistoricalRecords

from apps.catalog.models import TimeStampedModel


class Product(TimeStampedModel):
    name = models.CharField(max_length=160)
    sku = models.CharField(max_length=60, blank=True, unique=True, db_index=True)
    unit = models.CharField(max_length=30, default="unidad")
    cost = models.PositiveIntegerField(default=0, help_text="Costo por unidad en COP.")
    price = models.PositiveIntegerField(default=0, help_text="Precio de venta en COP.")
    stock = models.IntegerField(default=0, help_text="Existencia actual.")
    minimum_stock = models.PositiveIntegerField(
        default=0,
        help_text="Nivel mínimo para reabastecer.",
    )
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"
        ordering = ["name"]

    def __str__(self):
        return self.name


class StockMovementType(models.TextChoices):
    IN = "in", "Entrada"
    OUT = "out", "Salida"
    ADJUSTMENT = "adjustment", "Ajuste"


class StockMovement(TimeStampedModel):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="movements",
    )
    movement_type = models.CharField(
        max_length=10,
        choices=StockMovementType.choices,
    )
    quantity = models.PositiveIntegerField()
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = "Movimiento de inventario"
        verbose_name_plural = "Movimientos de inventario"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.product} · {self.get_movement_type_display()} {self.quantity}"
