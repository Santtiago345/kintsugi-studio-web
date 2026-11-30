import datetime

from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.booking.models import Appointment, AppointmentItem
from apps.catalog.models import Professional, Service
from apps.clients.models import Client
from apps.inventory.models import Product, StockMovementType
from apps.inventory.services import apply_movement


class Command(BaseCommand):
    help = "Carga datos de demostración: catálogo, clientes, citas e inventario."

    def handle(self, *args, **options):
        call_command("seed_catalog")
        self._seed_clients()
        self._seed_products()
        self._seed_appointments()

        self.stdout.write(
            self.style.SUCCESS(
                f"Demo lista: {Client.objects.count()} clientes, "
                f"{Appointment.objects.count()} citas, "
                f"{Product.objects.count()} productos, "
                f"{Service.objects.count()} servicios, "
                f"{Professional.objects.count()} profesionales."
            )
        )

    def _seed_clients(self):
        data = [
            ("Ana María Pérez", "3132065167", "ana.perez@example.com"),
            ("Lucía Gómez", "3001112222", "lucia.gomez@example.com"),
            ("Valentina Rojas", "3013334444", "valentina.rojas@example.com"),
        ]
        for name, phone, email in data:
            Client.objects.get_or_create(
                email=email,
                defaults={"name": name, "phone": phone},
            )

    def _seed_products(self):
        data = [
            ("Acetona 500 ml", "ACE-500", 12),
            ("Esmalte semipermanente", "ESM-100", 25),
            ("Aceite de cutícula", "ACU-200", 8),
        ]
        for name, sku, stock in data:
            product, created = Product.objects.get_or_create(
                sku=sku,
                defaults={"name": name, "cost": 5000, "price": 12000, "stock": stock},
            )
            if created:
                apply_movement(
                    product=product,
                    movement_type=StockMovementType.IN,
                    quantity=stock,
                    notes="Inventario inicial",
                )

    def _seed_appointments(self):
        professional = Professional.objects.filter(is_active=True).first()
        service = Service.objects.filter(
            is_active=True,
            professional_services__professional=professional,
        ).first()
        if professional is None or service is None:
            return

        duration = service.duration_max or service.duration_min or 60
        today = timezone.localdate()
        tomorrow = today + datetime.timedelta(days=1)

        demo = [
            (today, datetime.time(10, 0), "ana.perez@example.com"),
            (today, datetime.time(11, 0), "lucia.gomez@example.com"),
            (tomorrow, datetime.time(9, 0), "valentina.rojas@example.com"),
        ]
        for day, start, email in demo:
            client = Client.objects.filter(email=email).first()
            end = (
                datetime.datetime.combine(day, start)
                + datetime.timedelta(minutes=duration)
            ).time()

            appointment, created = Appointment.objects.get_or_create(
                professional=professional,
                date=day,
                start_time=start,
                defaults={
                    "client": client,
                    "client_name": client.name if client else "Cliente demo",
                    "client_phone": client.phone if client else "",
                    "end_time": end,
                    "status": "confirmed",
                },
            )
            if created:
                AppointmentItem.objects.get_or_create(
                    appointment=appointment,
                    service=service,
                    defaults={"price": service.price, "duration_min": duration},
                )
