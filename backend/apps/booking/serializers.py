from rest_framework import serializers

from apps.catalog.models import Professional, Service
from apps.catalog.serializers import ServiceSerializer
from apps.clients.models import Client

from .models import Appointment, AppointmentItem
from .policies import can_client_cancel, can_client_reschedule


class AppointmentItemSerializer(serializers.ModelSerializer):
    service = ServiceSerializer(read_only=True)

    class Meta:
        model = AppointmentItem
        fields = ["id", "service", "price", "duration_min"]


class AppointmentSerializer(serializers.ModelSerializer):
    professional = serializers.CharField(source="professional.name", read_only=True)
    professional_id = serializers.IntegerField(read_only=True)
    duration_min = serializers.SerializerMethodField()
    items = AppointmentItemSerializer(many=True, read_only=True)
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    reschedule_count = serializers.IntegerField(read_only=True)
    can_cancel = serializers.SerializerMethodField()
    can_reschedule = serializers.SerializerMethodField()

    class Meta:
        model = Appointment
        fields = [
            "id",
            "professional",
            "professional_id",
            "duration_min",
            "client",
            "client_name",
            "client_phone",
            "client_email",
            "date",
            "start_time",
            "end_time",
            "status",
            "status_label",
            "notes",
            "reschedule_count",
            "can_cancel",
            "can_reschedule",
            "items",
        ]

    def get_duration_min(self, obj):
        start = obj.start_time.hour * 60 + obj.start_time.minute
        end = obj.end_time.hour * 60 + obj.end_time.minute
        return max(end - start, 0)

    def get_can_cancel(self, obj):
        return can_client_cancel(obj)

    def get_can_reschedule(self, obj):
        return can_client_reschedule(obj)


class AppointmentCreateSerializer(serializers.Serializer):
    professional = serializers.PrimaryKeyRelatedField(
        queryset=Professional.objects.filter(is_active=True)
    )
    services = serializers.PrimaryKeyRelatedField(
        queryset=Service.objects.filter(is_active=True),
        many=True,
    )
    client = serializers.PrimaryKeyRelatedField(
        queryset=Client.objects.filter(is_active=True),
        required=False,
        allow_null=True,
    )
    date = serializers.DateField()
    start_time = serializers.TimeField()
    client_name = serializers.CharField(max_length=120)
    client_phone = serializers.CharField(max_length=30, required=False, allow_blank=True)
    client_email = serializers.EmailField(required=False, allow_blank=True)
    notes = serializers.CharField(required=False, allow_blank=True)

    def validate_services(self, value):
        if not value:
            raise serializers.ValidationError("Debe incluir al menos un servicio.")
        return value


class AppointmentUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = ["status", "notes", "client"]
