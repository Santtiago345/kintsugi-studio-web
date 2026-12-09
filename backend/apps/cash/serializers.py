from django.utils import timezone
from rest_framework import serializers

from apps.booking.models import Appointment
from apps.catalog.models import Professional
from apps.clients.models import Client

from .models import (
    CashClosing,
    CommissionAdjustment,
    Expense,
    Payment,
    PaymentMethod,
    Settlement,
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
