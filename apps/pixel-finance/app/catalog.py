"""Ürün ve hizmet kataloğu ile katalog teklifleri (LED satış, LED kiralama, ajans hizmetleri).

Katalog fiyatları PiXeL X'in 2026 belgelerinden birebir alınmıştır (tahmin yoktur):
  * "PiXeL X Satış Fiyat Listesi 2026"   – LED Poster ve Küp LED Box, USD / adet, KDV hariç
  * "PiXeL X LED Kiralama Kataloğu 2026" – P1.86 GOB iç mekân LED Poster, TL / gün / adet, KDV hariç
  * "PiXeL X Ajans Hizmetleri 2026"      – sosyal medya, prodüksiyon, tasarım; TL, KDV hariç, peşin
Katalog yalnızca boşken bir kez yüklenir; sonra her kalem Katalog ekranından değiştirilebilir.

Teklif hesabı (Decimal, kuruşa yuvarlama):
  Satır tutarı  = miktar × (gün sayısı, yalnız "gün × adet" biriminde) × birim fiyat × (1 − satır indirimi %)
  Para birimi   = USD satır TL teklifte (ve tersi) teklif kuruyla çevrilir
  Ara toplam    = Σ satır tutarı;  Genel indirim = ara toplam × genel indirim %
  KDV           = Σ (satırın indirim sonrası payı × satır KDV oranı)
  Genel toplam  = ara toplam − genel indirim + KDV
"""
from __future__ import annotations

import json
import re
from datetime import date, timedelta

from fastapi import HTTPException

from . import crud, db
from .money import D, ZERO, money, pct, to_str

SATIS = "PiXeL X Satış Fiyat Listesi 2026"
KIRALAMA = "PiXeL X LED Kiralama Kataloğu 2026"
AJANS = "PiXeL X Ajans Hizmetleri 2026"

