import pytest
from rest_framework.test import APIClient

from apps.booking.models import Appointment
from apps.catalog.models import Professional, Schedule


@pytest.mark.django_db
def test_daily_summary_counts_and_occupancy():
    professional = Professional.objects.create(name="Marce")
    Schedule.objects.create(
        professional=professional,
        weekday=0,
        start_time="08:00",
        end_time="12:00",
    )

    Appointment.objects.create(
        professional=professional,
        client_name="Ana",
        date="2026-11-30",
        start_time="08:00",
        end_time="08:40",
        status="confirmed",
    )
    Appointment.objects.create(
        professional=professional,
        client_name="Bea",
        date="2026-11-30",
        start_time="09:00",
        end_time="09:20",
        status="no_show",
    )
    Appointment.objects.create(
        professional=professional,
        client_name="Ca",
        date="2026-11-30",
        start_time="10:00",
        end_time="10:30",
        status="cancelled",
    )

    response = APIClient().get("/api/v1/dashboard/daily/", {"date": "2026-11-30"})

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 3
    assert data["no_show"] == 1
    assert data["by_status"]["confirmed"] == 1
    assert data["by_status"]["cancelled"] == 1
    # Ocupadas: confirmada 40 min + no-show 20 min = 60; cancelada se ignora.
    assert data["occupied_minutes"] == 60
    assert data["capacity_minutes"] == 240
    assert data["occupancy_rate"] == 0.25


@pytest.mark.django_db
def test_daily_summary_requires_date():
    response = APIClient().get("/api/v1/dashboard/daily/")

    assert response.status_code == 400


@pytest.mark.django_db
def test_daily_summary_empty_day():
    response = APIClient().get("/api/v1/dashboard/daily/", {"date": "2026-12-01"})

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0
    assert data["no_show"] == 0
