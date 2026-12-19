"""USD/TRY kurunun Türkiye Cumhuriyet Merkez Bankası'ndan (TCMB) otomatik güncellenmesi.

Kaynak: https://www.tcmb.gov.tr/kurlar/today.xml – TCMB'nin her iş günü yayımladığı gösterge kurlar.
Kullanılan değer: ABD Doları "Döviz Satış" (ForexSelling). Kur elle de girilebilir; otomatik güncelleme
Ayarlar'dan kapatılabilir. Bağlantı yoksa mevcut kur korunur, uygulama çalışmaya devam eder.
"""
from __future__ import annotations

import threading
import urllib.request
import xml.etree.ElementTree as ET
from decimal import Decimal, InvalidOperation

from . import db

TCMB_URL = "https://www.tcmb.gov.tr/kurlar/today.xml"
SOURCE_LABEL = "TCMB döviz satış"


class FxError(Exception):
    pass


def parse_tcmb(xml_bytes: bytes, code: str = "USD") -> tuple[Decimal, str]:
    """TCMB today.xml içinden (kur, bülten tarihi 'YYYY-MM-DD') döndürür."""
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError as exc:
        raise FxError("TCMB yanıtı okunamadı") from exc
    day, month, year = (root.get("Tarih") or "..").split(".")
    for cur in root.iter("Currency"):
        if cur.get("CurrencyCode") == code or cur.get("Kod") == code:
            try:
                unit = Decimal((cur.findtext("Unit") or "1").strip())
                rate = Decimal((cur.findtext("ForexSelling") or "").strip()) / unit
            except (InvalidOperation, ZeroDivisionError) as exc:
                raise FxError(f"TCMB {code} kuru geçersiz") from exc
            if rate <= 0:
                raise FxError(f"TCMB {code} kuru geçersiz")
            return rate.quantize(Decimal("0.0001")), f"{year}-{month}-{day}"
    raise FxError(f"TCMB bülteninde {code} bulunamadı")


def fetch_tcmb(timeout: float = 10) -> tuple[Decimal, str]:
    req = urllib.request.Request(TCMB_URL, headers={"User-Agent": "PiXeL-FINANCE/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 – sabit TCMB adresi
            return parse_tcmb(resp.read(1_000_000))
    except FxError:
        raise
    except Exception as exc:  # ağ hatası, zaman aşımı vb.
        raise FxError("TCMB'ye bağlanılamadı. İnternet bağlantısını kontrol edin veya kuru elle girin.") from exc


def update_usd(conn, user: dict | None = None, ip: str | None = None, fetch=fetch_tcmb) -> dict:
    """Kuru TCMB'den çekip ayarlara yazar ve işlem geçmişine kaydeder."""
    rate, bulletin = fetch()
    with db.tx(conn):
        before = {k: db.get_setting(conn, k) for k in ("usd_try", "usd_try_date", "usd_try_source")}
        after = {"usd_try": str(rate), "usd_try_date": bulletin, "usd_try_source": SOURCE_LABEL,
                 "usd_try_checked": db.today().isoformat()}
        for k, v in after.items():
            conn.execute("INSERT OR REPLACE INTO settings(key, value) VALUES (?, ?)", (k, v))
        db.audit(conn, user, "settings", "settings", None, before, after, ip)
    return after


class AutoFx(threading.Thread):
    """Otomatik güncelleme açıksa başlangıçta ve sonra her 3 saatte bir, günde en fazla bir başarılı güncelleme yapar."""

    def __init__(self, conn):
        super().__init__(daemon=True, name="pixel-auto-fx")
        self.conn = conn
        self.stop_event = threading.Event()

    def run(self):
        while not self.stop_event.is_set():
            try:
                if (db.get_setting(self.conn, "usd_auto_update", "1") == "1"
                        and db.get_setting(self.conn, "usd_try_checked") != db.today().isoformat()):
                    update_usd(self.conn)
            except Exception as exc:  # kur hatası uygulamayı durdurmamalı
                print(f"[otomatik kur] {exc}")
            self.stop_event.wait(3 * 3600)
