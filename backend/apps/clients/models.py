from django.db import models

from apps.catalog.models import TimeStampedModel
from .normalize import normalize_email, normalize_phone


class Client(TimeStampedModel):
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=30, blank=True, db_index=True)
    email = models.EmailField(blank=True, db_index=True)
    document = models.CharField(max_length=30, blank=True)
    phone_normalized = models.CharField(max_length=20, blank=True, db_index=True)
    email_normalized = models.EmailField(blank=True, db_index=True)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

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
