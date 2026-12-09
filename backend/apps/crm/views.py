from django.db import transaction
from django.utils import timezone
from django_filters import rest_framework as drf_filters
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import mixins, status, viewsets
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsStaffRole

from .models import (
    Campaign,
    ClientSegment,
    GiftCard,
    GiftCardRedemption,
    Referral,
    SatisfactionSurvey,
)
from .serializers import (
    CampaignCreateSerializer,
    CampaignSerializer,
    GiftCardCreateSerializer,
    GiftCardRedemptionSerializer,
    GiftCardRedeemSerializer,
    GiftCardSerializer,
    PublicSurveySerializer,
    PublicSurveySubmitSerializer,
    ReferralConvertSerializer,
    ReferralCreateSerializer,
    ReferralSerializer,
    SatisfactionSurveyCreateSerializer,
    SatisfactionSurveySerializer,
    SegmentSummarySerializer,
)
from .services import (
    convert_referral,
    generate_gift_card_code,
    generate_survey_token,
    redeem_gift_card,
    reward_referral,
    segment_summary,
)


class SegmentSummaryView(APIView):
    """Segmentos de clientes y cumpleaños próximos."""

    permission_classes = [IsStaffRole]

    @extend_schema(
        parameters=[OpenApiParameter("segment", str, required=False)],
        responses=SegmentSummarySerializer,
    )
    def get(self, request):
        segment = request.query_params.get("segment") or ClientSegment.NEW
        if segment not in ClientSegment.values:
            return Response(
                {"detail": "Segmento no válido."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(segment_summary(segment))


class ReferralFilter(drf_filters.FilterSet):
    class Meta:
        model = Referral
        fields = ["referrer", "status"]


class ReferralViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Referral.objects.select_related(
        "referrer",
        "referred_client",
        "created_by",
    )
    serializer_class = ReferralSerializer
    permission_classes = [IsStaffRole]
    filter_backends = [drf_filters.DjangoFilterBackend]
    filterset_class = ReferralFilter
    ordering = ["-created_at"]

    def create(self, request, *args, **kwargs):
        serializer = ReferralCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        referral = serializer.save(
            created_by=request.user if request.user.is_authenticated else None
        )
        return Response(
            ReferralSerializer(referral).data,
            status=status.HTTP_201_CREATED,
        )

    def convert(self, request, pk=None):
        referral = self.get_object()
        serializer = ReferralConvertSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            convert_referral(
                referral,
                referred_client=serializer.validated_data.get("referred_client"),
            )
        except ValueError as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(ReferralSerializer(referral).data)

    def reward(self, request, pk=None):
        referral = self.get_object()
        try:
            reward_referral(referral)
        except ValueError as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(ReferralSerializer(referral).data)


class GiftCardFilter(drf_filters.FilterSet):
    code = drf_filters.CharFilter(field_name="code", lookup_expr="iexact")

    class Meta:
        model = GiftCard
        fields = ["status", "recipient_name"]


class GiftCardViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = GiftCard.objects.select_related("created_by")
    serializer_class = GiftCardSerializer
    permission_classes = [IsStaffRole]
    filter_backends = [drf_filters.DjangoFilterBackend]
    filterset_class = GiftCardFilter
    ordering = ["-created_at"]

    def create(self, request, *args, **kwargs):
        serializer = GiftCardCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        card = GiftCard.objects.create(
            code=generate_gift_card_code(),
            initial_amount=data["initial_amount"],
            balance=data["initial_amount"],
            purchaser_name=data.get("purchaser_name", ""),
            recipient_name=data["recipient_name"],
            recipient_phone=data.get("recipient_phone", ""),
            recipient_email=data.get("recipient_email", ""),
            expires_at=data.get("expires_at"),
            notes=data.get("notes", ""),
            created_by=request.user if request.user.is_authenticated else None,
        )
        return Response(
            GiftCardSerializer(card).data,
            status=status.HTTP_201_CREATED,
        )

    def redeem(self, request, pk=None):
        serializer = GiftCardRedeemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            card = GiftCard.objects.select_for_update().get(pk=pk)
            try:
                redemption = redeem_gift_card(
                    card,
                    serializer.validated_data["amount"],
                    notes=serializer.validated_data.get("notes", ""),
                    created_by=request.user
                    if request.user.is_authenticated
                    else None,
                )
            except ValueError as exc:
                return Response(
                    {"detail": str(exc)},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        return Response(
            {
                "gift_card": GiftCardSerializer(card).data,
                "redemption": GiftCardRedemptionSerializer(redemption).data,
            }
        )


class GiftCardRedemptionViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = GiftCardRedemption.objects.select_related(
        "gift_card",
        "created_by",
    )
    serializer_class = GiftCardRedemptionSerializer
    permission_classes = [IsStaffRole]
    ordering = ["-redeemed_at"]


class SurveyFilter(drf_filters.FilterSet):
    submitted = drf_filters.BooleanFilter(method="filter_submitted")

    class Meta:
        model = SatisfactionSurvey
        fields = ["client", "rating"]

    def filter_submitted(self, queryset, name, value):
        if value:
            return queryset.filter(submitted_at__isnull=False)
        return queryset.filter(submitted_at__isnull=True)


class SatisfactionSurveyViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = SatisfactionSurvey.objects.select_related(
        "client",
        "appointment",
        "created_by",
    )
    serializer_class = SatisfactionSurveySerializer
    permission_classes = [IsStaffRole]
    filter_backends = [drf_filters.DjangoFilterBackend]
    filterset_class = SurveyFilter
    ordering = ["-created_at"]

    def create(self, request, *args, **kwargs):
        serializer = SatisfactionSurveyCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        appointment = data.get("appointment")
        if appointment is not None and SatisfactionSurvey.objects.filter(
            appointment=appointment
        ).exists():
            return Response(
                {"detail": "Esa cita ya tiene una encuesta."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        survey = SatisfactionSurvey.objects.create(
            client=data["client"],
            appointment=appointment,
            token=generate_survey_token(),
            created_by=request.user if request.user.is_authenticated else None,
        )
        return Response(
            SatisfactionSurveySerializer(survey).data,
            status=status.HTTP_201_CREATED,
        )


class PublicSurveyView(APIView):
    """Encuesta pública por token, sin autenticación."""

    permission_classes = [AllowAny]

    def get(self, request, token):
        try:
            survey = SatisfactionSurvey.objects.select_related(
                "client",
                "appointment",
            ).get(token=token)
        except SatisfactionSurvey.DoesNotExist:
            return Response(
                {"detail": "Encuesta no encontrada."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(PublicSurveySerializer(survey).data)

    def post(self, request, token):
        try:
            survey = SatisfactionSurvey.objects.select_related(
                "client",
                "appointment",
            ).get(token=token)
        except SatisfactionSurvey.DoesNotExist:
            return Response(
                {"detail": "Encuesta no encontrada."},
                status=status.HTTP_404_NOT_FOUND,
            )
        if survey.is_submitted:
            return Response(
                {"detail": "La encuesta ya fue respondida."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = PublicSurveySubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        survey.rating = serializer.validated_data["rating"]
        survey.comment = serializer.validated_data.get("comment", "")
        survey.submitted_at = timezone.now()
        survey.save(update_fields=["rating", "comment", "submitted_at", "updated_at"])
        return Response(PublicSurveySerializer(survey).data)


class CampaignFilter(drf_filters.FilterSet):
    class Meta:
        model = Campaign
        fields = ["status", "segment", "channel"]


class CampaignViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Campaign.objects.select_related("created_by")
    serializer_class = CampaignSerializer
    permission_classes = [IsStaffRole]
    filter_backends = [drf_filters.DjangoFilterBackend]
    filterset_class = CampaignFilter
    ordering = ["-created_at"]

    def create(self, request, *args, **kwargs):
        serializer = CampaignCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        campaign = serializer.save(
            created_by=request.user if request.user.is_authenticated else None
        )
        return Response(
            CampaignSerializer(campaign).data,
            status=status.HTTP_201_CREATED,
        )
