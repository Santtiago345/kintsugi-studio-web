from django.db import models
from simple_history.models import HistoricalRecords

from apps.catalog.models import Professional, Service, TimeStampedModel


class AppointmentStatus(models.TextChoices):
    PENDING = "pending", "Pendiente"
    CONFIRMED = "confirmed", "Confirmada"
    COMPLETED = "completed", "Completada"
    CANCELLED = "cancelled", "Cancelada"
    NO_SHOW = "no_show", "No asistió"


class Appointment(TimeStampedModel):
    professional = models.ForeignKey(
        Professional,
        on_delete=models.PROTECT,
        related_name="appointments",
    )
    client = models.ForeignKey(
        "clients.Client",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="appointments",
    )
    client_name = models.CharField(max_length=120)
    client_phone = models.CharField(max_length=30, blank=True)
    client_email = models.EmailField(blank=True)
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    status = models.CharField(
        max_length=10,
        choices=AppointmentStatus.choices,
        default=AppointmentStatus.PENDING,
    )
    notes = models.TextField(blank=True)
    reschedule_count = models.PositiveSmallIntegerField(
        default=0,
        help_text=(
            "Reprogramaciones hechas por la clienta. La política permite una; "
            "el personal no consume esta cuota."
        ),
    )

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Cita"
        verbose_name_plural = "Citas"
        ordering = ["date", "start_time"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(start_time__lt=models.F("end_time")),
                name="appt_start_lt_end",
            )
        ]

    def __str__(self):
        return (
            f"{self.client_name} · {self.date} "
            f"{self.start_time}–{self.end_time} ({self.get_status_display()})"
        )


class AppointmentItem(TimeStampedModel):
    appointment = models.ForeignKey(
        Appointment,
        on_delete=models.CASCADE,
        related_name="items",
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        related_name="appointment_items",
    )
    price = models.PositiveIntegerField(
        default=0,
        help_text="Precio al momento de agendar.",
    )
    duration_min = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Duración reservada al momento de agendar.",
    )

    class Meta:
        verbose_name = "Servicio de la cita"
        verbose_name_plural = "Servicios de la cita"
        ordering = ["id"]

    def __str__(self):
        return f"{self.service} · {self.appointment}"
