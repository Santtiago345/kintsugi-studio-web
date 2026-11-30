import pytest
from django.db import IntegrityError, transaction

from apps.catalog.models import (
    PriceType,
    Professional,
    ProfessionalService,
    Schedule,
    Service,
    ServiceCategory,
    Weekday,
)


@pytest.mark.django_db
def test_service_price_types():
    category = ServiceCategory.objects.create(name="Cabello", slug="cabello", order=1)

    fixed = Service.objects.create(
        name="Corte estructural", category=category, price_type=PriceType.FIXED, price=45000
    )
    ranged = Service.objects.create(
        name="Charms", category=category, price_type=PriceType.RANGE, price=2000, price_max=7000
    )

    assert fixed.price_type == PriceType.FIXED
    assert ranged.price_type == PriceType.RANGE
    assert ranged.price_max == 7000


@pytest.mark.django_db
def test_service_category_ordering():
    ServiceCategory.objects.create(name="Manicura", slug="manicura", order=2)
    ServiceCategory.objects.create(name="Cabello", slug="cabello", order=1)

    assert list(ServiceCategory.objects.values_list("slug", flat=True)) == ["cabello", "manicura"]


@pytest.mark.django_db
def test_professional_service_unique():
    category = ServiceCategory.objects.create(name="Manicura", slug="manicura")
    service = Service.objects.create(
        name="Semipermanente", category=category, price_type=PriceType.FROM, price=45000
    )
    professional = Professional.objects.create(name="Nico")

    ProfessionalService.objects.create(professional=professional, service=service)

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            ProfessionalService.objects.create(professional=professional, service=service)


@pytest.mark.django_db
def test_schedule_weekday_choices():
    professional = Professional.objects.create(name="Nico")

    slot = Schedule.objects.create(
        professional=professional, weekday=Weekday.MONDAY, start_time="08:00", end_time="19:00"
    )

    assert slot.get_weekday_display() == "Lunes"
