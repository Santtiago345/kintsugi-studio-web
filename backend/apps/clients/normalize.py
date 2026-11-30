"""Funciones de normalización compartidas entre modelos y servicios."""

import re


def normalize_phone(value):
    """Reduce un teléfono a sus dígitos, sin el prefijo de país (57) cuando aplica.

    Normaliza números colombianos: «+57 313 206 5167» y «313 206 5167» producen el
    mismo valor «3132065167», lo que permite detectar duplicados.
    """
    digits = re.sub(r"\D", "", value or "")
    if len(digits) > 10 and digits.startswith("57"):
        digits = digits[2:]
    return digits


def normalize_email(value):
    return (value or "").strip().lower()
