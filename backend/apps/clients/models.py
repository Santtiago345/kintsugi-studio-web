from django.conf import settings
from django.db import models
from simple_history.models import HistoricalRecords

from apps.catalog.models import TimeStampedModel
from .normalize import normalize_email, normalize_phone


class Client(TimeStampedModel):
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=30, blank=True, db_index=True)
    email = models.EmailField(blank=True, db_index=True)
    document = models.CharField(max_length=30, blank=True)
    birthday = models.DateField(
        null=True,
        blank=True,
        help_text="Cumpleaños para el bono y la campaña anual.",
    )
    phone_normalized = models.CharField(max_length=20, blank=True, db_index=True)
    email_normalized = models.EmailField(blank=True, db_index=True)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="client_profile",
        help_text="Usuario del portal que puede ver este perfil en modo lectura.",
    )

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"
        ordering = ["name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.phone_normalized = normalize_phone(self.phone)
        self.email_normalized = normalize_email(self.email)
        super().save(*args, **kwargs)
