import pytest

from ..models import Product, StockMovement, StockMovementType
from ..services import InsufficientStockError, apply_movement


@pytest.fixture
def product(db):
    return Product.objects.create(name="Acetona", sku="ACE-01", cost=5000, price=9000, stock=10)


@pytest.mark.django_db
def test_in_movement_adds_stock(product):
    apply_movement(product=product, movement_type=StockMovementType.IN, quantity=5)

    product.refresh_from_db()
    assert product.stock == 15
    assert StockMovement.objects.count() == 1


@pytest.mark.django_db
def test_out_movement_subtracts_stock(product):
    apply_movement(product=product, movement_type=StockMovementType.OUT, quantity=3)

    product.refresh_from_db()
    assert product.stock == 7


@pytest.mark.django_db
def test_out_movement_insufficient_stock(product):
    with pytest.raises(InsufficientStockError):
        apply_movement(product=product, movement_type=StockMovementType.OUT, quantity=11)

    product.refresh_from_db()
    assert product.stock == 10


@pytest.mark.django_db
def test_adjustment_sets_stock(product):
    apply_movement(product=product, movement_type=StockMovementType.ADJUSTMENT, quantity=4)

    product.refresh_from_db()
    assert product.stock == 4


@pytest.mark.django_db
def test_product_str(product):
    assert str(product) == "Acetona"
