"""PDF teklif çıktısı ve Excel dışa aktarma."""
from __future__ import annotations

import io
import json
import re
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

# Kurumsal kimlik: "PiXeL X Ajans Hizmetleri 2026" PDF'inden ölçülen renkler.
INK = colors.HexColor("#06070C")
BLUE = colors.HexColor("#1F7BFF")
CYAN = colors.HexColor("#22D3EE")
PURPLE = colors.HexColor("#8B5CF6")
GREY = colors.HexColor("#5A6378")
RULE = colors.HexColor("#E3E7F0")
APP_DIR = Path(__file__).resolve().parent
LOGO_SVG = APP_DIR.parent / "static" / "brand" / "pixel-logo.svg"
FONT_CANDIDATES = [
    (str(APP_DIR / "fonts" / "Poppins-400.ttf"), str(APP_DIR / "fonts" / "Poppins-700.ttf")),  # kurumsal yazı tipi
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
]
_font = None
_logo = None


def _fonts():
    """Kurumsal Poppins yazı tipini kaydeder; yoksa Türkçe destekli bir sistem yazı tipine, en son Helvetica'ya düşer."""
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


def _logo_paths():
    """Logo SVG'sindeki vektör yolları (M/L/C/Z) – logo yeniden çizilmez, kurumsal dosyadan okunur."""
    global _logo
    if _logo is None:
        txt = LOGO_SVG.read_text(encoding="utf-8")
        vb = [float(x) for x in re.search(r'viewBox="([^"]+)"', txt).group(1).split()]
        paths = []
        for fill, d in re.findall(r'<path fill="([^"]+)" d="([^"]+)"', txt):
            toks = re.findall(r"[MLCZ]|-?\d*\.?\d+(?:e-?\d+)?", d)
            paths.append((fill, toks))
        _logo = (vb[2], vb[3], paths)
    return _logo


def draw_logo(pdf, x: float, y: float, width: float) -> float:
    """Logoyu sol alt köşesi (x, y) olacak şekilde çizer; çizilen yüksekliği döndürür."""
    vw, vh, paths = _logo_paths()
    k = width / vw
    for fill, toks in paths:
        p = pdf.beginPath()
        i, cmd = 0, None
        pt = lambda j: (x + float(toks[j]) * k, y + (vh - float(toks[j + 1])) * k)  # noqa: E731
        while i < len(toks):
            if toks[i] in "MLCZ":
                cmd = toks[i]
                i += 1
                if cmd == "Z":
                    p.close()
                    continue
            if cmd == "M":
                p.moveTo(*pt(i)); i += 2; cmd = "L"  # noqa: E702
            elif cmd == "L":
                p.lineTo(*pt(i)); i += 2  # noqa: E702
            elif cmd == "C":
                (x1, y1), (x2, y2), (x3, y3) = pt(i), pt(i + 2), pt(i + 4)
                p.curveTo(x1, y1, x2, y2, x3, y3); i += 6  # noqa: E702
            else:
                i += 1
        pdf.setFillColor(colors.HexColor(fill))
        pdf.drawPath(p, fill=1, stroke=0)
    return vh * k


