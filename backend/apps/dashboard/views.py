import datetime

from drf_spectacular.utils import (
    OpenApiParameter,
    extend_schema,
    inline_serializer,
)
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsStaffRole
from apps.booking.models import Appointment, AppointmentStatus
from apps.catalog.models import Schedule


def _minutes(value):
    return value.hour * 60 + value.minute


class DailySummaryView(APIView):
    """Resumen diario: citas, estado, no-show y ocupación."""

    permission_classes = [IsStaffRole]

    @extend_schema(
        parameters=[OpenApiParameter("date", str, required=True)],
        responses=inline_serializer(
            name="DailySummaryResponse",
            fields={
                "date": serializers.CharField(),
                "total": serializers.IntegerField(),
                "by_status": serializers.DictField(child=serializers.IntegerField()),
                "no_show": serializers.IntegerField(),
                "occupied_minutes": serializers.IntegerField(),
                "capacity_minutes": serializers.IntegerField(),
                "occupancy_rate": serializers.FloatField(),
            },
        ),
    )
    def get(self, request):
        date_raw = request.query_params.get("date")
        if not date_raw:
            return Response(
                {"detail": "El parámetro 'date' es obligatorio (YYYY-MM-DD)."},
                status=400,
            )
        try:
            day = datetime.date.fromisoformat(date_raw)
        except ValueError:
            return Response(
                {"detail": "El parámetro 'date' no es una fecha válida (YYYY-MM-DD)."},
                status=400,
            )

        appointments = Appointment.objects.filter(date=day)

        by_status = {status: 0 for status in AppointmentStatus.values}
        occupied_minutes = 0
        for appointment in appointments:
            by_status[appointment.status] = by_status.get(appointment.status, 0) + 1
            if appointment.status != AppointmentStatus.CANCELLED:
                occupied_minutes += _minutes(appointment.end_time) - _minutes(
                    appointment.start_time
                )

        weekday = day.weekday()
        capacity_minutes = sum(
            _minutes(schedule.end_time) - _minutes(schedule.start_time)
            for schedule in Schedule.objects.filter(
                professional__is_active=True,
                weekday=weekday,
            )
        )
        occupancy_rate = (
            round(occupied_minutes / capacity_minutes, 3) if capacity_minutes else 0
        )

        return Response(
            {
                "date": date_raw,
                "total": appointments.count(),
                "by_status": by_status,
                "no_show": by_status[AppointmentStatus.NO_SHOW],
                "occupied_minutes": occupied_minutes,
                "capacity_minutes": capacity_minutes,
                "occupancy_rate": occupancy_rate,
            }
        )
