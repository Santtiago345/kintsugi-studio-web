from django.utils import timezone
from rest_framework import serializers

from apps.booking.models import Appointment
from apps.catalog.models import Professional
from apps.clients.models import Client

from .models import (
    CashClosing,
    CommissionAdjustment,
    Expense,
    Payable,
    PayableStatus,
    Payment,
    PaymentMethod,
    Settlement,
    Supplier,
    SupplierPayment,
)
from .services import monday_of


class PaymentSerializer(serializers.ModelSerializer):
    client_name = serializers.SerializerMethodField()
    appointment_label = serializers.SerializerMethodField()
    method_label = serializers.CharField(source="get_method_display", read_only=True)
    created_by_name = serializers.CharField(source="created_by.username", read_only=True)

    class Meta:
        model = Payment
        fields = [
            "id",
            "appointment",
            "appointment_label",
            "client",
            "client_name",
            "amount",
            "method",
            "method_label",
            "notes",
            "paid_at",
            "created_by",
            "created_by_name",
        ]
        read_only_fields = fields

    def get_client_name(self, obj):
        if obj.client:
            return obj.client.name
        if obj.appointment:
            return obj.appointment.client_name
        return "Sin clienta"

    def get_appointment_label(self, obj):
        if not obj.appointment:
            return ""
        return (
            f"{obj.appointment.client_name} · "
            f"{obj.appointment.start_time:%H:%M}"
        )


class ExpenseSerializer(serializers.ModelSerializer):
    category_label = serializers.CharField(
        source="get_category_display",
        read_only=True,
    )
    payment_method_label = serializers.CharField(
        source="get_payment_method_display",
        read_only=True,
    )
    professional_name = serializers.CharField(
        source="professional.name",
        read_only=True,
    )
    created_by_name = serializers.CharField(
        source="created_by.username",
        read_only=True,
    )

    class Meta:
        model = Expense
        fields = [
            "id",
            "category",
            "category_label",
            "amount",
            "description",
            "notes",
            "payment_method",
            "payment_method_label",
            "occurred_on",
            "professional",
            "professional_name",
            "created_by",
            "created_by_name",
            "created_at",
        ]
        read_only_fields = fields


class ExpenseCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Expense
        fields = [
            "category",
            "amount",
            "description",
            "notes",
            "payment_method",
            "occurred_on",
            "professional",
        ]

    def validate_description(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Describe el gasto.")
        return value


class CashClosingSerializer(serializers.ModelSerializer):
    closed_by_name = serializers.CharField(
        source="closed_by.username",
        read_only=True,
    )

    class Meta:
        model = CashClosing
        fields = [
            "id",
            "date",
            "total_income",
            "cash_income",
            "total_expenses",
            "cash_expenses",
            "expected_cash",
            "counted_cash",
            "difference",
            "notes",
            "closed_by",
            "closed_by_name",
            "closed_at",
        ]
        read_only_fields = fields


class CashClosingCreateSerializer(serializers.Serializer):
    date = serializers.DateField(required=False)
    counted_cash = serializers.IntegerField(min_value=0)
    notes = serializers.CharField(required=False, allow_blank=True)

    def validate_date(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError(
                "No se puede cerrar la caja de una fecha futura."
            )
        if CashClosing.objects.filter(date=value).exists():
            raise serializers.ValidationError("La caja de ese día ya está cerrada.")
        return value


class CommissionAdjustmentSerializer(serializers.ModelSerializer):
    professional_name = serializers.CharField(
        source="professional.name",
        read_only=True,
    )
    kind_label = serializers.CharField(source="get_kind_display", read_only=True)
    created_by_name = serializers.CharField(
        source="created_by.username",
        read_only=True,
    )

    class Meta:
        model = CommissionAdjustment
        fields = [
            "id",
            "professional",
            "professional_name",
            "date",
            "kind",
            "kind_label",
            "amount",
            "concept",
            "notes",
            "created_by",
            "created_by_name",
            "created_at",
        ]
        read_only_fields = fields


class CommissionAdjustmentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CommissionAdjustment
        fields = ["professional", "date", "kind", "amount", "concept", "notes"]

    def validate_concept(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Escribe el concepto del ajuste.")
        return value


class SettlementSerializer(serializers.ModelSerializer):
    professional_name = serializers.CharField(
        source="professional.name",
        read_only=True,
    )
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    created_by_name = serializers.CharField(
        source="created_by.username",
        read_only=True,
    )

    class Meta:
        model = Settlement
        fields = [
            "id",
            "professional",
            "professional_name",
            "week_start",
            "week_end",
            "sales_total",
            "commission_rate",
            "commission_amount",
            "advances_total",
            "bonuses_total",
            "deductions_total",
            "supply_expenses_total",
            "transport_days",
            "transport_daily_rate",
            "transport_total",
            "net_total",
            "status",
            "status_label",
            "notes",
            "paid_at",
            "created_by",
            "created_by_name",
            "created_at",
        ]
        read_only_fields = fields


class SettlementCreateSerializer(serializers.Serializer):
    professional = serializers.PrimaryKeyRelatedField(
        queryset=Professional.objects.all(),
    )
    week_start = serializers.DateField()
    commission_rate = serializers.IntegerField(
        required=False,
        min_value=0,
        max_value=100,
    )
    transport_days = serializers.IntegerField(required=False, min_value=0)
    notes = serializers.CharField(required=False, allow_blank=True)

    def validate_week_start(self, value):
        week_start = monday_of(value)
        if week_start > monday_of(timezone.localdate()):
            raise serializers.ValidationError(
                "No se puede liquidar una semana futura."
            )
        return week_start

    def validate(self, attrs):
        exists = Settlement.objects.filter(
            professional=attrs["professional"],
            week_start=attrs["week_start"],
        ).exists()
        if exists:
            raise serializers.ValidationError(
                "Ese profesional ya tiene una liquidación para esa semana."
            )
        return attrs


class SettlementPreviewSerializer(serializers.Serializer):
    professional = serializers.IntegerField()
    professional_name = serializers.CharField()
    week_start = serializers.DateField()
    week_end = serializers.DateField()
    sales_total = serializers.IntegerField()
    commission_rate = serializers.IntegerField()
    commission_amount = serializers.IntegerField()
    advances_total = serializers.IntegerField()
    bonuses_total = serializers.IntegerField()
    deductions_total = serializers.IntegerField()
    supply_expenses_total = serializers.IntegerField()
    transport_days = serializers.IntegerField()
    transport_daily_rate = serializers.IntegerField()
    transport_total = serializers.IntegerField()
    net_total = serializers.IntegerField()
    settlement_id = serializers.IntegerField(allow_null=True)
    settlement_status = serializers.CharField(allow_null=True)


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = [
            "id",
            "name",
            "document",
            "contact_name",
            "phone",
            "email",
            "address",
            "notes",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class PayableSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    balance = serializers.SerializerMethodField()
    is_overdue = serializers.BooleanField(read_only=True)
    created_by_name = serializers.CharField(
        source="created_by.username",
        read_only=True,
    )

    class Meta:
        model = Payable
        fields = [
            "id",
            "supplier",
            "supplier_name",
            "concept",
            "invoice_number",
            "amount",
            "paid_total",
            "balance",
            "issue_date",
            "due_date",
            "status",
            "status_label",
            "is_overdue",
            "notes",
            "created_by",
            "created_by_name",
            "created_at",
        ]
        read_only_fields = fields

    def get_balance(self, obj):
        return obj.balance


class PayableCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payable
        fields = [
            "supplier",
            "concept",
            "invoice_number",
            "amount",
            "issue_date",
            "due_date",
            "notes",
        ]

    def validate_concept(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Describe la cuenta por pagar.")
        return value

    def validate(self, attrs):
        issue_date = attrs.get("issue_date") or timezone.localdate()
        if attrs["due_date"] < issue_date:
            raise serializers.ValidationError(
                "La fecha de vencimiento no puede ser anterior a la emisión."
            )
        return attrs


class PayableUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payable
        fields = [
            "concept",
            "invoice_number",
            "amount",
            "issue_date",
            "due_date",
            "notes",
        ]

    def validate_amount(self, value):
        if self.instance and value < self.instance.paid_total:
            raise serializers.ValidationError(
                "El valor no puede ser menor a lo ya pagado."
            )
        return value

    def validate(self, attrs):
        issue_date = attrs.get(
            "issue_date",
            self.instance.issue_date if self.instance else timezone.localdate(),
        )
        due_date = attrs.get(
            "due_date",
            self.instance.due_date if self.instance else issue_date,
        )
        if due_date < issue_date:
            raise serializers.ValidationError(
                "La fecha de vencimiento no puede ser anterior a la emisión."
            )
        return attrs


class SupplierPaymentSerializer(serializers.ModelSerializer):
    payable_label = serializers.SerializerMethodField()
    supplier_name = serializers.CharField(
        source="payable.supplier.name",
        read_only=True,
    )
    method_label = serializers.CharField(
        source="get_method_display",
        read_only=True,
    )
    created_by_name = serializers.CharField(
        source="created_by.username",
        read_only=True,
    )

    class Meta:
        model = SupplierPayment
        fields = [
            "id",
            "payable",
            "payable_label",
            "supplier_name",
            "amount",
            "method",
            "method_label",
            "reference",
            "notes",
            "paid_at",
            "created_by",
            "created_by_name",
        ]
        read_only_fields = fields

    def get_payable_label(self, obj):
        return f"{obj.payable.supplier.name} · {obj.payable.concept}"


class SupplierPaymentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = SupplierPayment
        fields = ["payable", "amount", "method", "reference", "notes"]

    def validate(self, attrs):
        payable = attrs["payable"]
        if payable.status in (PayableStatus.PAID, PayableStatus.VOID):
            raise serializers.ValidationError(
                "La cuenta por pagar ya está cerrada."
            )
        if attrs["amount"] > payable.balance:
            raise serializers.ValidationError(
                f"El pago supera el saldo pendiente (${payable.balance:,})."
            )
        return attrs


class PayableSummarySerializer(serializers.Serializer):
    pending_total = serializers.IntegerField()
    pending_count = serializers.IntegerField()
    overdue_total = serializers.IntegerField()
    overdue_count = serializers.IntegerField()
    due_soon_total = serializers.IntegerField()
    paid_this_month = serializers.IntegerField()
    supplier_count = serializers.IntegerField()


class PaymentCreateSerializer(serializers.Serializer):
    appointment = serializers.PrimaryKeyRelatedField(
        queryset=Appointment.objects.all(),
        required=False,
        allow_null=True,
    )
    client = serializers.PrimaryKeyRelatedField(
        queryset=Client.objects.all(),
        required=False,
        allow_null=True,
    )
    amount = serializers.IntegerField(min_value=1)
    method = serializers.ChoiceField(
        choices=PaymentMethod.choices,
        default=PaymentMethod.CASH,
    )
    notes = serializers.CharField(required=False, allow_blank=True)
    mark_completed = serializers.BooleanField(required=False, default=False)
