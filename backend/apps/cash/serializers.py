from rest_framework import serializers

from apps.booking.models import Appointment
from apps.clients.models import Client

from .models import Payment, PaymentMethod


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
