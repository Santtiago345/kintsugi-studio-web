from django.utils import timezone
from rest_framework import serializers

from apps.clients.models import Client

from .models import (
    Campaign,
    GiftCard,
    GiftCardRedemption,
    Referral,
    SatisfactionSurvey,
)


class SegmentClientSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    phone = serializers.CharField()
    email = serializers.CharField()
    birthday = serializers.DateField(allow_null=True)
    next_birthday = serializers.DateField(allow_null=True)
    completed_90d = serializers.IntegerField()
    last_completed = serializers.DateField(allow_null=True)
    total_spent_12m = serializers.IntegerField()
    segments = serializers.ListField(child=serializers.CharField())


class SegmentSummarySerializer(serializers.Serializer):
    as_of = serializers.DateField()
    segment = serializers.CharField()
    counts = serializers.DictField(child=serializers.IntegerField())
    clients = SegmentClientSerializer(many=True)
    birthday_upcoming = SegmentClientSerializer(many=True)
    rules = serializers.DictField(child=serializers.IntegerField())


class ReferralSerializer(serializers.ModelSerializer):
    referrer_name = serializers.CharField(source="referrer.name", read_only=True)
    referred_client_name = serializers.CharField(
        source="referred_client.name",
        read_only=True,
    )
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    created_by_name = serializers.CharField(
        source="created_by.username",
        read_only=True,
    )
    total_reward = serializers.SerializerMethodField()

    class Meta:
        model = Referral
        fields = [
            "id",
            "referrer",
            "referrer_name",
            "referred_name",
            "referred_phone",
            "referred_email",
            "referred_client",
            "referred_client_name",
            "status",
            "status_label",
            "discount_amount",
            "bonus_amount",
            "total_reward",
            "notes",
            "converted_at",
            "rewarded_at",
            "created_by",
            "created_by_name",
            "created_at",
        ]
        read_only_fields = fields

    def get_total_reward(self, obj):
        return obj.discount_amount + obj.bonus_amount


class ReferralCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Referral
        fields = [
            "referrer",
            "referred_name",
            "referred_phone",
            "referred_email",
            "referred_client",
            "notes",
        ]

    def validate(self, attrs):
        referrer = attrs["referrer"]
        referred_client = attrs.get("referred_client")
        if referred_client is not None and referred_client.pk == referrer.pk:
            raise serializers.ValidationError(
                "Una clienta no puede referirse a sí misma."
            )
        return attrs


class ReferralConvertSerializer(serializers.Serializer):
    referred_client = serializers.PrimaryKeyRelatedField(
        queryset=Client.objects.all(),
        required=False,
        allow_null=True,
    )


class GiftCardSerializer(serializers.ModelSerializer):
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    is_expired = serializers.BooleanField(read_only=True)
    created_by_name = serializers.CharField(
        source="created_by.username",
        read_only=True,
    )

    class Meta:
        model = GiftCard
        fields = [
            "id",
            "code",
            "initial_amount",
            "balance",
            "purchaser_name",
            "recipient_name",
            "recipient_phone",
            "recipient_email",
            "status",
            "status_label",
            "is_expired",
            "expires_at",
            "notes",
            "created_by",
            "created_by_name",
            "created_at",
        ]
        read_only_fields = fields


class GiftCardCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = GiftCard
        fields = [
            "initial_amount",
            "purchaser_name",
            "recipient_name",
            "recipient_phone",
            "recipient_email",
            "expires_at",
            "notes",
        ]

    def validate_expires_at(self, value):
        if value is not None and value < timezone.localdate():
            raise serializers.ValidationError("La fecha de vencimiento ya pasó.")
        return value

    def validate(self, attrs):
        if attrs["initial_amount"] <= 0:
            raise serializers.ValidationError("El valor debe ser mayor a cero.")
        return attrs


class GiftCardRedeemSerializer(serializers.Serializer):
    amount = serializers.IntegerField(min_value=1)
    notes = serializers.CharField(required=False, allow_blank=True)


class GiftCardRedemptionSerializer(serializers.ModelSerializer):
    gift_card_code = serializers.CharField(
        source="gift_card.code",
        read_only=True,
    )
    created_by_name = serializers.CharField(
        source="created_by.username",
        read_only=True,
    )

    class Meta:
        model = GiftCardRedemption
        fields = [
            "id",
            "gift_card",
            "gift_card_code",
            "amount",
            "notes",
            "redeemed_at",
            "created_by",
            "created_by_name",
        ]
        read_only_fields = fields


class SatisfactionSurveySerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source="client.name", read_only=True)
    is_submitted = serializers.BooleanField(read_only=True)
    created_by_name = serializers.CharField(
        source="created_by.username",
        read_only=True,
    )

    class Meta:
        model = SatisfactionSurvey
        fields = [
            "id",
            "client",
            "client_name",
            "appointment",
            "token",
            "rating",
            "comment",
            "submitted_at",
            "is_submitted",
            "created_by",
            "created_by_name",
            "created_at",
        ]
        read_only_fields = fields


class SatisfactionSurveyCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = SatisfactionSurvey
        fields = ["client", "appointment"]

    def validate(self, attrs):
        appointment = attrs.get("appointment")
        client = attrs["client"]
        if appointment is not None and appointment.client_id != client.pk:
            raise serializers.ValidationError(
                "La cita no pertenece a la clienta seleccionada."
            )
        return attrs


class PublicSurveySerializer(serializers.ModelSerializer):
    client_name = serializers.SerializerMethodField()
    appointment_date = serializers.DateField(
        source="appointment.date",
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = SatisfactionSurvey
        fields = [
            "token",
            "client_name",
            "appointment_date",
            "rating",
            "comment",
            "submitted_at",
            "is_submitted",
        ]

    def get_client_name(self, obj):
        parts = obj.client.name.split()
        if len(parts) <= 1:
            return obj.client.name
        return f"{parts[0]} {parts[-1][0]}."


class PublicSurveySubmitSerializer(serializers.Serializer):
    rating = serializers.IntegerField(min_value=1, max_value=5)
    comment = serializers.CharField(required=False, allow_blank=True)


class CampaignSerializer(serializers.ModelSerializer):
    segment_label = serializers.CharField(
        source="get_segment_display",
        read_only=True,
    )
    channel_label = serializers.CharField(
        source="get_channel_display",
        read_only=True,
    )
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    created_by_name = serializers.CharField(
        source="created_by.username",
        read_only=True,
    )

    class Meta:
        model = Campaign
        fields = [
            "id",
            "name",
            "segment",
            "segment_label",
            "channel",
            "channel_label",
            "message",
            "status",
            "status_label",
            "scheduled_for",
            "sent_at",
            "notes",
            "created_by",
            "created_by_name",
            "created_at",
        ]
        read_only_fields = fields


class CampaignCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Campaign
        fields = ["name", "segment", "channel", "message", "scheduled_for", "notes"]

    def validate_message(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Escribe el mensaje de la campaña.")
        return value


class ReferralSummarySerializer(serializers.Serializer):
    referrer = serializers.IntegerField()
    referrer_name = serializers.CharField()
    converted = serializers.IntegerField()
    pending = serializers.IntegerField()
    reward_total = serializers.IntegerField()
