import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework.test import APIClient

from apps.accounts.roles import ADMINISTRADOR, ensure_roles


@pytest.fixture
def staff_user(db):
    ensure_roles()
    user = get_user_model().objects.create_user(
        username="staff_test", password="pass12345"
    )
    user.groups.add(Group.objects.get(name=ADMINISTRADOR))
    return user


@pytest.fixture
def staff_client(staff_user):
    client = APIClient()
    client.force_authenticate(user=staff_user)
    return client
