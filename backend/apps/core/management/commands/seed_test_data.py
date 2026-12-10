"""Carga datos de prueba exclusivamente en el entorno de test.

Este comando nunca debe ejecutarse contra producción. Para evitarlo:

1. Exige `KINTSUGI_ENV=test`.
2. Rechaza las bases de datos cuyo nombre sea `neondb`, `production` o `prod`.

El comando es idempotente: puede ejecutarse en cada despliegue de `test` sin
duplicar clientas, productos ni citas.
"""

import datetime
import os

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.accounts.roles import (
    ADMINISTRADOR,
    CLIENTE,
    OPERARIO,
    PROFESIONAL,
    ensure_roles,
)
from apps.booking.models import Appointment, AppointmentItem
from apps.cash.models import CommissionAdjustment, Payable, Supplier
from apps.cash.services import monday_of
from apps.crm.models import Campaign, GiftCard, Referral, SatisfactionSurvey
from apps.catalog.models import Professional, ProfessionalService, Service
from apps.clients.models import Client
from apps.inventory.models import Product, StockMovementType
from apps.inventory.services import apply_movement

DEFAULT_PASSWORD = os.environ.get("TEST_DEMO_PASSWORD", "Demo12345!")

BLOCKED_DATABASES = {"neondb", "production", "prod"}

DEMO_CLIENTS = [
    ("camila.demo@example.com", "Camila Rodríguez", "3001234567"),
    ("ana.demo@example.com", "Ana María Pérez", "3101112233"),
    ("lucia.demo@example.com", "Lucía Gómez", "3202223344"),
    ("valentina.demo@example.com", "Valentina Rojas", "3153334455"),
]

DEMO_PRODUCTS = [
    ("DEMO-ACE-500", "Acetona 500 ml", "unidad", 4500, 12000, 6, 10),
    ("DEMO-ESM-100", "Esmalte semipermanente", "unidad", 12000, 28000, 24, 10),
    ("DEMO-BAS-250", "Base rubber", "unidad", 9000, 22000, 4, 8),
    ("DEMO-GUA-100", "Guantes de nitrilo", "caja", 18000, 32000, 40, 20),
]


