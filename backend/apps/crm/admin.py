from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin

from .models import (
    Campaign,
    GiftCard,
    GiftCardRedemption,
    Referral,
    SatisfactionSurvey,
)


@admin.register(Referral)
class ReferralAdmin(SimpleHistoryAdmin):
    list_display = (
        "referrer",
        "referred_name",
        "status",
        "discount_amount",
        "bonus_amount",
        "created_at",
    )
    list_filter = ("status",)
    search_fields = ("referrer__name", "referred_name", "referred_phone")
    raw_id_fields = ("referrer", "referred_client", "created_by")


@admin.register(GiftCard)
class GiftCardAdmin(SimpleHistoryAdmin):
    list_display = (
        "code",
        "recipient_name",
        "initial_amount",
        "balance",
        "status",
        "expires_at",
    )
    list_filter = ("status",)
    search_fields = ("code", "recipient_name", "recipient_phone", "recipient_email")
    raw_id_fields = ("created_by",)


@admin.register(GiftCardRedemption)
class GiftCardRedemptionAdmin(SimpleHistoryAdmin):
    list_display = ("gift_card", "amount", "redeemed_at", "created_by")
    date_hierarchy = "redeemed_at"
    raw_id_fields = ("gift_card", "created_by")


@admin.register(SatisfactionSurvey)
class SatisfactionSurveyAdmin(SimpleHistoryAdmin):
    list_display = ("client", "rating", "submitted_at", "created_at")
    list_filter = ("rating",)
    search_fields = ("client__name", "token")
    raw_id_fields = ("client", "appointment", "created_by")


@admin.register(Campaign)
class CampaignAdmin(SimpleHistoryAdmin):
    list_display = ("name", "segment", "channel", "status", "scheduled_for")
    list_filter = ("status", "segment", "channel")
    search_fields = ("name", "message")
    raw_id_fields = ("created_by",)
