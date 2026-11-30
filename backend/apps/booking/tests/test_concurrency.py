import datetime
import threading

import pytest
from django.db import connection

from apps.catalog.models import Professional, Service, ServiceCategory

from ..models import Appointment
from ..services import OverlapError, create_appointment

MONDAY = datetime.date(2026, 11, 30)


@pytest.mark.django_db(transaction=True)
def test_concurrent_booking_does_not_double_book(db):
    """Dos reservas simultáneas del mismo bloque: solo una debe ganar."""
    if connection.vendor != "postgresql":
        pytest.skip("La prueba de concurrencia requiere bloqueo de fila (PostgreSQL).")

    professional = Professional.objects.create(name="Marce")
    category = ServiceCategory.objects.create(name="Cabello", slug="cabello")
    service = Service.objects.create(
        name="Corte estructural",
        category=category,
        price=45000,
        duration_min=40,
    )

    results = []
    barrier = threading.Barrier(2)

    def book(client_name):
        barrier.wait()
        try:
            create_appointment(
                professional=professional,
                date=MONDAY,
                start_time="10:00",
                services=[service],
                client_name=client_name,
            )
            results.append("ok")
        except OverlapError:
            results.append("overlap")

    threads = [
        threading.Thread(target=book, args=("Ana",)),
        threading.Thread(target=book, args=("Bea",)),
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert sorted(results) == ["ok", "overlap"]
    assert Appointment.objects.count() == 1
