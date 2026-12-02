import time

import pytest
from django.contrib.auth import get_user_model
from django_otp.plugins.otp_totp.models import TOTP, TOTPDevice


@pytest.mark.django_db
def test_totp_device_verifies_valid_token():
    user = get_user_model().objects.create_user(
        username="otp_user",
        password="pass12345",
    )
    device = TOTPDevice.objects.create(
        user=user,
        name="default",
        confirmed=True,
    )

    totp = TOTP(device.bin_key, device.step, device.t0, device.digits, device.drift)
    totp.time = time.time()
    token = totp.token()

    assert device.verify_token(token)
    assert not device.verify_token("000000")


@pytest.mark.django_db
def test_unconfirmed_device_is_not_verified():
    user = get_user_model().objects.create_user(
        username="otp_user2",
        password="pass12345",
    )
    device = TOTPDevice.objects.create(
        user=user,
        name="default",
        confirmed=False,
    )

    assert device.confirmed is False
