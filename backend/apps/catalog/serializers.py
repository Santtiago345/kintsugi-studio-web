from rest_framework import serializers

from .models import (
    Professional,
    ProfessionalService,
    Schedule,
    ScheduleException,
    Service,
    ServiceCategory,
)


class ServiceCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceCategory
        fields = ["id", "name", "slug", "order"]


class ServiceSerializer(serializers.ModelSerializer):
    category = serializers.CharField(source="category.name", read_only=True)
    category_slug = serializers.CharField(source="category.slug", read_only=True)
    popularity = serializers.SerializerMethodField()

    class Meta:
        model = Service
        fields = [
            "id",
            "name",
            "category",
            "category_slug",
            "price_type",
            "price",
            "price_max",
            "duration_min",
            "duration_max",
            "description",
            "notes",
            "is_active",
            "popularity",
        ]

    def get_popularity(self, obj):
        """Reservas no canceladas; 0 cuando el servicio viene anidado en una cita."""
        return getattr(obj, "popularity", 0)


class ProfessionalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Professional
        fields = ["id", "name", "role", "color", "is_active"]


class ProfessionalServiceSerializer(serializers.ModelSerializer):
    service = serializers.CharField(source="service.name", read_only=True)
    category_slug = serializers.CharField(source="service.category.slug", read_only=True)

    class Meta:
        model = ProfessionalService
        fields = ["id", "service", "category_slug"]


class ScheduleSerializer(serializers.ModelSerializer):
    professional = serializers.CharField(source="professional.name", read_only=True)
    weekday_label = serializers.CharField(source="get_weekday_display", read_only=True)

    class Meta:
        model = Schedule
        fields = [
            "id",
            "professional",
            "weekday",
            "weekday_label",
            "start_time",
            "end_time",
        ]


class ScheduleExceptionSerializer(serializers.ModelSerializer):
    professional = serializers.CharField(source="professional.name", read_only=True)
    reason_label = serializers.CharField(source="get_reason_display", read_only=True)

    class Meta:
        model = ScheduleException
        fields = [
            "id",
            "professional",
            "date",
            "start_time",
            "end_time",
            "reason",
            "reason_label",
        ]