# (bölüm, ad, ölçü/kapsam, birim, fiyat, para birimi, kaynak, açıklama)
CATALOG = [
    ("satis_ic", "Indoor P1.86 GOB LED Poster 192×64", "192 × 64 cm (Y × G)", "adet", "2300", "USD", SATIS, ""),
    ("satis_ic", "Indoor P2.5 LED Poster 192×64", "192 × 64 cm (Y × G)", "adet", "1600", "USD", SATIS, ""),
    ("satis_ic", "Indoor P1.86 LED Poster 192×96", "192 × 96 cm (Y × G)", "adet", "3240", "USD", SATIS, ""),
    ("satis_ic", "Indoor P2.5 LED Poster 192×96", "192 × 96 cm (Y × G)", "adet", "2200", "USD", SATIS, ""),
    ("satis_ic", "Indoor P1.86 Katlanabilir LED Poster 192×64", "192 × 64 cm (Y × G) · case dahil", "adet", "3190", "USD", SATIS, ""),
    ("satis_ic", "Indoor P2.5 Katlanabilir LED Poster 192×64", "192 × 64 cm (Y × G) · case dahil", "adet", "2600", "USD", SATIS, ""),
    ("satis_dis", "Outdoor P2.5 LED Poster 192×64", "192 × 64 cm (Y × G)", "adet", "2800", "USD", SATIS, ""),
    ("satis_dis", "Outdoor P3 LED Poster 192×64", "192 × 64 cm (Y × G)", "adet", "2000", "USD", SATIS, ""),
    ("satis_dis", "Outdoor P4 LED Poster 192×64", "192 × 64 cm (Y × G)", "adet", "1560", "USD", SATIS, ""),
    ("satis_dis", "Outdoor P2.5 LED Poster 192×96", "192 × 96 cm (Y × G)", "adet", "4180", "USD", SATIS, ""),
    ("satis_dis", "Outdoor P3 LED Poster 192×96", "192 × 96 cm (Y × G)", "adet", "2900", "USD", SATIS, ""),
    ("satis_dis", "Outdoor P4 LED Poster 192×96", "192 × 96 cm (Y × G)", "adet", "2340", "USD", SATIS, ""),
    ("satis_dis", "Outdoor P2.5 LED Poster 160×64", "160 × 64 cm (Y × G)", "adet", "2300", "USD", SATIS, ""),
    ("satis_dis", "Outdoor P3 LED Poster 160×64", "160 × 64 cm (Y × G)", "adet", "1800", "USD", SATIS, ""),
    ("satis_dis", "Outdoor P3 A Duba LED Poster 96×64", "96 × 64 cm (Y × G) · case dahil", "adet", "1560", "USD", SATIS, ""),
    ("satis_kup", "Indoor P1.86 Küp LED Box 32×32", "Yüz ölçüsü 32 × 32 cm", "adet", "1400", "USD", SATIS, "Mağaza, showroom ve fuar stantları"),
    ("satis_kup", "Indoor P1.86 Küp LED Box 64×64", "Yüz ölçüsü 64 × 64 cm", "adet", "2000", "USD", SATIS, "Mağaza, showroom ve fuar stantları"),
    ("satis_kup", "Outdoor P2.5 Küp LED Box 32×32", "Yüz ölçüsü 32 × 32 cm", "adet", "2200", "USD", SATIS, "Açık hava etkinlikleri"),
    ("satis_kup", "Outdoor P2.5 Küp LED Box 64×64", "Yüz ölçüsü 64 × 64 cm", "adet", "3200", "USD", SATIS, "Açık hava etkinlikleri"),
    ("kiralama", "Kiralık LED Poster · Tekli düz (P1.86 GOB)", "192 × 64 cm · iç mekân · bağımsız dikey ekran", "gun_adet", "10000", "TRY", KIRALAMA,
     "Karşılama, yönlendirme ve tanıtım için bağımsız dikey yayın."),
    ("kiralama", "Kiralık LED Poster · Katlanabilir / birleştirilebilir (P1.86 GOB)", "192 × 64 cm · iç mekân · esnek ve çoklu ekran düzeni",
     "gun_adet", "12000", "TRY", KIRALAMA, "Birden fazla ekranı yan yana kullanarak geniş bir yayın yüzeyi oluşturur."),
    ("ajans_sosyal", "Sosyal medya Paket A", "4 Reels video + 4 özgün görsel / ay · reklam yönetimi dahil değil", "ay", "37500", "TRY", AJANS,
     "Aylık içerik planı ve takvimi, marka kimliğine uygun tasarımlar, özel gün story içerikleri, yaratıcı fikirler, aylık performans raporu."),
    ("ajans_sosyal", "Sosyal medya Paket B", "4 Reels video + 4 özgün görsel / ay · reklam yönetimi ve bütçe planı", "ay", "52500", "TRY", AJANS,
     "Tüm ortak hizmetler dahil."),
    ("ajans_sosyal", "Sosyal medya Paket C", "8 Reels video + 8 özgün görsel / ay · reklam yönetimi ve bütçe planı", "ay", "52500", "TRY", AJANS,
     "Tüm ortak hizmetler dahil."),
    ("ajans_sosyal", "Sosyal medya Paket D", "8 Reels video + 8 özgün görsel / ay · reklam yönetimi ve bütçe planı", "ay", "67500", "TRY", AJANS,
     "Tüm ortak hizmetler dahil."),
    ("ajans_produksiyon", "Instagram video içeriği", "20–40 sn · çekim + montaj", "adet", "7500", "TRY", AJANS, ""),
    ("ajans_produksiyon", "Instagram video içeriği · 5'li paket", "5 × 20–40 sn · çekim + montaj (adet başı 6.000 TL)", "paket", "30000", "TRY", AJANS, ""),
    ("ajans_produksiyon", "Instagram video içeriği · 10'lu paket", "10 × 20–40 sn · çekim + montaj (adet başı 5.250 TL)", "paket", "52500", "TRY", AJANS, ""),
    ("ajans_produksiyon", "Tanıtım klibi", "30–60 sn · çekim + montaj + drone", "adet", "37500", "TRY", AJANS, ""),
    ("ajans_produksiyon", "Drone çekimi", "10–40 sn · çekim + montaj", "adet", "15000", "TRY", AJANS, ""),
    ("ajans_produksiyon", "Fotoğraf çekimi", "Çekim + rötuş", "adet", "1500", "TRY", AJANS, ""),
    ("ajans_produksiyon", "Fotoğraf çekimi · 5'li paket", "5 fotoğraf · çekim + rötuş (adet başı 1.200 TL)", "paket", "6000", "TRY", AJANS, ""),
    ("ajans_produksiyon", "Fotoğraf çekimi · 10'lu paket", "10 fotoğraf · çekim + rötuş (adet başı 1.200 TL)", "paket", "12000", "TRY", AJANS, ""),
    ("ajans_tasarim", "Grafik tasarım hizmeti", "Sosyal medya, afiş, broşür", "adet", "1500", "TRY", AJANS, ""),
    ("ajans_tasarim", "Grafik tasarım hizmeti · 10'lu paket", "10 tasarım · sosyal medya, afiş, broşür (adet başı 1.125 TL)", "paket", "11250", "TRY", AJANS, ""),
    ("ajans_tasarim", "Dijital reklam bütçe yönetimi", "Kampanya kurulumu ve optimizasyon", "adet", "22500", "TRY", AJANS, ""),
    ("ajans_tasarim", "Profesyonel logo tasarımı", "Logo ve kullanım varyasyonları", "adet", "22500", "TRY", AJANS, ""),
    ("ajans_tasarim", "Kurumsal kimlik tasarımı", "Kartvizit, antetli, renk ve yazı sistemi", "adet", "52500", "TRY", AJANS, ""),
    ("ajans_tasarim", "Kurumsal web sitesi", "Tanıtım sitesi", "adet", "30000", "TRY", AJANS, ""),
    ("ajans_tasarim", "Kurumsal e-ticaret web sitesi", "Online satış altyapısı", "adet", "60000", "TRY", AJANS, ""),
]

