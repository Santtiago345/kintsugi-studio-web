from django.conf import settings
from django.db import models
from django.utils import timezone
from simple_history.models import HistoricalRecords

from apps.booking.models import Appointment
from apps.catalog.models import TimeStampedModel
from apps.clients.models import Client


class PaymentMethod(models.TextChoices):
    CASH = "cash", "Efectivo"
    CARD = "card", "Tarjeta"
    TRANSFER = "transfer", "Transferencia"
    NEQUI = "nequi", "Nequi"
    DAVIPLATA = "daviplata", "Daviplata"


class ExpenseCategory(models.TextChoices):
    SUPPLIES = "supplies", "Insumos y productos"
    RENT = "rent", "Arriendo"
    UTILITIES = "utilities", "Servicios públicos"
    TRANSPORT = "transport", "Transporte"
    MARKETING = "marketing", "Marketing"
    MAINTENANCE = "maintenance", "Mantenimiento"
    TAXES = "taxes", "Impuestos"
    OTHER = "other", "Otros"


class Payment(TimeStampedModel):
    appointment = models.ForeignKey(
        Appointment,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="payments",
        help_text="Cita cobrada, si el pago corresponde a una.",
    )
    client = models.ForeignKey(
        Client,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="payments",
    )
    amount = models.PositiveIntegerField(help_text="Monto cobrado en COP.")
    method = models.CharField(
        max_length=20,
        choices=PaymentMethod.choices,
        default=PaymentMethod.CASH,
    )
    notes = models.TextField(blank=True)
    paid_at = models.DateTimeField(default=timezone.now, db_index=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="payments_created",
    )

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Pago"
        verbose_name_plural = "Pagos"
        ordering = ["-paid_at"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount__gt=0),
                name="payment_amount_positive",
            )
        ]

    def __str__(self):
        return f"{self.get_method_display()} · ${self.amount:,} · {self.paid_at:%Y-%m-%d}"


class Expense(TimeStampedModel):
    category = models.CharField(
        max_length=20,
        choices=ExpenseCategory.choices,
        default=ExpenseCategory.SUPPLIES,
    )
    amount = models.PositiveIntegerField(help_text="Monto gastado en COP.")
    description = models.CharField(max_length=200)
    notes = models.TextField(blank=True)
    payment_method = models.CharField(
        max_length=20,
        choices=PaymentMethod.choices,
        default=PaymentMethod.CASH,
        help_text="Medio con el que se pagó el gasto.",
    )
    occurred_on = models.DateField(
        default=timezone.localdate,
        db_index=True,
        help_text="Fecha en que se realizó el gasto.",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="expenses_created",
    )

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Gasto"
        verbose_name_plural = "Gastos"
        ordering = ["-occurred_on", "-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount__gt=0),
                name="expense_amount_positive",
            )
        ]

    def __str__(self):
        return f"{self.get_category_display()} · ${self.amount:,} · {self.occurred_on}"


class CashClosing(TimeStampedModel):
    """Cierre diario de caja con los totales congelados al momento de cerrar."""

    date = models.DateField(unique=True, db_index=True)
    total_income = models.PositiveIntegerField(
        default=0,
        help_text="Pagos del día (todos los medios), congelados al cerrar.",
    )
    cash_income = models.PositiveIntegerField(
        default=0,
        help_text="Pagos en efectivo del día.",
    )
    total_expenses = models.PositiveIntegerField(
        default=0,
        help_text="Gastos del día (todos los medios).",
    )
    cash_expenses = models.PositiveIntegerField(
        default=0,
        help_text="Gastos pagados en efectivo.",
    )
    expected_cash = models.IntegerField(
        default=0,
        help_text="Efectivo esperado: ingresos en efectivo menos gastos en efectivo.",
    )
    counted_cash = models.PositiveIntegerField(
        default=0,
        help_text="Efectivo contado físicamente al cerrar.",
    )
    difference = models.IntegerField(
        default=0,
        help_text="Contado menos esperado: positivo sobra, negativo falta.",
    )
    notes = models.TextField(blank=True)
    closed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="cash_closings",
    )
    closed_at = models.DateTimeField(default=timezone.now)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Cierre de caja"
        verbose_name_plural = "Cierres de caja"
        ordering = ["-date"]

    def __str__(self):
        return f"Cierre {self.date} · contado ${self.counted_cash:,}"
