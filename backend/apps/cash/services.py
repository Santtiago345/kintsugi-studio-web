"""Cálculos compartidos de caja, gastos, cierre y comisiones."""

import datetime
from decimal import ROUND_HALF_UP, Decimal

from django.db.models import Count, Q, Sum

from apps.booking.models import Appointment, AppointmentStatus
from apps.catalog.models import Professional

from .models import (
    AdjustmentKind,
    CommissionAdjustment,
    Expense,
    ExpenseCategory,
    Payment,
    PaymentMethod,
    Settlement,
    SupplierPayment,
)


def _zero_by_choice(choices):
    return {choice.value: 0 for choice in choices}


def day_totals(day):
    """Totales de pagos y gastos de un día, sin congelar.

    Lo usan el resumen diario y el cierre de caja. El cierre guarda una copia de
    estos valores para que los movimientos posteriores no alteren el histórico.
    """
    payments = Payment.objects.filter(paid_at__date=day)
    payment_totals = payments.aggregate(total=Sum("amount"), count=Count("id"))

    by_method = _zero_by_choice(PaymentMethod)
    by_method_count = _zero_by_choice(PaymentMethod)
    for row in payments.values("method").annotate(
        total=Sum("amount"),
        count=Count("id"),
    ):
        by_method[row["method"]] = row["total"] or 0
        by_method_count[row["method"]] = row["count"]

    expenses = Expense.objects.filter(occurred_on=day)
    expense_totals = expenses.aggregate(total=Sum("amount"), count=Count("id"))

    expenses_by_category = _zero_by_choice(ExpenseCategory)
    for row in expenses.values("category").annotate(total=Sum("amount")):
        expenses_by_category[row["category"]] = row["total"] or 0

    cash_expenses = (
        expenses.filter(payment_method=PaymentMethod.CASH).aggregate(
            total=Sum("amount")
        )["total"]
        or 0
    )

    supplier_payments = SupplierPayment.objects.filter(paid_at__date=day)
    supplier_payment_totals = supplier_payments.aggregate(
        total=Sum("amount"),
        count=Count("id"),
    )
    cash_supplier_payments = (
        supplier_payments.filter(method=PaymentMethod.CASH).aggregate(
            total=Sum("amount")
        )["total"]
        or 0
    )

    income_total = payment_totals["total"] or 0
    supplier_payments_total = supplier_payment_totals["total"] or 0
    expenses_total = (expense_totals["total"] or 0) + supplier_payments_total
    expense_count = (expense_totals["count"] or 0) + (
        supplier_payment_totals["count"] or 0
    )
    cash_expenses = cash_expenses + cash_supplier_payments
    cash_income = by_method[PaymentMethod.CASH]

    return {
        "date": day.isoformat(),
        "income_total": income_total,
        "payment_count": payment_totals["count"] or 0,
        "by_method": by_method,
        "by_method_count": by_method_count,
        "expenses_total": expenses_total,
        "expense_count": expense_count,
        "expenses_by_category": expenses_by_category,
        "supplier_payments_total": supplier_payments_total,
        "supplier_payment_count": supplier_payment_totals["count"] or 0,
        "cash_supplier_payments": cash_supplier_payments,
        "cash_income": cash_income,
        "cash_expenses": cash_expenses,
        "expected_cash": cash_income - cash_expenses,
        "net": income_total - expenses_total,
    }


def monday_of(day):
    """Lunes de la semana que contiene `day`."""
    return day - datetime.timedelta(days=day.weekday())


def _commission_amount(sales_total, rate):
    amount = Decimal(sales_total) * Decimal(rate) / Decimal(100)
    return int(amount.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def commission_preview(professional, week_start, commission_rate=None):
    """Vista previa de la liquidación semanal de un profesional.

    La venta se calcula con las citas completadas del periodo. Los descuentos por
    tintes o consumos se toman de los gastos atribuidos al profesional.
    """
    week_start = monday_of(week_start)
    week_end = week_start + datetime.timedelta(days=6)

    appointments = Appointment.objects.filter(
        professional=professional,
        status=AppointmentStatus.COMPLETED,
        date__range=(week_start, week_end),
    )
    sales_total = appointments.aggregate(total=Sum("items__price"))["total"] or 0
    transport_days = appointments.values("date").distinct().count()

    adjustment_totals = CommissionAdjustment.objects.filter(
        professional=professional,
        date__range=(week_start, week_end),
    ).aggregate(
        advances=Sum("amount", filter=Q(kind=AdjustmentKind.ADVANCE)),
        bonuses=Sum("amount", filter=Q(kind=AdjustmentKind.BONUS)),
        deductions=Sum("amount", filter=Q(kind=AdjustmentKind.DEDUCTION)),
    )
    advances_total = adjustment_totals["advances"] or 0
    bonuses_total = adjustment_totals["bonuses"] or 0
    deductions_total = adjustment_totals["deductions"] or 0

    supply_expenses_total = (
        Expense.objects.filter(
            professional=professional,
            occurred_on__range=(week_start, week_end),
        ).aggregate(total=Sum("amount"))["total"]
        or 0
    )

    rate = commission_rate if commission_rate is not None else professional.commission_rate
    commission_amount = _commission_amount(sales_total, rate)
    transport_total = transport_days * professional.transport_daily_rate
    net_total = (
        commission_amount
        + bonuses_total
        + transport_total
        - advances_total
        - deductions_total
        - supply_expenses_total
    )

    settlement = Settlement.objects.filter(
        professional=professional,
        week_start=week_start,
    ).first()

    return {
        "professional": professional.id,
        "professional_name": professional.name,
        "week_start": week_start,
        "week_end": week_end,
        "sales_total": sales_total,
        "commission_rate": rate,
        "commission_amount": commission_amount,
        "advances_total": advances_total,
        "bonuses_total": bonuses_total,
        "deductions_total": deductions_total,
        "supply_expenses_total": supply_expenses_total,
        "transport_days": transport_days,
        "transport_daily_rate": professional.transport_daily_rate,
        "transport_total": transport_total,
        "net_total": net_total,
        "settlement_id": settlement.id if settlement else None,
        "settlement_status": settlement.status if settlement else None,
    }


def commission_previews(week_start, professionals=None):
    week_start = monday_of(week_start)
    if professionals is None:
        professionals = Professional.objects.filter(is_active=True)
    return [
        commission_preview(professional, week_start)
        for professional in professionals
    ]
