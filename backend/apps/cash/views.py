import datetime

from django.db.models import Count, Sum
from django_filters import rest_framework as drf_filters
from drf_spectacular.utils import (
    OpenApiParameter,
    extend_schema,
    inline_serializer,
)
from rest_framework import mixins, serializers, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsStaffRole

from .models import Payment, PaymentMethod
from .serializers import PaymentCreateSerializer, PaymentSerializer


class PaymentFilter(drf_filters.FilterSet):
    date = drf_filters.DateFilter(field_name="paid_at", lookup_expr="date")
    date_from = drf_filters.DateFilter(field_name="paid_at", lookup_expr="date__gte")
    date_to = drf_filters.DateFilter(field_name="paid_at", lookup_expr="date__lte")

    class Meta:
        model = Payment
        fields = ["method", "appointment", "client"]


class PaymentViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Payment.objects.select_related(
        "appointment",
        "client",
        "created_by",
    )
    serializer_class = PaymentSerializer
    permission_classes = [IsStaffRole]
    filter_backends = [drf_filters.DjangoFilterBackend]
    filterset_class = PaymentFilter
    ordering = ["-paid_at"]

    def get_serializer_class(self):
        if self.action == "create":
            return PaymentCreateSerializer
        return PaymentSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        appointment = data.get("appointment")
        client = data.get("client")
        if client is None and appointment is not None:
            client = appointment.client

        payment = Payment.objects.create(
            appointment=appointment,
            client=client,
            amount=data["amount"],
            method=data["method"],
            notes=data.get("notes", ""),
            created_by=request.user if request.user.is_authenticated else None,
        )

        if data.get("mark_completed") and appointment is not None:
            if appointment.status != "cancelled":
                appointment.status = "completed"
                appointment.save(update_fields=["status", "updated_at"])

        return Response(
            PaymentSerializer(payment).data,
            status=status.HTTP_201_CREATED,
        )


class DailyCashSummaryView(APIView):
    """Resumen de caja del día: total, cantidad y desglose por método."""

    permission_classes = [IsStaffRole]

    @extend_schema(
        parameters=[OpenApiParameter("date", str, required=True)],
        responses=inline_serializer(
            name="DailyCashSummaryResponse",
            fields={
                "date": serializers.CharField(),
                "total": serializers.IntegerField(),
                "count": serializers.IntegerField(),
                "by_method": serializers.DictField(child=serializers.IntegerField()),
                "by_method_count": serializers.DictField(
                    child=serializers.IntegerField()
                ),
            },
        ),
    )
    def get(self, request):
        date_raw = request.query_params.get("date")
        if not date_raw:
            return Response(
                {"detail": "El parámetro 'date' es obligatorio (YYYY-MM-DD)."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            day = datetime.date.fromisoformat(date_raw)
        except ValueError:
            return Response(
                {"detail": "El parámetro 'date' no es una fecha válida (YYYY-MM-DD)."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        payments = Payment.objects.filter(paid_at__date=day)
        totals = payments.aggregate(total=Sum("amount"), count=Count("id"))
        by_method = {choice.value: 0 for choice in PaymentMethod}
        by_method_count = {choice.value: 0 for choice in PaymentMethod}
        for row in payments.values("method").annotate(
            total=Sum("amount"),
            count=Count("id"),
        ):
            by_method[row["method"]] = row["total"] or 0
            by_method_count[row["method"]] = row["count"]

        return Response(
            {
                "date": date_raw,
                "total": totals["total"] or 0,
                "count": totals["count"] or 0,
                "by_method": by_method,
                "by_method_count": by_method_count,
            }
        )