REVENUE_CATEGORIES = {  # teklif türü -> gelir kategorisi (fatura gelir tablosunda bu başlıkta görünür)
    "satis": "LED ekran satış geliri",
    "kiralama": "LED ekran kiralama geliri",
    "ajans": "Ajans hizmet geliri",
}
SYSTEM = {"id": None, "username": "sistem", "role": "admin"}


def seed_catalog(conn) -> int:
    """Katalog boşsa belgelerdeki fiyatları yükler (gerçek kayıt, örnek veri değildir). Gelir kategorilerini tamamlar."""
    for name in REVENUE_CATEGORIES.values():
        if not conn.execute("SELECT 1 FROM categories WHERE name = ?", (name,)).fetchone():
            crud.save(conn, "categories", {"name": name, "kind": "gelir", "behavior": "degisken"}, SYSTEM)
    if conn.execute("SELECT count(*) FROM catalog_items").fetchone()[0]:
        return 0
    for section, name, spec, unit, price, cur, source, desc in CATALOG:
        crud.save(conn, "catalog_items", {"section": section, "name": name, "spec": spec, "unit": unit, "price": price,
                                          "currency": cur, "kdv_rate": "20", "active": 1, "description": desc, "source": source}, SYSTEM)
    return len(CATALOG)


def section_kind(section: str) -> str:
    return "satis" if section.startswith("satis") else "kiralama" if section == "kiralama" else "ajans" if section.startswith("ajans") else "diger"


def business_days_after(start: date, n: int) -> date:
    d = start
    while n > 0:
        d += timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def validity_date(conn, start: date) -> date:
    """Ayarlardaki geçerlilik metninden ("3 iş günü", "15 gün") son tarihi hesaplar."""
    text = (db.get_setting(conn, "quote_validity", "3 iş günü") or "").lower()
    m = re.search(r"(\d+)", text)
    n = int(m.group(1)) if m else 3
    return business_days_after(start, n) if "iş" in text else start + timedelta(days=n)


