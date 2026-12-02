from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand

from apps.accounts.roles import (
    ADMINISTRADOR,
    OPERARIO,
    ROLES,
    ensure_roles,
)


class Command(BaseCommand):
    help = (
        "Crea o actualiza un usuario y le asigna un rol. "
        "Solo para desarrollo/demo: la contraseña se pasa por CLI."
    )

    def add_arguments(self, parser):
        parser.add_argument("username")
        parser.add_argument("--password", required=True)
        parser.add_argument("--role", required=True, choices=ROLES)
        parser.add_argument("--email", default="")
        parser.add_argument(
            "--staff",
            action="store_true",
            help="Habilita el acceso al Django Admin aunque el rol no sea de staff.",
        )

    def handle(self, *args, **options):
        ensure_roles()
        User = get_user_model()
        role = options["role"]

        user, created = User.objects.get_or_create(username=options["username"])
        user.email = options["email"]
        user.set_password(options["password"])
        user.is_staff = options["staff"] or role in (OPERARIO, ADMINISTRADOR)
        user.is_superuser = role == OPERARIO
        user.save()
        user.groups.set([Group.objects.get(name=role)])

        action = "creado" if created else "actualizado"
        self.stdout.write(
            self.style.SUCCESS(f"Usuario {user.username} {action} con rol {role}.")
        )
