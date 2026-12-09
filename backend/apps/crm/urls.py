from django.urls import path

from .views import (
    CampaignViewSet,
    GiftCardRedemptionViewSet,
    GiftCardViewSet,
    PublicSurveyView,
    ReferralViewSet,
    SatisfactionSurveyViewSet,
    SegmentSummaryView,
)

app_name = "crm"

referral_list = ReferralViewSet.as_view({"get": "list", "post": "create"})
referral_detail = ReferralViewSet.as_view({"get": "retrieve"})
referral_convert = ReferralViewSet.as_view({"post": "convert"})
referral_reward = ReferralViewSet.as_view({"post": "reward"})

gift_card_list = GiftCardViewSet.as_view({"get": "list", "post": "create"})
gift_card_detail = GiftCardViewSet.as_view({"get": "retrieve"})
gift_card_redeem = GiftCardViewSet.as_view({"post": "redeem"})

redemption_list = GiftCardRedemptionViewSet.as_view({"get": "list"})
redemption_detail = GiftCardRedemptionViewSet.as_view({"get": "retrieve"})

survey_list = SatisfactionSurveyViewSet.as_view({"get": "list", "post": "create"})
survey_detail = SatisfactionSurveyViewSet.as_view({"get": "retrieve"})

campaign_list = CampaignViewSet.as_view({"get": "list", "post": "create"})
campaign_detail = CampaignViewSet.as_view({"get": "retrieve"})

urlpatterns = [
    path("crm/segments/", SegmentSummaryView.as_view(), name="segment-summary"),
    path("crm/referrals/", referral_list, name="referral-list"),
    path("crm/referrals/<int:pk>/", referral_detail, name="referral-detail"),
    path(
        "crm/referrals/<int:pk>/convert/",
        referral_convert,
        name="referral-convert",
    ),
    path(
        "crm/referrals/<int:pk>/reward/",
        referral_reward,
        name="referral-reward",
    ),
    path("crm/gift-cards/", gift_card_list, name="gift-card-list"),
    path("crm/gift-cards/<int:pk>/", gift_card_detail, name="gift-card-detail"),
    path(
        "crm/gift-cards/<int:pk>/redeem/",
        gift_card_redeem,
        name="gift-card-redeem",
    ),
    path(
        "crm/gift-card-redemptions/",
        redemption_list,
        name="gift-card-redemption-list",
    ),
    path(
        "crm/gift-card-redemptions/<int:pk>/",
        redemption_detail,
        name="gift-card-redemption-detail",
    ),
    path("crm/surveys/", survey_list, name="survey-list"),
    path("crm/surveys/<int:pk>/", survey_detail, name="survey-detail"),
    path(
        "surveys/public/<str:token>/",
        PublicSurveyView.as_view(),
        name="public-survey",
    ),
    path("crm/campaigns/", campaign_list, name="campaign-list"),
    path("crm/campaigns/<int:pk>/", campaign_detail, name="campaign-detail"),
]
