from django.conf import settings
from django.db import models
from django.utils import timezone
from simple_history.models import HistoricalRecords

from apps.booking.models import Appointment
from apps.catalog.models import Professional, TimeStampedModel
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
    professional = models.ForeignKey(
        Professional,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="expenses",
        help_text="Profesional al que se atribuye el gasto (p. ej. tintes).",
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


class AdjustmentKind(models.TextChoices):
    ADVANCE = "advance", "Anticipo"
    BONUS = "bonus", "Bonificación"
    DEDUCTION = "deduction", "Deducción"


class CommissionAdjustment(TimeStampedModel):
    """Anticipo, bonificación o deducción aplicada a la liquidación semanal."""

    professional = models.ForeignKey(
        Professional,
        on_delete=models.PROTECT,
        related_name="commission_adjustments",
    )
    date = models.DateField(default=timezone.localdate, db_index=True)
    kind = models.CharField(
        max_length=20,
        choices=AdjustmentKind.choices,
        default=AdjustmentKind.ADVANCE,
    )
    amount = models.PositiveIntegerField(help_text="Monto en COP.")
    concept = models.CharField(max_length=200)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="commission_adjustments_created",
    )

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Ajuste de comisión"
        verbose_name_plural = "Ajustes de comisión"
        ordering = ["-date", "-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount__gt=0),
                name="commission_adjustment_amount_positive",
            )
        ]

    def __str__(self):
        return f"{self.get_kind_display()} · {self.professional} · ${self.amount:,}"


class SettlementStatus(models.TextChoices):
    DRAFT = "draft", "Borrador"
    PAID = "paid", "Pagada"


class Settlement(TimeStampedModel):
    """Liquidación semanal con los valores congelados al momento de liquidar."""

    professional = models.ForeignKey(
        Professional,
        on_delete=models.PROTECT,
        related_name="settlements",
    )
    week_start = models.DateField()
    week_end = models.DateField()
    sales_total = models.PositiveIntegerField(default=0)
    commission_rate = models.PositiveSmallIntegerField(default=55)
    commission_amount = models.PositiveIntegerField(default=0)
    advances_total = models.PositiveIntegerField(default=0)
    bonuses_total = models.PositiveIntegerField(default=0)
    deductions_total = models.PositiveIntegerField(default=0)
    supply_expenses_total = models.PositiveIntegerField(default=0)
    transport_days = models.PositiveIntegerField(default=0)
    transport_daily_rate = models.PositiveIntegerField(default=0)
    transport_total = models.PositiveIntegerField(default=0)
    net_total = models.IntegerField(default=0)
    status = models.CharField(
        max_length=10,
        choices=SettlementStatus.choices,
        default=SettlementStatus.DRAFT,
    )
    notes = models.TextField(blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="settlements_created",
    )

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Liquidación"
        verbose_name_plural = "Liquidaciones"
        ordering = ["-week_start", "professional__name"]
        constraints = [
            models.UniqueConstraint(
                fields=["professional", "week_start"],
                name="uniq_settlement_professional_week",
            ),
            models.CheckConstraint(
                condition=models.Q(week_end__gte=models.F("week_start")),
                name="settlement_week_valid",
            ),
        ]

    def __str__(self):
        return f"{self.professional} · {self.week_start}–{self.week_end}"


class Supplier(TimeStampedModel):
    name = models.CharField(max_length=160, unique=True)
    document = models.CharField(
        max_length=40,
        blank=True,
        help_text="NIT o documento del proveedor.",
    )
    contact_name = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=200, blank=True)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Proveedor"
        verbose_name_plural = "Proveedores"
        ordering = ["name"]

    def __str__(self):
        return self.name


class PayableStatus(models.TextChoices):
    PENDING = "pending", "Pendiente"
    PARTIAL = "partial", "Abonada"
    PAID = "paid", "Pagada"
    VOID = "void", "Anulada"


class Payable(TimeStampedModel):
    """Cuenta por pagar: factura o compromiso con un proveedor."""

    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.PROTECT,
        related_name="payables",
    )
    concept = models.CharField(max_length=200)
    invoice_number = models.CharField(max_length=60, blank=True)
    amount = models.PositiveIntegerField(help_text="Valor total en COP.")
    paid_total = models.PositiveIntegerField(
        default=0,
        help_text="Suma de pagos registrados.",
    )
    issue_date = models.DateField(default=timezone.localdate)
    due_date = models.DateField(db_index=True)
    status = models.CharField(
        max_length=10,
        choices=PayableStatus.choices,
        default=PayableStatus.PENDING,
    )
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="payables_created",
    )

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Cuenta por pagar"
        verbose_name_plural = "Cuentas por pagar"
        ordering = ["due_date", "id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount__gt=0),
                name="payable_amount_positive",
            ),
            models.CheckConstraint(
                condition=models.Q(paid_total__lte=models.F("amount")),
                name="payable_paid_within_amount",
            ),
        ]

    @property
    def balance(self):
        return self.amount - self.paid_total

    @property
    def is_overdue(self):
        if self.status in (PayableStatus.PAID, PayableStatus.VOID):
            return False
        return self.due_date < timezone.localdate()

    def refresh_status(self, *, save=True):
        if self.status == PayableStatus.VOID:
            return
        if self.paid_total >= self.amount:
            self.status = PayableStatus.PAID
        elif self.paid_total > 0:
            self.status = PayableStatus.PARTIAL
        else:
            self.status = PayableStatus.PENDING
        if save:
            self.save(update_fields=["status", "updated_at"])

    def __str__(self):
        return f"{self.supplier} · {self.concept} · ${self.amount:,}"


class SupplierPayment(TimeStampedModel):
    payable = models.ForeignKey(
        Payable,
        on_delete=models.PROTECT,
        related_name="payments",
    )
    amount = models.PositiveIntegerField(help_text="Monto pagado en COP.")
    method = models.CharField(
        max_length=20,
        choices=PaymentMethod.choices,
        default=PaymentMethod.TRANSFER,
    )
    reference = models.CharField(
        max_length=100,
        blank=True,
        help_text="Referencia o número de transferencia.",
    )
    notes = models.TextField(blank=True)
    paid_at = models.DateTimeField(default=timezone.now, db_index=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="supplier_payments_created",
    )

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Pago a proveedor"
        verbose_name_plural = "Pagos a proveedores"
        ordering = ["-paid_at"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount__gt=0),
                name="supplier_payment_amount_positive",
            )
        ]

    def __str__(self):
        return f"{self.payable.supplier} · ${self.amount:,} · {self.paid_at:%Y-%m-%d}"
