"""PDF teklif çıktısı ve Excel dışa aktarma."""
from __future__ import annotations

import io
import json
from datetime import date
from decimal import Decimal
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from . import crud, db, services
from .money import D, to_str
from .schema import ENTITIES, PERIOD_LABELS, UNIT_TYPES

BLUE = colors.HexColor("#1F6BFF")
FONT_CANDIDATES = [
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ("/Library/Fonts/Arial Unicode.ttf", "/Library/Fonts/Arial Unicode.ttf"),
    ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
]
_font = None


def _fonts():
    """Türkçe karakter destekli bir TTF yazı tipi kaydeder; bulunamazsa Helvetica'ya düşer."""
    global _font
    if _font:
        return _font
    for reg, bold in FONT_CANDIDATES:
        if Path(reg).exists() and Path(bold).exists():
            pdfmetrics.registerFont(TTFont("PX", reg))
            pdfmetrics.registerFont(TTFont("PXB", bold))
            _font = ("PX", "PXB")
            return _font
    _font = ("Helvetica", "Helvetica-Bold")
    return _font


def tl(v, cur="TRY") -> str:
    d = D(v).quantize(D("0.01"))
    s = f"{d:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{s} {'TL' if cur == 'TRY' else cur}"


def quote_pdf(conn, campaign_id: int) -> bytes:
    c = crud.get(conn, "campaigns", campaign_id)
    cust = crud.get(conn, "customers", c["customer_id"])
    q = services.quote(conn, c)
    company = db.get_setting(conn, "company_name")
    reg, bold = _fonts()
    buf = io.BytesIO()
    pdf = canvas.Canvas(buf, pagesize=A4)
    w, h = A4
    pdf.setTitle(f"Teklif - {c['name']}")
    pdf.setFillColor(colors.black)
    pdf.rect(0, h - 38 * mm, w, 38 * mm, fill=1, stroke=0)
    pdf.setFillColor(colors.white)
    pdf.setFont(bold, 22)
    pdf.drawString(18 * mm, h - 20 * mm, "PiXeL")
    pdf.setFillColor(BLUE)
    pdf.drawString(18 * mm + pdfmetrics.stringWidth("PiXeL ", bold, 22), h - 20 * mm, "REKLAM TEKLİFİ")
    pdf.setFillColor(colors.white)
    pdf.setFont(reg, 9)
    pdf.drawString(18 * mm, h - 28 * mm, company)
    pdf.drawRightString(w - 18 * mm, h - 20 * mm, f"Teklif No: TKL-{c['id']:05d}")
    pdf.drawRightString(w - 18 * mm, h - 26 * mm, f"Tarih: {db.today().strftime('%d.%m.%Y')}")
    pdf.drawRightString(w - 18 * mm, h - 32 * mm, "Geçerlilik: 15 gün")

    y = h - 50 * mm
    pdf.setFillColor(colors.black)
    pdf.setFont(bold, 11)
    pdf.drawString(18 * mm, y, "Müşteri")
    pdf.setFont(reg, 10)
    for line in [cust["name"], cust.get("contact") or "", f"VD/VKN: {cust.get('tax_office') or '-'} / {cust.get('tax_no') or '-'}"]:
        y -= 5.5 * mm
        pdf.drawString(18 * mm, y, line)
    y -= 12 * mm
    pdf.setFont(bold, 11)
    pdf.drawString(18 * mm, y, f"Kampanya: {c['name']}")
    rows = [
        ("Reklam ağı", UNIT_TYPES.get(c["unit_type"], c["unit_type"])),
        ("Spot süresi", f"{c['spot_seconds']} saniye"),
        ("Yayın dönemi", f"{to_str(c['quantity'])} × {PERIOD_LABELS.get(c['period'], c['period'])}"),
        ("Ünite sayısı", str(c["units_count"])),
        ("Tarih aralığı", f"{date.fromisoformat(c['start_date']).strftime('%d.%m.%Y')} – {date.fromisoformat(c['end_date']).strftime('%d.%m.%Y')}"),
        ("Zaman dilimi / bölge", f"{q['band'] or 'Standart'} / {q['region'] or 'Standart'}"),
        ("Saatte gösterim (ünite başı)", f"{q['plays_per_hour'].quantize(D('0.1'))}"),
        ("Toplam tahmini gösterim", f"{int(q['total_plays']):,}".replace(",", ".")),
    ]
    y -= 4 * mm
    pdf.setFont(reg, 10)
    for k, v in rows:
        y -= 6.5 * mm
        pdf.setFillColor(colors.HexColor("#555555"))
        pdf.drawString(18 * mm, y, k)
        pdf.setFillColor(colors.black)
        pdf.drawRightString(w - 18 * mm, y, v)
        pdf.setStrokeColor(colors.HexColor("#E5E5E5"))
        pdf.line(18 * mm, y - 2 * mm, w - 18 * mm, y - 2 * mm)
    y -= 14 * mm
    money_rows = [("Liste fiyatı", tl(q["list_price"]))]
    for d in q["discounts"]:
        money_rows.append((f"{d['label']} (%{to_str(d['pct'])})", ""))
    if q["discount"] > 0:
        money_rows.append((f"Toplam indirim (%{to_str(q['effective_discount_pct'])})", "−" + tl(q["discount"])))
    money_rows += [("Ara toplam (KDV hariç)", tl(q["net_price"])),
                   (f"KDV (%{to_str(D(db.get_setting(conn, 'default_kdv', '20')))})", tl(q["kdv"]["vat"]))]
    for k, v in money_rows:
        pdf.setFont(reg, 10)
        pdf.drawString(18 * mm, y, k)
        pdf.drawRightString(w - 18 * mm, y, v)
        y -= 6.5 * mm
    y -= 4 * mm
    pdf.setFillColor(BLUE)
    pdf.rect(18 * mm, y - 4 * mm, w - 36 * mm, 11 * mm, fill=1, stroke=0)
    pdf.setFillColor(colors.white)
    pdf.setFont(bold, 12)
    pdf.drawString(22 * mm, y, "GENEL TOPLAM (KDV dahil)")
    pdf.drawRightString(w - 22 * mm, y, tl(q["kdv"]["gross"]))
    y -= 18 * mm
    pdf.setFillColor(colors.HexColor("#555555"))
    pdf.setFont(reg, 8)
    for line in ["Fiyatlar Türk Lirası cinsindendir. Yayın planı, kapasite durumuna göre rezervasyon onayı ile kesinleşir.",
                 "Gösterim sayıları döngü süresine göre hesaplanan tahminlerdir; saha koşulları nedeniyle farklılık gösterebilir.",
                 c.get("notes") or ""]:
        if line:
            pdf.drawString(18 * mm, y, line[:130])
            y -= 4.5 * mm
    pdf.showPage()
    pdf.save()
    return buf.getvalue()


