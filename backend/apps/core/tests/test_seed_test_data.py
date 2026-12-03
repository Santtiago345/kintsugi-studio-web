import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError

from apps.accounts.roles import CLIENTE, OPERARIO, PROFESIONAL
from apps.booking.models import Appointment, AppointmentItem
from apps.clients.models import Client
from apps.inventory.models import Product


@pytest.mark.django_db
def test_seed_test_data_requires_test_environment(monkeypatch):
    monkeypatch.delenv("KINTSUGI_ENV", raising=False)

    with pytest.raises(CommandError):
        call_command("seed_test_data", verbosity=0)


@pytest.mark.django_db
def test_seed_test_data_creates_demo_environment(monkeypatch):
    monkeypatch.setenv("KINTSUGI_ENV", "test")

    call_command("seed_test_data", verbosity=0)

    User = get_user_model()
    admin = User.objects.get(username="admin_demo")
    client_user = User.objects.get(username="clienta_demo")
    pro_user = User.objects.get(username="pro_demo")

    assert admin.groups.filter(name=OPERARIO).exists()
    assert admin.is_staff and admin.is_superuser
    assert client_user.groups.filter(name=CLIENTE).exists()
    assert pro_user.groups.filter(name=PROFESIONAL).exists()

    camila = Client.objects.get(email="camila.demo@example.com")
    assert camila.user == client_user
    assert pro_user.professional_profile is not None

    assert Product.objects.filter(sku__startswith="DEMO-").count() == 4
    assert Appointment.objects.count() >= 6
    assert AppointmentItem.objects.count() >= 6

    appointment = Appointment.objects.filter(
        client=camila,
        status="confirmed",
    ).first()
    assert appointment is not None
    assert appointment.items.exists()


@pytest.mark.django_db
def test_seed_test_data_is_idempotent(monkeypatch):
    monkeypatch.setenv("KINTSUGI_ENV", "test")

    call_command("seed_test_data", verbosity=0)
    appointments = Appointment.objects.count()
    clients = Client.objects.count()
    products = Product.objects.count()

    call_command("seed_test_data", verbosity=0)

    assert Appointment.objects.count() == appointments
    assert Client.objects.count() == clients
    assert Product.objects.count() == products
