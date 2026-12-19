"""PiXeL FINANCE finansal formül motoru.

Bu modül veritabanından bağımsız, saf (pure) fonksiyonlardan oluşur ve
``tests/test_finance.py`` ile otomatik test edilir. Tüm yüzde girdileri insan
okunur biçimdedir (20 = %20). Tüm tutarlar Decimal'dir.
"""
from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal

from .money import D, HUNDRED, ONE, ZERO, money, pct, safe_div

# ---------------------------------------------------------------------------
# Tarih yardımcıları
# ---------------------------------------------------------------------------


def add_months(d: date, months: int) -> date:
    y = d.year + (d.month - 1 + months) // 12
    m = (d.month - 1 + months) % 12 + 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def month_start(d: date) -> date:
    return d.replace(day=1)


def month_end(d: date) -> date:
    return d.replace(day=calendar.monthrange(d.year, d.month)[1])


def iter_months(start: date, end: date):
    """[start, end] aralığına değen her ay için (ay_başı, ay_sonu) üretir."""
    cur = month_start(start)
    while cur <= end:
        yield cur, month_end(cur)
        cur = add_months(cur, 1)


def overlap_days(a_start: date, a_end: date, b_start: date, b_end: date) -> int:
    s, e = max(a_start, b_start), min(a_end, b_end)
    return (e - s).days + 1 if e >= s else 0


def month_fraction_in_range(start: date, end: date) -> Decimal:
    """Bir tarih aralığının kaç 'ay' ettiğini gün oranıyla hesaplar.
    Ör. 1-31 Ocak = 1, 1-15 Haziran = 0.5."""
    total = ZERO
    for ms, me in iter_months(start, end):
        days = overlap_days(start, end, ms, me)
        total += D(days) / D(me.day)
    return total


# ---------------------------------------------------------------------------
# Amortisman
# ---------------------------------------------------------------------------


def depreciation_monthly(cost, salvage, life_months) -> Decimal:
    """Doğrusal (eşit tutarlı) aylık amortisman = (maliyet − hurda değer) / faydalı ömür (ay)."""
    life = int(life_months or 0)
    if life <= 0:
        return ZERO
    base = D(cost) - D(salvage)
    return base / D(life) if base > 0 else ZERO


def depreciation_for_period(cost, salvage, life_months, purchase: date, start: date, end: date) -> Decimal:
    """[start, end] dönemine düşen amortisman.

    Kural: satın alma ayı tam ay sayılır (ay başı kuralı); amortisman ayın
    1'inden başlar ve ``life_months`` tam ay sürer. Dönem ay içinde ise gün
    oranıyla bölünür.
    """
    life = int(life_months or 0)
    if life <= 0 or purchase is None:
        return ZERO
    dep_start = month_start(purchase)
    dep_end = add_months(dep_start, life) - timedelta(days=1)
    s, e = max(start, dep_start), min(end, dep_end)
    if e < s:
        return ZERO
    return depreciation_monthly(cost, salvage, life) * month_fraction_in_range(s, e)


def accumulated_depreciation(cost, salvage, life_months, purchase: date, as_of: date) -> Decimal:
    if purchase is None or as_of < month_start(purchase):
        return ZERO
    return depreciation_for_period(cost, salvage, life_months, purchase, month_start(purchase), as_of)


def net_book_value(cost, salvage, life_months, purchase: date, as_of: date) -> Decimal:
    return D(cost) - accumulated_depreciation(cost, salvage, life_months, purchase, as_of)


# ---------------------------------------------------------------------------
# KDV ve döviz
# ---------------------------------------------------------------------------


def vat_from_net(net, vat_pct) -> dict:
    net = D(net)
    vat = money(net * pct(vat_pct))
    return {"net": money(net), "vat": vat, "gross": money(net) + vat}


def net_from_gross(gross, vat_pct) -> Decimal:
    return D(gross) / (ONE + pct(vat_pct))


