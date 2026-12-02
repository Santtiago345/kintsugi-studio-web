import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command

from apps.accounts.roles import ADMINISTRADOR, CLIENTE, OPERARIO, PROFESIONAL
from apps.catalog.models import Service, ServiceCategory


@pytest.mark.django_db
def test_bootstrap_seeds_roles_and_catalog():
    call_command("bootstrap", "--if-empty", verbosity=0)

    assert Service.objects.count() > 0
    assert set(Group.objects.values_list("name", flat=True)) >= {
        OPERARIO,
        ADMINISTRADOR,
        PROFESIONAL,
        CLIENTE,
    }


@pytest.mark.django_db
def test_bootstrap_does_not_overwrite_existing_catalog():
    category = ServiceCategory.objects.create(name="Cabello", slug="cabello")
    service = Service.objects.create(
        name="Corte personalizado",
        category=category,
        price=123456,
    )

    call_command("bootstrap", "--if-empty", verbosity=0)

    service.refresh_from_db()
    assert Service.objects.count() == 1
    assert service.price == 123456


@pytest.mark.django_db
def test_bootstrap_creates_superuser_from_environment(monkeypatch):
    monkeypatch.setenv("DJANGO_SUPERUSER_USERNAME", "operario")
    monkeypatch.setenv("DJANGO_SUPERUSER_PASSWORD", "ClaveSegura123!")
    monkeypatch.setenv("DJANGO_SUPERUSER_EMAIL", "operario@example.com")

    call_command("bootstrap", "--if-empty", verbosity=0)

    user = get_user_model().objects.get(username="operario")
    assert user.is_staff is True
    assert user.is_superuser is True
    assert user.email == "operario@example.com"
    assert user.check_password("ClaveSegura123!")
    assert user.groups.filter(name=OPERARIO).exists()


@pytest.mark.django_db
def test_bootstrap_keeps_existing_superuser_password(monkeypatch):
    monkeypatch.setenv("DJANGO_SUPERUSER_USERNAME", "operario")
    monkeypatch.setenv("DJANGO_SUPERUSER_PASSWORD", "ClaveInicial123!")
    call_command("bootstrap", "--if-empty", verbosity=0)

    user = get_user_model().objects.get(username="operario")
    user.set_password("ClaveCambiada456!")
    user.save()

    monkeypatch.setenv("DJANGO_SUPERUSER_PASSWORD", "OtraClave789!")
    call_command("bootstrap", "--if-empty", verbosity=0)

    user.refresh_from_db()
    assert user.check_password("ClaveCambiada456!")
