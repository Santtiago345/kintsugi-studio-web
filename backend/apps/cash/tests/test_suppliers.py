import datetime

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.roles import CLIENTE, ensure_roles

from ..models import Payable, Supplier, SupplierPayment


@pytest.fixture
def supplier(db):
    return Supplier.objects.create(
        name="Distribuidora Bella",
        contact_name="Carolina",
        phone="3001234567",
        email="ventas@bella.example.com",
    )


@pytest.fixture
def payable(db, supplier):
    today = timezone.localdate()
    return Payable.objects.create(
        supplier=supplier,
        concept="Tintes y productos",
        invoice_number="FV-001",
        amount=100000,
        issue_date=today - datetime.timedelta(days=5),
        due_date=today + datetime.timedelta(days=5),
    )


@pytest.fixture
def client_user(db):
    ensure_roles()
    user = get_user_model().objects.create_user(
        username="clienta_finanzas",
        password="pass12345",
    )
    user.groups.add(Group.objects.get(name=CLIENTE))
    return user


@pytest.mark.django_db
def test_staff_can_create_and_list_suppliers(staff_client):
    response = staff_client.post(
        "/api/v1/suppliers/",
        {
            "name": "Distribuidora Bella",
            "document": "900123456",
            "contact_name": "Carolina",
            "phone": "3001234567",
            "email": "ventas@bella.example.com",
        },
        format="json",
    )

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Distribuidora Bella"
    assert data["is_active"] is True

    listing = staff_client.get("/api/v1/suppliers/")
    assert listing.status_code == 200
    assert len(listing.json()) == 1


@pytest.mark.django_db
def test_suppliers_require_staff(client_user):
    client = APIClient()
    client.force_authenticate(user=client_user)

    assert client.get("/api/v1/suppliers/").status_code == 403
    assert client.get("/api/v1/payables/").status_code == 403
    assert client.get("/api/v1/payables/summary/").status_code == 403
    assert client.get("/api/v1/supplier-payments/").status_code == 403
    assert APIClient().get("/api/v1/suppliers/").status_code == 401


@pytest.mark.django_db
def test_create_payable_validates_dates(staff_client, supplier):
    today = timezone.localdate()
    response = staff_client.post(
        "/api/v1/payables/",
        {
            "supplier": supplier.id,
            "concept": "Insumos",
            "amount": 80000,
            "issue_date": today.isoformat(),
            "due_date": (today - datetime.timedelta(days=1)).isoformat(),
        },
        format="json",
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_partial_and_full_supplier_payments(staff_client, payable):
    partial = staff_client.post(
        "/api/v1/supplier-payments/",
        {
            "payable": payable.id,
            "amount": 40000,
            "method": "transfer",
            "reference": "TRX-123",
        },
        format="json",
    )

    assert partial.status_code == 201
    payable.refresh_from_db()
    assert payable.paid_total == 40000
    assert payable.status == "partial"
    assert payable.balance == 60000

    overpay = staff_client.post(
        "/api/v1/supplier-payments/",
        {"payable": payable.id, "amount": 70000},
        format="json",
    )
    assert overpay.status_code == 400

    full = staff_client.post(
        "/api/v1/supplier-payments/",
        {"payable": payable.id, "amount": 60000, "method": "cash"},
        format="json",
    )
    assert full.status_code == 201
    payable.refresh_from_db()
    assert payable.paid_total == 100000
    assert payable.status == "paid"
    assert payable.balance == 0

    closed = staff_client.post(
        "/api/v1/supplier-payments/",
        {"payable": payable.id, "amount": 1000},
        format="json",
    )
    assert closed.status_code == 400


@pytest.mark.django_db
def test_payable_summary_and_overdue_filter(staff_client, supplier):
    today = timezone.localdate()
    overdue = Payable.objects.create(
        supplier=supplier,
        concept="Factura vencida",
        amount=100000,
        issue_date=today - datetime.timedelta(days=20),
        due_date=today - datetime.timedelta(days=2),
    )
    upcoming = Payable.objects.create(
        supplier=supplier,
        concept="Factura próxima",
        amount=50000,
        issue_date=today,
        due_date=today + datetime.timedelta(days=3),
    )
    SupplierPayment.objects.create(
        payable=overdue,
        amount=20000,
        method="transfer",
    )
    overdue.paid_total = 20000
    overdue.save(update_fields=["paid_total", "updated_at"])
    overdue.refresh_status()
    SupplierPayment.objects.create(
        payable=upcoming,
        amount=10000,
        method="card",
    )
    upcoming.paid_total = 10000
    upcoming.save(update_fields=["paid_total", "updated_at"])
    upcoming.refresh_status()

    response = staff_client.get("/api/v1/payables/summary/")

    assert response.status_code == 200
    data = response.json()
    assert data["pending_total"] == 120000
    assert data["pending_count"] == 2
    assert data["overdue_total"] == 80000
    assert data["overdue_count"] == 1
    assert data["due_soon_total"] == 40000
    assert data["paid_this_month"] == 30000
    assert data["supplier_count"] == 1

    overdue_list = staff_client.get("/api/v1/payables/", {"overdue": "true"})
    assert overdue_list.status_code == 200
    assert [item["concept"] for item in overdue_list.json()] == ["Factura vencida"]


@pytest.mark.django_db
def test_cash_summary_includes_supplier_payments(
    staff_client,
    supplier,
):
    today = timezone.localdate()
    payable = Payable.objects.create(
        supplier=supplier,
        concept="Compra del día",
        amount=100000,
        issue_date=today,
        due_date=today,
    )
    SupplierPayment.objects.create(
        payable=payable,
        amount=30000,
        method="cash",
        paid_at=timezone.now(),
    )
    SupplierPayment.objects.create(
        payable=payable,
        amount=20000,
        method="card",
        paid_at=timezone.now(),
    )

    response = staff_client.get(
        "/api/v1/payments/daily/",
        {"date": today.isoformat()},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["supplier_payments_total"] == 50000
    assert data["supplier_payment_count"] == 2
    assert data["cash_supplier_payments"] == 30000
    assert data["expenses_total"] == 50000
    assert data["expense_count"] == 2
    assert data["cash_expenses"] == 30000
    assert data["expected_cash"] == -30000
    assert data["net"] == -50000
