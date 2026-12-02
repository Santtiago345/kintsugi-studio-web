"""Roles de Kintsugi Studio y utilidades de autorización.

Los roles se implementan con grupos de Django para no cambiar el modelo de usuario
y mantener compatibilidad con el admin y con SimpleJWT.
"""

from django.contrib.auth.models import Group

OPERARIO = "Operario"
ADMINISTRADOR = "Administrador"
PROFESIONAL = "Profesional"
CLIENTE = "Cliente"

ROLES = (OPERARIO, ADMINISTRADOR, PROFESIONAL, CLIENTE)
STAFF_ROLES = (OPERARIO, ADMINISTRADOR)


def ensure_roles() -> None:
    """Crea los grupos de roles si no existen. Es idempotente."""
    for role in ROLES:
        Group.objects.get_or_create(name=role)


def get_user_role(user) -> str | None:
    """Devuelve el rol efectivo del usuario.

    Un superusuario siempre se considera Operario. Si un usuario tiene varios
    grupos, se respeta el orden de mayor privilegio.
    """
    if not user or not user.is_authenticated:
        return None
    if user.is_superuser or user.groups.filter(name=OPERARIO).exists():
        return OPERARIO
    for role in (ADMINISTRADOR, PROFESIONAL, CLIENTE):
        if user.groups.filter(name=role).exists():
            return role
    return None


def is_staff_role(user) -> bool:
    return get_user_role(user) in STAFF_ROLES


def is_operario(user) -> bool:
    return get_user_role(user) == OPERARIO


def is_administrador(user) -> bool:
    return get_user_role(user) == ADMINISTRADOR


def is_professional(user) -> bool:
    return get_user_role(user) == PROFESIONAL


def is_client(user) -> bool:
    return get_user_role(user) == CLIENTE
