import pytest

from ..models import Client


@pytest.mark.django_db
def test_client_creation_and_update_are_recorded():
    client = Client.objects.create(name="Ana", phone="3132065167")

    assert client.history.count() == 1

    client.name = "Ana María"
    client.save()

    assert client.history.count() == 2
    assert client.history.latest().name == "Ana María"


@pytest.mark.django_db
def test_history_records_previous_values():
    client = Client.objects.create(name="Ana", phone="3132065167")
    client.name = "Ana María"
    client.save()

    previous = client.history.earliest()
    assert previous.name == "Ana"
