import datetime

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.roles import CLIENTE, OPERARIO, ensure_roles
from apps.booking.models import Appointment
from apps.catalog.models import Professional, Schedule
from apps.clients.models import Client


def auth(user):
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def client_user(db):
    ensure_roles()
    user = get_user_model().objects.create_user(
        username="clienta_uno", password="pass12345"
    )
    user.groups.add(Group.objects.get(name=CLIENTE))
    return user


@pytest.fixture
def client_profile(client_user):
    return Client.objects.create(name="Ana", email="ana@example.com", user=client_user)


@pytest.fixture
def professional(db):
    professional = Professional.objects.create(name="Marce")
    for weekday in range(7):
        Schedule.objects.create(
            professional=professional,
            weekday=weekday,
            start_time=datetime.time(8, 0),
            end_time=datetime.time(20, 0),
        )
    return professional


@pytest.fixture
def appointment(professional, client_profile):
    day = timezone.localdate() + datetime.timedelta(days=7)
    return Appointment.objects.create(
        professional=professional,
        client=client_profile,
        client_name=client_profile.name,
        date=day,
        start_time=datetime.time(10, 0),
        end_time=datetime.time(11, 0),
        status="confirmed",
    )


@pytest.mark.django_db
def test_client_can_cancel_own_future_appointment(client_user, appointment):
    response = auth(client_user).post(
        f"/api/v1/appointments/{appointment.id}/cancel/"
    )

    assert response.status_code == 200
    appointment.refresh_from_db()
    assert appointment.status == "cancelled"