def _sheet(wb, title, headers, rows):
    for ch in "/\\?*[]:":
        title = title.replace(ch, "-")
    ws = wb.create_sheet(title[:31])
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="000000")
        cell.alignment = Alignment(vertical="center")
    for r in rows:
        ws.append([_xl(v) for v in r])
    for i, hd in enumerate(headers, 1):
        ws.column_dimensions[get_column_letter(i)].width = max(12, min(40, len(str(hd)) + 4))
    ws.freeze_panes = "A2"
    return ws


def _xl(v):
    if isinstance(v, Decimal):
        return float(v)  # Excel hücresi sayısal olmalı; kaynak değer 2 haneli Decimal'dir
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False, default=str)
    return v


def entity_rows(conn, entity):
    ent = ENTITIES[entity]
    fields = [fl for fl in ent["fields"] if fl["type"] != "json"]
    headers = ["ID"] + [fl["label"] for fl in fields] + ["Örnek veri"]
    rows = []
    for r in crud.list_rows(conn, entity, limit=100000):
        row = [r["id"]]
        for fl in fields:
            v = r.get(fl["name"])
            if fl["type"] == "ref":
                v = r.get("_labels", {}).get(fl["name"])
            elif fl["type"] == "enum" and v is not None:
                v = fl["options"].get(str(v), v)
            elif fl["type"] in ("money", "dec") and v is not None:
                v = D(v)
            row.append(v)
        row.append("Evet" if r["is_sample"] else "Hayır")
        rows.append(row)
    return headers, rows


