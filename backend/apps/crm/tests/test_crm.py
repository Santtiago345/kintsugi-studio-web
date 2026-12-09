import datetime

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.roles import CLIENTE, ensure_roles
from apps.booking.models import Appointment, AppointmentItem
from apps.catalog.models import Professional, Service, ServiceCategory
from apps.clients.models import Client

from ..models import GiftCard, Referral, SatisfactionSurvey


@pytest.fixture
def professional(db):
    return Professional.objects.create(name="Nico")


@pytest.fixture
def service(db):
    category = ServiceCategory.objects.create(name="Cabello", slug="cabello")
    return Service.objects.create(
        name="Corte",
        category=category,
        price=50000,
        duration_min=60,
    )


@pytest.fixture
def client_user(db):
    ensure_roles()
    user = get_user_model().objects.create_user(
        username="clienta_crm",
        password="pass12345",
    )
    user.groups.add(Group.objects.get(name=CLIENTE))
    return user


def make_appointment(client, professional, service, day, price, status="completed"):
    appointment = Appointment.objects.create(
        professional=professional,
        client=client,
        client_name=client.name,
        date=day,
        start_time=datetime.time(10, 0),
        end_time=datetime.time(11, 0),
        status=status,
    )
    AppointmentItem.objects.create(
        appointment=appointment,
        service=service,
        price=price,
        duration_min=60,
    )
    return appointment


def set_created_days_ago(client, days):
    Client.objects.filter(pk=client.pk).update(
        created_at=timezone.now() - datetime.timedelta(days=days)
    )


@pytest.mark.django_db
def test_segments_count_and_filter_clients(staff_client, professional, service):
    today = timezone.localdate()

    inactive = Client.objects.create(name="Ana Inactiva")
    set_created_days_ago(inactive, 120)
    make_appointment(
        inactive,
        professional,
        service,
        today - datetime.timedelta(days=120),
        50000,
    )

    frequent = Client.objects.create(name="Bea Frecuente")
    for days in (50, 40, 10):
        make_appointment(
            frequent,
            professional,
            service,
            today - datetime.timedelta(days=days),
            50000,
        )

    high_value = Client.objects.create(name="Carla Alto Valor")
    set_created_days_ago(high_value, 200)
    make_appointment(
        high_value,
        professional,
        service,
        today - datetime.timedelta(days=10),
        600000,
    )

    birthday_day = today + datetime.timedelta(days=3)
    birthday = Client.objects.create(
        name="Dora Cumpleaños",
        birthday=datetime.date(1995, birthday_day.month, birthday_day.day),
    )

    response = staff_client.get("/api/v1/crm/segments/")

    assert response.status_code == 200
    data = response.json()
    assert data["counts"]["new"] == 2
    assert data["counts"]["frequent"] == 1
    assert data["counts"]["inactive"] == 1
    assert data["counts"]["high_value"] == 1
    assert data["counts"]["birthday"] == 1

    new_names = {item["name"] for item in data["clients"]}
    assert new_names == {frequent.name, birthday.name}
    assert data["birthday_upcoming"][0]["id"] == birthday.id

    high_value_response = staff_client.get(
        "/api/v1/crm/segments/",
        {"segment": "high_value"},
    )
    assert high_value_response.status_code == 200
    assert [item["id"] for item in high_value_response.json()["clients"]] == [
        high_value.id
    ]

    bad = staff_client.get("/api/v1/crm/segments/", {"segment": "otro"})
    assert bad.status_code == 400


@pytest.mark.django_db
def test_referral_conversion_and_bonus(staff_client):
    referrer = Client.objects.create(name="Ana")
    referred = [
        Client.objects.create(name=f"Referida {index}") for index in range(3)
    ]

    referral_ids = []
    for index, client in enumerate(referred):
        response = staff_client.post(
            "/api/v1/crm/referrals/",
            {
                "referrer": referrer.id,
                "referred_name": client.name,
                "referred_client": client.id,
                "referred_phone": client.phone,
            },
            format="json",
        )
        assert response.status_code == 201
        referral_ids.append(response.json()["id"])

    first = staff_client.post(
        f"/api/v1/crm/referrals/{referral_ids[0]}/convert/",
        {},
        format="json",
    )
    assert first.status_code == 200
    assert first.json()["status"] == "converted"
    assert first.json()["bonus_amount"] == 0

    second = staff_client.post(
        f"/api/v1/crm/referrals/{referral_ids[1]}/convert/",
        {},
        format="json",
    )
    assert second.status_code == 200
    assert second.json()["bonus_amount"] == 0

    third = staff_client.post(
        f"/api/v1/crm/referrals/{referral_ids[2]}/convert/",
        {},
        format="json",
    )
    assert third.status_code == 200
    assert third.json()["bonus_amount"] == 20000
    assert third.json()["total_reward"] == 25000

    rewarded = staff_client.post(
        f"/api/v1/crm/referrals/{referral_ids[2]}/reward/",
        {},
        format="json",
    )
    assert rewarded.status_code == 200
    assert rewarded.json()["status"] == "rewarded"
    assert rewarded.json()["rewarded_at"] is not None

    again = staff_client.post(
        f"/api/v1/crm/referrals/{referral_ids[2]}/reward/",
        {},
        format="json",
    )
    assert again.status_code == 400


