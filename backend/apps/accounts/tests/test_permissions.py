import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework.test import APIClient

from apps.accounts.roles import (
    ADMINISTRADOR,
    CLIENTE,
    PROFESIONAL,
    ensure_roles,
)
from apps.booking.models import Appointment
from apps.catalog.models import Professional
from apps.clients.models import Client


def make_user(username, role):
    user = get_user_model().objects.create_user(username=username, password="pass12345")
    user.groups.add(Group.objects.get(name=role))
    return user


def authenticated(user):
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def staff_user(db):
    ensure_roles()
    return make_user("staff", ADMINISTRADOR)


@pytest.fixture
def professional_user(db):
    ensure_roles()
    return make_user("pro", PROFESIONAL)


@pytest.fixture
def client_user(db):
    ensure_roles()
    return make_user("cli", CLIENTE)


@pytest.mark.django_db
def test_catalog_is_public():
    response = APIClient().get("/api/v1/services/")

    assert response.status_code == 200


@pytest.mark.django_db
def test_clients_require_authentication():
    assert APIClient().get("/api/v1/clients/").status_code == 401


@pytest.mark.django_db
def test_client_role_cannot_create_clients(client_user):
    response = authenticated(client_user).post(
        "/api/v1/clients/", {"name": "Intrusa"}, format="json"
    )

    assert response.status_code == 403


@pytest.mark.django_db
def test_professional_sees_only_own_appointments(professional_user):
    other_user = make_user("pro2", PROFESIONAL)
    own_professional = Professional.objects.create(name="Marce", user=professional_user)
    other_professional = Professional.objects.create(name="Nico", user=other_user)

    own = Appointment.objects.create(
        professional=own_professional,
        client_name="Ana",
        date="2026-12-01",
        start_time="09:00",
        end_time="10:00",
    )
    Appointment.objects.create(
        professional=other_professional,
        client_name="Bea",
        date="2026-12-01",
        start_time="11:00",
        end_time="12:00",
    )

    response = authenticated(professional_user).get("/api/v1/appointments/")

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [own.id]


@pytest.mark.django_db
def test_client_sees_only_own_appointments(client_user):
    other_user = make_user("cli2", CLIENTE)
    professional = Professional.objects.create(name="Marce")
    own_client = Client.objects.create(name="Ana", user=client_user)
    other_client = Client.objects.create(name="Bea", user=other_user)

    own = Appointment.objects.create(
        professional=professional,
        client=own_client,
        client_name="Ana",
        date="2026-12-01",
        start_time="09:00",
        end_time="10:00",
    )
    Appointment.objects.create(
        professional=professional,
        client=other_client,
        client_name="Bea",
        date="2026-12-01",
        start_time="11:00",
        end_time="12:00",
    )

    response = authenticated(client_user).get("/api/v1/appointments/")

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [own.id]


@pytest.mark.django_db
def test_staff_sees_all_appointments(staff_user):
    professional = Professional.objects.create(name="Marce")
    Appointment.objects.create(
        professional=professional,
        client_name="Ana",
        date="2026-12-01",
        start_time="09:00",
        end_time="10:00",
    )
    Appointment.objects.create(
        professional=professional,
        client_name="Bea",
        date="2026-12-01",
        start_time="11:00",
        end_time="12:00",
    )

    response = authenticated(staff_user).get("/api/v1/appointments/")

    assert response.status_code == 200
    assert len(response.json()) == 2


@pytest.mark.django_db
def test_client_role_cannot_access_inventory(client_user):
    response = authenticated(client_user).get("/api/v1/products/")

    assert response.status_code == 403


@pytest.mark.django_db
def test_dashboard_requires_staff(client_user):
    response = authenticated(client_user).get(
        "/api/v1/dashboard/daily/", {"date": "2026-12-01"}
    )

    assert response.status_code == 403
