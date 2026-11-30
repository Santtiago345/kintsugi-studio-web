import pytest

from ..models import Client


@pytest.mark.django_db
def test_client_normalizes_phone_and_email_on_save():
    client = Client.objects.create(
        name="Ana",
        phone="+57 313 206 5167",
        email="  Ana@Example.com ",
    )

    assert client.phone_normalized == "3132065167"
    assert client.email_normalized == "ana@example.com"


@pytest.mark.django_db
def test_client_str():
    client = Client.objects.create(name="Ana")

    assert str(client) == "Ana"
