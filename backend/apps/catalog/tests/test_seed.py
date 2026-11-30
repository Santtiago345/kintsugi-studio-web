import pytest
from django.core.management import call_command

from apps.catalog.models import (
    Professional,
    ProfessionalService,
    Schedule,
    Service,
    ServiceCategory,
)


@pytest.mark.django_db
def test_seed_loads_full_catalog_and_is_idempotent():
    call_command("seed_catalog")

    assert ServiceCategory.objects.count() == 7
    assert Service.objects.count() == 72
    assert Professional.objects.count() == 6
    assert Schedule.objects.filter(professional__name="Nico").count() == 5
    assert Schedule.objects.filter(professional__name="Eliana").count() == 0
    assert ProfessionalService.objects.filter(professional__name="Marce").exists()

    # A second run must not duplicate rows.
    call_command("seed_catalog")
    assert Service.objects.count() == 72
    assert Professional.objects.count() == 6
    assert Schedule.objects.filter(professional__name="Nico").count() == 5
