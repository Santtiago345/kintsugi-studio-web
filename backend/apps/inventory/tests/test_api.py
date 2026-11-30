import pytest
from rest_framework.test import APIClient

from ..models import Product


@pytest.mark.django_db
def test_create_product():
    response = APIClient().post(
        "/api/v1/products/",
        {"name": "Acetona", "sku": "ACE-01", "cost": 5000, "price": 9000},
        format="json",
    )

    assert response.status_code == 201
    assert response.json()["stock"] == 0


@pytest.mark.django_db
def test_create_movement_updates_stock():
    product = Product.objects.create(name="Acetona", sku="ACE-01", stock=10)

    response = APIClient().post(
        "/api/v1/movements/",
        {"product": product.id, "movement_type": "out", "quantity": 4},
        format="json",
    )

    assert response.status_code == 201
    assert response.json()["movement_type_label"] == "Salida"

    product.refresh_from_db()
    assert product.stock == 6


@pytest.mark.django_db
def test_create_movement_insufficient_stock_returns_400():
    product = Product.objects.create(name="Acetona", sku="ACE-01", stock=2)

    response = APIClient().post(
        "/api/v1/movements/",
        {"product": product.id, "movement_type": "out", "quantity": 5},
        format="json",
    )

    assert response.status_code == 400
    product.refresh_from_db()
    assert product.stock == 2


@pytest.mark.django_db
def test_list_movements_filtered_by_product():
    a = Product.objects.create(name="Acetona", sku="ACE-01")
    b = Product.objects.create(name="Tinte", sku="TIN-01")
    APIClient().post(
        "/api/v1/movements/",
        {"product": a.id, "movement_type": "in", "quantity": 3},
        format="json",
    )
    APIClient().post(
        "/api/v1/movements/",
        {"product": b.id, "movement_type": "in", "quantity": 1},
        format="json",
    )

    response = APIClient().get("/api/v1/movements/", {"product": a.id})

    assert response.status_code == 200
    assert len(response.json()) == 1
