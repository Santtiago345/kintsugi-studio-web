"""Cálculos compartidos de caja, gastos y cierre diario."""

from django.db.models import Count, Sum

from .models import Expense, ExpenseCategory, Payment, PaymentMethod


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
    income_total = payment_totals["total"] or 0
    expenses_total = expense_totals["total"] or 0
    cash_income = by_method[PaymentMethod.CASH]

    return {
        "date": day.isoformat(),
        "income_total": income_total,
        "payment_count": payment_totals["count"] or 0,
        "by_method": by_method,
        "by_method_count": by_method_count,
        "expenses_total": expenses_total,
        "expense_count": expense_totals["count"] or 0,
        "expenses_by_category": expenses_by_category,
        "cash_income": cash_income,
        "cash_expenses": cash_expenses,
        "expected_cash": cash_income - cash_expenses,
        "net": income_total - expenses_total,
    }
