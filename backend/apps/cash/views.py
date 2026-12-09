import datetime

from django.db import transaction
from django.db.models import F, Q, Sum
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
    Payable,
    PayableStatus,
    Payment,
    Settlement,
    SettlementStatus,
    Supplier,
    SupplierPayment,
)
from .serializers import (
    CashClosingCreateSerializer,
    CashClosingSerializer,
    CommissionAdjustmentCreateSerializer,
    CommissionAdjustmentSerializer,
    ExpenseCreateSerializer,
    ExpenseSerializer,
    PayableCreateSerializer,
    PayableSerializer,
    PayableSummarySerializer,
    PayableUpdateSerializer,
    PaymentCreateSerializer,
    PaymentSerializer,
    SettlementCreateSerializer,
    SettlementPreviewSerializer,
    SettlementSerializer,
    SupplierPaymentCreateSerializer,
    SupplierPaymentSerializer,
    SupplierSerializer,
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
                "supplier_payments_total": serializers.IntegerField(),
                "supplier_payment_count": serializers.IntegerField(),
                "cash_supplier_payments": serializers.IntegerField(),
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
                "supplier_payments_total": totals["supplier_payments_total"],
                "supplier_payment_count": totals["supplier_payment_count"],
                "cash_supplier_payments": totals["cash_supplier_payments"],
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


class SupplierFilter(drf_filters.FilterSet):
    class Meta:
        model = Supplier
        fields = ["is_active"]


class SupplierViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    """Proveedores del estudio."""

    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    permission_classes = [IsStaffRole]
    filter_backends = [drf_filters.DjangoFilterBackend]
    filterset_class = SupplierFilter
    ordering = ["name"]


class PayableFilter(drf_filters.FilterSet):
    due_from = drf_filters.DateFilter(field_name="due_date", lookup_expr="gte")
    due_to = drf_filters.DateFilter(field_name="due_date", lookup_expr="lte")
    overdue = drf_filters.BooleanFilter(method="filter_overdue")

    class Meta:
        model = Payable
        fields = ["supplier", "status"]

    def filter_overdue(self, queryset, name, value):
        today = timezone.localdate()
        closed = (PayableStatus.PAID, PayableStatus.VOID)
        if value:
            return queryset.filter(due_date__lt=today).exclude(status__in=closed)
        return queryset.filter(
            Q(due_date__gte=today) | Q(status__in=closed)
        )


class PayableViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    """Cuentas por pagar con saldo y vencimiento."""

    queryset = Payable.objects.select_related("supplier", "created_by")
    serializer_class = PayableSerializer
    permission_classes = [IsStaffRole]
    filter_backends = [drf_filters.DjangoFilterBackend]
    filterset_class = PayableFilter
    ordering = ["due_date", "id"]

    def get_serializer_class(self):
        if self.action == "create":
            return PayableCreateSerializer
        if self.action in ("update", "partial_update"):
            return PayableUpdateSerializer
        return PayableSerializer

    def create(self, request, *args, **kwargs):
        serializer = PayableCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payable = serializer.save(
            created_by=request.user if request.user.is_authenticated else None
        )
        return Response(
            PayableSerializer(payable).data,
            status=status.HTTP_201_CREATED,
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = PayableUpdateSerializer(
            instance,
            data=request.data,
            partial=partial,
        )
        serializer.is_valid(raise_exception=True)
        payable = serializer.save()
        payable.refresh_status()
        return Response(PayableSerializer(payable).data)


class SupplierPaymentFilter(drf_filters.FilterSet):
    supplier = drf_filters.NumberFilter(field_name="payable__supplier")
    date = drf_filters.DateFilter(field_name="paid_at", lookup_expr="date")
    date_from = drf_filters.DateFilter(field_name="paid_at", lookup_expr="date__gte")
    date_to = drf_filters.DateFilter(field_name="paid_at", lookup_expr="date__lte")

    class Meta:
        model = SupplierPayment
        fields = ["payable", "method"]


class SupplierPaymentViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    """Pagos aplicados a cuentas por pagar."""

    queryset = SupplierPayment.objects.select_related(
        "payable",
        "payable__supplier",
        "created_by",
    )
    serializer_class = SupplierPaymentSerializer
    permission_classes = [IsStaffRole]
    filter_backends = [drf_filters.DjangoFilterBackend]
    filterset_class = SupplierPaymentFilter
    ordering = ["-paid_at"]

    def create(self, request, *args, **kwargs):
        serializer = SupplierPaymentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        with transaction.atomic():
            payable = Payable.objects.select_for_update().get(
                pk=data["payable"].pk
            )
            if payable.status in (PayableStatus.PAID, PayableStatus.VOID):
                return Response(
                    {"detail": "La cuenta por pagar ya está cerrada."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if data["amount"] > payable.balance:
                return Response(
                    {
                        "detail": (
                            "El pago supera el saldo pendiente "
                            f"(${payable.balance:,})."
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            payment = SupplierPayment.objects.create(
                payable=payable,
                amount=data["amount"],
                method=data.get("method", "transfer"),
                reference=data.get("reference", ""),
                notes=data.get("notes", ""),
                created_by=request.user if request.user.is_authenticated else None,
            )
            payable.paid_total += data["amount"]
            payable.save(update_fields=["paid_total", "updated_at"])
            payable.refresh_status()

        return Response(
            SupplierPaymentSerializer(payment).data,
            status=status.HTTP_201_CREATED,
        )


class PayableSummaryView(APIView):
    """Totales de cuentas por pagar y pagos del mes."""

    permission_classes = [IsStaffRole]

    @extend_schema(responses=PayableSummarySerializer)
    def get(self, request):
        today = timezone.localdate()
        month_start = today.replace(day=1)
        open_statuses = (PayableStatus.PENDING, PayableStatus.PARTIAL)
        open_payables = Payable.objects.filter(status__in=open_statuses)
        balance_expression = Sum(F("amount") - F("paid_total"))

        pending_total = (
            open_payables.aggregate(total=balance_expression)["total"] or 0
        )
        overdue_payables = open_payables.filter(due_date__lt=today)
        overdue_total = (
            overdue_payables.aggregate(total=balance_expression)["total"] or 0
        )
        due_soon = open_payables.filter(
            due_date__gte=today,
            due_date__lte=today + datetime.timedelta(days=7),
        )
        due_soon_total = due_soon.aggregate(total=balance_expression)["total"] or 0

        paid_this_month = (
            SupplierPayment.objects.filter(
                paid_at__date__gte=month_start,
                paid_at__date__lte=today,
            ).aggregate(total=Sum("amount"))["total"]
            or 0
        )

        return Response(
            {
                "pending_total": pending_total,
                "pending_count": open_payables.count(),
                "overdue_total": overdue_total,
                "overdue_count": overdue_payables.count(),
                "due_soon_total": due_soon_total,
                "paid_this_month": paid_this_month,
                "supplier_count": Supplier.objects.filter(is_active=True).count(),
            }
        )
