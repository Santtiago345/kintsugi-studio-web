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

from ..models import Payment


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