class Command(BaseCommand):
    help = "Carga datos de prueba solo en el entorno de test."

    def add_arguments(self, parser):
        parser.add_argument(
            "--password",
            default=DEFAULT_PASSWORD,
            help="Contraseña de los usuarios demo (por defecto TEST_DEMO_PASSWORD).",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        self._assert_test_environment()

        ensure_roles()
        call_command("seed_catalog", verbosity=0)

        users = self._seed_users(options["password"])
        clients = self._seed_clients(users)
        self._seed_products()
        appointments = self._seed_appointments(clients)
        self._seed_commission_adjustment()
        self._seed_supplier_payable()
        self._seed_crm(clients, users)

        self.stdout.write(
            self.style.SUCCESS(
                "Datos de prueba listos: "
                f"{len(users)} usuarios, {len(clients)} clientas, "
                f"{len(DEMO_PRODUCTS)} productos, {appointments} citas, "
                f"{Service.objects.count()} servicios."
            )
        )
        self.stdout.write(
            "Usuarios: admin_demo (Operario), pro_demo (Profesional), "
            "clienta_demo (Cliente)."
        )

    def _assert_test_environment(self) -> None:
        env = os.environ.get("KINTSUGI_ENV", "").strip().lower()
        if env != "test":
            raise CommandError(
                "seed_test_data solo puede ejecutarse con KINTSUGI_ENV=test."
            )

        database_name = str(settings.DATABASES["default"].get("NAME", "")).lower()
        if database_name in BLOCKED_DATABASES:
            raise CommandError(
                "seed_test_data rechaza la base de datos "
                f"'{database_name}': parece ser producción."
            )

    def _seed_users(self, password: str) -> dict[str, object]:
        User = get_user_model()

        def upsert(username, role, *, first_name="", last_name="", email=""):
            user, _ = User.objects.get_or_create(username=username)
            user.first_name = first_name or user.first_name
            user.last_name = last_name or user.last_name
            user.email = email or user.email
            user.is_active = True
            user.is_staff = role in (OPERARIO, ADMINISTRADOR)
            user.is_superuser = role == OPERARIO
            user.set_password(password)
            user.save()
            user.groups.set([Group.objects.get(name=role)])
            return user

        admin = upsert(
            "admin_demo",
            OPERARIO,
            first_name="Admin",
            last_name="Demo",
            email="admin.demo@example.com",
        )
        client_user = upsert(
            "clienta_demo",
            CLIENTE,
            first_name="Camila",
            last_name="Rodríguez",
            email="camila.demo@example.com",
        )
        pro_user = upsert(
            "pro_demo",
            PROFESIONAL,
            first_name="Profesional",
            last_name="Demo",
            email="pro.demo@example.com",
        )

        professional = Professional.objects.filter(is_active=True).first()
        if professional is not None:
            professional.user = pro_user
            professional.save(update_fields=["user", "updated_at"])

        return {"admin": admin, "client": client_user, "professional": pro_user}

    def _seed_clients(self, users: dict[str, object]) -> dict[str, Client]:
        clients: dict[str, Client] = {}
        for email, name, phone in DEMO_CLIENTS:
            client, _ = Client.objects.update_or_create(
                email=email,
                defaults={"name": name, "phone": phone, "is_active": True},
            )
            clients[email] = client

        camila = clients["camila.demo@example.com"]
        camila.user = users["client"]
        camila.save(update_fields=["user", "updated_at"])
        return clients

    def _seed_products(self) -> None:
        for sku, name, unit, cost, price, stock, minimum in DEMO_PRODUCTS:
            product, created = Product.objects.get_or_create(
                sku=sku,
                defaults={
                    "name": name,
                    "unit": unit,
                    "cost": cost,
                    "price": price,
                    "minimum_stock": minimum,
                    "stock": 0,
                },
            )
            if created:
                apply_movement(
                    product=product,
                    movement_type=StockMovementType.IN,
                    quantity=stock,
                    notes="Inventario inicial de pruebas",
                )

    def _seed_appointments(self, clients: dict[str, Client]) -> int:
        if not Professional.objects.filter(is_active=True).exists() or not Service.objects.filter(
            is_active=True
        ).exists():
            self.stdout.write(self.style.WARNING("Sin profesionales o servicios: no se crean citas."))
            return 0

        today = timezone.localdate()
        demo_plan = [
            ("Balayage", "Marce", today, datetime.time(9, 0), "confirmed", "camila.demo@example.com"),
            ("Semipermanente", "Nico", today, datetime.time(11, 0), "completed", "ana.demo@example.com"),
            (
                "Pedicura semipermanente",
                "Laura",
                today,
                datetime.time(14, 0),
                "pending",
                "lucia.demo@example.com",
            ),
            (
                "Laminado de cejas",
                "Danna",
                today,
                datetime.time(16, 0),
                "no_show",
                "valentina.demo@example.com",
            ),
            (
                "Corte estructural",
                "Marce",
                today + datetime.timedelta(days=1),
                datetime.time(10, 0),
                "confirmed",
                "camila.demo@example.com",
            ),
            (
                "Soft gel",
                "Nico",
                today - datetime.timedelta(days=1),
                datetime.time(11, 0),
                "completed",
                "camila.demo@example.com",
            ),
        ]

        created_count = 0
        for service_name, professional_name, day, start, status, email in demo_plan:
            client = clients[email]
            link = (
                ProfessionalService.objects.filter(
                    service__name__iexact=service_name,
                    professional__name__iexact=professional_name,
                    service__is_active=True,
                )
                .select_related("service", "professional")
                .first()
            )
            if link is None:
                link = (
                    ProfessionalService.objects.filter(
                        service__name__iexact=service_name,
                        service__is_active=True,
                    )
                    .select_related("service", "professional")
                    .first()
                )
            if link is None:
                link = (
                    ProfessionalService.objects.filter(
                        service__name__icontains=service_name,
                        service__is_active=True,
                    )
                    .select_related("service", "professional")
                    .first()
                )
            if link is None:
                self.stdout.write(
                    self.style.WARNING(f"Sin profesional para '{service_name}': se omite la cita.")
                )
                continue

            professional = link.professional
            service = link.service
            duration = service.duration_max or service.duration_min or 60
            end = (
                datetime.datetime.combine(day, start) + datetime.timedelta(minutes=duration)
            ).time()

            appointment, created = Appointment.objects.get_or_create(
                professional=professional,
                date=day,
                start_time=start,
                defaults={
                    "client": client,
                    "client_name": client.name,
                    "client_phone": client.phone,
                    "client_email": client.email,
                    "end_time": end,
                    "status": status,
                    "notes": "Cita de demostración (entorno de test).",
                },
            )
            if created:
                created_count += 1

            AppointmentItem.objects.get_or_create(
                appointment=appointment,
                service=service,
                defaults={"price": service.price, "duration_min": duration},
            )

        return created_count

    def _seed_commission_adjustment(self) -> None:
        professional = (
            Professional.objects.filter(user__username="pro_demo").first()
            or Professional.objects.filter(is_active=True).first()
        )
        if professional is None:
            return
        today = timezone.localdate()
        CommissionAdjustment.objects.get_or_create(
            professional=professional,
            date=monday_of(today),
            kind="advance",
            concept="Almuerzo (demo)",
            defaults={"amount": 20000, "notes": "Ajuste de demostración."},
        )

    def _seed_supplier_payable(self) -> None:
        today = timezone.localdate()
        supplier, _ = Supplier.objects.get_or_create(
            name="Distribuidora Bella (demo)",
            defaults={
                "document": "900123456",
                "contact_name": "Carolina",
                "phone": "3001234567",
                "email": "ventas@bella.example.com",
                "notes": "Proveedor de demostración.",
            },
        )
        Payable.objects.get_or_create(
            supplier=supplier,
            concept="Insumos de prueba",
            invoice_number="DEMO-FV-001",
            defaults={
                "amount": 180000,
                "issue_date": today,
                "due_date": today + datetime.timedelta(days=10),
                "notes": "Cuenta por pagar de demostración.",
            },
        )

    def _seed_crm(self, clients, users) -> None:
        today = timezone.localdate()
        camila = clients["camila.demo@example.com"]
        birthday_day = today + datetime.timedelta(days=4)
        camila.birthday = datetime.date(1995, birthday_day.month, birthday_day.day)
        camila.save(update_fields=["birthday", "updated_at"])

        Referral.objects.get_or_create(
            referrer=camila,
            referred_name="Andrea Demo",
            defaults={
                "referred_phone": "3015557788",
                "notes": "Referido de demostración.",
            },
        )
        GiftCard.objects.get_or_create(
            code="DEMOKINT",
            defaults={
                "initial_amount": 100000,
                "balance": 100000,
                "recipient_name": "Camila Rodríguez",
                "recipient_phone": "3001234567",
                "expires_at": today + datetime.timedelta(days=90),
                "notes": "Tarjeta de regalo de demostración.",
                "created_by": users["admin"],
            },
        )
        SatisfactionSurvey.objects.get_or_create(
            token="demo-encuesta",
            defaults={
                "client": camila,
                "created_by": users["admin"],
            },
        )
        Campaign.objects.get_or_create(
            name="Reactivación demo",
            defaults={
                "segment": "inactive",
                "channel": "whatsapp",
                "message": "Hola, hace tiempo no te vemos. Agenda tu próxima cita.",
                "scheduled_for": today + datetime.timedelta(days=7),
                "notes": "Campaña de demostración.",
                "created_by": users["admin"],
            },
        )
