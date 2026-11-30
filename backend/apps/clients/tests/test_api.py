import pytest
from rest_framework.test import APIClient

from apps.booking.models import Appointment
from apps.catalog.models import Professional

from ..models import Client


@pytest.mark.django_db
def test_create_and_list_clients():
    client = APIClient()

    created = client.post(
        "/api/v1/clients/",
        {"name": "Ana", "phone": "+57 313 206 5167"},
        format="json",
    )
    assert created.status_code == 201
    assert created.json()["name"] == "Ana"

    listed = client.get("/api/v1/clients/")
    assert listed.status_code == 200
    assert len(listed.json()) == 1


@pytest.mark.django_db
def test_client_duplicates_action():
    a = Client.objects.create(name="Ana", phone="3132065167")
    b = Client.objects.create(name="Ana duplicada", phone="313 206 5167")

    response = APIClient().get(f"/api/v1/clients/{a.id}/duplicates/")

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [b.id]


@pytest.mark.django_db
def test_client_appointments_history():
    client = Client.objects.create(name="Ana")
    professional = Professional.objects.create(name="Marce")
    Appointment.objects.create(
        professional=professional,
        client=client,
        client_name="Ana",
        date="2026-11-30",
        start_time="10:00",
        end_time="10:40",
    )

    response = APIClient().get(f"/api/v1/clients/{client.id}/appointments/")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["client"] == client.id