def compute(conn, data: dict) -> dict:
    """Teklif kalemlerini katalogla tamamlar ve toplamları hesaplar. Döndürür: kalemler, toplamlar, tür."""
    cur = data.get("currency") or "TRY"
    fx = D(data.get("fx_rate") or db.get_setting(conn, "usd_try"))
    if fx <= 0:
        raise HTTPException(422, "Kur sıfırdan büyük olmalı")
    raw = data.get("lines") or []
    if isinstance(raw, str):
        raw = json.loads(raw or "[]")
    if not raw:
        raise HTTPException(422, "Teklife en az bir kalem ekleyin")
    default_days = None
    if data.get("event_start") and data.get("event_end"):
        a, b = date.fromisoformat(str(data["event_start"])), date.fromisoformat(str(data["event_end"]))
        if b < a:
            raise HTTPException(422, "Etkinlik bitişi başlangıçtan önce olamaz")
        default_days = (b - a).days + 1
    lines, subtotal, cost, kinds = [], ZERO, ZERO, {}
    for i, ln in enumerate(raw, 1):
        item = None
        if ln.get("item_id"):
            row = conn.execute("SELECT * FROM catalog_items WHERE id = ?", (ln["item_id"],)).fetchone()
            if not row:
                raise HTTPException(422, f"{i}. kalem: katalog kaydı bulunamadı")
            item = dict(row)
        name = (ln.get("name") or (item or {}).get("name") or "").strip()
        if not name:
            raise HTTPException(422, f"{i}. kalem: ürün / hizmet adı zorunlu")
        unit = ln.get("unit") or (item or {}).get("unit") or "adet"
        lcur = ln.get("currency") or (item or {}).get("currency") or "TRY"
        try:
            qty = D(ln.get("qty") or 1)
            price = D(ln["unit_price"]) if ln.get("unit_price") not in (None, "") else D((item or {}).get("price") or 0)
            ldisc = D(ln.get("discount_pct") or 0)
            days = D(ln.get("days") or default_days or 1) if unit == "gun_adet" else D(1)
            kdv = D(ln.get("kdv_rate") if ln.get("kdv_rate") not in (None, "") else (item or {}).get("kdv_rate") or db.get_setting(conn, "default_kdv", "20"))
            ucost = D(ln.get("unit_cost") if ln.get("unit_cost") not in (None, "") else (item or {}).get("cost") or 0)
        except (ArithmeticError, ValueError, TypeError):
            raise HTTPException(422, f"{i}. kalem: sayısal değerleri kontrol edin")
        if qty <= 0 or price < 0 or days <= 0 or not ZERO <= ldisc <= 100 or kdv < 0:
            raise HTTPException(422, f"{i}. kalem: miktar ve gün 0'dan büyük, fiyat negatif olmamalı, indirim 0–100 arası olmalı")
        conv = D(1)
        if lcur != cur:
            conv = fx if (lcur == "USD" and cur == "TRY") else (D(1) / fx)
        amount = money(qty * days * price * (1 - pct(ldisc)) * conv)
        line_cost = money(qty * days * ucost * conv)
        section = (item or {}).get("section") or ln.get("section") or "diger"
        kind = section_kind(section)
        kinds[kind] = kinds.get(kind, ZERO) + amount
        subtotal += amount
        cost += line_cost
        lines.append({"item_id": (item or {}).get("id") or ln.get("item_id"), "section": section, "name": name,
                      "spec": ln.get("spec") if ln.get("spec") is not None else (item or {}).get("spec") or "",
                      "unit": unit, "qty": to_str(qty), "days": to_str(days) if unit == "gun_adet" else None,
                      "unit_price": to_str(price), "currency": lcur, "discount_pct": to_str(ldisc), "kdv_rate": to_str(kdv),
                      "unit_cost": to_str(ucost), "amount": to_str(amount)})
    gdisc = D(data.get("discount_pct") or 0)
    if not ZERO <= gdisc <= 100:
        raise HTTPException(422, "Genel indirim 0–100 arası olmalı")
    discount = money(subtotal * pct(gdisc))
    net = subtotal - discount
    factor = (net / subtotal) if subtotal else ZERO
    vat = money(sum((D(ln["amount"]) * factor * pct(ln["kdv_rate"]) for ln in lines), ZERO))
    real = {k: v for k, v in kinds.items() if k != "diger"} or kinds
    kind = next(iter(real)) if len(real) == 1 else "karma"
    return {"lines": lines, "subtotal": money(subtotal), "discount": discount, "net": money(net), "kdv": vat,
            "total": money(net + vat), "cost": money(cost), "profit": money(net - cost) if cost else None,
            "kind": kind, "kinds": {k: money(v) for k, v in kinds.items()}, "fx_rate": to_str(fx), "currency": cur,
            "days": default_days}


