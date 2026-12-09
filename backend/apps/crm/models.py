from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone
from simple_history.models import HistoricalRecords

from apps.booking.models import Appointment
from apps.catalog.models import TimeStampedModel
from apps.clients.models import Client


class ClientSegment(models.TextChoices):
    NEW = "new", "Nuevos"
    FREQUENT = "frequent", "Frecuentes"
    INACTIVE = "inactive", "Inactivos"
    BIRTHDAY = "birthday", "Cumpleaños"
    HIGH_VALUE = "high_value", "Alto valor"


class ReferralStatus(models.TextChoices):
    PENDING = "pending", "Pendiente"
    CONVERTED = "converted", "Convertido"
    REWARDED = "rewarded", "Recompensado"
    CANCELLED = "cancelled", "Cancelado"


class Referral(TimeStampedModel):
    """Cliente referido por otra clienta."""

    referrer = models.ForeignKey(
        Client,
        on_delete=models.PROTECT,
        related_name="referrals_made",
    )
    referred_name = models.CharField(max_length=120)
    referred_phone = models.CharField(max_length=30, blank=True)
    referred_email = models.EmailField(blank=True)
    referred_client = models.ForeignKey(
        Client,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="referrals_received",
        help_text="Ficha creada cuando el referido se convierte en cliente.",
    )
    status = models.CharField(
        max_length=10,
        choices=ReferralStatus.choices,
        default=ReferralStatus.PENDING,
    )
    discount_amount = models.PositiveIntegerField(
        default=5000,
        help_text="Descuento por referido convertido en COP.",
    )
    bonus_amount = models.PositiveIntegerField(
        default=0,
        help_text="Bono adicional al llegar a tres referidos en COP.",
    )
    notes = models.TextField(blank=True)
    converted_at = models.DateTimeField(null=True, blank=True)
    rewarded_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="referrals_created",
    )

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Referido"
        verbose_name_plural = "Referidos"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.referrer} → {self.referred_name} ({self.get_status_display()})"


class GiftCardStatus(models.TextChoices):
    ACTIVE = "active", "Activa"
    REDEEMED = "redeemed", "Redimida"
    EXPIRED = "expired", "Vencida"
    CANCELLED = "cancelled", "Anulada"


class GiftCard(TimeStampedModel):
    code = models.CharField(max_length=16, unique=True, db_index=True)
    initial_amount = models.PositiveIntegerField(help_text="Valor inicial en COP.")
    balance = models.PositiveIntegerField(help_text="Saldo disponible en COP.")
    purchaser_name = models.CharField(max_length=120, blank=True)
    recipient_name = models.CharField(max_length=120)
    recipient_phone = models.CharField(max_length=30, blank=True)
    recipient_email = models.EmailField(blank=True)
    status = models.CharField(
        max_length=10,
        choices=GiftCardStatus.choices,
        default=GiftCardStatus.ACTIVE,
    )
    expires_at = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="gift_cards_created",
    )

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Tarjeta de regalo"
        verbose_name_plural = "Tarjetas de regalo"
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(initial_amount__gt=0),
                name="gift_card_amount_positive",
            ),
            models.CheckConstraint(
                condition=models.Q(balance__lte=models.F("initial_amount")),
                name="gift_card_balance_within_amount",
            ),
        ]

    @property
    def is_expired(self):
        return self.expires_at is not None and self.expires_at < timezone.localdate()

    def refresh_status(self, *, save=True):
        if self.status == GiftCardStatus.CANCELLED:
            return
        if self.balance <= 0:
            self.status = GiftCardStatus.REDEEMED
        elif self.is_expired:
            self.status = GiftCardStatus.EXPIRED
        else:
            self.status = GiftCardStatus.ACTIVE
        if save:
            self.save(update_fields=["status", "updated_at"])

    def __str__(self):
        return f"{self.code} · {self.recipient_name} · ${self.balance:,}"


class GiftCardRedemption(TimeStampedModel):
    gift_card = models.ForeignKey(
        GiftCard,
        on_delete=models.PROTECT,
        related_name="redemptions",
    )
    amount = models.PositiveIntegerField(help_text="Monto redimido en COP.")
    notes = models.TextField(blank=True)
    redeemed_at = models.DateTimeField(default=timezone.now, db_index=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="gift_card_redemptions_created",
    )

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Redención de tarjeta"
        verbose_name_plural = "Redenciones de tarjeta"
        ordering = ["-redeemed_at"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount__gt=0),
                name="gift_card_redemption_amount_positive",
            )
        ]

    def __str__(self):
        return f"{self.gift_card.code} · ${self.amount:,}"


class SatisfactionSurvey(TimeStampedModel):
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name="surveys",
    )
    appointment = models.ForeignKey(
        Appointment,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="surveys",
    )
    token = models.CharField(max_length=64, unique=True, db_index=True)
    rating = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    comment = models.TextField(blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="surveys_created",
    )

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Encuesta de satisfacción"
        verbose_name_plural = "Encuestas de satisfacción"
        ordering = ["-created_at"]

    @property
    def is_submitted(self):
        return self.submitted_at is not None

    def __str__(self):
        return f"{self.client} · {self.rating or 'Sin responder'}"


class CampaignStatus(models.TextChoices):
    DRAFT = "draft", "Borrador"
    READY = "ready", "Lista"
    SENT = "sent", "Enviada"
    CANCELLED = "cancelled", "Cancelada"


class CampaignChannel(models.TextChoices):
    EMAIL = "email", "Correo"
    WHATSAPP = "whatsapp", "WhatsApp"


class Campaign(TimeStampedModel):
    """Campaña planificada; el envío se conecta en la Fase 2.5."""

    name = models.CharField(max_length=160)
    segment = models.CharField(max_length=20, choices=ClientSegment.choices)
    channel = models.CharField(
        max_length=20,
        choices=CampaignChannel.choices,
        default=CampaignChannel.WHATSAPP,
    )
    message = models.TextField()
    status = models.CharField(
        max_length=10,
        choices=CampaignStatus.choices,
        default=CampaignStatus.DRAFT,
    )
    scheduled_for = models.DateField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="campaigns_created",
    )

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Campaña"
        verbose_name_plural = "Campañas"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} · {self.get_segment_display()}"
