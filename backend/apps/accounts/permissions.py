from rest_framework.permissions import BasePermission

from .roles import (
    ADMINISTRADOR,
    OPERARIO,
    get_user_role,
    is_client,
    is_professional,
    is_staff_role,
)


class IsOperario(BasePermission):
    message = "Solo el operario puede realizar esta acción."

    def has_permission(self, request, view):
        return get_user_role(request.user) == OPERARIO


class IsAdministradorOrOperario(BasePermission):
    message = "Solo administradores u operarios pueden realizar esta acción."

    def has_permission(self, request, view):
        return get_user_role(request.user) in (OPERARIO, ADMINISTRADOR)


class IsProfessional(BasePermission):
    message = "Solo los profesionales pueden realizar esta acción."

    def has_permission(self, request, view):
        return is_professional(request.user)


class IsClient(BasePermission):
    message = "Solo los clientes pueden realizar esta acción."

    def has_permission(self, request, view):
        return is_client(request.user)


class IsStaffRole(BasePermission):
    message = "Solo administradores u operarios pueden realizar esta acción."

    def has_permission(self, request, view):
        return is_staff_role(request.user)
