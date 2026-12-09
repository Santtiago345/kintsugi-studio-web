import datetime

from django.utils import timezone
from django_filters import rest_framework as drf_filters
from drf_spectacular.utils import (
    OpenApiParameter,
    extend_schema,
    inline_serializer,
)
from rest_framework import mixins, serializers, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsStaffRole

from .models import CashClosing, Expense, Payment
from .serializers import (
    CashClosingCreateSerializer,
    CashClosingSerializer,
    ExpenseCreateSerializer,
    ExpenseSerializer,
    PaymentCreateSerializer,
    PaymentSerializer,
)
from .services import day_totals


class PaymentFilter(drf_filters.FilterSet):
    date = drf_filters.DateFilter(field_name="paid_at", lookup_expr="date")
    date_from = drf_filters.DateFilter(field_name="paid_at", lookup_expr="date__gte")
    date_to = drf_filters.DateFilter(field_name="paid_at", lookup_expr="date__lte")

    class Meta:
        model = Payment
        fields = ["method", "appointment", "client"]


class PaymentViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Payment.objects.select_related(
        "appointment",
        "client",
        "created_by",
    )
    serializer_class = PaymentSerializer
    permission_classes = [IsStaffRole]
    filter_backends = [drf_filters.DjangoFilterBackend]
    filterset_class = PaymentFilter
    ordering = ["-paid_at"]

    def get_serializer_class(self):
        if self.action == "create":
            return PaymentCreateSerializer
        return PaymentSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        appointment = data.get("appointment")
        client = data.get("client")
        if client is None and appointment is not None:
            client = appointment.client

        payment = Payment.objects.create(
            appointment=appointment,
            client=client,
            amount=data["amount"],
            method=data["method"],
            notes=data.get("notes", ""),
            created_by=request.user if request.user.is_authenticated else None,
        )

        if data.get("mark_completed") and appointment is not None:
            if appointment.status != "cancelled":
                appointment.status = "completed"
                appointment.save(update_fields=["status", "updated_at"])

        return Response(
            PaymentSerializer(payment).data,
            status=status.HTTP_201_CREATED,
        )


class DailyCashSummaryView(APIView):
    """Resumen de caja del día: ingresos, gastos, métodos y efectivo esperado."""

    permission_classes = [IsStaffRole]

    @extend_schema(
        parameters=[OpenApiParameter("date", str, required=True)],
        responses=inline_serializer(
            name="DailyCashSummaryResponse",
            fields={
                "date": serializers.CharField(),
                "total": serializers.IntegerField(),
                "count": serializers.IntegerField(),
                "by_method": serializers.DictField(child=serializers.IntegerField()),
                "by_method_count": serializers.DictField(
                    child=serializers.IntegerField()
                ),
                "expenses_total": serializers.IntegerField(),
                "expense_count": serializers.IntegerField(),
                "expenses_by_category": serializers.DictField(
                    child=serializers.IntegerField()
                ),
                "cash_income": serializers.IntegerField(),
                "cash_expenses": serializers.IntegerField(),
                "expected_cash": serializers.IntegerField(),
                "net": serializers.IntegerField(),
            },
        ),
    )
    def get(self, request):
        date_raw = request.query_params.get("date")
        if not date_raw:
            return Response(
                {"detail": "El parámetro 'date' es obligatorio (YYYY-MM-DD)."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            day = datetime.date.fromisoformat(date_raw)
        except ValueError:
            return Response(
                {"detail": "El parámetro 'date' no es una fecha válida (YYYY-MM-DD)."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        totals = day_totals(day)

        return Response(
            {
                "date": totals["date"],
                "total": totals["income_total"],
                "count": totals["payment_count"],
                "by_method": totals["by_method"],
                "by_method_count": totals["by_method_count"],
                "expenses_total": totals["expenses_total"],
                "expense_count": totals["expense_count"],
                "expenses_by_category": totals["expenses_by_category"],
                "cash_income": totals["cash_income"],
                "cash_expenses": totals["cash_expenses"],
                "expected_cash": totals["expected_cash"],
                "net": totals["net"],
            }
        )


class ExpenseFilter(drf_filters.FilterSet):
    date = drf_filters.DateFilter(field_name="occurred_on")
    date_from = drf_filters.DateFilter(field_name="occurred_on", lookup_expr="gte")
    date_to = drf_filters.DateFilter(field_name="occurred_on", lookup_expr="lte")

    class Meta:
        model = Expense
        fields = ["category", "payment_method"]


class ExpenseViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """Gastos operativos del estudio, filtrables por fecha y categoría."""

    queryset = Expense.objects.select_related("created_by")
    serializer_class = ExpenseSerializer
    permission_classes = [IsStaffRole]
    filter_backends = [drf_filters.DjangoFilterBackend]
    filterset_class = ExpenseFilter
    ordering = ["-occurred_on", "-created_at"]

    def create(self, request, *args, **kwargs):
        serializer = ExpenseCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        expense = serializer.save(
            created_by=request.user if request.user.is_authenticated else None
        )
        return Response(
            ExpenseSerializer(expense).data,
            status=status.HTTP_201_CREATED,
        )


class CashClosingFilter(drf_filters.FilterSet):
    date_from = drf_filters.DateFilter(field_name="date", lookup_expr="gte")
    date_to = drf_filters.DateFilter(field_name="date", lookup_expr="lte")

    class Meta:
        model = CashClosing
        fields = ["date"]


class CashClosingViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    """Cierres diarios de caja con totales congelados."""

    queryset = CashClosing.objects.select_related("closed_by")
    serializer_class = CashClosingSerializer
    permission_classes = [IsStaffRole]
    filter_backends = [drf_filters.DjangoFilterBackend]
    filterset_class = CashClosingFilter
    ordering = ["-date"]

    def create(self, request, *args, **kwargs):
        serializer = CashClosingCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        day = data.get("date") or timezone.localdate()
        if CashClosing.objects.filter(date=day).exists():
            return Response(
                {"detail": "La caja de ese día ya está cerrada."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        totals = day_totals(day)
        counted_cash = data["counted_cash"]
        closing = CashClosing.objects.create(
            date=day,
            total_income=totals["income_total"],
            cash_income=totals["cash_income"],
            total_expenses=totals["expenses_total"],
            cash_expenses=totals["cash_expenses"],
            expected_cash=totals["expected_cash"],
            counted_cash=counted_cash,
            difference=counted_cash - totals["expected_cash"],
            notes=data.get("notes", ""),
            closed_by=request.user if request.user.is_authenticated else None,
            closed_at=timezone.now(),
        )
        return Response(
            CashClosingSerializer(closing).data,
            status=status.HTTP_201_CREATED,
        )
