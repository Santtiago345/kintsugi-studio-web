from django.conf import settings
from django.core.validators import MaxValueValidator
from django.db import models
from simple_history.models import HistoricalRecords


class PriceType(models.TextChoices):
    FIXED = "fixed", "Fijo"
    FROM = "from", "Desde"
    RANGE = "range", "Rango"


class Weekday(models.IntegerChoices):
    MONDAY = 0, "Lunes"
    TUESDAY = 1, "Martes"
    WEDNESDAY = 2, "Miércoles"
    THURSDAY = 3, "Jueves"
    FRIDAY = 4, "Viernes"
    SATURDAY = 5, "Sábado"
    SUNDAY = 6, "Domingo"


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class ServiceCategory(TimeStampedModel):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=80, unique=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class Service(TimeStampedModel):
    name = models.CharField(max_length=160)
    category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.PROTECT,
        related_name="services",
    )
    price_type = models.CharField(
        max_length=10,
        choices=PriceType.choices,
        default=PriceType.FIXED,
    )
    price = models.PositiveIntegerField(
        default=0,
        help_text="Precio fijo, o mínimo para 'desde' y 'rango'.",
    )
    price_max = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Precio máximo para 'rango'.",
    )
    duration_min = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Duración mínima en minutos.",
    )
    duration_max = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Duración máxima en minutos; la agenda reserva el límite superior.",
    )
    description = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Servicio"
        verbose_name_plural = "Servicios"
        ordering = ["category__order", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["name", "category"],
                name="uniq_service_name_category",
            )
        ]

    def __str__(self):
        return self.name


class Professional(TimeStampedModel):
    name = models.CharField(max_length=80, unique=True)
    role = models.CharField(max_length=120, blank=True)
    color = models.CharField(max_length=9, default="#C9A04A")
    is_active = models.BooleanField(default=True)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="professional_profile",
        help_text="Usuario que puede consultar la agenda de este profesional.",
    )
    commission_rate = models.PositiveSmallIntegerField(
        default=55,
        validators=[MaxValueValidator(100)],
        help_text="Porcentaje de comisión del profesional sobre las ventas.",
    )
    transport_daily_rate = models.PositiveIntegerField(
        default=7100,
        help_text="Auxilio de transporte por día trabajado en COP; 0 si no aplica.",
    )

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Profesional"
        verbose_name_plural = "Profesionales"
        ordering = ["name"]

    def __str__(self):
        return self.name


class ProfessionalService(TimeStampedModel):
    professional = models.ForeignKey(
        Professional,
        on_delete=models.CASCADE,
        related_name="professional_services",
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name="professional_services",
    )

    class Meta:
        verbose_name = "Servicio por profesional"
        verbose_name_plural = "Servicios por profesional"
        constraints = [
            models.UniqueConstraint(
                fields=["professional", "service"],
                name="uniq_professional_service",
            )
        ]

    def __str__(self):
        return f"{self.professional} — {self.service}"


class Schedule(TimeStampedModel):
    professional = models.ForeignKey(
        Professional,
        on_delete=models.CASCADE,
        related_name="schedules",
    )
    weekday = models.PositiveSmallIntegerField(choices=Weekday.choices)
    start_time = models.TimeField()
    end_time = models.TimeField()

    class Meta:
        verbose_name = "Horario"
        verbose_name_plural = "Horarios"
        ordering = ["professional", "weekday", "start_time"]
        constraints = [
            models.UniqueConstraint(
                fields=["professional", "weekday", "start_time"],
                name="uniq_schedule_slot",
            )
        ]

    def __str__(self):
        return f"{self.professional} · {self.get_weekday_display()} {self.start_time}–{self.end_time}"


class ScheduleException(TimeStampedModel):
    class Reason(models.TextChoices):
        REST = "rest", "Descanso"
        REDUCED = "reduced", "Horario reducido"
        HOLIDAY = "holiday", "Festivo"

    professional = models.ForeignKey(
        Professional,
        on_delete=models.CASCADE,
        related_name="schedule_exceptions",
    )
    date = models.DateField()
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    reason = models.CharField(
        max_length=10,
        choices=Reason.choices,
        default=Reason.REST,
    )

    class Meta:
        verbose_name = "Excepción de horario"
        verbose_name_plural = "Excepciones de horario"
        ordering = ["date", "professional"]
        constraints = [
            models.UniqueConstraint(
                fields=["professional", "date"],
                name="uniq_exception_date",
            )
        ]

    def __str__(self):
        return f"{self.professional} · {self.date} ({self.get_reason_display()})"
