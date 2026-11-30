import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.catalog.models import (
    Professional,
    ProfessionalService,
    Schedule,
    Service,
    ServiceCategory,
)

DATA_FILE = (
    Path(__file__).resolve().parent.parent.parent / "data" / "catalog.json"
)


class Command(BaseCommand):
    help = "Carga el catálogo base: categorías, 72 servicios, profesionales, horarios y mapeos."

    @transaction.atomic
    def handle(self, *args, **options):
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))

        categories = {
            item["slug"]: ServiceCategory.objects.update_or_create(
                slug=item["slug"],
                defaults={"name": item["name"], "order": item["order"]},
            )[0]
            for item in data["categories"]
        }

        for item in data["services"]:
            Service.objects.update_or_create(
                name=item["name"],
                category=categories[item["category"]],
                defaults={
                    "price_type": item.get("price_type", "fixed"),
                    "price": item.get("price", 0),
                    "price_max": item.get("price_max"),
                    "duration_min": item.get("duration_min"),
                    "duration_max": item.get("duration_max"),
                    "description": item.get("description", ""),
                    "notes": item.get("notes", ""),
                    "is_active": item.get("is_active", True),
                },
            )

        for item in data["professionals"]:
            professional, _ = Professional.objects.update_or_create(
                name=item["name"],
                defaults={
                    "role": item.get("role", ""),
                    "color": item.get("color", "#C9A04A"),
                    "is_active": item.get("active", True),
                },
            )

            Schedule.objects.filter(professional=professional).delete()
            for slot in item.get("schedule", []):
                Schedule.objects.create(
                    professional=professional,
                    weekday=slot["weekday"],
                    start_time=slot["start"],
                    end_time=slot["end"],
                )

            ProfessionalService.objects.filter(professional=professional).delete()
            for slug in item.get("categories", []):
                for service in categories[slug].services.all():
                    ProfessionalService.objects.get_or_create(
                        professional=professional,
                        service=service,
                    )

        self.stdout.write(
            self.style.SUCCESS(
                f"Catálogo cargado: {ServiceCategory.objects.count()} categorías, "
                f"{Service.objects.count()} servicios, "
                f"{Professional.objects.count()} profesionales."
            )
        )
