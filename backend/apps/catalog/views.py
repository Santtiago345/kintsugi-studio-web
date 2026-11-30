from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets

from .models import Professional, Service, ServiceCategory
from .serializers import (
    ProfessionalSerializer,
    ServiceCategorySerializer,
    ServiceSerializer,
)


class ServiceCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ServiceCategory.objects.all()
    serializer_class = ServiceCategorySerializer
    pagination_class = None


class ServiceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Service.objects.filter(is_active=True).select_related("category")
    serializer_class = ServiceSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["category__slug", "price_type"]
    search_fields = ["name", "notes"]
    ordering_fields = ["name", "price", "duration_min"]
    ordering = ["category__order", "name"]


class ProfessionalViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Professional.objects.filter(is_active=True)
    serializer_class = ProfessionalSerializer
    pagination_class = None
