"""Hassas parasal hesaplama yardımcıları.

Tüm parasal ve oransal hesaplar Python ``decimal.Decimal`` ile yapılır; float
kullanılmaz. Veritabanında tutarlar metin (TEXT) olarak saklanır ve
okunurken Decimal'e çevrilir.
"""
from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation, getcontext

getcontext().prec = 34

ZERO = Decimal("0")
ONE = Decimal("1")
HUNDRED = Decimal("100")
CENT = Decimal("0.01")


def D(value) -> Decimal:
    """Değeri Decimal'e çevirir. Float girdiyi önce metne çevirir (ikili hata taşımaz)."""
    if value is None or value == "":
        return ZERO
    if isinstance(value, Decimal):
        return value
    if isinstance(value, bool):
        return Decimal(int(value))
    if isinstance(value, int):
        return Decimal(value)
    if isinstance(value, float):
        return Decimal(repr(value))
    text = str(value).strip().replace(" ", "")
    try:
        result = Decimal(text)
    except InvalidOperation as exc:
        raise ValueError(f"Geçersiz sayı: {value!r}") from exc
    if not result.is_finite():
        raise ValueError(f"Geçersiz sayı: {value!r}")
    return result


def money(value) -> Decimal:
    """Kuruş hassasiyetine (2 hane) yarım-yukarı yuvarlar."""
    return D(value).quantize(CENT, rounding=ROUND_HALF_UP)


def rate(value, places: int = 6) -> Decimal:
    return D(value).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)


def pct(value) -> Decimal:
    """Yüzde girdisini (ör. 20) orana (0.20) çevirir."""
    return D(value) / HUNDRED


def safe_div(a, b, default=None):
    b = D(b)
    if b == 0:
        return default
    return D(a) / b


def to_str(value) -> str:
    """Decimal'i JSON için normalize metne çevirir (bilimsel gösterim olmadan)."""
    if value is None:
        return None
    d = D(value)
    if d == d.to_integral():
        return str(d.quantize(ONE))
    return format(d.normalize(), "f")


def jsonable(obj):
    """Sözlük/liste içindeki Decimal değerleri metne çevirir."""
    if isinstance(obj, Decimal):
        return to_str(obj)
    if isinstance(obj, dict):
        return {k: jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(v) for v in obj]
    return obj
