"""Políticas de la cita para el portal de la clienta.

La clienta puede cancelar o reprogramar hasta 12 horas antes y solo puede
reprogramar una vez. El personal del salón conserva la capacidad operativa de
mover citas sin consumir esa cuota.
"""

import datetime

from django.utils import timezone

RESCHEDULE_WINDOW_HOURS = 12
MAX_CLIENT_RESCHEDULES = 1
ACTIVE_STATUSES = {"pending", "confirmed"}


def appointment_start(appointment):
    """Inicio de la cita como datetime consciente de la zona horaria."""
    return timezone.make_aware(
        datetime.datetime.combine(appointment.date, appointment.start_time)
    )


def within_client_window(appointment, now=None):
    """True si todavía faltan al menos 12 horas para la cita."""
    now = now or timezone.now()
    return appointment_start(appointment) - now >= datetime.timedelta(
        hours=RESCHEDULE_WINDOW_HOURS
    )


def can_client_cancel(appointment, now=None):
    return (
        appointment.status in ACTIVE_STATUSES
        and within_client_window(appointment, now)
    )


def can_client_reschedule(appointment, now=None):
    return (
        can_client_cancel(appointment, now)
        and appointment.reschedule_count < MAX_CLIENT_RESCHEDULES
    )


def new_start_has_enough_notice(new_start, now=None):
    """La nueva fecha también debe respetar la ventana de 12 horas."""
    now = now or timezone.now()
    return new_start - now >= datetime.timedelta(hours=RESCHEDULE_WINDOW_HOURS)
