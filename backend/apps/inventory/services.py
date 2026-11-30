"""Aplicación de movimientos de inventario sobre el stock de productos."""

from django.db import transaction

from .models import Product, StockMovement, StockMovementType


class InsufficientStockError(Exception):
    """No hay stock suficiente para registrar una salida."""


@transaction.atomic
def apply_movement(*, product, movement_type, quantity, notes=""):
    """Crea un movimiento y actualiza el stock de forma consistente."""
    product = Product.objects.select_for_update().get(pk=product.pk)

    if movement_type == StockMovementType.IN:
        product.stock += quantity
    elif movement_type == StockMovementType.OUT:
        if product.stock < quantity:
            raise InsufficientStockError(
                f"Stock insuficiente: {product.name} tiene {product.stock} y se intentan retirar {quantity}."
            )
        product.stock -= quantity
    elif movement_type == StockMovementType.ADJUSTMENT:
        product.stock = quantity

    product.save(update_fields=["stock", "updated_at"])

    return StockMovement.objects.create(
        product=product,
        movement_type=movement_type,
        quantity=quantity,
        notes=notes,
    )
