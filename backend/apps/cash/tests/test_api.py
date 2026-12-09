import datetime

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.roles import CLIENTE, ensure_roles
from apps.booking.models import Appointment
from apps.catalog.models import Professional
from apps.clients.models import Client

from ..models import CashClosing, Expense, Payment


@pytest.fixture
def appointment(db):
    professional = Professional.objects.create(name="Marce")
    client = Client.objects.create(name="Ana", email="ana@example.com")
    return Appointment.objects.create(
        professional=professional,
        client=client,
        client_name="Ana",
        client_email="ana@example.com",
        date=timezone.localdate(),
        start_time=datetime.time(10, 0),
        end_time=datetime.time(11, 0),
        status="confirmed",
    )


@pytest.fixture
def client_user(db):
    ensure_roles()
    user = get_user_model().objects.create_user(
        username="clienta", password="pass12345"
    )
    user.groups.add(Group.objects.get(name=CLIENTE))
    return user


@pytest.mark.django_db
def test_staff_can_register_payment(staff_client, appointment):
    response = staff_client.post(
        "/api/v1/payments/",
        {
            "appointment": appointment.id,
            "amount": 45000,
            "method": "cash",
            "mark_completed": True,
        },
        format="json",
    )

    assert response.status_code == 201
    data = response.json()
    assert data["amount"] == 45000
    assert data["client_name"] == "Ana"

    appointment.refresh_from_db()
    assert appointment.status == "completed"


@pytest.mark.django_db
def test_client_cannot_register_payment(client_user):
    client = APIClient()
    client.force_authenticate(user=client_user)

    response = client.post(
        "/api/v1/payments/",
        {"amount": 45000, "method": "cash"},
        format="json",
    )

    assert response.status_code == 403


@pytest.mark.django_db
def test_daily_summary_groups_by_method(staff_client):
    today = timezone.localdate()
    Payment.objects.create(amount=30000, method="cash", paid_at=timezone.now())
    Payment.objects.create(amount=50000, method="card", paid_at=timezone.now())
    Payment.objects.create(amount=20000, method="cash", paid_at=timezone.now())

    response = staff_client.get(
        "/api/v1/payments/daily/",
        {"date": today.isoformat()},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 100000
    assert data["count"] == 3
    assert data["by_method"]["cash"] == 50000
    assert data["by_method"]["card"] == 50000
    assert data["by_method_count"]["cash"] == 2


@pytest.mark.django_db
def test_payments_require_staff():
    response = APIClient().get("/api/v1/payments/")

    assert response.status_code == 401


@pytest.mark.django_db
def test_staff_can_register_expense(staff_client):
    today = timezone.localdate()

    response = staff_client.post(
        "/api/v1/expenses/",
        {
            "category": "supplies",
            "amount": 63000,
            "description": "Tintes y guantes",
            "payment_method": "cash",
            "occurred_on": today.isoformat(),
        },
        format="json",
    )

    assert response.status_code == 201
    data = response.json()
    assert data["amount"] == 63000
    assert data["category_label"] == "Insumos y productos"
    assert data["payment_method_label"] == "Efectivo"
    assert data["created_by_name"] == "staff_test"


@pytest.mark.django_db
def test_expenses_require_staff(client_user):
    client = APIClient()
    client.force_authenticate(user=client_user)

    response = client.post(
        "/api/v1/expenses/",
        {"amount": 10000, "description": "Prueba"},
        format="json",
    )

    assert response.status_code == 403


@pytest.mark.django_db
def test_expenses_filter_by_date(staff_client):
    today = timezone.localdate()
    yesterday = today - datetime.timedelta(days=1)
    Expense.objects.create(
        amount=10000,
        description="Hoy",
        category="supplies",
        occurred_on=today,
    )
    Expense.objects.create(
        amount=20000,
        description="Ayer",
        category="transport",
        occurred_on=yesterday,
    )

    response = staff_client.get(
        "/api/v1/expenses/",
        {"date": today.isoformat()},
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["description"] == "Hoy"


@pytest.mark.django_db
def test_daily_summary_includes_expenses_and_net(staff_client):
    today = timezone.localdate()
    Payment.objects.create(amount=100000, method="cash", paid_at=timezone.now())
    Payment.objects.create(amount=50000, method="card", paid_at=timezone.now())
    Expense.objects.create(
        amount=30000,
        description="Insumos",
        category="supplies",
        payment_method="cash",
        occurred_on=today,
    )
    Expense.objects.create(
        amount=20000,
        description="Publicidad",
        category="marketing",
        payment_method="card",
        occurred_on=today,
    )

    response = staff_client.get(
        "/api/v1/payments/daily/",
        {"date": today.isoformat()},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 150000
    assert data["expenses_total"] == 50000
    assert data["expenses_by_category"]["supplies"] == 30000
    assert data["expenses_by_category"]["marketing"] == 20000
    assert data["cash_income"] == 100000
    assert data["cash_expenses"] == 30000
    assert data["expected_cash"] == 70000
    assert data["net"] == 100000


@pytest.mark.django_db
def test_cash_closing_snapshots_totals(staff_client):
    today = timezone.localdate()
    Payment.objects.create(amount=100000, method="cash", paid_at=timezone.now())
    Payment.objects.create(amount=50000, method="card", paid_at=timezone.now())
    Expense.objects.create(
        amount=30000,
        description="Insumos",
        category="supplies",
        payment_method="cash",
        occurred_on=today,
    )

    response = staff_client.post(
        "/api/v1/cash/closings/",
        {"counted_cash": 75000, "notes": "Cierre del día"},
        format="json",
    )

    assert response.status_code == 201
    data = response.json()
    assert data["date"] == today.isoformat()
    assert data["total_income"] == 150000
    assert data["cash_income"] == 100000
    assert data["total_expenses"] == 30000
    assert data["cash_expenses"] == 30000
    assert data["expected_cash"] == 70000
    assert data["counted_cash"] == 75000
    assert data["difference"] == 5000
    assert data["closed_by_name"] == "staff_test"

    # Un pago posterior no altera el cierre ya congelado.
    Payment.objects.create(amount=90000, method="cash", paid_at=timezone.now())
    closing = CashClosing.objects.get(date=today)
    assert closing.total_income == 150000
    assert closing.cash_income == 100000


@pytest.mark.django_db
def test_cash_closing_rejects_duplicate(staff_client):
    today = timezone.localdate()
    CashClosing.objects.create(date=today)

    response = staff_client.post(
        "/api/v1/cash/closings/",
        {"counted_cash": 0},
        format="json",
    )

    assert response.status_code == 400
    assert "ya está cerrada" in response.json()["detail"]


@pytest.mark.django_db
def test_cash_closing_rejects_future_date(staff_client):
    future = timezone.localdate() + datetime.timedelta(days=1)

    response = staff_client.post(
        "/api/v1/cash/closings/",
        {"date": future.isoformat(), "counted_cash": 0},
        format="json",
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_cash_closings_require_staff(client_user):
    client = APIClient()
    client.force_authenticate(user=client_user)

    response = client.get("/api/v1/cash/closings/")

    assert response.status_code == 403