def next_number(conn, d: date) -> str:
    prefix = f"TKL-{d.year}-"
    last = conn.execute("SELECT number FROM quotes WHERE number LIKE ? ORDER BY number DESC LIMIT 1", (prefix + "%",)).fetchone()
    n = int(last["number"].rsplit("-", 1)[1]) + 1 if last and last["number"].rsplit("-", 1)[1].isdigit() else 1
    return f"{prefix}{n:04d}"


def before_save(conn, data: dict, existing: dict | None) -> dict:
    if existing and existing.get("status") == "faturalandi" and existing.get("invoice_id"):
        changed = {k for k in ("lines", "currency", "fx_rate", "discount_pct", "customer_id") if str(data.get(k)) != str(existing.get(k))}
        if changed:
            raise HTTPException(409, "Faturalanmış teklifin kalemleri ve tutarı değiştirilemez. Gerekirse faturayı düzeltin.")
    d = date.fromisoformat(str(data["date"]))
    if not data.get("number"):
        data["number"] = next_number(conn, d)
    if not data.get("valid_until"):
        data["valid_until"] = validity_date(conn, d).isoformat()
    if not data.get("payment_terms"):
        data["payment_terms"] = db.get_setting(conn, "quote_payment_terms", "Peşin")
    if data.get("currency") == "TRY" and not data.get("fx_rate"):
        data["fx_rate"] = db.get_setting(conn, "usd_try")
    r = compute(conn, data)
    data.update({"lines": json.dumps(r["lines"], ensure_ascii=False), "fx_rate": r["fx_rate"], "kind": r["kind"],
                 "net_amount": to_str(r["net"]), "kdv_amount": to_str(r["kdv"]), "total_amount": to_str(r["total"]),
                 "cost_amount": to_str(r["cost"])})
    return data


def to_invoice(conn, qid: int, user: dict, ip=None) -> dict:
    """Kabul edilen teklifi alacak faturasına dönüştürür (gelir ve alacak kaydı oluşur)."""
    q = crud.get(conn, "quotes", qid)
    if q.get("invoice_id"):
        raise HTTPException(409, "Bu teklif zaten faturalandı")
    if q["status"] == "red":
        raise HTTPException(409, "Reddedilmiş teklif faturalanamaz")
    r = compute(conn, q)
    net = r["net"]
    kdv_rate = (r["kdv"] / net * 100).quantize(D("0.0001")) if net else D(0)
    rates = {ln["kdv_rate"] for ln in r["lines"]}
    if len(rates) == 1:
        kdv_rate = D(rates.pop())
    main_kind = max(r["kinds"], key=r["kinds"].get)
    cat = conn.execute("SELECT id FROM categories WHERE name = ?", (REVENUE_CATEGORIES.get(main_kind, ""),)).fetchone()
    number = "F-" + q["number"]
    today = db.today().isoformat()
    inv = crud.save(conn, "invoices", {
        "number": number, "customer_id": q["customer_id"], "category_id": cat["id"] if cat else None,
        "date": today, "due_date": today, "net_amount": to_str(net), "kdv_rate": to_str(kdv_rate),
        "currency": q["currency"], "fx_rate": q["fx_rate"] if q["currency"] == "USD" else "1", "installments": 1,
        "note": f"Teklif {q['number']}",
    }, user, ip=ip)
    with db.tx(conn):
        conn.execute("UPDATE quotes SET status = 'faturalandi', invoice_id = ?, updated_at = ? WHERE id = ?", (inv["id"], db.now_iso(), qid))
        db.audit(conn, user, "update", "quotes", qid, {"status": q["status"]}, {"status": "faturalandi", "invoice_id": inv["id"]}, ip)
    return inv
