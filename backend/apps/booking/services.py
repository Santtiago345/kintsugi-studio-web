"""Motor de disponibilidad y creación de citas."""

from datetime import datetime, timedelta

from django.db import transaction

from apps.catalog.models import Professional, Schedule, ScheduleException
from apps.clients.services import resolve_booking_client

from .models import Appointment, AppointmentItem, AppointmentStatus

# Granularidad con la que se ofrecen los huecos libres.
SLOT_STEP_MINUTES = 15

# Anticipación mínima para reservar. Pendiente de confirmar con el cliente
# (supuesto temporal documentado: 2 horas).
LEAD_TIME_MINUTES = 0


class BookingError(Exception):
    """Error de dominio al agendar una cita."""


class OverlapError(BookingError):
    """La cita se solapa con otra existente del mismo profesional."""


def reserved_duration(service):
    """Duración que la agenda reserva: el límite superior si hay rango, si no la fija."""
    duration = service.duration_max or service.duration_min
    if duration is None:
        raise BookingError(
            f"El servicio '{service.name}' no tiene una duración confirmada."
        )
    return duration


def _work_windows(professional, day):
    """Ventanas de atención de un profesional para un día, aplicando excepciones."""
    schedules = list(
        Schedule.objects.filter(
            professional=professional,
            weekday=day.weekday(),
        ).order_by("start_time")
    )
    if not schedules:
        return []

    exception = ScheduleException.objects.filter(
        professional=professional,
        date=day,
    ).first()

    if exception is not None:
        if exception.reason == ScheduleException.Reason.REST:
            return []
        if (
            exception.reason == ScheduleException.Reason.HOLIDAY
            and exception.start_time is None
            and exception.end_time is None
        ):
            return []

    windows = []
    for schedule in schedules:
        start = schedule.start_time
        end = schedule.end_time
        if exception is not None and exception.start_time is not None:
            start = exception.start_time
        if exception is not None and exception.end_time is not None:
            end = exception.end_time
        if start < end:
            windows.append((start, end))
    return windows


def _busy_intervals(professional, day):
    return list(
        Appointment.objects.filter(professional=professional, date=day)
        .exclude(status=AppointmentStatus.CANCELLED)
        .values_list("start_time", "end_time")
    )


def _combine(day, time):
    return datetime.combine(day, time)


def _to_time(value):
    if isinstance(value, str):
        return datetime.strptime(value, "%H:%M").time()
    return value


def _is_free(start, end, busy):
    for busy_start, busy_end in busy:
        if start < busy_end and end > busy_start:
            return False
    return True


def available_slots(professional, day, duration_min):
    """Huecos libres alineados a SLOT_STEP_MINUTES dentro de las ventanas del profesional."""
    if duration_min <= 0:
        return []

    windows = _work_windows(professional, day)
    if not windows:
        return []

    busy = _busy_intervals(professional, day)
    step = timedelta(minutes=SLOT_STEP_MINUTES)
    duration = timedelta(minutes=duration_min)

    slots = []
    for window_start, window_end in windows:
        cursor = _combine(day, window_start)
        window_end_dt = _combine(day, window_end)
        while cursor + duration <= window_end_dt:
            slot_end = cursor + duration
            if _is_free(cursor.time(), slot_end.time(), busy):
                slots.append(
                    {
                        "start": cursor.time().isoformat(timespec="minutes"),
                        "end": slot_end.time().isoformat(timespec="minutes"),
                    }
                )
            cursor += step
    return slots


@transaction.atomic
def create_appointment(
    *,
    professional,
    date,
    start_time,
    services,
    client_name,
    client_phone="",
    client_email="",
    notes="",
    client=None,
    user=None,
):
    """Crea una cita validando que no se solape; serializa con lock sobre el profesional.

    Si no llega una ficha explícita (reserva pública), resuelve o crea la ficha de
    CRM por teléfono/correo para que la cita aparezca en el historial del cliente.
    """
    professional = Professional.objects.select_for_update().get(pk=professional.pk)

    if not professional.is_active:
        raise BookingError("El profesional no está activo.")

    if not services:
        raise BookingError("La cita debe incluir al menos un servicio.")

    durations = [reserved_duration(service) for service in services]
    total = sum(durations)
    if total <= 0:
        raise BookingError("La cita no tiene una duración válida.")

    start_dt = _combine(date, _to_time(start_time))
    end_time = (start_dt + timedelta(minutes=total)).time()

    overlapping = (
        Appointment.objects.filter(professional=professional, date=date)
        .exclude(status=AppointmentStatus.CANCELLED)
        .filter(start_time__lt=end_time, end_time__gt=start_time)
    )
    if overlapping.exists():
        raise OverlapError("El horario ya está ocupado para este profesional.")

    if client is None:
        client = resolve_booking_client(
            name=client_name,
            phone=client_phone,
            email=client_email,
            user=user,
        )

    appointment = Appointment.objects.create(
        professional=professional,
        client=client,
        client_name=client_name,
        client_phone=client_phone,
        client_email=client_email,
        date=date,
        start_time=start_time,
        end_time=end_time,
        status=AppointmentStatus.PENDING,
        notes=notes,
    )

    for service in services:
        AppointmentItem.objects.create(
            appointment=appointment,
            service=service,
            price=service.price,
            duration_min=reserved_duration(service),
        )

    return appointment
