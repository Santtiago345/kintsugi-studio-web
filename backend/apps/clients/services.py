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