@pytest.mark.django_db
def test_client_cannot_cancel_another_client_appointment(client_user, appointment):
    other_user = get_user_model().objects.create_user(
        username="clienta_dos", password="pass12345"
    )
    other_user.groups.add(Group.objects.get(name=CLIENTE))
    other_client = Client.objects.create(name="Otra", user=other_user)
    other_appointment = Appointment.objects.create(
        professional=appointment.professional,
        client=other_client,
        client_name=other_client.name,
        date=appointment.date,
        start_time=datetime.time(12, 0),
        end_time=datetime.time(13, 0),
        status="confirmed",
    )

    response = auth(client_user).post(
        f"/api/v1/appointments/{other_appointment.id}/cancel/"
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_client_can_reschedule_own_appointment(client_user, appointment):
    response = auth(client_user).post(
        f"/api/v1/appointments/{appointment.id}/reschedule/",
        {"date": appointment.date.isoformat(), "start_time": "12:00"},
        format="json",
    )

    assert response.status_code == 200
    appointment.refresh_from_db()
    assert appointment.start_time == datetime.time(12, 0)
    assert appointment.end_time == datetime.time(13, 0)


@pytest.mark.django_db
def test_reschedule_rejects_conflicting_slot(client_user, appointment):
    Appointment.objects.create(
        professional=appointment.professional,
        date=appointment.date,
        start_time=datetime.time(12, 0),
        end_time=datetime.time(13, 0),
        client_name="Otra",
        status="confirmed",
    )

    response = auth(client_user).post(
        f"/api/v1/appointments/{appointment.id}/reschedule/",
        {"date": appointment.date.isoformat(), "start_time": "12:00"},
        format="json",
    )

    assert response.status_code == 409


@pytest.mark.django_db
def test_reschedule_rejects_outside_schedule(client_user, appointment):
    response = auth(client_user).post(
        f"/api/v1/appointments/{appointment.id}/reschedule/",
        {"date": appointment.date.isoformat(), "start_time": "06:00"},
        format="json",
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_completed_appointment_cannot_be_cancelled(client_user, appointment):
    appointment.status = "completed"
    appointment.save(update_fields=["status"])

    response = auth(client_user).post(
        f"/api/v1/appointments/{appointment.id}/cancel/"
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_client_cannot_cancel_inside_12_hours(client_user, appointment, monkeypatch):
    fixed_now = timezone.make_aware(datetime.datetime(2026, 12, 10, 9, 0))
    monkeypatch.setattr(timezone, "now", lambda: fixed_now)
    appointment.date = datetime.date(2026, 12, 10)
    appointment.start_time = datetime.time(18, 0)
    appointment.end_time = datetime.time(19, 0)
    appointment.save(update_fields=["date", "start_time", "end_time"])

    response = auth(client_user).post(
        f"/api/v1/appointments/{appointment.id}/cancel/"
    )

    assert response.status_code == 400
    assert "12 horas" in response.json()["detail"]


@pytest.mark.django_db
def test_client_cannot_reschedule_inside_12_hours(client_user, appointment, monkeypatch):
    fixed_now = timezone.make_aware(datetime.datetime(2026, 12, 10, 9, 0))
    monkeypatch.setattr(timezone, "now", lambda: fixed_now)
    appointment.date = datetime.date(2026, 12, 10)
    appointment.start_time = datetime.time(18, 0)
    appointment.end_time = datetime.time(19, 0)
    appointment.save(update_fields=["date", "start_time", "end_time"])

    response = auth(client_user).post(
        f"/api/v1/appointments/{appointment.id}/reschedule/",
        {"date": "2026-12-11", "start_time": "12:00"},
        format="json",
    )

    assert response.status_code == 400
    assert "12 horas" in response.json()["detail"]


@pytest.mark.django_db
def test_client_cannot_reschedule_more_than_once(client_user, appointment, monkeypatch):
    fixed_now = timezone.make_aware(datetime.datetime(2026, 12, 10, 9, 0))
    monkeypatch.setattr(timezone, "now", lambda: fixed_now)
    appointment.date = datetime.date(2026, 12, 20)
    appointment.start_time = datetime.time(10, 0)
    appointment.end_time = datetime.time(11, 0)
    appointment.save(update_fields=["date", "start_time", "end_time"])

    first = auth(client_user).post(
        f"/api/v1/appointments/{appointment.id}/reschedule/",
        {"date": "2026-12-21", "start_time": "12:00"},
        format="json",
    )
    assert first.status_code == 200
    appointment.refresh_from_db()
    assert appointment.reschedule_count == 1

    second = auth(client_user).post(
        f"/api/v1/appointments/{appointment.id}/reschedule/",
        {"date": "2026-12-22", "start_time": "12:00"},
        format="json",
    )

    assert second.status_code == 400
    assert "una vez" in second.json()["detail"]
    appointment.refresh_from_db()
    assert appointment.reschedule_count == 1


@pytest.mark.django_db
def test_staff_can_reschedule_inside_window_without_consuming_client_quota(
    client_user, appointment, monkeypatch
):
    ensure_roles()
    staff = get_user_model().objects.create_user(
        username="operario_uno", password="pass12345"
    )
    staff.groups.add(Group.objects.get(name=OPERARIO))

    fixed_now = timezone.make_aware(datetime.datetime(2026, 12, 10, 9, 0))
    monkeypatch.setattr(timezone, "now", lambda: fixed_now)
    appointment.date = datetime.date(2026, 12, 10)
    appointment.start_time = datetime.time(18, 0)
    appointment.end_time = datetime.time(19, 0)
    appointment.save(update_fields=["date", "start_time", "end_time"])

    response = auth(staff).post(
        f"/api/v1/appointments/{appointment.id}/reschedule/",
        {"date": "2026-12-10", "start_time": "19:00"},
        format="json",
    )

    assert response.status_code == 200
    appointment.refresh_from_db()
    assert appointment.reschedule_count == 0


@pytest.mark.django_db
def test_appointment_exposes_client_policy_flags(client_user, appointment):
    response = auth(client_user).get(f"/api/v1/appointments/{appointment.id}/")

    assert response.status_code == 200
    data = response.json()
    assert data["can_cancel"] is True
    assert data["can_reschedule"] is True
    assert data["reschedule_count"] == 0
