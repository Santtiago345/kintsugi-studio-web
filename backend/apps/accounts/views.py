from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .roles import get_user_role


class MeView(APIView):
    """Datos del usuario autenticado, su rol y sus perfiles vinculados."""

    permission_classes = [IsAuthenticated]

    @extend_schema(
        responses=inline_serializer(
            name="MeResponse",
            fields={
                "id": serializers.IntegerField(),
                "username": serializers.CharField(),
                "email": serializers.EmailField(allow_null=True),
                "first_name": serializers.CharField(),
                "last_name": serializers.CharField(),
                "role": serializers.CharField(allow_null=True),
                "is_staff": serializers.BooleanField(),
                "is_superuser": serializers.BooleanField(),
                "professional_id": serializers.IntegerField(allow_null=True),
                "client_id": serializers.IntegerField(allow_null=True),
            },
        ),
    )
    def get(self, request):
        user = request.user
        professional = getattr(user, "professional_profile", None)
        client = getattr(user, "client_profile", None)

        return Response(
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "role": get_user_role(user),
                "is_staff": user.is_staff,
                "is_superuser": user.is_superuser,
                "professional_id": professional.id if professional else None,
                "client_id": client.id if client else None,
            }
        )


class LogoutView(APIView):
    """Invalida el refresh token (requiere token_blacklist)."""

    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=inline_serializer(
            name="LogoutRequest",
            fields={"refresh": serializers.CharField()},
        ),
        responses={204: None},
    )
    def post(self, request):
        raw = request.data.get("refresh")
        if not raw:
            return Response(
                {"detail": "El campo 'refresh' es obligatorio."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            RefreshToken(raw).blacklist()
        except TokenError:
            return Response(
                {"detail": "Token inválido o expirado."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)
