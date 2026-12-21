"""Finansal formül motoru için birim testleri (elle doğrulanmış beklenen değerler)."""
from datetime import date
from decimal import Decimal as Dec

import pytest

from app import finance as fin
from app.money import D, money


def test_decimal_no_float_drift():
    assert D(0.1) + D(0.2) == Dec("0.3")
    assert money("2.675") == Dec("2.68")  # yarım-yukarı yuvarlama
    with pytest.raises(ValueError):
        D("abc")


def test_vat():
    v = fin.vat_from_net("1000", 20)
    assert v == {"net": Dec("1000.00"), "vat": Dec("200.00"), "gross": Dec("1200.00")}
    assert money(fin.net_from_gross("1200", 20)) == Dec("1000.00")


def test_currency_conversion():
    assert fin.convert("100", "USD", "34.5", "TRY") == Dec("3450.0")
    assert money(fin.convert("3450", "TRY", "34.5", "USD")) == Dec("100.00")
    with pytest.raises(ValueError):
        fin.convert("1", "TRY", "0", "USD")


def test_straight_line_depreciation():
    assert fin.depreciation_monthly("36000", "3600", 36) == Dec("900")
    # Ay başı kuralı: 15 Ocak'ta alınan varlık Ocak ayı için tam ay amortismana girer
    assert fin.depreciation_for_period("36000", "3600", 36, date(2026, 1, 15), date(2026, 1, 1), date(2026, 1, 31)) == Dec("900")
    # Yarım ay
    assert money(fin.depreciation_for_period("36000", "0", 36, date(2026, 1, 1), date(2026, 6, 1), date(2026, 6, 15))) == Dec("500.00")
    # Ömür sonunda toplam = maliyet − hurda
    total = fin.depreciation_for_period("36000", "3600", 36, date(2026, 1, 1), date(2026, 1, 1), date(2030, 12, 31))
    assert money(total) == Dec("32400.00")
    assert money(fin.net_book_value("36000", "3600", 36, date(2026, 1, 1), date(2026, 12, 31))) == Dec("25200.00")


def test_payroll_monthly_and_hourly():
    p = fin.PayrollInput(wage_model="aylik", monthly_salary=D("22500"), sgk_employer_pct=D("20"), meal_daily=D("200"),
                         transport_daily=D("100"), monthly_days=D("26"), overtime_multiplier=D("1.5"), monthly_hours_divisor=D("225"))
    r = fin.payroll_cost(p, overtime_hours=10, bonus=1000)
    # saatlik eşdeğer 100, mesai 10 × 100 × 1,5 = 1500
    assert r["overtime"] == Dec("1500.00")
    assert r["gross"] == Dec("25000.00")
    assert r["sgk_employer"] == Dec("5000.00")
    assert r["benefits"] == Dec("7800.00")
    assert r["total_cost"] == Dec("37800.00")
    h = fin.PayrollInput(wage_model="saatlik", hourly_rate=D("150"), sgk_employer_pct=D("22.75"))
    r2 = fin.payroll_cost(h, worked_hours=160, worked_days=20)
    assert r2["base_wage"] == Dec("24000.00")
    assert r2["sgk_employer"] == Dec("5460.00")


def test_income_statement_layers():
    s = fin.income_statement(1000, 400, 200, 100, 50, tax_pct=25)
    assert s["gross_profit"] == Dec("600.00")
    assert s["operating_profit"] == Dec("300.00")
    assert s["profit_before_tax"] == Dec("250.00")
    assert s["tax"] == Dec("62.50") and s["tax_estimated"]
    assert s["net_profit"] == Dec("187.50")
    assert s["net_margin_pct"] == Dec("18.75")
    loss = fin.income_statement(100, 200, 0, 0, 0, tax_pct=25)
    assert loss["tax"] == 0 and loss["net_profit"] == Dec("-100.00")


def test_roi_payback_breakeven():
    assert fin.roi_pct(120000, 1000000) == Dec("12.00")
    assert fin.payback_months(1622450, 50000) == Dec("32.4")
    assert fin.payback_months(1000, 0) is None
    assert fin.breakeven_revenue(70000, D("0.30")) == Dec("100000.00")
    assert fin.breakeven_revenue(1, 1) is None


def test_annuity():
    assert money(fin.annuity_payment(120000, 0, 12)) == Dec("10000.00")
    # 100.000 TL, yıllık %12, 12 ay → 8.884,88 TL
    assert money(fin.annuity_payment(100000, 12, 12)) == Dec("8884.88")


def test_loop_and_airtime():
    m = fin.loop_metrics(120, 15)
    assert m["plays_per_hour"] == 30 and m["slots_per_loop"] == 8 and m["loop_share"] == Dec("0.125")
    assert fin.airtime_hours("ay", 1, 8, 6, 26) == 208
    assert fin.airtime_hours("hafta", 2, 8, 6, 26) == 96
    assert fin.airtime_hours("dakika", 30, 8, 6, 26) == Dec("0.5")
    with pytest.raises(ValueError):
        fin.loop_metrics(10, 15)