def convert(amount, currency: str, usd_try, target: str = "TRY") -> Decimal:
    """TRY ↔ USD çevirisi. ``usd_try`` 1 USD'nin TL karşılığıdır."""
    amount, r = D(amount), D(usd_try)
    if currency == target:
        return amount
    if currency == "USD" and target == "TRY":
        return amount * r
    if currency == "TRY" and target == "USD":
        if r == 0:
            raise ValueError("Döviz kuru sıfır olamaz")
        return amount / r
    raise ValueError(f"Desteklenmeyen para birimi: {currency}->{target}")


# ---------------------------------------------------------------------------
# Personel maliyeti
# ---------------------------------------------------------------------------


@dataclass
class PayrollInput:
    wage_model: str  # 'saatlik' | 'aylik'
    hourly_rate: Decimal = ZERO
    monthly_salary: Decimal = ZERO
    daily_hours: Decimal = D(8)
    monthly_days: Decimal = D(26)
    overtime_multiplier: Decimal = D("1.5")
    sgk_employer_pct: Decimal = D("22.75")
    meal_daily: Decimal = ZERO
    transport_daily: Decimal = ZERO
    other_monthly: Decimal = ZERO
    monthly_hours_divisor: Decimal = D(225)


def payroll_cost(p: PayrollInput, worked_hours=None, worked_days=None, overtime_hours=ZERO, bonus=ZERO) -> dict:
    """Bir aylık işveren personel maliyeti.

    * Saatlik model: brüt ücret = saatlik ücret × normal çalışma saati.
      Çalışma kaydı yoksa saat = günlük saat × aylık gün.
    * Aylık model: brüt ücret = aylık brüt maaş (gün oranıyla, çalışılan gün < aylık gün ise orantılanmaz;
      aylık ücret sabittir).
    * Fazla mesai saat ücreti = saatlik ücret (aylıkta maaş / aylık saat böleni, varsayılan 225) × çarpan.
    * İşveren SGK = (brüt + fazla mesai + prim) × SGK işveren oranı.
    * Yan haklar = (yemek + ulaşım günlük) × çalışılan gün + diğer aylık yan haklar.
    * Toplam işveren maliyeti = brüt + fazla mesai + prim + SGK + yan haklar.
    """
    days = D(worked_days) if worked_days is not None else D(p.monthly_days)
    if p.wage_model == "saatlik":
        hours = D(worked_hours) if worked_hours is not None else D(p.daily_hours) * days
        base = D(p.hourly_rate) * hours
        hourly_equiv = D(p.hourly_rate)
    else:
        hours = D(worked_hours) if worked_hours is not None else D(p.daily_hours) * days
        base = D(p.monthly_salary)
        hourly_equiv = safe_div(p.monthly_salary, p.monthly_hours_divisor, ZERO)
    overtime = hourly_equiv * D(overtime_hours) * D(p.overtime_multiplier)
    bonus = D(bonus)
    sgk_base = base + overtime + bonus
    sgk = sgk_base * pct(p.sgk_employer_pct)
    benefits = (D(p.meal_daily) + D(p.transport_daily)) * days + D(p.other_monthly)
    total = sgk_base + sgk + benefits
    return {
        "hours": hours,
        "days": days,
        "base_wage": money(base),
        "overtime": money(overtime),
        "bonus": money(bonus),
        "gross": money(sgk_base),
        "sgk_employer": money(sgk),
        "benefits": money(benefits),
        "total_cost": money(total),
    }


# ---------------------------------------------------------------------------
# Kârlılık, ROI, başabaş
# ---------------------------------------------------------------------------