def workbook(conn, start: date, end: date) -> bytes:
    wb = Workbook()
    wb.remove(wb.active)
    p = services.pnl(conn, start, end)
    ws = _sheet(wb, "Gelir Tablosu", ["Kalem", "Tutar (TL)"], [
        ("Dönem", f"{start.isoformat()} – {end.isoformat()}"), ("Gelir", p["revenue"]),
        ("Doğrudan hizmet maliyetleri", p["direct_costs"]), ("Brüt kâr", p["gross_profit"]),
        ("Faaliyet giderleri", p["operating_expenses"]), ("Amortisman", p["depreciation"]),
        ("Faaliyet kârı", p["operating_profit"]), ("Finansman giderleri", p["finance_costs"]),
        ("Vergi öncesi kâr", p["profit_before_tax"]), ("Vergi" + (" (tahmini)" if p["tax_estimated"] else ""), p["tax"]),
        ("Net kâr", p["net_profit"]), ("Sabit giderler", p["fixed_costs"]), ("Değişken giderler", p["variable_costs"])])
    ws.column_dimensions["A"].width = 36
    _sheet(wb, "Gider Kırılımı", ["Kategori", "Sınıf", "Davranış", "Tutar (TL)"],
           [(l["name"], l["kind"], l["behavior"], l["amount"]) for l in p["lines"]])
    rec = services.receivables(conn)
    _sheet(wb, "Alacaklar", ["Fatura", "Müşteri", "Vade", "Brüt", "Tahsil", "Kalan", "Para", "Kalan TL", "Gecikmiş"],
           [(r["number"], r["customer"], r["due_date"], r["gross"], r["paid"], r["remaining"], r["currency"], r["remaining_try"], r["overdue"])
            for r in rec["rows"]])
    pay = services.payables_report(conn)
    _sheet(wb, "Borçlar", ["Tedarikçi", "Açıklama", "Vade", "Brüt", "Ödenen", "Kalan", "Kalan TL"],
           [(r["supplier"], r["description"], r["due_date"], r["gross"], r["paid"], r["remaining"], r["remaining_try"]) for r in pay["rows"]])
    _sheet(wb, "Müşteri Kârlılığı", ["Müşteri", "Satış", "Maliyet", "Kâr", "Marj %", "Faturalanan", "Tahsil edilen", "Açık bakiye"],
           [(r["name"], r["sales"], r["cost"], r["profit"], r["margin_pct"], r["invoiced"], r["collected"], r["outstanding"])
            for r in services.customer_profitability(conn)])
    for entity in ("transactions", "invoices", "payables", "customers", "campaigns", "bookings", "employees", "work_logs",
                   "payroll_items", "units", "assets", "accounts", "budgets"):
        headers, rows = entity_rows(conn, entity)
        _sheet(wb, ENTITIES[entity]["label"], headers, rows)
    meta = wb.create_sheet("Bilgi")
    meta.append(["PiXeL FINANCE dışa aktarım", db.now_iso()])
    meta.append(["Uyarı", "Bu dosya yönetim raporudur; resmi muhasebe kaydı veya vergi beyanı yerine geçmez."])
    meta.append(["Örnek veriler dahil", "Evet" if db.include_sample(conn) else "Hayır"])
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()
