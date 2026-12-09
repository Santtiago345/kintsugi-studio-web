import datetime

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.booking.models import Appointment, AppointmentItem
from apps.catalog.models import Professional, Service, ServiceCategory

from ..models import CommissionAdjustment, Expense, Settlement


@pytest.fixture
def professional(db):
    return Professional.objects.create(
        name="Nico",
        commission_rate=55,
        transport_daily_rate=7100,
    )


@pytest.fixture
def service(db):
    category = ServiceCategory.objects.create(name="Cabello", slug="cabello")
    return Service.objects.create(
        name="Corte",
        category=category,
        price=100000,
        duration_min=60,
    )


def make_appointment(professional, service, day, price, status="completed"):
    appointment = Appointment.objects.create(
        professional=professional,
        client_name="Ana",
        date=day,
        start_time=datetime.time(10, 0),
        end_time=datetime.time(11, 0),
        status=status,
    )
    AppointmentItem.objects.create(
        appointment=appointment,
        service=service,
        price=price,
        duration_min=60,
    )
    return appointment


@pytest.mark.django_db
def test_preview_computes_sales_commission_and_transport(
    staff_client,
    professional,
    service,
):
    make_appointment(professional, service, datetime.date(2026, 12, 7), 100000)
    make_appointment(professional, service, datetime.date(2026, 12, 8), 50000)
    make_appointment(
        professional,
        service,
        datetime.date(2026, 12, 9),
        999999,
        status="cancelled",
    )

    response = staff_client.get(
        "/api/v1/commissions/settlements/preview/",
        {"week_start": "2026-12-07"},
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    item = data[0]
    assert item["professional_name"] == "Nico"
    assert item["sales_total"] == 150000
    assert item["commission_rate"] == 55
    assert item["commission_amount"] == 82500
    assert item["transport_days"] == 2
    assert item["transport_total"] == 14200
    assert item["net_total"] == 96700
    assert item["settlement_id"] is None


@pytest.mark.django_db
def test_preview_deducts_adjustments_and_supply_expenses(
    staff_client,
    professional,
    service,
):
    make_appointment(professional, service, datetime.date(2026, 12, 7), 150000)
    CommissionAdjustment.objects.create(
        professional=professional,
        date=datetime.date(2026, 12, 7),
        kind="advance",
        amount=30000,
        concept="Almuerzo",
    )
    CommissionAdjustment.objects.create(
        professional=professional,
        date=datetime.date(2026, 12, 8),
        kind="bonus",
        amount=5000,
        concept="Meta",
    )
    CommissionAdjustment.objects.create(
        professional=professional,
        date=datetime.date(2026, 12, 8),
        kind="deduction",
        amount=2000,
        concept="Consumo",
    )
    Expense.objects.create(
        professional=professional,
        occurred_on=datetime.date(2026, 12, 8),
        category="supplies",
        amount=10000,
        description="Tintes",
    )
    Expense.objects.create(
        occurred_on=datetime.date(2026, 12, 8),
        category="supplies",
        amount=40000,
        description="Insumos generales",
    )

    response = staff_client.get(
        "/api/v1/commissions/settlements/preview/",
        {"week_start": "2026-12-07", "professional": professional.id},
    )

    assert response.status_code == 200
    item = response.json()[0]
    assert item["sales_total"] == 150000
    assert item["commission_amount"] == 82500
    assert item["advances_total"] == 30000
    assert item["bonuses_total"] == 5000
    assert item["deductions_total"] == 2000
    assert item["supply_expenses_total"] == 10000
    assert item["net_total"] == 82500 + 5000 + 7100 - 30000 - 2000 - 10000


@pytest.mark.django_db
def test_create_settlement_snapshots_and_rejects_duplicate(
    staff_client,
    professional,
    service,
):
    make_appointment(professional, service, datetime.date(2026, 12, 7), 100000)

    response = staff_client.post(
        "/api/v1/commissions/settlements/",
        {"professional": professional.id, "week_start": "2026-12-07"},
        format="json",
    )

    assert response.status_code == 201
    data = response.json()
    assert data["week_start"] == "2026-12-07"
    assert data["week_end"] == "2026-12-13"
    assert data["sales_total"] == 100000
    assert data["commission_amount"] == 55000
    assert data["transport_days"] == 1
    assert data["transport_total"] == 7100
    assert data["net_total"] == 62100
    assert data["status"] == "draft"

    # Un cierre posterior no altera la liquidación ya guardada.
    make_appointment(professional, service, datetime.date(2026, 12, 8), 900000)
    settlement = Settlement.objects.get(id=data["id"])
    assert settlement.sales_total == 100000

    duplicate = staff_client.post(
        "/api/v1/commissions/settlements/",
        {"professional": professional.id, "week_start": "2026-12-09"},
        format="json",
    )
    assert duplicate.status_code == 400


@pytest.mark.django_db
def test_create_settlement_allows_rate_and_transport_override(
    staff_client,
    professional,
    service,
):
    make_appointment(professional, service, datetime.date(2026, 12, 7), 100000)

    response = staff_client.post(
        "/api/v1/commissions/settlements/",
        {
            "professional": professional.id,
            "week_start": "2026-12-07",
            "commission_rate": 60,
            "transport_days": 0,
        },
        format="json",
    )

    assert response.status_code == 201
    data = response.json()
    assert data["commission_rate"] == 60
    assert data["commission_amount"] == 60000
    assert data["transport_days"] == 0
    assert data["transport_total"] == 0
    assert data["net_total"] == 60000


@pytest.mark.django_db
def test_mark_settlement_as_paid(staff_client, professional):
    settlement = Settlement.objects.create(
        professional=professional,
        week_start=datetime.date(2026, 12, 7),
        week_end=datetime.date(2026, 12, 13),
        net_total=50000,
    )

    response = staff_client.post(
        f"/api/v1/commissions/settlements/{settlement.id}/pay/",
    )

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "paid"
    assert data["paid_at"] is not None

    again = staff_client.post(
        f"/api/v1/commissions/settlements/{settlement.id}/pay/",
    )
    assert again.status_code == 400


@pytest.mark.django_db
def test_settlement_rejects_future_week(staff_client, professional):
    future = timezone.localdate() + datetime.timedelta(days=14)

    response = staff_client.post(
        "/api/v1/commissions/settlements/",
        {"professional": professional.id, "week_start": future.isoformat()},
        format="json",
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_commission_endpoints_require_staff(professional):
    client = APIClient()

    assert client.get("/api/v1/commissions/settlements/preview/").status_code == 401
    assert client.get("/api/v1/commissions/settlements/").status_code == 401
    assert client.get("/api/v1/commissions/adjustments/").status_code == 401


@pytest.mark.django_db
def test_staff_can_register_adjustment(staff_client, professional):
    response = staff_client.post(
        "/api/v1/commissions/adjustments/",
        {
            "professional": professional.id,
            "date": "2026-12-08",
            "kind": "advance",
            "amount": 25000,
            "concept": "Avance semanal",
        },
        format="json",
    )

    assert response.status_code == 201
    data = response.json()
    assert data["professional_name"] == "Nico"
    assert data["kind_label"] == "Anticipo"
    assert data["created_by_name"] == "staff_test"
