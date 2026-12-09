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
from apps.catalog.models import Professional

from .models import (
    CashClosing,
    CommissionAdjustment,
    Expense,
    Payment,
    Settlement,
    SettlementStatus,
)
from .serializers import (
    CashClosingCreateSerializer,
    CashClosingSerializer,
    CommissionAdjustmentCreateSerializer,
    CommissionAdjustmentSerializer,
    ExpenseCreateSerializer,
    ExpenseSerializer,
    PaymentCreateSerializer,
    PaymentSerializer,
    SettlementCreateSerializer,
    SettlementPreviewSerializer,
    SettlementSerializer,
)
from .services import commission_preview, commission_previews, day_totals, monday_of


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
        fields = ["category", "payment_method", "professional"]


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


class CommissionAdjustmentFilter(drf_filters.FilterSet):
    date = drf_filters.DateFilter(field_name="date")
    date_from = drf_filters.DateFilter(field_name="date", lookup_expr="gte")
    date_to = drf_filters.DateFilter(field_name="date", lookup_expr="lte")

    class Meta:
        model = CommissionAdjustment
        fields = ["professional", "kind"]


class CommissionAdjustmentViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """Anticipos, bonificaciones y deducciones de la liquidación semanal."""

    queryset = CommissionAdjustment.objects.select_related(
        "professional",
        "created_by",
    )
    serializer_class = CommissionAdjustmentSerializer
    permission_classes = [IsStaffRole]
    filter_backends = [drf_filters.DjangoFilterBackend]
    filterset_class = CommissionAdjustmentFilter
    ordering = ["-date", "-created_at"]

    def create(self, request, *args, **kwargs):
        serializer = CommissionAdjustmentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        adjustment = serializer.save(
            created_by=request.user if request.user.is_authenticated else None
        )
        return Response(
            CommissionAdjustmentSerializer(adjustment).data,
            status=status.HTTP_201_CREATED,
        )


class SettlementFilter(drf_filters.FilterSet):
    week_start = drf_filters.DateFilter(field_name="week_start")
    week_from = drf_filters.DateFilter(field_name="week_start", lookup_expr="gte")
    week_to = drf_filters.DateFilter(field_name="week_start", lookup_expr="lte")

    class Meta:
        model = Settlement
        fields = ["professional", "status"]


class SettlementViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    """Liquidaciones semanales por profesional con valores congelados."""

    queryset = Settlement.objects.select_related("professional", "created_by")
    serializer_class = SettlementSerializer
    permission_classes = [IsStaffRole]
    filter_backends = [drf_filters.DjangoFilterBackend]
    filterset_class = SettlementFilter
    ordering = ["-week_start", "professional__name"]

    def create(self, request, *args, **kwargs):
        serializer = SettlementCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        professional = data["professional"]
        preview = commission_preview(
            professional,
            data["week_start"],
            commission_rate=data.get("commission_rate"),
        )
        transport_days = data.get("transport_days", preview["transport_days"])
        transport_total = transport_days * professional.transport_daily_rate
        net_total = (
            preview["commission_amount"]
            + preview["bonuses_total"]
            + transport_total
            - preview["advances_total"]
            - preview["deductions_total"]
            - preview["supply_expenses_total"]
        )

        settlement = Settlement.objects.create(
            professional=professional,
            week_start=preview["week_start"],
            week_end=preview["week_end"],
            sales_total=preview["sales_total"],
            commission_rate=preview["commission_rate"],
            commission_amount=preview["commission_amount"],
            advances_total=preview["advances_total"],
            bonuses_total=preview["bonuses_total"],
            deductions_total=preview["deductions_total"],
            supply_expenses_total=preview["supply_expenses_total"],
            transport_days=transport_days,
            transport_daily_rate=professional.transport_daily_rate,
            transport_total=transport_total,
            net_total=net_total,
            notes=data.get("notes", ""),
            created_by=request.user if request.user.is_authenticated else None,
        )
        return Response(
            SettlementSerializer(settlement).data,
            status=status.HTTP_201_CREATED,
        )

    def pay(self, request, pk=None):
        settlement = self.get_object()
        if settlement.status == SettlementStatus.PAID:
            return Response(
                {"detail": "La liquidación ya está marcada como pagada."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        settlement.status = SettlementStatus.PAID
        settlement.paid_at = timezone.now()
        settlement.save(update_fields=["status", "paid_at", "updated_at"])
        return Response(SettlementSerializer(settlement).data)


class SettlementPreviewView(APIView):
    """Vista previa de liquidaciones para una semana (una o todas)."""

    permission_classes = [IsStaffRole]

    @extend_schema(
        parameters=[
            OpenApiParameter("week_start", str, required=True),
            OpenApiParameter("professional", int, required=False),
        ],
        responses=SettlementPreviewSerializer(many=True),
    )
    def get(self, request):
        week_raw = request.query_params.get("week_start")
        if not week_raw:
            return Response(
                {"detail": "El parámetro 'week_start' es obligatorio (YYYY-MM-DD)."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            week_start = datetime.date.fromisoformat(week_raw)
        except ValueError:
            return Response(
                {"detail": "El parámetro 'week_start' no es una fecha válida."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        professionals = Professional.objects.filter(is_active=True)
        professional_raw = request.query_params.get("professional")
        if professional_raw:
            try:
                professional_id = int(professional_raw)
            except ValueError:
                return Response(
                    {"detail": "El parámetro 'professional' debe ser un entero."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            professionals = professionals.filter(id=professional_id)
            if not professionals.exists():
                return Response(
                    {"detail": "Profesional no encontrado."},
                    status=status.HTTP_404_NOT_FOUND,
                )

        previews = commission_previews(monday_of(week_start), professionals)
        return Response(SettlementPreviewSerializer(previews, many=True).data)