def test_price_quote_and_warnings():
    q = fin.price_quote(base_hourly_10s=100, spot_seconds=10, duration_multiplier=1, period="saat", quantity=10, units=2,
                        daily_hours=8, weekly_days=6, monthly_days=26, period_factor=1, discount_pct=10,
                        unit_hour_cost=240, loop_seconds=120, target_occupancy_pct=50, target_margin_pct=20, commission_pct=0)
    assert q["list_price"] == Dec("2000.00")
    assert q["net_price"] == Dec("1800.00")
    assert q["allocated_cost"] == Dec("400.00")   # 240 × 10 × 2 × 10/120
    assert q["full_cost"] == Dec("800.00")        # %50 doluluk
    assert q["min_price"] == Dec("1000.00")       # 800 / 0,8
    assert q["profit"] == Dec("1000.00")
    assert q["total_plays"] == 600
    assert q["max_discount_pct"] == Dec("50.00")
    assert q["warnings"] == []
    loss = fin.price_quote(base_hourly_10s=100, spot_seconds=10, duration_multiplier=1, period="saat", quantity=10, units=2,
                           daily_hours=8, weekly_days=6, monthly_days=26, period_factor=1, discount_pct=85,
                           unit_hour_cost=240, loop_seconds=120, target_occupancy_pct=50, target_margin_pct=20)
    assert loss["warnings"][0]["level"] == "critical"
    under = fin.price_quote(base_hourly_10s=100, spot_seconds=10, duration_multiplier=1, period="saat", quantity=10, units=2,
                            daily_hours=8, weekly_days=6, monthly_days=26, period_factor=1, discount_pct=55,
                            unit_hour_cost=240, loop_seconds=120, target_occupancy_pct=50, target_margin_pct=20)
    assert [w["level"] for w in under["warnings"]] == ["warning"]


def test_capacity_max_load_exact():
    def b(sd, ed, sh, eh, s):
        return {"start_date": date(2026, 1, sd), "end_date": date(2026, 1, ed), "start_hour": sh, "end_hour": eh, "spot_seconds": s}
    new = b(1, 31, 10, 18, 30)
    # İki rezervasyon birbiriyle çakışmıyor (farklı saatler): en yoğun an 30 + 60 = 90
    others = [b(1, 31, 10, 12, 60), b(1, 31, 14, 18, 60)]
    assert fin.max_concurrent_load(new, others) == 90
    # Üst üste binen: 30 + 60 + 40 = 130
    assert fin.max_concurrent_load(new, others + [b(5, 6, 11, 12, 40)]) == 130
    # Tarih dışı rezervasyon sayılmaz
    assert fin.max_concurrent_load(b(1, 3, 10, 18, 30), [b(4, 9, 10, 18, 100)]) == 30
    assert fin.sold_seconds_hours(b(1, 10, 10, 18, 15), date(2026, 1, 6), date(2026, 1, 31)) == 15 * 8 * 5


def test_simulation_defaults_consistency():
    r = fin.simulate({})
    total = sum(r["cost_breakdown"].values())
    assert total == r["total_costs"]
    assert r["revenue"] == r["revenue_walk"] + r["revenue_moto"]
    assert r["investment_total"] == Dec("1622450.00")  # 292.000 + 1.330.450
    assert r["gross_profit"] == r["revenue"] - r["direct_costs"]
    # Başabaş dolulukta net kâr ~0 olmalı
    occ = r["breakeven_occupancy_pct"]
    be = fin.simulate({"walk_occupancy_pct": occ, "moto_occupancy_pct": occ})
    assert abs(be["operating_profit"] - be["finance_costs"]) < 200


def test_simulation_responds_to_inputs():
    base = fin.simulate({})
    more = fin.simulate({"moto_units": 7, "moto_staff": 7, "extra_investment": 532180})
    assert more["revenue"] > base["revenue"]
    assert more["investment_total"] == Dec("2154630.00")
    loan = fin.simulate({"loan_amount": 500000, "loan_annual_rate_pct": 36, "loan_term_months": 24})
    assert loan["finance_costs"] > 0 and loan["net_profit"] < base["net_profit"]
    with pytest.raises(ValueError):
        fin.simulate({"walk_units": -1})


def test_derive_scenarios():
    base = dict(fin.SIM_DEFAULTS)
    opt, pes = fin.derive_scenario(base, "iyimser"), fin.derive_scenario(base, "kotumser")
    assert opt["walk_occupancy_pct"] == Dec("58.50") and pes["walk_occupancy_pct"] == Dec("27.00")
    assert fin.simulate(opt)["net_profit"] > fin.simulate(base)["net_profit"] > fin.simulate(pes)["net_profit"]


def test_income_statement_rows_consistent_to_the_kurus():
    """Her ara toplam, tablodaki yuvarlanmış satırlardan kuruşu kuruşuna çıkmalı."""
    from decimal import Decimal as Dc
    import random
    rnd = random.Random(7)
    for _ in range(500):
        vals = [Dc(rnd.randint(0, 10**9)) / Dc(1000) for _ in range(5)]
        p = fin.income_statement(*vals, tax_pct="25")
        g = {k: Dc(str(v)) for k, v in p.items() if k in ("revenue", "direct_costs", "gross_profit", "operating_expenses", "depreciation",
                                                     "operating_profit", "finance_costs", "profit_before_tax", "tax", "net_profit")}
        assert g["gross_profit"] == g["revenue"] - g["direct_costs"]
        assert g["operating_profit"] == g["gross_profit"] - g["operating_expenses"] - g["depreciation"]
        assert g["profit_before_tax"] == g["operating_profit"] - g["finance_costs"]
        assert g["net_profit"] == g["profit_before_tax"] - g["tax"]
