import datetime

from django.utils import timezone
from django_filters import rest_framework as drf_filters
from drf_spectacular.utils import (
    OpenApiParameter,
    extend_schema,
    inline_serializer,
)
from rest_framework import filters, mixins, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.roles import is_client, is_professional, is_staff_role
from apps.catalog.models import Professional, Schedule

from .models import Appointment, AppointmentStatus
from .policies import (
    MAX_CLIENT_RESCHEDULES,
    can_client_cancel,
    can_client_reschedule,
    new_start_has_enough_notice,
)
from .serializers import (
    AppointmentCreateSerializer,
    AppointmentSerializer,
    AppointmentUpdateSerializer,
)
from .services import BookingError, OverlapError, available_slots, create_appointment


def _minutes(value):
    return value.hour * 60 + value.minute


def _appointment_start(appointment):
    return timezone.make_aware(
        datetime.datetime.combine(appointment.date, appointment.start_time)
    )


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
                user=request.user,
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

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        """Cancela una cita futura. El queryset ya limita el acceso por rol."""
        appointment = self.get_object()

        if appointment.status in (
            AppointmentStatus.CANCELLED,
            AppointmentStatus.COMPLETED,
        ):
            return Response(
                {"detail": "Esta cita ya no se puede cancelar."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if _appointment_start(appointment) <= timezone.now():
            return Response(
                {"detail": "Solo puedes cancelar citas futuras."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if is_client(request.user) and not can_client_cancel(appointment):
            return Response(
                {
                    "detail": (
                        "Solo puedes cancelar con al menos 12 horas de anticipación. "
                        "Escríbenos por WhatsApp si necesitas ayuda."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        appointment.status = AppointmentStatus.CANCELLED
        appointment.save(update_fields=["status", "updated_at"])
        return Response(AppointmentSerializer(appointment).data)

    @action(detail=True, methods=["post"])
    def reschedule(self, request, pk=None):
        """Mueve una cita futura validando horario, disponibilidad y solapes."""
        appointment = self.get_object()

        if appointment.status in (
            AppointmentStatus.CANCELLED,
            AppointmentStatus.COMPLETED,
        ):
            return Response(
                {"detail": "Esta cita ya no se puede reprogramar."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if is_client(request.user):
            if appointment.reschedule_count >= MAX_CLIENT_RESCHEDULES:
                return Response(
                    {
                        "detail": (
                            "Esta cita ya fue reprogramada una vez. "
                            "Escríbenos por WhatsApp si necesitas moverla de nuevo."
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if not can_client_reschedule(appointment):
                return Response(
                    {
                        "detail": (
                            "Solo puedes reprogramar con al menos 12 horas de anticipación."
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        date_raw = request.data.get("date")
        start_raw = request.data.get("start_time")
        try:
            day = datetime.date.fromisoformat(str(date_raw))
            start = datetime.time.fromisoformat(str(start_raw))
        except (TypeError, ValueError):
            return Response(
                {"detail": "Envia 'date' (YYYY-MM-DD) y 'start_time' (HH:MM)."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        duration = _minutes(appointment.end_time) - _minutes(appointment.start_time)
        if duration <= 0:
            return Response(
                {"detail": "La cita no tiene una duración válida."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        new_start = timezone.make_aware(datetime.datetime.combine(day, start))
        if new_start <= timezone.now():
            return Response(
                {"detail": "La nueva fecha debe ser futura."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if is_client(request.user) and not new_start_has_enough_notice(new_start):
            return Response(
                {
                    "detail": (
                        "La nueva fecha debe tener al menos 12 horas de anticipación."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        new_end = new_start + datetime.timedelta(minutes=duration)
        end_time = new_end.time()

        in_schedule = Schedule.objects.filter(
            professional=appointment.professional,
            weekday=day.weekday(),
            start_time__lte=start,
            end_time__gte=end_time,
        ).exists()
        if not in_schedule:
            return Response(
                {"detail": "La nueva hora está fuera del horario del profesional."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        conflict = (
            Appointment.objects.filter(
                professional=appointment.professional,
                date=day,
                start_time__lt=end_time,
                end_time__gt=start,
            )
            .exclude(pk=appointment.pk)
            .exclude(status=AppointmentStatus.CANCELLED)
            .exists()
        )
        if conflict:
            return Response(
                {"detail": "Ese horario ya está ocupado. Elige otro."},
                status=status.HTTP_409_CONFLICT,
            )

        appointment.date = day
        appointment.start_time = start
        appointment.end_time = end_time
        update_fields = ["date", "start_time", "end_time", "updated_at"]
        if is_client(request.user):
            appointment.reschedule_count += 1
            update_fields.append("reschedule_count")
        appointment.save(update_fields=update_fields)
        return Response(AppointmentSerializer(appointment).data)
