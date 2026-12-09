import datetime

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.catalog.models import Professional, Schedule, Service, ServiceCategory
from apps.clients.models import Client

from ..models import Appointment

MONDAY = datetime.date(2026, 11, 30)


@pytest.fixture
def professional(db):
    return Professional.objects.create(name="Marce")


@pytest.fixture
def service(db):
    category = ServiceCategory.objects.create(name="Cabello", slug="cabello")
    return Service.objects.create(
        name="Corte estructural",
        category=category,
        price=45000,
        duration_min=40,
    )


@pytest.mark.django_db
def test_availability_endpoint(professional):
    Schedule.objects.create(
        professional=professional,
        weekday=0,
        start_time="08:00",
        end_time="09:00",
    )
    response = APIClient().get(
        "/api/v1/availability/",
        {"professional": professional.id, "date": "2026-11-30", "duration": 30},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["professional"] == "Marce"
    assert data["slots"][0]["start"] == "08:00"


@pytest.mark.django_db
def test_availability_requires_params(professional):
    client = APIClient()

    assert client.get("/api/v1/availability/").status_code == 400
    assert (
        client.get("/api/v1/availability/", {"professional": professional.id}).status_code
        == 400
    )


@pytest.mark.django_db
def test_create_appointment_endpoint(professional, service):
    payload = {
        "professional": professional.id,
        "services": [service.id],
        "date": "2026-11-30",
        "start_time": "10:00",
        "client_name": "Ana",
    }
    response = APIClient().post("/api/v1/appointments/", payload, format="json")

    assert response.status_code == 201
    data = response.json()
    assert data["end_time"] == "10:40:00"
    assert data["status"] == "pending"
    assert len(data["items"]) == 1


@pytest.mark.django_db
def test_authenticated_booking_links_client_profile(professional, service):
    user = get_user_model().objects.create_user(
        username="clienta", password="pass12345"
    )
    profile = Client.objects.create(name="Camila", user=user)

    api = APIClient()
    api.force_authenticate(user=user)
    response = api.post(
        "/api/v1/appointments/",
        {
            "professional": professional.id,
            "services": [service.id],
            "date": "2026-11-30",
            "start_time": "10:00",
            "client_name": "Camila",
            "client_phone": "300 111 2222",
        },
        format="json",
    )

    assert response.status_code == 201
    appointment = Appointment.objects.get(pk=response.json()["id"])
    assert appointment.client == profile


@pytest.mark.django_db
def test_create_appointment_conflict(professional, service):
    client = APIClient()
    payload = {
        "professional": professional.id,
        "services": [service.id],
        "date": "2026-11-30",
        "start_time": "10:00",
        "client_name": "Ana",
    }

    assert client.post("/api/v1/appointments/", payload, format="json").status_code == 201
    assert client.post("/api/v1/appointments/", payload, format="json").status_code == 409


@pytest.mark.django_db
def test_retrieve_appointment(professional, service, staff_client):
    client = staff_client
    payload = {
        "professional": professional.id,
        "services": [service.id],
        "date": "2026-11-30",
        "start_time": "10:00",
        "client_name": "Ana",
    }
    created = client.post("/api/v1/appointments/", payload, format="json").json()

    response = client.get(f"/api/v1/appointments/{created['id']}/")

    assert response.status_code == 200
    assert response.json()["client_name"] == "Ana"


@pytest.mark.django_db
def test_update_appointment_status(professional, service, staff_client):
    client = staff_client
    payload = {
        "professional": professional.id,
        "services": [service.id],
        "date": "2026-11-30",
        "start_time": "10:00",
        "client_name": "Ana",
    }
    created = client.post("/api/v1/appointments/", payload, format="json").json()

    response = client.patch(
        f"/api/v1/appointments/{created['id']}/",
        {"status": "confirmed"},
        format="json",
    )

    assert response.status_code == 200
    assert response.json()["status"] == "confirmed"
    assert response.json()["status_label"] == "Confirmada"


@pytest.mark.django_db
def test_list_appointments_filtered_by_date(professional, service, staff_client):
    client = staff_client
    payload = {
        "professional": professional.id,
        "services": [service.id],
        "date": "2026-11-30",
        "start_time": "10:00",
        "client_name": "Ana",
    }
    client.post("/api/v1/appointments/", payload, format="json")

    same_day = client.get("/api/v1/appointments/", {"date": "2026-11-30"})
    other_day = client.get("/api/v1/appointments/", {"date": "2026-12-01"})

    assert same_day.status_code == 200
    assert len(same_day.json()) == 1
    assert len(other_day.json()) == 0
