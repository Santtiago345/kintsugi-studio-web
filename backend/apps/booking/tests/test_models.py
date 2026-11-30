import datetime

import pytest
from django.db import IntegrityError, transaction

from apps.catalog.models import Professional, Service, ServiceCategory

from ..models import Appointment, AppointmentItem, AppointmentStatus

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
def test_appointment_defaults_and_str(professional, service):
    appointment = Appointment.objects.create(
        professional=professional,
        client_name="Ana",
        date=MONDAY,
        start_time="10:00",
        end_time="10:40",
    )

    assert appointment.status == AppointmentStatus.PENDING
    assert "Ana" in str(appointment)
    assert "Pendiente" in str(appointment)


@pytest.mark.django_db
def test_appointment_item_snapshot(professional, service):
    appointment = Appointment.objects.create(
        professional=professional,
        client_name="Ana",
        date=MONDAY,
        start_time="10:00",
        end_time="10:40",
    )
    item = AppointmentItem.objects.create(
        appointment=appointment,
        service=service,
        price=45000,
        duration_min=40,
    )

    assert item.price == 45000
    assert item.duration_min == 40
    assert item.service == service


@pytest.mark.django_db
def test_start_must_precede_end(professional):
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Appointment.objects.create(
                professional=professional,
                client_name="Ana",
                date=MONDAY,
                start_time="10:40",
                end_time="10:00",
            )
