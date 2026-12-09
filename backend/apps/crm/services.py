"""Reglas de segmentación y utilidades del CRM."""

import datetime
import secrets

from django.db.models import Count, Max, Q, Sum
from django.utils import timezone

from apps.booking.models import AppointmentStatus
from apps.clients.models import Client

from .models import (
    ClientSegment,
    GiftCard,
    GiftCardStatus,
    Referral,
    ReferralStatus,
)

NEW_DAYS = 30
FREQUENT_DAYS = 90
FREQUENT_MIN_VISITS = 3
INACTIVE_DAYS = 90
HIGH_VALUE_DAYS = 365
HIGH_VALUE_MIN_SPEND = 500000
BIRTHDAY_WINDOW_DAYS = 7
REFERRAL_DISCOUNT = 5000
REFERRAL_BONUS = 20000
REFERRAL_BONUS_AT = 3

GIFT_CARD_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def next_birthday(birthday, today=None):
    """Próxima ocurrencia del cumpleaños, manejando el 29 de febrero."""
    today = today or timezone.localdate()
    for year in (today.year, today.year + 1):
        try:
            occurrence = birthday.replace(year=year)
        except ValueError:
            occurrence = datetime.date(year, 3, 1)
        if occurrence >= today:
            return occurrence
    return None


def _client_rows(today):
    return list(
        Client.objects.filter(is_active=True).annotate(
            completed_90d=Count(
                "appointments",
                filter=Q(
                    appointments__status=AppointmentStatus.COMPLETED,
                    appointments__date__gte=today - datetime.timedelta(days=FREQUENT_DAYS),
                ),
                distinct=True,
            ),
            last_completed=Max(
                "appointments__date",
                filter=Q(appointments__status=AppointmentStatus.COMPLETED),
            ),
            total_spent_12m=Sum(
                "appointments__items__price",
                filter=Q(
                    appointments__status=AppointmentStatus.COMPLETED,
                    appointments__date__gte=today
                    - datetime.timedelta(days=HIGH_VALUE_DAYS),
                ),
            ),
        )
    )


def _row_segments(row, today):
    segments = []
    created = row.created_at.date()
    if created >= today - datetime.timedelta(days=NEW_DAYS):
        segments.append(ClientSegment.NEW)
    if row.completed_90d >= FREQUENT_MIN_VISITS:
        segments.append(ClientSegment.FREQUENT)
    if row.last_completed:
        if row.last_completed < today - datetime.timedelta(days=INACTIVE_DAYS):
            segments.append(ClientSegment.INACTIVE)
    elif created < today - datetime.timedelta(days=INACTIVE_DAYS):
        segments.append(ClientSegment.INACTIVE)
    if (row.total_spent_12m or 0) >= HIGH_VALUE_MIN_SPEND:
        segments.append(ClientSegment.HIGH_VALUE)

    upcoming = next_birthday(row.birthday, today) if row.birthday else None
    if upcoming and (upcoming - today).days <= BIRTHDAY_WINDOW_DAYS:
        segments.append(ClientSegment.BIRTHDAY)
    return segments, upcoming


def _serialize_client(row, segments, upcoming):
    return {
        "id": row.id,
        "name": row.name,
        "phone": row.phone,
        "email": row.email,
        "birthday": row.birthday,
        "next_birthday": upcoming,
        "completed_90d": row.completed_90d,
        "last_completed": row.last_completed,
        "total_spent_12m": row.total_spent_12m or 0,
        "segments": segments,
    }


def segment_summary(segment=None, today=None):
    """Cuenta los clientes por segmento y lista el segmento solicitado."""
    today = today or timezone.localdate()
    rows = _client_rows(today)
    counts = {choice.value: 0 for choice in ClientSegment}
    serialized = []
    birthdays = []

    for row in rows:
        segments, upcoming = _row_segments(row, today)
        for item in segments:
            counts[item] += 1
        client = _serialize_client(row, segments, upcoming)
        serialized.append(client)
        if ClientSegment.BIRTHDAY in segments:
            birthdays.append(client)

    selected = segment or ClientSegment.NEW
    clients = [client for client in serialized if selected in client["segments"]]
    clients.sort(key=lambda client: client["name"])
    birthdays.sort(key=lambda client: client["next_birthday"] or today)

    return {
        "as_of": today,
        "segment": selected,
        "counts": counts,
        "clients": clients,
        "birthday_upcoming": birthdays,
        "rules": {
            "new_days": NEW_DAYS,
            "frequent_days": FREQUENT_DAYS,
            "frequent_min_visits": FREQUENT_MIN_VISITS,
            "inactive_days": INACTIVE_DAYS,
            "high_value_days": HIGH_VALUE_DAYS,
            "high_value_min_spend": HIGH_VALUE_MIN_SPEND,
            "birthday_window_days": BIRTHDAY_WINDOW_DAYS,
        },
    }


def convert_referral(referral, referred_client=None):
    """Marca un referido como convertido y otorga el bono al tercero."""
    if referral.status != ReferralStatus.PENDING:
        raise ValueError("El referido ya no está pendiente.")
    converted_count = (
        Referral.objects.filter(
            referrer=referral.referrer,
            status__in=(ReferralStatus.CONVERTED, ReferralStatus.REWARDED),
        )
        .exclude(pk=referral.pk)
        .count()
        + 1
    )
    bonus_already_awarded = Referral.objects.filter(
        referrer=referral.referrer,
        bonus_amount__gt=0,
    ).exists()

    referral.status = ReferralStatus.CONVERTED
    referral.converted_at = timezone.now()
    if referred_client is not None:
        referral.referred_client = referred_client
    if converted_count >= REFERRAL_BONUS_AT and not bonus_already_awarded:
        referral.bonus_amount = REFERRAL_BONUS
    referral.save()
    return referral


def reward_referral(referral):
    if referral.status != ReferralStatus.CONVERTED:
        raise ValueError("Solo se puede recompensar un referido convertido.")
    referral.status = ReferralStatus.REWARDED
    referral.rewarded_at = timezone.now()
    referral.save()
    return referral


def generate_gift_card_code():
    while True:
        code = "".join(secrets.choice(GIFT_CARD_ALPHABET) for _ in range(8))
        if not GiftCard.objects.filter(code=code).exists():
            return code


def redeem_gift_card(gift_card, amount, notes="", created_by=None):
    if gift_card.status != GiftCardStatus.ACTIVE:
        raise ValueError("La tarjeta no está activa.")
    if gift_card.is_expired:
        gift_card.refresh_status()
        raise ValueError("La tarjeta está vencida.")
    if amount <= 0 or amount > gift_card.balance:
        raise ValueError("El monto supera el saldo disponible.")

    redemption = gift_card.redemptions.create(
        amount=amount,
        notes=notes,
        created_by=created_by,
    )
    gift_card.balance -= amount
    gift_card.save(update_fields=["balance", "updated_at"])
    gift_card.refresh_status()
    return redemption


def generate_survey_token():
    from .models import SatisfactionSurvey

    while True:
        token = secrets.token_urlsafe(24)
        if not SatisfactionSurvey.objects.filter(token=token).exists():
            return token
