"""Prepara una instalación nueva sin sobrescribir datos existentes.

Se ejecuta al arrancar el contenedor (`bootstrap --if-empty`):

1. Crea los grupos de roles (idempotente).
2. Carga el catálogo solo si la tabla de servicios está vacía.
3. Crea el superusuario si existen las variables `DJANGO_SUPERUSER_*`.

El catálogo no se vuelve a cargar cuando ya hay servicios, para no revertir
precios o descripciones editados desde el admin.
"""

import os

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.accounts.roles import OPERARIO, ensure_roles
from apps.catalog.models import Service


class Command(BaseCommand):
    help = "Prepara roles, catálogo inicial y superusuario opcional."

    def add_arguments(self, parser):
        parser.add_argument(
            "--if-empty",
            action="store_true",
            help="Carga el catálogo solo si no hay servicios registrados.",
        )
        parser.add_argument(
            "--demo",
            action="store_true",
            help="Carga también los datos de demostración (clientes, citas, inventario).",
        )
        parser.add_argument(
            "--with-superuser",
            action="store_true",
            help="Fuerza la creación del superusuario desde DJANGO_SUPERUSER_*.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        ensure_roles()

        has_services = Service.objects.exists()
        should_seed = not options["if_empty"] or not has_services
        if should_seed:
            call_command("seed_catalog", verbosity=options["verbosity"])
            self.stdout.write(self.style.SUCCESS("Catálogo base cargado."))
        else:
            self.stdout.write("Catálogo existente: no se sobrescribe.")

        if options["demo"]:
            call_command("seed_demo", verbosity=options["verbosity"])
            self.stdout.write(self.style.SUCCESS("Datos de demostración cargados."))

        if options["with_superuser"] or self._has_superuser_env():
            self._create_superuser()

    @staticmethod
    def _has_superuser_env() -> bool:
        return bool(
            os.environ.get("DJANGO_SUPERUSER_USERNAME")
            and os.environ.get("DJANGO_SUPERUSER_PASSWORD")
        )

    def _create_superuser(self) -> None:
        username = os.environ.get("DJANGO_SUPERUSER_USERNAME")
        password = os.environ.get("DJANGO_SUPERUSER_PASSWORD")
        email = os.environ.get("DJANGO_SUPERUSER_EMAIL", "")

        if not username or not password:
            raise CommandError(
                "Define DJANGO_SUPERUSER_USERNAME y DJANGO_SUPERUSER_PASSWORD "
                "para crear el superusuario."
            )

        User = get_user_model()
        user, created = User.objects.get_or_create(
            username=username,
            defaults={"email": email},
        )
        user.is_staff = True
        user.is_superuser = True
        if email:
            user.email = email
        if created:
            user.set_password(password)
        user.save()
        user.groups.set([Group.objects.get(name=OPERARIO)])

        action = "creado" if created else "actualizado"
        self.stdout.write(
            self.style.SUCCESS(f"Superusuario {username} {action} con rol {OPERARIO}.")
        )