def gradient_bar(pdf, x: float, y: float, width: float, height: float):
    """Kurumsal mavi → camgöbeği → mor geçişli şerit."""
    pdf.saveState()
    p = pdf.beginPath()
    p.rect(x, y, width, height)
    pdf.clipPath(p, stroke=0, fill=0)
    pdf.linearGradient(x, y, x + width, y, (BLUE, CYAN, PURPLE), (0, 0.5, 1), extend=False)
    pdf.restoreState()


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
    setting = lambda k, d="": db.get_setting(conn, k, d) or d  # noqa: E731
    pdf.setFillColor(INK)
    pdf.rect(0, h - 42 * mm, w, 42 * mm, fill=1, stroke=0)
    draw_logo(pdf, 18 * mm, h - 21 * mm, 42 * mm)
    pdf.setFillColor(colors.HexColor("#9AA4BD"))
    pdf.setFont(reg, 6.5)
    pdf.drawString(18 * mm, h - 26 * mm, "D I G I T A L   D I S P L A Y   N E T W O R K")
    pdf.setFillColor(CYAN)
    pdf.setFont(bold, 8)
    pdf.drawString(18 * mm, h - 34 * mm, "REKLAM TEKLİFİ")
    pdf.setFillColor(colors.white)
    pdf.setFont(reg, 8.5)
    pdf.drawString(18 * mm + pdfmetrics.stringWidth("REKLAM TEKLİFİ  ", bold, 8), h - 34 * mm, f"·  {company}")
    pdf.setFont(bold, 10)
    pdf.drawRightString(w - 18 * mm, h - 15 * mm, f"TKL-{c['id']:05d}")
    pdf.setFont(reg, 8.5)
    pdf.setFillColor(colors.HexColor("#CFD6E6"))
    pdf.drawRightString(w - 18 * mm, h - 21 * mm, f"Tarih: {db.today().strftime('%d.%m.%Y')}")
    pdf.drawRightString(w - 18 * mm, h - 26 * mm, f"Geçerlilik: {setting('quote_validity', '3 iş günü')}")
    gradient_bar(pdf, 0, h - 43.2 * mm, w, 1.2 * mm)

    y = h - 54 * mm
    pdf.setFillColor(BLUE)
    pdf.setFont(bold, 8)
    pdf.drawString(18 * mm, y, "MÜŞTERİ")
    pdf.setFillColor(INK)
    pdf.setFont(reg, 10)
    for line in [cust["name"], cust.get("contact") or "", f"VD/VKN: {cust.get('tax_office') or '-'} / {cust.get('tax_no') or '-'}"]:
        y -= 5.5 * mm
        pdf.drawString(18 * mm, y, line)
    y -= 12 * mm
    pdf.setFillColor(BLUE)
    pdf.setFont(bold, 8)
    pdf.drawString(18 * mm, y + 6 * mm, "KAMPANYA")
    pdf.setFillColor(INK)
    pdf.setFont(bold, 12)
    pdf.drawString(18 * mm, y, c["name"])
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
        pdf.setFillColor(GREY)
        pdf.drawString(18 * mm, y, k)
        pdf.setFillColor(INK)
        pdf.drawRightString(w - 18 * mm, y, v)
        pdf.setStrokeColor(RULE)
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
    pdf.setFillColor(INK)
    pdf.roundRect(18 * mm, y - 4.5 * mm, w - 36 * mm, 12 * mm, 2 * mm, fill=1, stroke=0)
    pdf.setFillColor(BLUE)
    pdf.rect(18 * mm, y - 4.5 * mm, 1.6 * mm, 12 * mm, fill=1, stroke=0)
    pdf.setFillColor(colors.white)
    pdf.setFont(bold, 12)
    pdf.drawString(22 * mm, y, "GENEL TOPLAM (KDV dahil)")
    pdf.drawRightString(w - 22 * mm, y, tl(q["kdv"]["gross"]))
    y -= 18 * mm
    pdf.setFillColor(GREY)
    pdf.setFont(reg, 7.5)
    for line in ["Fiyatlar Türk Lirası cinsindendir. Yayın planı, kapasite durumuna göre rezervasyon onayı ile kesinleşir.",
                 "Gösterim sayıları döngü süresine göre hesaplanan tahminlerdir; saha koşulları nedeniyle farklılık gösterebilir.",
                 c.get("notes") or ""]:
        if line:
            pdf.drawString(18 * mm, y, line[:130])
            y -= 4.5 * mm
    # Alt bilgi: iletişim (Ayarlar > Teklif belgesi)
    pdf.setFillColor(INK)
    pdf.rect(0, 0, w, 20 * mm, fill=1, stroke=0)
    gradient_bar(pdf, 0, 20 * mm, w, 1 * mm)
    pdf.setFillColor(colors.white)
    pdf.setFont(bold, 9)
    pdf.drawString(18 * mm, 11 * mm, setting("brand_tagline", "Görünürlük Gelecektir."))
    pdf.setFont(reg, 7.5)
    pdf.setFillColor(colors.HexColor("#CFD6E6"))
    contacts = "   ·   ".join(v for v in (setting("contact_email"), setting("contact_web"), setting("contact_instagram")) if v)
    pdf.drawRightString(w - 18 * mm, 11 * mm, contacts)
    pdf.setFillColor(colors.HexColor("#9AA4BD"))
    pdf.setFont(reg, 6.5)
    pdf.drawString(18 * mm, 6 * mm, "Bu belge bilgi amaçlı bir fiyat teklifidir; fatura veya resmi muhasebe belgesi yerine geçmez.")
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