def income_statement(revenue, direct_costs, operating_expenses, depreciation, finance_costs, tax_pct=None, recorded_tax=None) -> dict:
    """Gelir tablosu kademeleri.

    Brüt kâr = Gelir − Doğrudan hizmet maliyetleri
    Faaliyet kârı (FVÖK) = Brüt kâr − Faaliyet giderleri − Amortisman
    Vergi öncesi kâr = Faaliyet kârı − Finansman giderleri
    Vergi = kayıtlı vergi varsa o, yoksa max(0, VÖK) × kurumlar vergisi oranı (tahmini)
    Net kâr = VÖK − Vergi
    """
    # Kalemler önce kuruşa yuvarlanır, ara toplamlar yuvarlanmış kalemlerden hesaplanır;
    # böylece tablodaki her satır kendi içinde tutarlıdır (ör. Net kâr = VÖK − Vergi, kuruşu kuruşuna).
    revenue, direct = money(revenue), money(direct_costs)
    opex, dep, fin = money(operating_expenses), money(depreciation), money(finance_costs)
    gross = revenue - direct
    ebit = gross - opex - dep
    ebt = ebit - fin
    if recorded_tax is not None and D(recorded_tax) != 0:
        tax, tax_estimated = D(recorded_tax), False
    else:
        tax, tax_estimated = (ebt * pct(tax_pct) if ebt > 0 and tax_pct is not None else ZERO), True
    tax = money(tax)
    net = ebt - tax
    return {
        "revenue": money(revenue),
        "direct_costs": money(direct),
        "gross_profit": money(gross),
        "operating_expenses": money(opex),
        "depreciation": money(dep),
        "operating_profit": money(ebit),
        "finance_costs": money(fin),
        "profit_before_tax": money(ebt),
        "tax": money(tax),
        "tax_estimated": tax_estimated,
        "net_profit": money(net),
        "gross_margin_pct": _margin(gross, revenue),
        "operating_margin_pct": _margin(ebit, revenue),
        "net_margin_pct": _margin(net, revenue),
    }


def _margin(part, whole):
    r = safe_div(part, whole)
    return None if r is None else (r * HUNDRED).quantize(D("0.01"))


def roi_pct(annual_net_profit, investment):
    """Yıllık ROI % = yıllık net kâr / toplam yatırım × 100."""
    r = safe_div(annual_net_profit, investment)
    return None if r is None else (r * HUNDRED).quantize(D("0.01"))


def payback_months(investment, monthly_cash_flow):
    """Geri dönüş süresi (ay) = yatırım / aylık faaliyet nakit akışı (net kâr + amortisman).
    Nakit akışı ≤ 0 ise yatırım geri dönmez → None."""
    cf = D(monthly_cash_flow)
    if cf <= 0:
        return None
    return (D(investment) / cf).quantize(D("0.1"))


def breakeven_revenue(fixed_costs, variable_cost_ratio):
    """Başabaş ciro = sabit giderler / katkı payı oranı; katkı payı oranı = 1 − değişken gider oranı."""
    cm = ONE - D(variable_cost_ratio)
    if cm <= 0:
        return None
    return money(D(fixed_costs) / cm)


def annuity_payment(principal, annual_rate_pct, months) -> Decimal:
    """Eşit taksitli kredi aylık ödemesi: P·r / (1 − (1+r)^−n)."""
    p, n = D(principal), int(months or 0)
    if p <= 0 or n <= 0:
        return ZERO
    r = pct(annual_rate_pct) / D(12)
    if r == 0:
        return p / D(n)
    return p * r / (ONE - (ONE + r) ** (-n))


# ---------------------------------------------------------------------------
# Reklam fiyatlandırma ve kapasite
# ---------------------------------------------------------------------------

PERIODS = ("dakika", "saat", "gun", "hafta", "ay")


def airtime_hours(period: str, quantity, daily_hours, weekly_days, monthly_days) -> Decimal:
    """Seçilen dönem ve adet için ünite başına yayın saati."""
    q = D(quantity)
    if period == "dakika":
        return q / D(60)  # önce çarpıp sonra bölmek yuvarlama artığı bırakmaz
    factors = {
        "saat": ONE,
        "gun": D(daily_hours),
        "hafta": D(daily_hours) * D(weekly_days),
        "ay": D(daily_hours) * D(monthly_days),
    }
    if period not in factors:
        raise ValueError(f"Geçersiz dönem: {period}")
    return q * factors[period]


