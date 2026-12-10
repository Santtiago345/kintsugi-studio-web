import datetime

import pytest
from rest_framework.test import APIClient

from apps.booking.models import Appointment, AppointmentItem
from apps.catalog.models import (
    Professional,
    ProfessionalService,
    Service,
    ServiceCategory,
)


@pytest.fixture
def catalog(db):
    hair = ServiceCategory.objects.create(name="Cabello", slug="cabello", order=1)
    nails = ServiceCategory.objects.create(name="Manicura", slug="manicura", order=2)

    Service.objects.create(
        name="Balayage", category=hair, price_type="from", price=270000, duration_min=300, duration_max=420
    )
    Service.objects.create(
        name="Semipermanente", category=nails, price_type="from", price=45000, duration_min=100
    )
    Service.objects.create(name="Servicio inactivo", category=nails, price_type="fixed", price=1, is_active=False)

    Professional.objects.create(name="Nico", is_active=True)
    Professional.objects.create(name="Eliana", is_active=False)

    return hair, nails


@pytest.mark.django_db
def test_list_services_excludes_inactive(catalog):
    response = APIClient().get("/api/v1/services/")

    assert response.status_code == 200
    names = [item["name"] for item in response.json()]
    assert "Balayage" in names
    assert "Semipermanente" in names
    assert "Servicio inactivo" not in names


@pytest.mark.django_db
def test_filter_services_by_category(catalog):
    response = APIClient().get("/api/v1/services/", {"category__slug": "manicura"})

    assert response.status_code == 200
    assert [item["name"] for item in response.json()] == ["Semipermanente"]


@pytest.mark.django_db
def test_list_categories(catalog):
    response = APIClient().get("/api/v1/categories/")

    assert response.status_code == 200
    assert [item["slug"] for item in response.json()] == ["cabello", "manicura"]


@pytest.mark.django_db
def test_list_professionals_excludes_inactive(catalog):
    response = APIClient().get("/api/v1/professionals/")

    assert response.status_code == 200
    assert [item["name"] for item in response.json()] == ["Nico"]


@pytest.mark.django_db
def test_service_professionals_action(catalog):
    hair, _ = catalog
    balayage = Service.objects.get(name="Balayage")
    nico = Professional.objects.get(name="Nico")
    ProfessionalService.objects.create(professional=nico, service=balayage)

    response = APIClient().get(f"/api/v1/services/{balayage.id}/professionals/")

    assert response.status_code == 200
    assert [item["name"] for item in response.json()] == ["Nico"]


@pytest.mark.django_db
def test_services_expose_non_cancelled_booking_popularity(catalog):
    balayage = Service.objects.get(name="Balayage")
    semipermanente = Service.objects.get(name="Semipermanente")
    nico = Professional.objects.get(name="Nico")
    day = datetime.date(2026, 12, 1)

    for index, service in enumerate((balayage, balayage, semipermanente)):
        appointment = Appointment.objects.create(
            professional=nico,
            date=day,
            start_time=datetime.time(9 + index, 0),
            end_time=datetime.time(10 + index, 0),
            status="completed",
            client_name=f"Clienta {index}",
        )
        AppointmentItem.objects.create(
            appointment=appointment,
            service=service,
            price=service.price,
            duration_min=service.duration_min or 0,
        )

    cancelled = Appointment.objects.create(
        professional=nico,
        date=day,
        start_time=datetime.time(15, 0),
        end_time=datetime.time(16, 0),
        status="cancelled",
        client_name="Clienta cancelada",
    )
    AppointmentItem.objects.create(
        appointment=cancelled,
        service=balayage,
        price=balayage.price,
        duration_min=balayage.duration_min or 0,
    )

    response = APIClient().get("/api/v1/services/")

    assert response.status_code == 200
    popularity = {item["name"]: item["popularity"] for item in response.json()}
    assert popularity["Balayage"] == 2
    assert popularity["Semipermanente"] == 1
