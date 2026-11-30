import datetime

import pytest

from apps.catalog.models import Professional, Service, ServiceCategory
from apps.clients.models import Client

from ..models import Appointment, AppointmentStatus
from ..services import BookingError, OverlapError, create_appointment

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
def test_create_computes_end_time_and_snapshots(professional, service):
    appointment = create_appointment(
        professional=professional,
        date=MONDAY,
        start_time="10:00",
        services=[service],
        client_name="Ana",
    )

    assert appointment.end_time == datetime.time(10, 40)
    assert appointment.status == AppointmentStatus.PENDING

    item = appointment.items.get()
    assert item.price == 45000
    assert item.duration_min == 40


@pytest.mark.django_db
def test_multiple_services_sum_durations(professional, service):
    appointment = create_appointment(
        professional=professional,
        date=MONDAY,
        start_time="10:00",
        services=[service, service],
        client_name="Ana",
    )

    assert appointment.end_time == datetime.time(11, 20)
    assert appointment.items.count() == 2


@pytest.mark.django_db
def test_range_service_reserves_upper_bound(professional, service):
    service.duration_min = 300
    service.duration_max = 420
    service.save()

    appointment = create_appointment(
        professional=professional,
        date=MONDAY,
        start_time="08:00",
        services=[service],
        client_name="Ana",
    )

    assert appointment.end_time == datetime.time(15, 0)


@pytest.mark.django_db
def test_overlapping_appointment_is_rejected(professional, service):
    create_appointment(
        professional=professional,
        date=MONDAY,
        start_time="10:00",
        services=[service],
        client_name="Ana",
    )

    with pytest.raises(OverlapError):
        create_appointment(
            professional=professional,
            date=MONDAY,
            start_time="10:20",
            services=[service],
            client_name="Bea",
        )


@pytest.mark.django_db
def test_adjacent_appointments_do_not_overlap(professional, service):
    create_appointment(
        professional=professional,
        date=MONDAY,
        start_time="10:00",
        services=[service],
        client_name="Ana",
    )
    create_appointment(
        professional=professional,
        date=MONDAY,
        start_time="10:40",
        services=[service],
        client_name="Bea",
    )

    assert Appointment.objects.count() == 2


@pytest.mark.django_db
def test_cancelled_appointment_is_ignored(professional, service):
    appointment = create_appointment(
        professional=professional,
        date=MONDAY,
        start_time="10:00",
        services=[service],
        client_name="Ana",
    )
    appointment.status = AppointmentStatus.CANCELLED
    appointment.save()

    create_appointment(
        professional=professional,
        date=MONDAY,
        start_time="10:00",
        services=[service],
        client_name="Bea",
    )

    assert Appointment.objects.count() == 2


@pytest.mark.django_db
def test_inactive_professional_is_rejected(db):
    professional = Professional.objects.create(name="Yuliana", is_active=False)
    category = ServiceCategory.objects.create(name="Manicura", slug="manicura")
    service = Service.objects.create(
        name="Semipermanente",
        category=category,
        price=45000,
        duration_min=100,
    )

    with pytest.raises(BookingError):
        create_appointment(
            professional=professional,
            date=MONDAY,
            start_time="10:00",
            services=[service],
            client_name="Ana",
        )


@pytest.mark.django_db
def test_service_without_duration_is_rejected(professional):
    category = ServiceCategory.objects.create(name="Maquillaje", slug="maquillaje")
    service = Service.objects.create(
        name="Maquillaje social",
        category=category,
        price=50000,
    )

    with pytest.raises(BookingError):
        create_appointment(
            professional=professional,
            date=MONDAY,
            start_time="10:00",
            services=[service],
            client_name="Ana",
        )


@pytest.mark.django_db
def test_create_with_client_link(professional, service):
    client = Client.objects.create(name="Ana")

    appointment = create_appointment(
        professional=professional,
        date=MONDAY,
        start_time="10:00",
        services=[service],
        client_name="Ana",
        client=client,
    )

    assert appointment.client == client
