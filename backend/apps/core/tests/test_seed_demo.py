import pytest
from django.core.management import call_command

from apps.booking.models import Appointment
from apps.clients.models import Client
from apps.inventory.models import Product


@pytest.mark.django_db
def test_seed_demo_loads_data_and_is_idempotent():
    call_command("seed_demo")

    assert Client.objects.count() == 3
    assert Product.objects.count() == 3
    assert Appointment.objects.count() == 3

    # Una segunda ejecución no debe duplicar datos.
    call_command("seed_demo")
    assert Client.objects.count() == 3
    assert Product.objects.count() == 3
    assert Appointment.objects.count() == 3
