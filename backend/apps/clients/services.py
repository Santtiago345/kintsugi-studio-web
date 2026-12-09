"""Normalización y detección de clientes duplicados."""

from django.db import models

from .models import Client
from .normalize import normalize_email, normalize_phone


def find_duplicates(phone=None, email=None, exclude_id=None):
    """Devuelve clientes que comparten teléfono o correo normalizado con los datos dados."""
    queryset = Client.objects.all()
    if exclude_id is not None:
        queryset = queryset.exclude(pk=exclude_id)

    conditions = models.Q()
    normalized_phone = normalize_phone(phone)
    normalized_email = normalize_email(email)
    if normalized_phone:
        conditions |= models.Q(phone_normalized=normalized_phone)
    if normalized_email:
        conditions |= models.Q(email_normalized=normalized_email)

    if not conditions:
        return Client.objects.none()

    return queryset.filter(conditions).distinct()


def _fill_missing(client, *, name, phone, email):
    """Completa solo los campos vacíos de una ficha existente y la guarda."""
    updated = []
    if not client.name and name:
        client.name = name.strip()
        updated.append("name")
    if not client.phone and phone:
        client.phone = phone.strip()
        updated.append("phone")
    if not client.email and email:
        client.email = email.strip()
        updated.append("email")

    if updated:
        client.save(
            update_fields=[
                *updated,
                "phone_normalized",
                "email_normalized",
                "updated_at",
            ]
        )
    return client


def resolve_booking_client(*, name, phone, email, user=None):
    """Resuelve la ficha de CRM de una reserva.

    - Si la sesión pertenece a un usuario con perfil de cliente, usa esa ficha.
    - Si no, reutiliza una ficha por teléfono o correo normalizado.
    - Si no hay contacto ni coincidencias, crea una ficha nueva.

    Devuelve ``None`` cuando no hay teléfono ni correo: sin datos de contacto no
    se puede deduplicar y la cita queda solo con los datos denormalizados.
    """
    if user is not None and getattr(user, "is_authenticated", False):
        profile = getattr(user, "client_profile", None)
        if profile is not None:
            return _fill_missing(profile, name=name, phone=phone, email=email)

    name = (name or "").strip()
    phone = (phone or "").strip()
    email = (email or "").strip()
    normalized_phone = normalize_phone(phone)
    normalized_email = normalize_email(email)

    match = None
    if normalized_phone:
        match = (
            Client.objects.filter(phone_normalized=normalized_phone)
            .order_by("id")
            .first()
        )
    if match is None and normalized_email:
        match = (
            Client.objects.filter(email_normalized=normalized_email)
            .order_by("id")
            .first()
        )
    if match is not None:
        return _fill_missing(match, name=name, phone=phone, email=email)

    if not normalized_phone and not normalized_email:
        return None

    return Client.objects.create(
        name=name or email or phone,
        phone=phone,
        email=email,
    )
