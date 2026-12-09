from django.utils import timezone
from rest_framework import serializers

from apps.booking.models import Appointment
from apps.clients.models import Client

from .models import CashClosing, Expense, Payment, PaymentMethod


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
