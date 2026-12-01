import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from rest_framework.test import APIClient

from apps.accounts.roles import CLIENTE, ROLES, ensure_roles


@pytest.mark.django_db
def test_setup_roles_creates_all_groups():
    call_command("setup_roles")

    assert Group.objects.filter(name__in=ROLES).count() == len(ROLES)


@pytest.mark.django_db
def test_token_obtain_and_me_returns_role():
    ensure_roles()
    user = get_user_model().objects.create_user("ana", password="secret12345")
    user.groups.add(Group.objects.get(name=CLIENTE))

    client = APIClient()
    response = client.post(
        "/api/v1/auth/token/",
        {"username": "ana", "password": "secret12345"},
        format="json",
    )

    assert response.status_code == 200
    access = response.json()["access"]

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    me = client.get("/api/v1/auth/me/")

    assert me.status_code == 200
    assert me.json()["username"] == "ana"
    assert me.json()["role"] == CLIENTE


@pytest.mark.django_db
def test_me_requires_authentication():
    assert APIClient().get("/api/v1/auth/me/").status_code == 401


@pytest.mark.django_db
def test_create_user_with_role_command():
    call_command(
        "create_user_with_role",
        "marce",
        "--password",
        "secret12345",
        "--role",
        "Profesional",
    )

    user = get_user_model().objects.get(username="marce")
    assert user.groups.filter(name="Profesional").exists()
    assert user.check_password("secret12345")
