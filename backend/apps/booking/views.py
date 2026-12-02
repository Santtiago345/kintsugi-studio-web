import datetime

from django_filters import rest_framework as drf_filters
from drf_spectacular.utils import (
    OpenApiParameter,
    extend_schema,
    inline_serializer,
)
from rest_framework import filters, mixins, serializers, status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.roles import is_client, is_professional, is_staff_role
from apps.catalog.models import Professional

from .models import Appointment
from .serializers import (
    AppointmentCreateSerializer,
    AppointmentSerializer,
    AppointmentUpdateSerializer,
)
from .services import BookingError, OverlapError, available_slots, create_appointment


class AppointmentFilter(drf_filters.FilterSet):
    date_from = drf_filters.DateFilter(field_name="date", lookup_expr="gte")
    date_to = drf_filters.DateFilter(field_name="date", lookup_expr="lte")

    class Meta:
        model = Appointment
        fields = ["date", "professional", "status", "client", "date_from", "date_to"]


class AvailabilityView(APIView):
    """Devuelve los huecos libres de un profesional para una fecha y duración dadas."""

    permission_classes = [AllowAny]

    @extend_schema(
        parameters=[
            OpenApiParameter("professional", int, required=True),
            OpenApiParameter("date", str, required=True),
            OpenApiParameter("duration", int, required=True),
        ],
        responses=inline_serializer(
            name="AvailabilityResponse",
            fields={
                "professional": serializers.CharField(),
                "date": serializers.CharField(),
                "duration": serializers.IntegerField(),
                "slots": serializers.ListField(
                    child=inline_serializer(
                        name="AvailabilitySlot",
                        fields={
                            "start": serializers.CharField(),
                            "end": serializers.CharField(),
                        },
                    )
                ),
            },
        ),
    )
    def get(self, request):
        params = request.query_params

        try:
            professional_id = int(params.get("professional", ""))
        except (TypeError, ValueError):
            return Response(
                {"detail": "El parámetro 'professional' es obligatorio y numérico."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        date_raw = params.get("date")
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

        try:
            duration = int(params.get("duration", ""))
        except (TypeError, ValueError):
            return Response(
                {"detail": "El parámetro 'duration' es obligatorio y en minutos."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if duration <= 0:
            return Response(
                {"detail": "El parámetro 'duration' debe ser positivo."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            professional = Professional.objects.get(pk=professional_id, is_active=True)
        except Professional.DoesNotExist:
            return Response(
                {"detail": "Profesional no encontrado o inactivo."},
                status=status.HTTP_404_NOT_FOUND,
            )

        slots = available_slots(professional, day, duration)
        return Response(
            {
                "professional": professional.name,
                "date": date_raw,
                "duration": duration,
                "slots": slots,
            }
        )


class AppointmentViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Appointment.objects.select_related("professional").prefetch_related(
        "items__service"
    )
    serializer_class = AppointmentSerializer
    filter_backends = [drf_filters.DjangoFilterBackend, filters.OrderingFilter]
    filterset_class = AppointmentFilter
    ordering_fields = ["date", "start_time"]
    ordering = ["date", "start_time"]

    def get_permissions(self):
        if self.action == "create":
            return [AllowAny()]
        return [IsAuthenticated()]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if not user or not user.is_authenticated:
            return queryset.none()
        if is_staff_role(user):
            return queryset
        if is_professional(user):
            return queryset.filter(professional__user=user)
        if is_client(user):
            return queryset.filter(client__user=user)
        return queryset.none()

    def get_serializer_class(self):
        if self.action == "create":
            return AppointmentCreateSerializer
        if self.action in ("update", "partial_update"):
            return AppointmentUpdateSerializer
        return AppointmentSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        # Solo el staff puede vincular una cita a una ficha de cliente existente.
        client_obj = data.get("client") if is_staff_role(request.user) else None

        try:
            appointment = create_appointment(
                professional=data["professional"],
                date=data["date"],
                start_time=data["start_time"],
                services=data["services"],
                client_name=data["client_name"],
                client_phone=data.get("client_phone", ""),
                client_email=data.get("client_email", ""),
                notes=data.get("notes", ""),
                client=client_obj,
            )
        except OverlapError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_409_CONFLICT)
        except BookingError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            AppointmentSerializer(appointment).data,
            status=status.HTTP_201_CREATED,
        )

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        user = request.user
        allowed = is_staff_role(user) or (
            is_professional(user) and instance.professional.user_id == user.id
        )
        if not allowed:
            return Response(
                {"detail": "No tienes permiso para modificar esta cita."},
                status=status.HTTP_403_FORBIDDEN,
            )
        if not is_staff_role(user) and "client" in request.data:
            return Response(
                {"detail": "Solo administradores pueden reasignar la clienta."},
                status=status.HTTP_403_FORBIDDEN,
            )

        partial = kwargs.pop("partial", False)
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(AppointmentSerializer(instance).data)
