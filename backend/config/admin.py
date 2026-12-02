"""Personalización del sitio de administración.

Se sustituye la clase del sitio por defecto por `OTPAdminSite` para exigir
autenticación de dos factores (TOTP) a los usuarios que tengan un dispositivo
OTP configurado. Los usuarios sin dispositivo siguen usando el admin normal.
"""

from django.contrib import admin
from django_otp.admin import OTPAdminSite

admin.site.__class__ = OTPAdminSite
admin.site.site_header = "Kintsugi Studio"
admin.site.site_title = "Kintsugi Studio"
admin.site.index_title = "Administración"