def loop_metrics(loop_seconds, spot_seconds) -> dict:
    """Döngü süresi ve tekrar sayısı.
    Saatte tekrar = 3600 / döngü süresi; döngüdeki slot sayısı = ⌊döngü / spot⌋."""
    loop, spot = D(loop_seconds), D(spot_seconds)
    if loop <= 0 or spot <= 0:
        raise ValueError("Döngü ve spot süresi pozitif olmalı")
    if spot > loop:
        raise ValueError("Spot süresi döngü süresinden uzun olamaz")
    return {
        "plays_per_hour": D(3600) / loop,
        "slots_per_loop": int(loop // spot),
        "loop_share": spot / loop,
    }


def price_quote(*, base_hourly_10s, spot_seconds, duration_multiplier, period, quantity, units,
                daily_hours, weekly_days, monthly_days, period_factor, region_multiplier=ONE,
                band_multiplier=ONE, discount_pct=ZERO, unit_hour_cost=ZERO, loop_seconds=120,
                target_occupancy_pct=100, target_margin_pct=0, commission_pct=0) -> dict:
    """Reklam teklif fiyatı ve kârlılık.

    Liste fiyatı = baz saatlik fiyat (10 sn, 1 ünite) × süre çarpanı × yayın saati × ünite
                   × bölge çarpanı × zaman dilimi çarpanı × dönem çarpanı
    Net fiyat = liste × (1 − indirim%)
    Doğrudan pay maliyeti = ünite-saat maliyeti × yayın saati × ünite × (spot / döngü)
    Tam maliyet (boş kapasite payı dahil) = doğrudan pay maliyeti / hedef doluluk
    Minimum fiyat = tam maliyet / (1 − hedef marj − satış komisyonu)
    Kâr = net fiyat × (1 − komisyon) − tam maliyet
    """
    lm = loop_metrics(loop_seconds, spot_seconds)
    hours = airtime_hours(period, quantity, daily_hours, weekly_days, monthly_days)
    units = D(units)
    plays = hours * lm["plays_per_hour"] * units
    list_price = (D(base_hourly_10s) * D(duration_multiplier) * hours * units * D(region_multiplier)
                  * D(band_multiplier) * D(period_factor))
    discount = list_price * pct(discount_pct)
    net = list_price - discount
    allocated = D(unit_hour_cost) * hours * units * lm["loop_share"]
    occ = pct(target_occupancy_pct)
    full_cost = allocated / occ if occ > 0 else allocated
    commission = net * pct(commission_pct)
    denom = ONE - pct(target_margin_pct) - pct(commission_pct)
    min_price = full_cost / denom if denom > 0 else None
    profit = net - commission - full_cost
    warnings = []
    if net - commission < allocated:
        warnings.append({"level": "critical", "text": "ZARAR: Net fiyat, tam dolulukta bile yayın maliyetini karşılamıyor."})
    elif profit < 0:
        warnings.append({"level": "serious", "text": "ZARAR RİSKİ: Hedef doluluk varsayımında teklif zarar ediyor."})
    if min_price is not None and net < min_price and profit >= 0:
        warnings.append({"level": "warning", "text": "Net fiyat, hedef kâr marjı için gereken minimum fiyatın altında."})
    max_discount = None
    if min_price is not None and list_price > 0:
        max_discount = max(ZERO, (ONE - min_price / list_price) * HUNDRED).quantize(D("0.01"))
    return {
        "airtime_hours_per_unit": hours,
        "plays_per_hour": lm["plays_per_hour"],
        "slots_per_loop": lm["slots_per_loop"],
        "total_plays": plays.quantize(D("1")),
        "list_price": money(list_price),
        "discount": money(discount),
        "net_price": money(net),
        "commission": money(commission),
        "allocated_cost": money(allocated),
        "full_cost": money(full_cost),
        "min_price": money(min_price) if min_price is not None else None,
        "profit": money(profit),
        "margin_pct": _margin(profit, net),
        "cost_per_play": money(safe_div(full_cost, plays, ZERO)),
        "price_per_play": money(safe_div(net, plays, ZERO)),
        "max_discount_pct": max_discount,
        "warnings": warnings,
    }


def max_concurrent_load(new: dict, others: list[dict]) -> int:
    """Bir ünitede, yeni rezervasyonla çakışan anlarda toplam spot saniyesinin en büyüğünü verir.

    Her rezervasyon (tarih aralığı × saat aralığı) bir dikdörtgendir; dikdörtgen
    toplamının maksimumu her zaman bazı dikdörtgenlerin sol-alt köşe koordinatlarında
    oluşur. Bu yüzden yalnızca başlangıç tarihleri × başlangıç saatleri denetlenir (kesin sonuç).
    Tarihler dahil, bitiş saati hariçtir.
    """
    def covers(b, d, h):
        return b["start_date"] <= d <= b["end_date"] and b["start_hour"] <= h < b["end_hour"]

    rel = [o for o in others if o["start_date"] <= new["end_date"] and o["end_date"] >= new["start_date"]
           and o["start_hour"] < new["end_hour"] and o["end_hour"] > new["start_hour"]]
    dates = {new["start_date"]} | {o["start_date"] for o in rel if new["start_date"] <= o["start_date"] <= new["end_date"]}
    hours = {new["start_hour"]} | {o["start_hour"] for o in rel if new["start_hour"] <= o["start_hour"] < new["end_hour"]}
    best = 0
    for d in dates:
        for h in hours:
            if covers(new, d, h):
                load = int(new["spot_seconds"]) + sum(int(o["spot_seconds"]) for o in rel if covers(o, d, h))
                best = max(best, load)
    return best


def sold_seconds_hours(booking: dict, start: date, end: date) -> Decimal:
    """Rezervasyonun dönem içindeki satılmış kapasitesi (spot saniyesi × saat)."""
    days = overlap_days(booking["start_date"], booking["end_date"], start, end)
    return D(booking["spot_seconds"]) * D(booking["end_hour"] - booking["start_hour"]) * D(days)


# ---------------------------------------------------------------------------
# Simülasyon
# ---------------------------------------------------------------------------

SIM_DEFAULTS: dict[str, str] = {
    "walk_units": "6", "moto_units": "5",
    "walk_staff": "6", "moto_staff": "5", "office_staff": "1",
    "hours_per_day": "8", "days_per_month": "26", "loop_seconds": "120",
    "walk_occupancy_pct": "45", "moto_occupancy_pct": "45",
    "walk_price_10s_hour": "59.5", "moto_price_10s_hour": "119", "avg_discount_pct": "10",
    "walk_staff_gross": "28000", "moto_staff_gross": "32000", "office_staff_gross": "45000",
    "overtime_hours_per_staff": "0", "overtime_multiplier": "1.5", "monthly_hours_divisor": "225",
    "sgk_employer_pct": "22.75", "meal_daily": "250", "transport_daily": "150",
    "fuel_per_moto_monthly": "6000", "maintenance_walk_monthly": "750", "maintenance_moto_monthly": "2500",
    "battery_walk_monthly": "600", "battery_moto_monthly": "900", "internet_per_unit_monthly": "450",
    "overhead_fixed_monthly": "35000", "sales_commission_pct": "5",
    "walk_investment": "292000", "moto_investment": "1330450", "extra_investment": "0",
    "depreciation_months": "36", "salvage_pct": "10",
    "loan_amount": "0", "loan_annual_rate_pct": "0", "loan_term_months": "24",
    "corporate_tax_pct": "25",
}

SIM_LABELS: dict[str, str] = {
    "walk_units": "Yürüyen reklam ünitesi (adet)", "moto_units": "Motosiklet (adet)",
    "walk_staff": "Yürüyen ağ personeli", "moto_staff": "Moto ağ personeli (sürücü)", "office_staff": "Ofis/yönetim personeli",
    "hours_per_day": "Günlük çalışma süresi (saat)", "days_per_month": "Aylık çalışma günü", "loop_seconds": "Döngü süresi (sn)",
    "walk_occupancy_pct": "Walk doluluk oranı (%)", "moto_occupancy_pct": "Moto doluluk oranı (%)",
    "walk_price_10s_hour": "Walk satış fiyatı (10 sn / saat / ünite, TL)", "moto_price_10s_hour": "Moto satış fiyatı (10 sn / saat / ünite, TL)",
    "avg_discount_pct": "Ortalama indirim (%)",
    "walk_staff_gross": "Walk personeli aylık brüt (TL)", "moto_staff_gross": "Moto personeli aylık brüt (TL)", "office_staff_gross": "Ofis personeli aylık brüt (TL)",
    "overtime_hours_per_staff": "Kişi başı aylık fazla mesai (saat)", "overtime_multiplier": "Fazla mesai çarpanı", "monthly_hours_divisor": "Aylık saat böleni",
    "sgk_employer_pct": "İşveren SGK oranı (%)", "meal_daily": "Günlük yemek (TL)", "transport_daily": "Günlük ulaşım (TL)",
    "fuel_per_moto_monthly": "Motosiklet başı aylık yakıt (TL)", "maintenance_walk_monthly": "Walk ünite aylık bakım (TL)", "maintenance_moto_monthly": "Moto ünite aylık bakım (TL)",
    "battery_walk_monthly": "Walk batarya/şarj aylık (TL)", "battery_moto_monthly": "Moto batarya/şarj aylık (TL)", "internet_per_unit_monthly": "Ünite başı internet aylık (TL)",
    "overhead_fixed_monthly": "Diğer sabit genel giderler aylık (TL)", "sales_commission_pct": "Satış komisyonu (% ciro)",
    "walk_investment": "Yürüyen ağ başlangıç yatırımı (TL)", "moto_investment": "Motosikletli ağ başlangıç yatırımı (TL)", "extra_investment": "Ek / yeni yatırım (TL)",
    "depreciation_months": "Amortisman süresi (ay)", "salvage_pct": "Hurda değer (% yatırım)",
    "loan_amount": "Kredi tutarı (TL)", "loan_annual_rate_pct": "Kredi yıllık faiz (%)", "loan_term_months": "Kredi vadesi (ay)",
    "corporate_tax_pct": "Kurumlar vergisi (%)",
}

SIM_GROUPS = [
    ("Envanter ve personel", ["walk_units", "moto_units", "walk_staff", "moto_staff", "office_staff"]),
    ("Çalışma düzeni", ["hours_per_day", "days_per_month", "loop_seconds"]),
    ("Satış", ["walk_occupancy_pct", "moto_occupancy_pct", "walk_price_10s_hour", "moto_price_10s_hour", "avg_discount_pct", "sales_commission_pct"]),
    ("Personel ücretleri", ["walk_staff_gross", "moto_staff_gross", "office_staff_gross", "overtime_hours_per_staff", "overtime_multiplier", "monthly_hours_divisor", "sgk_employer_pct", "meal_daily", "transport_daily"]),
    ("Operasyon giderleri", ["fuel_per_moto_monthly", "maintenance_walk_monthly", "maintenance_moto_monthly", "battery_walk_monthly", "battery_moto_monthly", "internet_per_unit_monthly", "overhead_fixed_monthly"]),
    ("Yatırım", ["walk_investment", "moto_investment", "extra_investment", "depreciation_months", "salvage_pct"]),
    ("Vergi ve finansman", ["loan_amount", "loan_annual_rate_pct", "loan_term_months", "corporate_tax_pct"]),
]

SCENARIO_PRESETS = {
    # (doluluk çarpanı, fiyat çarpanı, gider çarpanı)
    "iyimser": (D("1.30"), D("1.10"), D("0.95")),
    "gercekci": (ONE, ONE, ONE),
    "kotumser": (D("0.60"), D("0.90"), D("1.10")),
}

_COST_KEYS = ["fuel_per_moto_monthly", "maintenance_walk_monthly", "maintenance_moto_monthly", "battery_walk_monthly",
              "battery_moto_monthly", "internet_per_unit_monthly", "overhead_fixed_monthly"]


def derive_scenario(base: dict, kind: str) -> dict:
    """Baz senaryodan iyimser/gerçekçi/kötümser senaryo türetir."""
    occ_m, price_m, cost_m = SCENARIO_PRESETS[kind]
    p = {k: D(v) for k, v in {**SIM_DEFAULTS, **base}.items()}
    for k in ("walk_occupancy_pct", "moto_occupancy_pct"):
        p[k] = min(HUNDRED, p[k] * occ_m).quantize(D("0.01"))
    for k in ("walk_price_10s_hour", "moto_price_10s_hour"):
        p[k] = money(p[k] * price_m)
    for k in _COST_KEYS:
        p[k] = money(p[k] * cost_m)
    return p


def _staff_cost(gross, p) -> Decimal:
    inp = PayrollInput(wage_model="aylik", monthly_salary=D(gross), monthly_days=p["days_per_month"],
                       overtime_multiplier=p["overtime_multiplier"], sgk_employer_pct=p["sgk_employer_pct"],
                       meal_daily=p["meal_daily"], transport_daily=p["transport_daily"],
                       monthly_hours_divisor=p["monthly_hours_divisor"], daily_hours=p["hours_per_day"])
    return D(payroll_cost(inp, overtime_hours=p["overtime_hours_per_staff"])["total_cost"])


def simulate(params: dict) -> dict:
    """Aylık finansal simülasyon. Tüm girdiler değiştirilebilir; eksikler SIM_DEFAULTS'tan gelir."""
    p = {k: D(v) for k, v in {**SIM_DEFAULTS, **(params or {})}.items() if k in SIM_DEFAULTS}
    for k, v in p.items():
        if v < 0:
            raise ValueError(f"{SIM_LABELS.get(k, k)} negatif olamaz")
    if p["loop_seconds"] <= 0:
        raise ValueError("Döngü süresi pozitif olmalı")
    hours_month = p["hours_per_day"] * p["days_per_month"]
    slots = p["loop_seconds"] / D(10)  # döngüdeki 10 sn'lik slot sayısı
    disc = ONE - pct(p["avg_discount_pct"])
    walk_cap = p["walk_units"] * hours_month * slots * p["walk_price_10s_hour"] * disc
    moto_cap = p["moto_units"] * hours_month * slots * p["moto_price_10s_hour"] * disc
    walk_rev = walk_cap * pct(p["walk_occupancy_pct"])
    moto_rev = moto_cap * pct(p["moto_occupancy_pct"])
    revenue = walk_rev + moto_rev
    full_capacity_revenue = walk_cap + moto_cap

    walk_staff_cost = p["walk_staff"] * _staff_cost(p["walk_staff_gross"], p)
    moto_staff_cost = p["moto_staff"] * _staff_cost(p["moto_staff_gross"], p)
    office_staff_cost = p["office_staff"] * _staff_cost(p["office_staff_gross"], p)
    fuel = p["moto_units"] * p["fuel_per_moto_monthly"]
    maint_walk = p["walk_units"] * p["maintenance_walk_monthly"]
    maint_moto = p["moto_units"] * p["maintenance_moto_monthly"]
    battery_walk = p["walk_units"] * p["battery_walk_monthly"]
    battery_moto = p["moto_units"] * p["battery_moto_monthly"]
    internet_walk = p["walk_units"] * p["internet_per_unit_monthly"]
    internet_moto = p["moto_units"] * p["internet_per_unit_monthly"]
    commission = revenue * pct(p["sales_commission_pct"])
    direct = (walk_staff_cost + moto_staff_cost + fuel + maint_walk + maint_moto + battery_walk + battery_moto
              + internet_walk + internet_moto + commission)
    opex = office_staff_cost + p["overhead_fixed_monthly"]
    investment = p["walk_investment"] + p["moto_investment"] + p["extra_investment"]
    keep = ONE - pct(p["salvage_pct"])
    months = p["depreciation_months"]
    dep_walk = p["walk_investment"] * keep / months if months > 0 else ZERO
    dep_moto = p["moto_investment"] * keep / months if months > 0 else ZERO
    dep_extra = p["extra_investment"] * keep / months if months > 0 else ZERO
    depreciation = dep_walk + dep_moto + dep_extra
    n = int(p["loan_term_months"])
    installment = annuity_payment(p["loan_amount"], p["loan_annual_rate_pct"], n)
    interest = (installment * D(n) - p["loan_amount"]) / D(n) if n > 0 and installment > 0 else ZERO

    pl = income_statement(revenue, direct, opex, depreciation, interest, tax_pct=p["corporate_tax_pct"])
    fixed = direct - commission + opex + depreciation + interest
    be_rev = breakeven_revenue(fixed, pct(p["sales_commission_pct"]))
    be_occ = None
    if be_rev is not None and full_capacity_revenue > 0:
        be_occ = (be_rev / full_capacity_revenue * HUNDRED).quantize(D("0.01"))
    cash_flow = D(pl["net_profit"]) + depreciation

    total_units = p["walk_units"] + p["moto_units"]
    shared = opex + interest + dep_extra
    def unit_cost(units, type_cost):
        if units <= 0:
            return ZERO
        share = shared * units / total_units if total_units > 0 else ZERO
        return (type_cost + share) / units
    walk_type_cost = walk_staff_cost + maint_walk + battery_walk + internet_walk + dep_walk
    moto_type_cost = moto_staff_cost + fuel + maint_moto + battery_moto + internet_moto + dep_moto
    walk_unit_cost = unit_cost(p["walk_units"], walk_type_cost)
    moto_unit_cost = unit_cost(p["moto_units"], moto_type_cost)
    staff_total = p["walk_staff"] + p["moto_staff"] + p["office_staff"]

    return {
        "inputs": p,
        "revenue_walk": money(walk_rev),
        "revenue_moto": money(moto_rev),
        "full_capacity_revenue": money(full_capacity_revenue),
        **pl,
        "cost_breakdown": {
            "Walk personel": money(walk_staff_cost), "Moto personel": money(moto_staff_cost),
            "Yakıt": money(fuel), "Bakım": money(maint_walk + maint_moto),
            "Batarya / şarj": money(battery_walk + battery_moto), "İnternet": money(internet_walk + internet_moto),
            "Satış komisyonu": money(commission), "Ofis personeli": money(office_staff_cost),
            "Genel sabit giderler": money(p["overhead_fixed_monthly"]), "Amortisman": money(depreciation),
            "Finansman (faiz)": money(interest),
        },
        "total_costs": money(direct + opex + depreciation + interest),
        "fixed_costs": money(fixed),
        "variable_costs": money(commission),
        "investment_total": money(investment),
        "breakeven_revenue": be_rev,
        "breakeven_occupancy_pct": be_occ,
        "monthly_cash_flow": money(cash_flow),
        "payback_months": payback_months(investment, cash_flow),
        "roi_annual_pct": roi_pct(D(pl["net_profit"]) * 12, investment),
        "loan_installment": money(installment),
        "unit_monthly_cost_walk": money(walk_unit_cost),
        "unit_monthly_cost_moto": money(moto_unit_cost),
        "unit_hour_cost_walk": money(safe_div(walk_unit_cost, hours_month, ZERO)),
        "unit_hour_cost_moto": money(safe_div(moto_unit_cost, hours_month, ZERO)),
        "tco_walk_unit": money(safe_div(p["walk_investment"], p["walk_units"], ZERO) * keep
                               + (walk_unit_cost - safe_div(dep_walk, p["walk_units"], ZERO)) * months),
        "tco_moto_unit": money(safe_div(p["moto_investment"], p["moto_units"], ZERO) * keep
                               + (moto_unit_cost - safe_div(dep_moto, p["moto_units"], ZERO)) * months),
        "revenue_per_staff": money(safe_div(revenue, staff_total, ZERO)),
        "profit_per_staff": money(safe_div(D(pl["operating_profit"]), staff_total, ZERO)),
        "monthly_hours_per_unit": hours_month,
    }


def compare(a: dict, b: dict, keys=None) -> list[dict]:
    keys = keys or ["revenue", "total_costs", "gross_profit", "operating_profit", "net_profit", "net_margin_pct",
                    "breakeven_occupancy_pct", "investment_total", "payback_months", "roi_annual_pct"]
    rows = []
    for k in keys:
        va, vb = a.get(k), b.get(k)
        diff = (D(vb) - D(va)) if va is not None and vb is not None else None
        rows.append({"key": k, "a": va, "b": vb, "diff": diff})
    return rows
