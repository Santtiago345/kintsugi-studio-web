from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.booking.models import Appointment
from apps.booking.serializers import AppointmentSerializer

from .models import Client
from .serializers import ClientSerializer
from .services import find_duplicates


class ClientViewSet(viewsets.ModelViewSet):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "phone", "email", "document"]
    ordering_fields = ["name", "created_at"]
    ordering = ["name"]

    @action(detail=True, methods=["get"])
    def appointments(self, request, pk=None):
        """Historial de citas del cliente."""
        client = self.get_object()
        appointments = (
            Appointment.objects.filter(client=client)
            .select_related("professional")
            .prefetch_related("items__service")
            .order_by("-date", "-start_time")
        )
        return Response(AppointmentSerializer(appointments, many=True).data)

    @action(detail=True, methods=["get"])
    def duplicates(self, request, pk=None):
        """Posibles duplicados del cliente (mismo teléfono o correo normalizado)."""
        client = self.get_object()
        duplicates = find_duplicates(
            phone=client.phone,
            email=client.email,
            exclude_id=client.pk,
        )
        return Response(ClientSerializer(duplicates, many=True).data)
