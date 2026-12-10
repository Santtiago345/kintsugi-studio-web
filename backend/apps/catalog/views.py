from django.db.models import Count, Q
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import Professional, Service, ServiceCategory
from .serializers import (
    ProfessionalSerializer,
    ServiceCategorySerializer,
    ServiceSerializer,
)


class ServiceCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ServiceCategory.objects.all()
    serializer_class = ServiceCategorySerializer
    permission_classes = [AllowAny]
    pagination_class = None


class ServiceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = (
        Service.objects.filter(is_active=True)
        .select_related("category")
        .annotate(
            popularity=Count(
                "appointment_items",
                filter=~Q(appointment_items__appointment__status="cancelled"),
                distinct=True,
            )
        )
    )
    serializer_class = ServiceSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["category__slug", "price_type"]
    search_fields = ["name", "notes"]
    ordering_fields = ["name", "price", "duration_min"]
    ordering = ["category__order", "name"]

    @action(detail=True, methods=["get"])
    def professionals(self, request, pk=None):
        """Profesionales activos que ofrecen el servicio."""
        service = self.get_object()
        professionals = (
            Professional.objects.filter(
                is_active=True,
                professional_services__service=service,
            ).distinct()
        )
        return Response(ProfessionalSerializer(professionals, many=True).data)


class ProfessionalViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Professional.objects.filter(is_active=True)
    serializer_class = ProfessionalSerializer
    permission_classes = [AllowAny]
    pagination_class = None
