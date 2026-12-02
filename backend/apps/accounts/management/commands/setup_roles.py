from django.core.management.base import BaseCommand

from apps.accounts.roles import ROLES, ensure_roles


class Command(BaseCommand):
    help = "Crea los grupos de roles: Operario, Administrador, Profesional y Cliente."

    def handle(self, *args, **options):
        ensure_roles()
        self.stdout.write(self.style.SUCCESS(f"Roles listos: {', '.join(ROLES)}"))
