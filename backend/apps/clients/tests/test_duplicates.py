import pytest

from ..models import Client
from ..services import find_duplicates


@pytest.mark.django_db
def test_find_duplicates_by_phone():
    a = Client.objects.create(name="Ana", phone="313 206 5167")
    b = Client.objects.create(name="Ana duplicada", phone="+57 3132065167")
    Client.objects.create(name="Bea", phone="300 111 2222")

    result = find_duplicates(phone="3132065167")

    assert set(result.values_list("pk", flat=True)) == {a.pk, b.pk}


@pytest.mark.django_db
def test_find_duplicates_by_email():
    a = Client.objects.create(name="Ana", email="ANA@x.com")
    b = Client.objects.create(name="Ana duplicada", email="ana@x.com")
    Client.objects.create(name="Bea", email="bea@x.com")

    result = find_duplicates(email="ana@x.com")

    assert set(result.values_list("pk", flat=True)) == {a.pk, b.pk}


@pytest.mark.django_db
def test_find_duplicates_excludes_self():
    a = Client.objects.create(name="Ana", phone="3132065167")

    assert not find_duplicates(phone="3132065167", exclude_id=a.pk).exists()


@pytest.mark.django_db
def test_find_duplicates_without_data_returns_empty():
    Client.objects.create(name="Ana", phone="3132065167")

    assert not find_duplicates().exists()