@pytest.mark.django_db
def test_referral_cannot_refer_itself(staff_client):
    client = Client.objects.create(name="Ana")

    response = staff_client.post(
        "/api/v1/crm/referrals/",
        {
            "referrer": client.id,
            "referred_name": client.name,
            "referred_client": client.id,
        },
        format="json",
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_gift_card_partial_and_full_redemption(staff_client):
    today = timezone.localdate()
    response = staff_client.post(
        "/api/v1/crm/gift-cards/",
        {
            "initial_amount": 100000,
            "recipient_name": "Ana",
            "recipient_phone": "3001234567",
            "expires_at": (today + datetime.timedelta(days=90)).isoformat(),
        },
        format="json",
    )

    assert response.status_code == 201
    data = response.json()
    assert len(data["code"]) == 8
    assert data["balance"] == 100000
    assert data["status"] == "active"

    partial = staff_client.post(
        f"/api/v1/crm/gift-cards/{data['id']}/redeem/",
        {"amount": 30000, "notes": "Primera visita"},
        format="json",
    )
    assert partial.status_code == 200
    assert partial.json()["gift_card"]["balance"] == 70000
    assert partial.json()["gift_card"]["status"] == "active"

    full = staff_client.post(
        f"/api/v1/crm/gift-cards/{data['id']}/redeem/",
        {"amount": 70000},
        format="json",
    )
    assert full.status_code == 200
    assert full.json()["gift_card"]["balance"] == 0
    assert full.json()["gift_card"]["status"] == "redeemed"

    over = staff_client.post(
        f"/api/v1/crm/gift-cards/{data['id']}/redeem/",
        {"amount": 1000},
        format="json",
    )
    assert over.status_code == 400


@pytest.mark.django_db
def test_expired_gift_card_cannot_be_redeemed(staff_client):
    card = GiftCard.objects.create(
        code="EXPIRED1",
        initial_amount=50000,
        balance=50000,
        recipient_name="Ana",
        expires_at=timezone.localdate() - datetime.timedelta(days=1),
    )

    response = staff_client.post(
        f"/api/v1/crm/gift-cards/{card.id}/redeem/",
        {"amount": 10000},
        format="json",
    )

    assert response.status_code == 400
    card.refresh_from_db()
    assert card.status == "expired"


@pytest.mark.django_db
def test_public_survey_flow(staff_client):
    client = Client.objects.create(name="Ana Pérez", phone="3001234567")

    created = staff_client.post(
        "/api/v1/crm/surveys/",
        {"client": client.id},
        format="json",
    )
    assert created.status_code == 201
    survey = created.json()
    token = survey["token"]
    assert survey["is_submitted"] is False

    public = APIClient()
    read = public.get(f"/api/v1/surveys/public/{token}/")
    assert read.status_code == 200
    assert read.json()["client_name"] == "Ana P."
    assert read.json()["is_submitted"] is False

    submitted = public.post(
        f"/api/v1/surveys/public/{token}/",
        {"rating": 5, "comment": "Excelente servicio"},
        format="json",
    )
    assert submitted.status_code == 200
    assert submitted.json()["is_submitted"] is True
    assert submitted.json()["rating"] == 5

    again = public.post(
        f"/api/v1/surveys/public/{token}/",
        {"rating": 4},
        format="json",
    )
    assert again.status_code == 400

    stored = SatisfactionSurvey.objects.get(token=token)
    assert stored.rating == 5
    assert stored.submitted_at is not None

    missing = public.get("/api/v1/surveys/public/no-existe/")
    assert missing.status_code == 404


@pytest.mark.django_db
def test_campaign_creation_and_permissions(staff_client, client_user):
    response = staff_client.post(
        "/api/v1/crm/campaigns/",
        {
            "name": "Reactivación",
            "segment": "inactive",
            "channel": "whatsapp",
            "message": "Te extrañamos, agenda tu próxima cita.",
        },
        format="json",
    )

    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "draft"
    assert data["segment_label"] == "Inactivos"

    listing = staff_client.get("/api/v1/crm/campaigns/")
    assert listing.status_code == 200
    assert len(listing.json()) == 1

    client = APIClient()
    client.force_authenticate(user=client_user)
    assert client.get("/api/v1/crm/segments/").status_code == 403
    assert client.get("/api/v1/crm/referrals/").status_code == 403
    assert client.get("/api/v1/crm/gift-cards/").status_code == 403
    assert client.get("/api/v1/crm/surveys/").status_code == 403
    assert client.get("/api/v1/crm/campaigns/").status_code == 403


@pytest.mark.django_db
def test_referral_and_gift_card_require_staff():
    client = APIClient()
    assert client.get("/api/v1/crm/referrals/").status_code == 401
    assert client.get("/api/v1/crm/gift-cards/").status_code == 401
    assert client.get("/api/v1/crm/surveys/").status_code == 401
    assert client.get("/api/v1/crm/segments/").status_code == 401


@pytest.mark.django_db
def test_referral_model_counts_converted():
    referrer = Client.objects.create(name="Ana")
    referred = Client.objects.create(name="Bea")
    Referral.objects.create(
        referrer=referrer,
        referred_name=referred.name,
        referred_client=referred,
    )
    assert Referral.objects.filter(referrer=referrer).count() == 1
