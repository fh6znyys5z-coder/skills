"""İş kuralları: kayıt kancaları, fiyatlandırma, kapasite, tahsilat/ödeme, bordro, raporlar."""
from __future__ import annotations

import json
from collections import defaultdict
from datetime import date, timedelta

from fastapi import HTTPException

from . import db, finance as fin
from .money import D, HUNDRED, ONE, ZERO, money, safe_div, to_str

ACTIVE_CAMPAIGN = ("onaylandi", "aktif", "tamamlandi")


def _d(s) -> date | None:
    return date.fromisoformat(s) if s else None


def settings_dec(conn, key, default="0"):
    return D(db.get_setting(conn, key, default))


def sample_flag(conn, alias=""):
    return db.sample_filter(conn, alias)


def category_by_name(conn, name: str, kind: str) -> int:
    row = conn.execute("SELECT id FROM categories WHERE name = ?", (name,)).fetchone()
    if row:
        return row["id"]
    return conn.execute("INSERT INTO categories(name, kind, behavior, created_at) VALUES (?,?,?,?)",
                        (name, kind, "sabit", db.now_iso())).lastrowid


# ---------------------------------------------------------------------------
# Senaryo ve fiyatlandırma bağlamı
# ---------------------------------------------------------------------------


def base_scenario(conn) -> tuple[dict, str]:
    row = conn.execute("SELECT name, params FROM scenarios WHERE is_base = 1 ORDER BY id LIMIT 1").fetchone()
    if row:
        return json.loads(row["params"]), row["name"]
    return dict(fin.SIM_DEFAULTS), "Varsayılan parametreler"


def pricing_context(conn) -> dict:
    params, name = base_scenario(conn)
    sim = fin.simulate(params)
    return {
        "base_scenario": name,
        "unit_hour_cost": {"walk": sim["unit_hour_cost_walk"], "moto": sim["unit_hour_cost_moto"]},
        "base_price": {"walk": settings_dec(conn, "base_price_walk_10s_hour"), "moto": settings_dec(conn, "base_price_moto_10s_hour")},
        "duration_multipliers": {k: D(v) for k, v in db.json_setting(conn, "duration_multipliers").items()},
        "period_factors": {k: D(v) for k, v in db.json_setting(conn, "period_factors").items()},
        "hours_per_day": settings_dec(conn, "hours_per_day", "8"),
        "weekly_days": settings_dec(conn, "weekly_days", "6"),
        "monthly_days": settings_dec(conn, "monthly_days", "26"),
        "target_margin_pct": settings_dec(conn, "target_margin_pct", "25"),
        "target_occupancy_pct": settings_dec(conn, "target_occupancy_pct", "45"),
        "commission_pct": settings_dec(conn, "sales_commission_pct", "0"),
        "loop_seconds": D(params.get("loop_seconds", 120)),
    }


def quote(conn, p: dict) -> dict:
    """Fiyat motoru: kampanya/teklif parametrelerinden fiyat, maliyet, kârlılık ve uyarılar."""
    ctx = pricing_context(conn)
    unit_type = p.get("unit_type") or "walk"
    if unit_type not in ("walk", "moto"):
        raise HTTPException(422, "Geçersiz ağ türü")
    spot = str(int(D(p.get("spot_seconds") or 10)))
    if spot not in ctx["duration_multipliers"]:
        raise HTTPException(422, "Spot süresi tarifede tanımlı değil (5/10/15/20/30 sn)")
    period = p.get("period") or "saat"
    if period not in ctx["period_factors"]:
        raise HTTPException(422, "Geçersiz dönem")
    daily_hours = ctx["hours_per_day"]
    band_mult, region_mult, band_name, region_name = ONE, ONE, None, None
    if p.get("band_id"):
        band = conn.execute("SELECT * FROM time_bands WHERE id = ?", (int(p["band_id"]),)).fetchone()
        if band:
            band_mult, band_name = D(band["multiplier"]), band["name"]
            daily_hours = min(daily_hours, D(band["end_hour"] - band["start_hour"]))
    if p.get("region_id"):
        reg = conn.execute("SELECT * FROM regions WHERE id = ?", (int(p["region_id"]),)).fetchone()
        if reg:
            region_mult, region_name = D(reg["multiplier"]), reg["name"]
    discounts = []
    if p.get("package_id"):
        pk = conn.execute("SELECT name, discount_pct FROM packages WHERE id = ?", (int(p["package_id"]),)).fetchone()
        if pk and D(pk["discount_pct"]) > 0:
            discounts.append((f"Paket indirimi ({pk['name']})", D(pk["discount_pct"])))
    if p.get("customer_id"):
        cu = conn.execute("SELECT name, special_discount_pct FROM customers WHERE id = ?", (int(p["customer_id"]),)).fetchone()
        if cu and D(cu["special_discount_pct"]) > 0:
            discounts.append((f"Kurumsal özel indirim ({cu['name']})", D(cu["special_discount_pct"])))
    if D(p.get("discount_pct") or 0) > 0:
        discounts.append(("Teklif indirimi", D(p.get("discount_pct"))))
    remain = ONE
    for _, d in discounts:
        if d > 100:
            raise HTTPException(422, "İndirim %100'ü aşamaz")
        remain *= ONE - d / HUNDRED
    effective = (ONE - remain) * HUNDRED
    units = int(D(p.get("units_count") or 1))
    if units < 1:
        raise HTTPException(422, "Ünite sayısı en az 1 olmalı")
    try:
        q = fin.price_quote(
            base_hourly_10s=ctx["base_price"][unit_type], spot_seconds=int(spot),
            duration_multiplier=ctx["duration_multipliers"][spot], period=period, quantity=D(p.get("quantity") or 1),
            units=units, daily_hours=daily_hours, weekly_days=ctx["weekly_days"], monthly_days=ctx["monthly_days"],
            period_factor=ctx["period_factors"][period], region_multiplier=region_mult, band_multiplier=band_mult,
            discount_pct=effective, unit_hour_cost=ctx["unit_hour_cost"][unit_type], loop_seconds=ctx["loop_seconds"],
            target_occupancy_pct=ctx["target_occupancy_pct"], target_margin_pct=ctx["target_margin_pct"],
            commission_pct=ctx["commission_pct"])
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    q.update({
        "discounts": [{"label": l, "pct": d} for l, d in discounts], "effective_discount_pct": effective.quantize(D("0.01")),
        "daily_hours": daily_hours, "band": band_name, "region": region_name, "context": ctx,
        "kdv": fin.vat_from_net(q["net_price"], db.get_setting(conn, "default_kdv", "20")),
    })
    return q


# ---------------------------------------------------------------------------
# Kayıt kancaları
# ---------------------------------------------------------------------------


def _tx_before(conn, data, existing):
    cat = conn.execute("SELECT kind FROM categories WHERE id = ?", (data["category_id"],)).fetchone()
    acc = conn.execute("SELECT currency FROM accounts WHERE id = ?", (data["account_id"],)).fetchone()
    if cat["kind"] in ("gelir", "tahsilat") and data["direction"] != "giris":
        raise HTTPException(422, "Gelir/tahsilat kategorisi yalnızca 'Giriş' olabilir")
    if cat["kind"] in ("direkt", "faaliyet", "finansman", "vergi", "odeme", "yatirim") and data["direction"] != "cikis":
        raise HTTPException(422, "Gider/ödeme kategorisi yalnızca 'Çıkış' olabilir")
    if acc["currency"] == "TRY":
        data["fx_rate"] = "1"
    elif D(data.get("fx_rate") or 0) in (ZERO, ONE):
        data["fx_rate"] = db.get_setting(conn, "usd_try")
    return data


def _fx_before(conn, data, existing):
    if data.get("currency") == "USD" and D(data.get("fx_rate") or 0) in (ZERO, ONE):
        data["fx_rate"] = db.get_setting(conn, "usd_try")
    elif data.get("currency") == "TRY":
        data["fx_rate"] = "1"
    return data


def _dates(data, a="start_date", b="end_date"):
    if data.get(a) and data.get(b) and data[b] < data[a]:
        raise HTTPException(422, "Bitiş tarihi başlangıçtan önce olamaz")


def _campaign_before(conn, data, existing):
    _dates(data)
    if data.get("package_id") and not existing:
        pk = conn.execute("SELECT * FROM packages WHERE id = ?", (data["package_id"],)).fetchone()
        if pk:
            for k in ("unit_type", "spot_seconds", "period", "quantity", "units_count", "band_id"):
                if pk[k] is not None:
                    data[k] = pk[k]
    q = quote(conn, data)
    data.update({"list_price": to_str(q["list_price"]), "net_price": to_str(q["net_price"]),
                 "full_cost": to_str(q["full_cost"]), "profit": to_str(q["profit"])})
    if existing and existing["status"] == "iptal" and data["status"] != "iptal":
        for b in conn.execute("SELECT * FROM bookings WHERE campaign_id = ?", (existing["id"],)):
            check_capacity(conn, dict(b), b["id"], reactivating=True)
    return data


def _invoice_before(conn, data, existing):
    _fx_before(conn, data, existing)
    if data["due_date"] < data["date"]:
        raise HTTPException(422, "Vade, fatura tarihinden önce olamaz")
    if not 1 <= int(data.get("installments") or 1) <= 36:
        raise HTTPException(422, "Taksit sayısı 1-36 arasında olmalı")
    if existing:
        paid = invoice_paid(conn, existing["id"])
        if paid > invoice_gross(data):
            raise HTTPException(422, "Fatura tutarı, yapılmış tahsilatların altına düşürülemez")
    return data


def _invoice_after(conn, rid, user):
    inv = dict(conn.execute("SELECT * FROM invoices WHERE id = ?", (rid,)).fetchone())
    n = int(inv["installments"] or 1)
    gross = invoice_gross(inv)
    part = money(gross / D(n))
    conn.execute("DELETE FROM invoice_installments WHERE invoice_id = ?", (rid,))
    for i in range(n):
        amount = part if i < n - 1 else gross - part * (n - 1)
        conn.execute("INSERT INTO invoice_installments(invoice_id, seq, due_date, amount) VALUES (?,?,?,?)",
                     (rid, i + 1, fin.add_months(_d(inv["due_date"]), i).isoformat(), to_str(amount)))


def _invoice_delete(conn, inv):
    for p in conn.execute("SELECT transaction_id FROM invoice_payments WHERE invoice_id = ?", (inv["id"],)).fetchall():
        if p["transaction_id"]:
            conn.execute("DELETE FROM transactions WHERE id = ?", (p["transaction_id"],))


def _payable_before(conn, data, existing):
    _fx_before(conn, data, existing)
    if data["due_date"] < data["date"]:
        raise HTTPException(422, "Vade, belge tarihinden önce olamaz")
    kind = conn.execute("SELECT kind FROM categories WHERE id = ?", (data["category_id"],)).fetchone()["kind"]
    if kind not in ("direkt", "faaliyet", "finansman", "vergi", "yatirim"):
        raise HTTPException(422, "Borç kaydı bir gider/yatırım kategorisi olmalı")
    if existing and payable_paid(conn, existing["id"]) > payable_gross(data):
        raise HTTPException(422, "Borç tutarı, yapılmış ödemelerin altına düşürülemez")
    return data


def _payable_delete(conn, p):
    for r in conn.execute("SELECT transaction_id FROM payable_payments WHERE payable_id = ?", (p["id"],)).fetchall():
        if r["transaction_id"]:
            conn.execute("DELETE FROM transactions WHERE id = ?", (r["transaction_id"],))


def _band_before(conn, data, existing):
    if not (0 <= data["start_hour"] < data["end_hour"] <= 24):
        raise HTTPException(422, "Saat aralığı 0-24 arasında ve başlangıç < bitiş olmalı")
    return data


def _worklog_before(conn, data, existing):
    if not ZERO <= D(data["hours"]) + D(data.get("overtime_hours") or 0) <= D(24):
        raise HTTPException(422, "Günlük toplam saat 0-24 arasında olmalı")
    return data


def _unit_before(conn, data, existing):
    if not 5 <= data["loop_seconds"] <= 3600:
        raise HTTPException(422, "Döngü süresi 5-3600 sn arasında olmalı")
    return data


def _scenario_before(conn, data, existing):
    params = json.loads(data["params"])
    try:
        fin.simulate(params)
    except (ValueError, ArithmeticError) as exc:
        raise HTTPException(422, f"Senaryo parametreleri geçersiz: {exc}")
    data["params"] = json.dumps({k: to_str(D(v)) for k, v in params.items() if k in fin.SIM_DEFAULTS}, ensure_ascii=False)
    if data.get("is_base"):
        conn.execute("UPDATE scenarios SET is_base = 0 WHERE id != ?", (existing["id"] if existing else -1,))
    return data


def _payroll_before(conn, data, existing):
    if data["kind"] in ("avans", "maas") and not data.get("account_id"):
        raise HTTPException(422, "Avans ve maaş ödemelerinde ödeme hesabı seçilmelidir")
    return data


def _payroll_after(conn, rid, user):
    item = dict(conn.execute("SELECT * FROM payroll_items WHERE id = ?", (rid,)).fetchone())
    if item["kind"] in ("avans", "maas"):
        cat = category_by_name(conn, "Personel ödemeleri (maaş/avans)", "odeme")
        acc = conn.execute("SELECT currency FROM accounts WHERE id = ?", (item["account_id"],)).fetchone()
        rate = "1" if acc["currency"] == "TRY" else db.get_setting(conn, "usd_try")
        amount = item["amount"] if acc["currency"] == "TRY" else to_str(money(D(item["amount"]) / D(rate)))
        emp = conn.execute("SELECT full_name FROM employees WHERE id = ?", (item["employee_id"],)).fetchone()
        desc = f"{'Avans' if item['kind'] == 'avans' else 'Maaş'} – {emp['full_name']} ({item['period']})"
        vals = (item["date"], item["account_id"], cat, "cikis", amount, "0", rate, desc, item["employee_id"], "bordro", item["is_sample"])
        if item["transaction_id"]:
            conn.execute("UPDATE transactions SET date=?, account_id=?, category_id=?, direction=?, amount=?, kdv_rate=?, fx_rate=?, "
                         "description=?, employee_id=?, source=?, is_sample=?, updated_at=? WHERE id=?", (*vals, db.now_iso(), item["transaction_id"]))
        else:
            tid = conn.execute("INSERT INTO transactions(date, account_id, category_id, direction, amount, kdv_rate, fx_rate, description, "
                               "employee_id, source, is_sample, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                               (*vals, db.now_iso(), db.now_iso())).lastrowid
            conn.execute("UPDATE payroll_items SET transaction_id = ? WHERE id = ?", (tid, rid))
    elif item["transaction_id"]:
        conn.execute("UPDATE payroll_items SET transaction_id = NULL WHERE id = ?", (rid,))
        conn.execute("DELETE FROM transactions WHERE id = ?", (item["transaction_id"],))


def _payroll_delete(conn, item):
    if item.get("transaction_id"):
        conn.execute("DELETE FROM transactions WHERE id = ?", (item["transaction_id"],))


def _tx_delete(conn, t):
    if t.get("source") in ("tahsilat", "borc", "bordro"):
        raise HTTPException(409, "Bu hareket bir tahsilat/ödeme/bordro kaydına bağlı. Kaynağı ilgili ekrandan silin.")


def _bookings_before(conn, data, existing):
    check_capacity(conn, data, existing["id"] if existing else None)
    return data


BEFORE_SAVE = {
    "transactions": _tx_before, "assets": _fx_before, "campaigns": _campaign_before, "invoices": _invoice_before,
    "payables": _payable_before, "time_bands": _band_before, "work_logs": _worklog_before, "units": _unit_before,
    "scenarios": _scenario_before, "bookings": _bookings_before, "payroll_items": _payroll_before,
}
def _quote_before(conn, data, existing):
    from . import catalog  # döngüsel içe aktarmayı önlemek için
    return catalog.before_save(conn, data, existing)


BEFORE_SAVE["quotes"] = _quote_before
AFTER_SAVE = {"invoices": _invoice_after, "payroll_items": _payroll_after}
BEFORE_DELETE = {"invoices": _invoice_delete, "payables": _payable_delete, "payroll_items": _payroll_delete,
                 "transactions": _tx_delete}


# ---------------------------------------------------------------------------
# Kapasite ve çifte rezervasyon
# ---------------------------------------------------------------------------


def _booking_norm(b) -> dict:
    return {"start_date": _d(b["start_date"]) if isinstance(b["start_date"], str) else b["start_date"],
            "end_date": _d(b["end_date"]) if isinstance(b["end_date"], str) else b["end_date"],
            "start_hour": int(b["start_hour"]), "end_hour": int(b["end_hour"]), "spot_seconds": int(b["spot_seconds"])}


def check_capacity(conn, data: dict, self_id=None, reactivating=False) -> dict:
    _dates(data)
    if not (0 <= int(data["start_hour"]) < int(data["end_hour"]) <= 24):
        raise HTTPException(422, "Yayın saatleri 0-24 arasında ve başlangıç < bitiş olmalı")
    unit = conn.execute("SELECT * FROM units WHERE id = ?", (data["unit_id"],)).fetchone()
    camp = conn.execute("SELECT * FROM campaigns WHERE id = ?", (data["campaign_id"],)).fetchone()
    if unit["status"] == "pasif":
        raise HTTPException(409, f"{unit['code']} pasif durumda; rezervasyon yapılamaz")
    if camp["unit_type"] != unit["type"]:
        raise HTTPException(409, "Ünite türü kampanyanın ağıyla uyuşmuyor")
    if int(data["spot_seconds"]) not in (5, 10, 15, 20, 30):
        raise HTTPException(422, "Spot süresi 5/10/15/20/30 sn olmalı")
    if int(data["spot_seconds"]) > unit["loop_seconds"]:
        raise HTTPException(409, "Spot süresi ünite döngü süresini aşıyor")
    new = _booking_norm(data)
    rows = conn.execute(
        "SELECT b.*, c.status FROM bookings b JOIN campaigns c ON c.id = b.campaign_id "
        "WHERE b.unit_id = ? AND b.id != ? AND c.status != 'iptal' AND b.start_date <= ? AND b.end_date >= ?",
        (data["unit_id"], self_id or -1, new["end_date"].isoformat(), new["start_date"].isoformat())).fetchall()
    for r in rows:
        if r["campaign_id"] == data["campaign_id"]:
            o = _booking_norm(r)
            if o["start_hour"] < new["end_hour"] and o["end_hour"] > new["start_hour"]:
                raise HTTPException(409, f"Çifte rezervasyon: bu kampanya {unit['code']} ünitesinde aynı tarih/saat aralığında zaten rezerve.")
    load = fin.max_concurrent_load(new, [_booking_norm(r) for r in rows])
    if load > unit["loop_seconds"] and (camp["status"] != "iptal" or reactivating):
        raise HTTPException(409, f"Kapasite aşımı: {unit['code']} ünitesinde en yoğun anda {load} sn reklam düşüyor; "
                                 f"döngü süresi {unit['loop_seconds']} sn. Saat/tarih aralığını veya üniteyi değiştirin.")
    return {"peak_load": load, "loop_seconds": unit["loop_seconds"]}


def capacity_report(conn, start: date, end: date) -> dict:
    hours = settings_dec(conn, "hours_per_day", "8")
    days = (end - start).days + 1
    units = conn.execute(f"SELECT * FROM units WHERE status != 'pasif'{sample_flag(conn)} ORDER BY code").fetchall()
    rows, tot_cap, tot_sold = [], ZERO, ZERO
    for u in units:
        cap = D(u["loop_seconds"]) * hours * D(days)
        sold = ZERO
        for b in conn.execute("SELECT b.* FROM bookings b JOIN campaigns c ON c.id = b.campaign_id WHERE b.unit_id = ? "
                              "AND c.status IN ('teklif','onaylandi','aktif','tamamlandi') AND b.start_date <= ? AND b.end_date >= ?",
                              (u["id"], end.isoformat(), start.isoformat())):
            sold += fin.sold_seconds_hours(_booking_norm(b), start, end)
        rows.append({"unit_id": u["id"], "code": u["code"], "name": u["name"], "type": u["type"],
                     "capacity": cap, "sold": sold, "empty": max(ZERO, cap - sold),
                     "occupancy_pct": (safe_div(sold, cap, ZERO) * HUNDRED).quantize(D("0.1"))})
        tot_cap += cap
        tot_sold += sold
    return {"start": start, "end": end, "unit_hours_per_day": hours, "rows": rows, "capacity": tot_cap, "sold": tot_sold,
            "occupancy_pct": (safe_div(tot_sold, tot_cap, ZERO) * HUNDRED).quantize(D("0.1")),
            "note": "Kapasite birimi: spot-saniye × saat (döngü süresi × günlük çalışma saati × gün)."}


# ---------------------------------------------------------------------------
# Fatura / tahsilat, borç / ödeme
# ---------------------------------------------------------------------------


def invoice_gross(inv) -> D:
    return fin.vat_from_net(inv["net_amount"], inv["kdv_rate"])["gross"]


def payable_gross(p) -> D:
    return fin.vat_from_net(p["net_amount"], p["kdv_rate"])["gross"]


def invoice_paid(conn, iid) -> D:
    return sum((D(r["amount"]) for r in conn.execute("SELECT amount FROM invoice_payments WHERE invoice_id = ?", (iid,))), ZERO)


def payable_paid(conn, pid) -> D:
    return sum((D(r["amount"]) for r in conn.execute("SELECT amount FROM payable_payments WHERE payable_id = ?", (pid,))), ZERO)


def _account_amount(conn, account_id, amount, currency):
    acc = conn.execute("SELECT * FROM accounts WHERE id = ?", (account_id,)).fetchone()
    if acc is None:
        raise HTTPException(422, "Hesap bulunamadı")
    rate = D(db.get_setting(conn, "usd_try"))
    amt = fin.convert(amount, currency, rate, acc["currency"])
    return acc, money(amt), ("1" if acc["currency"] == "TRY" else to_str(rate))


def record_invoice_payment(conn, invoice_id: int, payload: dict, user: dict, ip=None) -> dict:
    inv = conn.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,)).fetchone()
    if inv is None:
        raise HTTPException(404, "Fatura bulunamadı")
    amount = money(payload.get("amount"))
    kind = payload.get("kind") or "kismi"
    if kind not in ("kapora", "kismi", "tam"):
        raise HTTPException(422, "Tahsilat türü kapora/kismi/tam olmalı")
    pay_date = date.fromisoformat(payload.get("date") or db.today().isoformat())
    remaining = invoice_gross(inv) - invoice_paid(conn, invoice_id)
    if kind == "tam":
        amount = remaining
    if amount <= 0 or amount > remaining:
        raise HTTPException(422, f"Tahsilat tutarı 0'dan büyük ve kalan bakiyeyi ({remaining}) aşmayan bir değer olmalı")
    with db.tx(conn):
        acc, acc_amt, rate = _account_amount(conn, payload.get("account_id"), amount, inv["currency"])
        cat = category_by_name(conn, "Müşteri tahsilatı", "tahsilat")
        tid = conn.execute(
            "INSERT INTO transactions(date, account_id, category_id, direction, amount, kdv_rate, fx_rate, description, customer_id, "
            "source, is_sample, created_at, updated_at, created_by) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (pay_date.isoformat(), acc["id"], cat, "giris", to_str(acc_amt), "0", rate, f"Tahsilat {inv['number']} ({kind})",
             inv["customer_id"], "tahsilat", inv["is_sample"], db.now_iso(), db.now_iso(), user.get("id"))).lastrowid
        pid = conn.execute("INSERT INTO invoice_payments(invoice_id, date, amount, kind, account_id, transaction_id, is_sample, created_at) "
                           "VALUES (?,?,?,?,?,?,?,?)", (invoice_id, pay_date.isoformat(), to_str(amount), kind, acc["id"], tid,
                                                        inv["is_sample"], db.now_iso())).lastrowid
        db.audit(conn, user, "payment", "invoices", invoice_id, None, {"payment_id": pid, "amount": to_str(amount), "kind": kind}, ip)
    return {"payment_id": pid, "remaining": remaining - amount}


def delete_invoice_payment(conn, payment_id: int, user, ip=None):
    p = conn.execute("SELECT * FROM invoice_payments WHERE id = ?", (payment_id,)).fetchone()
    if p is None:
        raise HTTPException(404, "Tahsilat bulunamadı")
    with db.tx(conn):
        conn.execute("DELETE FROM invoice_payments WHERE id = ?", (payment_id,))
        if p["transaction_id"]:
            conn.execute("DELETE FROM transactions WHERE id = ?", (p["transaction_id"],))
        db.audit(conn, user, "payment_delete", "invoices", p["invoice_id"], dict(p), None, ip)


def record_payable_payment(conn, payable_id: int, payload: dict, user: dict, ip=None) -> dict:
    p = conn.execute("SELECT * FROM payables WHERE id = ?", (payable_id,)).fetchone()
    if p is None:
        raise HTTPException(404, "Borç bulunamadı")
    remaining = payable_gross(p) - payable_paid(conn, payable_id)
    amount = remaining if payload.get("full") else money(payload.get("amount"))
    pay_date = date.fromisoformat(payload.get("date") or db.today().isoformat())
    if amount <= 0 or amount > remaining:
        raise HTTPException(422, f"Ödeme tutarı 0'dan büyük ve kalan borcu ({remaining}) aşmayan bir değer olmalı")
    with db.tx(conn):
        acc, acc_amt, rate = _account_amount(conn, payload.get("account_id"), amount, p["currency"])
        cat = category_by_name(conn, "Tedarikçi ödemesi", "odeme")
        tid = conn.execute(
            "INSERT INTO transactions(date, account_id, category_id, direction, amount, kdv_rate, fx_rate, description, unit_id, "
            "source, is_sample, created_at, updated_at, created_by) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (pay_date.isoformat(), acc["id"], cat, "cikis", to_str(acc_amt), "0", rate, f"Ödeme: {p['supplier']} – {p['description']}",
             p["unit_id"], "borc", p["is_sample"], db.now_iso(), db.now_iso(), user.get("id"))).lastrowid
        pid = conn.execute("INSERT INTO payable_payments(payable_id, date, amount, account_id, transaction_id, is_sample, created_at) "
                           "VALUES (?,?,?,?,?,?,?)", (payable_id, pay_date.isoformat(), to_str(amount), acc["id"], tid, p["is_sample"],
                                                      db.now_iso())).lastrowid
        db.audit(conn, user, "payment", "payables", payable_id, None, {"payment_id": pid, "amount": to_str(amount)}, ip)
    return {"payment_id": pid, "remaining": remaining - amount}


def delete_payable_payment(conn, payment_id: int, user, ip=None):
    p = conn.execute("SELECT * FROM payable_payments WHERE id = ?", (payment_id,)).fetchone()
    if p is None:
        raise HTTPException(404, "Ödeme bulunamadı")
    with db.tx(conn):
        conn.execute("DELETE FROM payable_payments WHERE id = ?", (payment_id,))
        if p["transaction_id"]:
            conn.execute("DELETE FROM transactions WHERE id = ?", (p["transaction_id"],))
        db.audit(conn, user, "payment_delete", "payables", p["payable_id"], dict(p), None, ip)


def invoice_detail(conn, inv) -> dict:
    inv = dict(inv)
    gross = invoice_gross(inv)
    paid = invoice_paid(conn, inv["id"])
    fx = D(inv["fx_rate"] or 1)
    insts = [dict(r) for r in conn.execute("SELECT * FROM invoice_installments WHERE invoice_id = ? ORDER BY seq", (inv["id"],))]
    left, today = paid, db.today()
    next_due, overdue = None, ZERO
    for i in insts:
        amt = D(i["amount"])
        covered = min(amt, left)
        left -= covered
        i["remaining"] = amt - covered
        if i["remaining"] > 0:
            next_due = next_due or i["due_date"]
            if _d(i["due_date"]) < today:
                overdue += i["remaining"]
    remaining = gross - paid
    status = "odendi" if remaining <= 0 else ("kismi" if paid > 0 else "acik")
    customer = conn.execute("SELECT name FROM customers WHERE id = ?", (inv["customer_id"],)).fetchone()
    return {**inv, "customer": customer["name"] if customer else None, "kdv": fin.vat_from_net(inv["net_amount"], inv["kdv_rate"])["vat"],
            "gross": gross, "paid": paid, "remaining": remaining, "remaining_try": money(remaining * fx), "status": status,
            "overdue": overdue, "next_due": next_due, "installment_plan": insts,
            "payments": [dict(r) for r in conn.execute("SELECT * FROM invoice_payments WHERE invoice_id = ? ORDER BY date", (inv["id"],))]}


def payable_detail(conn, p) -> dict:
    p = dict(p)
    gross, paid = payable_gross(p), payable_paid(conn, p["id"])
    remaining = gross - paid
    cat = conn.execute("SELECT name FROM categories WHERE id = ?", (p["category_id"],)).fetchone()
    return {**p, "category": cat["name"] if cat else None, "gross": gross, "paid": paid, "remaining": remaining,
            "remaining_try": money(remaining * D(p["fx_rate"] or 1)),
            "status": "odendi" if remaining <= 0 else ("kismi" if paid > 0 else "acik"),
            "overdue": remaining > 0 and _d(p["due_date"]) < db.today(),
            "payments": [dict(r) for r in conn.execute("SELECT * FROM payable_payments WHERE payable_id = ? ORDER BY date", (p["id"],))]}


def receivables(conn) -> dict:
    rows = [invoice_detail(conn, r) for r in conn.execute(f"SELECT * FROM invoices WHERE 1=1{sample_flag(conn)} ORDER BY due_date")]
    open_rows = [r for r in rows if r["remaining"] > 0]
    aging = {"vadesi_gelmemis": ZERO, "0_30": ZERO, "31_60": ZERO, "61_90": ZERO, "90_ustu": ZERO}
    today = db.today()
    for r in open_rows:
        fx = D(r["fx_rate"] or 1)
        for i in r["installment_plan"]:
            if i["remaining"] <= 0:
                continue
            late = (today - _d(i["due_date"])).days
            key = "vadesi_gelmemis" if late <= 0 else "0_30" if late <= 30 else "31_60" if late <= 60 else "61_90" if late <= 90 else "90_ustu"
            aging[key] += money(i["remaining"] * fx)
    return {"rows": open_rows, "total_try": sum((r["remaining_try"] for r in open_rows), ZERO),
            "overdue_try": sum((money(r["overdue"] * D(r["fx_rate"] or 1)) for r in open_rows), ZERO), "aging": aging}


def payables_report(conn) -> dict:
    rows = [payable_detail(conn, r) for r in conn.execute(f"SELECT * FROM payables WHERE 1=1{sample_flag(conn)} ORDER BY due_date")]
    open_rows = [r for r in rows if r["remaining"] > 0]
    return {"rows": open_rows, "total_try": sum((r["remaining_try"] for r in open_rows), ZERO),
            "overdue_try": sum((r["remaining_try"] for r in open_rows if r["overdue"]), ZERO)}


# ---------------------------------------------------------------------------
# Personel ve bordro
# ---------------------------------------------------------------------------


def _payroll_input(conn, e) -> fin.PayrollInput:
    return fin.PayrollInput(
        wage_model=e["wage_model"], hourly_rate=D(e["hourly_rate"]), monthly_salary=D(e["monthly_salary"]),
        daily_hours=D(e["daily_hours"] or 8), monthly_days=D(e["monthly_days"] or 26),
        overtime_multiplier=D(e["overtime_multiplier"] or "1.5"), sgk_employer_pct=D(e["sgk_rate"] or 0),
        meal_daily=D(e["meal_daily"]), transport_daily=D(e["transport_daily"]), other_monthly=D(e["other_monthly"]),
        monthly_hours_divisor=settings_dec(conn, "monthly_hours_divisor", "225"))


def employee_month(conn, e, period: str) -> dict | None:
    y, m = map(int, period.split("-"))
    ms = date(y, m, 1)
    me = fin.month_end(ms)
    start, end = _d(e["start_date"]), _d(e["end_date"]) or date(9999, 12, 31)
    active_days = fin.overlap_days(start, end, ms, me)
    if active_days == 0:
        return None
    frac = D(active_days) / D(me.day)
    logs = conn.execute("SELECT hours, overtime_hours, date FROM work_logs WHERE employee_id = ? AND date BETWEEN ? AND ?",
                        (e["id"], ms.isoformat(), me.isoformat())).fetchall()
    inp = _payroll_input(conn, e)
    if logs:
        hours = sum((D(l["hours"]) for l in logs), ZERO)
        ot = sum((D(l["overtime_hours"]) for l in logs), ZERO)
        days = D(len({l["date"] for l in logs}))
    else:
        hours, ot, days = None, ZERO, (D(inp.monthly_days) * frac)
    if e["wage_model"] == "aylik" and frac < 1:
        inp.monthly_salary = D(inp.monthly_salary) * frac
        inp.other_monthly = D(inp.other_monthly) * frac
    items = conn.execute("SELECT kind, amount FROM payroll_items WHERE employee_id = ? AND period = ?", (e["id"], period)).fetchall()
    sums = defaultdict(lambda: ZERO)
    for it in items:
        sums[it["kind"]] += D(it["amount"])
    cost = fin.payroll_cost(inp, worked_hours=hours, worked_days=days, overtime_hours=ot, bonus=sums["prim"])
    return {"employee_id": e["id"], "code": e["code"], "full_name": e["full_name"], "cost_class": e["cost_class"],
            "wage_model": e["wage_model"], "unit_id": e["unit_id"], "source": "çalışma kaydı" if logs else "standart takvim",
            **cost, "overtime_hours": ot, "advance": sums["avans"], "salary_paid": sums["maas"], "deduction": sums["kesinti"],
            "paid_total": sums["avans"] + sums["maas"]}


def payroll(conn, period: str) -> dict:
    rows = []
    for e in conn.execute(f"SELECT * FROM employees WHERE 1=1{sample_flag(conn)} ORDER BY full_name"):
        r = employee_month(conn, e, period)
        if r:
            rows.append(r)
    keys = ("base_wage", "overtime", "bonus", "gross", "sgk_employer", "benefits", "total_cost", "advance", "salary_paid", "paid_total")
    return {"period": period, "rows": rows, "totals": {k: sum((D(r[k]) for r in rows), ZERO) for k in keys}}


def payroll_accrual(conn, start: date, end: date) -> dict:
    """Dönem içine düşen personel maliyeti tahakkuku (gün oranlı), gider sınıfına göre."""
    out = {"direkt": ZERO, "faaliyet": ZERO}
    emps = conn.execute(f"SELECT * FROM employees WHERE 1=1{sample_flag(conn)}").fetchall()
    for ms, me in fin.iter_months(start, end):
        frac = D(fin.overlap_days(start, end, ms, me)) / D(me.day)
        period = ms.strftime("%Y-%m")
        for e in emps:
            r = employee_month(conn, e, period)
            if r:
                out[e["cost_class"] or "direkt"] += D(r["total_cost"]) * frac
    return out


# ---------------------------------------------------------------------------
# Gelir tablosu ve finans kontrol merkezi
# ---------------------------------------------------------------------------


def depreciation_in(conn, start: date, end: date, unit_id=None) -> D:
    total = ZERO
    q = f"SELECT * FROM assets WHERE 1=1{sample_flag(conn)}"
    args = ()
    if unit_id is not None:
        q += " AND unit_id = ?"
        args = (unit_id,)
    for a in conn.execute(q, args):
        cost = D(a["amount"]) * D(a["fx_rate"] or 1)
        salvage = D(a["salvage"]) * D(a["fx_rate"] or 1)
        total += fin.depreciation_for_period(cost, salvage, a["life_months"], _d(a["purchase_date"]), start, end)
    return total


def pnl(conn, start: date, end: date) -> dict:
    s, e = start.isoformat(), end.isoformat()
    sf = sample_flag(conn, "t")
    lines = defaultdict(lambda: {"amount": ZERO})
    fixed = variable = ZERO

    def add(cat_id, name, kind, behavior, amount):
        nonlocal fixed, variable
        line = lines[(kind, name)]
        line.update({"category_id": cat_id, "name": name, "kind": kind, "behavior": behavior})
        line["amount"] += amount
        if kind in ("direkt", "faaliyet"):
            if behavior == "degisken":
                variable += amount
            else:
                fixed += amount

    sales_cat = conn.execute("SELECT id FROM categories WHERE name = 'Reklam satış geliri'").fetchone()
    for inv in conn.execute(f"SELECT t.*, c.name cname FROM invoices t LEFT JOIN categories c ON c.id = t.category_id "
                            f"WHERE t.date BETWEEN ? AND ?{sf}", (s, e)):
        amount = D(inv["net_amount"]) * D(inv["fx_rate"] or 1)
        if inv["category_id"] and inv["cname"]:  # faturada gelir türü seçiliyse (ör. LED satış, kiralama, ajans)
            add(inv["category_id"], inv["cname"], "gelir", "degisken", amount)
        else:
            add(sales_cat["id"] if sales_cat else None, "Reklam satış geliri", "gelir", "degisken", amount)
    for t in conn.execute(f"SELECT t.*, c.name cname, c.kind, c.behavior FROM transactions t JOIN categories c ON c.id = t.category_id "
                          f"WHERE t.date BETWEEN ? AND ? AND c.kind IN ('gelir','direkt','faaliyet','finansman','vergi'){sf}", (s, e)):
        net = fin.net_from_gross(t["amount"], t["kdv_rate"] or 0) * D(t["fx_rate"] or 1)
        add(t["category_id"], t["cname"], t["kind"], t["behavior"], net)
    for p in conn.execute(f"SELECT t.*, c.name cname, c.kind, c.behavior FROM payables t JOIN categories c ON c.id = t.category_id "
                          f"WHERE t.date BETWEEN ? AND ? AND c.kind IN ('direkt','faaliyet','finansman','vergi'){sf}", (s, e)):
        add(p["category_id"], p["cname"], p["kind"], p["behavior"], D(p["net_amount"]) * D(p["fx_rate"] or 1))
    acc = payroll_accrual(conn, start, end)
    if acc["direkt"]:
        add(None, "Saha personeli maliyeti (bordro tahakkuku)", "direkt", "sabit", acc["direkt"])
    if acc["faaliyet"]:
        add(None, "Ofis personeli maliyeti (bordro tahakkuku)", "faaliyet", "sabit", acc["faaliyet"])
    dep = depreciation_in(conn, start, end)
    by_kind = defaultdict(lambda: ZERO)
    for (kind, _), line in lines.items():
        by_kind[kind] += line["amount"]
    st = fin.income_statement(by_kind["gelir"], by_kind["direkt"], by_kind["faaliyet"], dep, by_kind["finansman"],
                              tax_pct=settings_dec(conn, "corporate_tax_pct", "25"),
                              recorded_tax=by_kind["vergi"] if by_kind["vergi"] else None)
    rows = sorted(({**v, "amount": money(v["amount"])} for v in lines.values()), key=lambda x: (x["kind"], -x["amount"]))
    return {"start": start, "end": end, **st, "lines": rows, "fixed_costs": money(fixed + dep),
            "variable_costs": money(variable), "payroll_direct": money(acc["direkt"]), "payroll_office": money(acc["faaliyet"])}


def period_ranges(anchor: date) -> dict:
    week_start = anchor - timedelta(days=anchor.weekday())
    return {
        "gunluk": (anchor, anchor),
        "haftalik": (week_start, week_start + timedelta(days=6)),
        "aylik": (fin.month_start(anchor), fin.month_end(anchor)),
        "yillik": (date(anchor.year, 1, 1), date(anchor.year, 12, 31)),
    }


def account_balances(conn, as_of: date | None = None) -> dict:
    as_of = as_of or db.today()
    rate = D(db.get_setting(conn, "usd_try"))
    rows, total = [], ZERO
    for a in conn.execute(f"SELECT * FROM accounts WHERE 1=1{sample_flag(conn)} ORDER BY kind, name"):
        bal = D(a["opening_balance"])
        for t in conn.execute("SELECT direction, amount FROM transactions WHERE account_id = ? AND date <= ? AND date >= ?",
                              (a["id"], as_of.isoformat(), a["opening_date"])):
            bal += D(t["amount"]) if t["direction"] == "giris" else -D(t["amount"])
        try_val = bal * rate if a["currency"] == "USD" else bal
        rows.append({"id": a["id"], "name": a["name"], "kind": a["kind"], "currency": a["currency"],
                     "balance": money(bal), "balance_try": money(try_val)})
        total += try_val
    return {"as_of": as_of, "rows": rows, "total_try": money(total),
            "kasa_try": money(sum((r["balance_try"] for r in rows if r["kind"] == "kasa"), ZERO)),
            "banka_try": money(sum((r["balance_try"] for r in rows if r["kind"] != "kasa"), ZERO))}


def monthly_series(conn, months: int = 12, end_month: date | None = None) -> list[dict]:
    end_month = fin.month_start(end_month or db.today())
    out = []
    for i in range(months - 1, -1, -1):
        ms = fin.add_months(end_month, -i)
        p = pnl(conn, ms, fin.month_end(ms))
        out.append({"month": ms.strftime("%Y-%m"), "revenue": p["revenue"],
                    "expenses": money(p["direct_costs"] + p["operating_expenses"] + p["depreciation"] + p["finance_costs"]),
                    "net_profit": p["net_profit"]})
    return out


def payroll_monthly_estimate(conn) -> D:
    return payroll(conn, db.today().strftime("%Y-%m"))["totals"]["total_cost"]


def calendar_events(conn, days: int = 90) -> list[dict]:
    today = db.today()
    horizon = today + timedelta(days=days)
    ev = []
    for r in receivables(conn)["rows"]:
        fx = D(r["fx_rate"] or 1)
        for i in r["installment_plan"]:
            if i["remaining"] > 0 and _d(i["due_date"]) <= horizon:
                ev.append({"date": i["due_date"], "type": "tahsilat", "direction": "giris", "amount": money(i["remaining"] * fx),
                           "title": f"{r['customer']} – {r['number']} taksit {i['seq']}", "overdue": _d(i["due_date"]) < today})
    for p in payables_report(conn)["rows"]:
        if _d(p["due_date"]) <= horizon:
            ev.append({"date": p["due_date"], "type": "borc", "direction": "cikis", "amount": p["remaining_try"],
                       "title": f"{p['supplier']} – {p['description']}", "overdue": p["overdue"]})
    for rc in conn.execute(f"SELECT r.*, c.name cname FROM recurring r JOIN categories c ON c.id = r.category_id WHERE r.active = 1{sample_flag(conn, 'r')}"):
        for ms, me in fin.iter_months(today, horizon):
            d = ms.replace(day=min(int(rc["day_of_month"]), me.day))
            if today <= d <= horizon:
                ev.append({"date": d.isoformat(), "type": "duzenli", "direction": "cikis", "amount": money(rc["amount"]),
                           "title": rc["name"], "overdue": False})
    pay_day = int(db.get_setting(conn, "payroll_day", "5"))
    est = payroll_monthly_estimate(conn)
    if est > 0:
        for ms, me in fin.iter_months(today, horizon):
            d = ms.replace(day=min(pay_day, me.day))
            if today <= d <= horizon:
                ev.append({"date": d.isoformat(), "type": "bordro", "direction": "cikis", "amount": money(est),
                           "title": "Personel maaş + SGK + yan haklar (tahmini)", "overdue": False})
    return sorted(ev, key=lambda x: x["date"])


def cash_forecast(conn, weeks: int = 13) -> dict:
    today = db.today()
    start_cash = account_balances(conn)["total_try"]
    events = calendar_events(conn, weeks * 7)
    out, bal = [], start_cash
    for w in range(weeks):
        ws = today + timedelta(days=7 * w)
        we = ws + timedelta(days=6)
        inflow = sum((e["amount"] for e in events if e["direction"] == "giris" and (ws <= _d(e["date"]) <= we or (w == 0 and _d(e["date"]) < ws))), ZERO)
        outflow = sum((e["amount"] for e in events if e["direction"] == "cikis" and (ws <= _d(e["date"]) <= we or (w == 0 and _d(e["date"]) < ws))), ZERO)
        bal = bal + inflow - outflow
        out.append({"week_start": ws.isoformat(), "inflow": money(inflow), "outflow": money(outflow), "balance": money(bal)})
    low = min(out, key=lambda r: r["balance"]) if out else None
    return {"start_cash": start_cash, "weeks": out, "lowest": low,
            "note": "Vadesi geçmiş alacak ve borçlar ilk haftaya yazılır. Bordro, mevcut personel için tahmini aylık işveren maliyetidir."}


def budget_vs_actual(conn, period: str) -> dict:
    y, m = map(int, period.split("-"))
    ms = date(y, m, 1)
    p = pnl(conn, ms, fin.month_end(ms))
    actual_by_cat = defaultdict(lambda: ZERO)
    for line in p["lines"]:
        if line["category_id"]:
            actual_by_cat[line["category_id"]] += line["amount"]
    rows = []
    for b in conn.execute(f"SELECT b.*, c.name cname, c.kind FROM budgets b JOIN categories c ON c.id = b.category_id "
                          f"WHERE b.period = ?{sample_flag(conn, 'b')}", (period,)):
        actual = actual_by_cat.get(b["category_id"], ZERO)
        budget = D(b["amount"])
        diff = actual - budget
        favorable = diff >= 0 if b["kind"] == "gelir" else diff <= 0
        rows.append({"category": b["cname"], "kind": b["kind"], "budget": money(budget), "actual": money(actual),
                     "diff": money(diff), "diff_pct": (safe_div(diff, budget, ZERO) * HUNDRED).quantize(D("0.1")),
                     "favorable": favorable})
    return {"period": period, "rows": rows, "pnl": p}


def dashboard(conn, anchor: date | None = None) -> dict:
    anchor = anchor or db.today()
    periods = {}
    for k, (s, e) in period_ranges(anchor).items():
        p = pnl(conn, s, e)
        periods[k] = {"start": s, "end": e, "revenue": p["revenue"], "net_profit": p["net_profit"]}
    month = period_ranges(anchor)["aylik"]
    mp = pnl(conn, *month)
    rec, pay = receivables(conn), payables_report(conn)
    bva = budget_vs_actual(conn, anchor.strftime("%Y-%m"))
    return {"anchor": anchor, "periods": periods, "month_pnl": mp, "balances": account_balances(conn),
            "receivables": {"total_try": rec["total_try"], "overdue_try": rec["overdue_try"], "count": len(rec["rows"]), "aging": rec["aging"]},
            "payables": {"total_try": pay["total_try"], "overdue_try": pay["overdue_try"], "count": len(pay["rows"])},
            "upcoming": calendar_events(conn, 30)[:12], "forecast": cash_forecast(conn), "series": monthly_series(conn, 12, anchor),
            "budget": bva["rows"], "capacity": capacity_report(conn, *month),
            "sample_included": db.include_sample(conn)}


# ---------------------------------------------------------------------------
# Yatırım, ünite, personel ve müşteri kârlılığı
# ---------------------------------------------------------------------------


def unit_revenue(conn, start: date, end: date) -> dict:
    """Onaylı kampanyaların net satışını, rezervasyon ağırlığına (spot sn × saat × gün) göre ünitelere dağıtır."""
    out = defaultdict(lambda: ZERO)
    unallocated = ZERO
    for c in conn.execute(f"SELECT * FROM campaigns WHERE status IN ('onaylandi','aktif','tamamlandi'){sample_flag(conn)}"):
        bks = [dict(b) for b in conn.execute("SELECT * FROM bookings WHERE campaign_id = ?", (c["id"],))]
        net = D(c["net_price"])
        if not bks:
            if _d(c["start_date"]) <= end and _d(c["end_date"]) >= start:
                total_days = (_d(c["end_date"]) - _d(c["start_date"])).days + 1
                unallocated += net * D(fin.overlap_days(_d(c["start_date"]), _d(c["end_date"]), start, end)) / D(total_days)
            continue
        weights = [fin.sold_seconds_hours(_booking_norm(b), _d(b["start_date"]), _d(b["end_date"])) for b in bks]
        total = sum(weights, ZERO)
        if total == 0:
            continue
        for b, w in zip(bks, weights):
            in_range = fin.sold_seconds_hours(_booking_norm(b), start, end)
            out[b["unit_id"]] += net * w / total * safe_div(in_range, w, ZERO)
    return {"by_unit": dict(out), "unallocated": unallocated}


def investment_report(conn) -> dict:
    today = db.today()
    sf = sample_flag(conn)
    units = [dict(u) for u in conn.execute(f"SELECT * FROM units WHERE 1=1{sf} ORDER BY code")]
    assets = [dict(a) for a in conn.execute(f"SELECT * FROM assets WHERE 1=1{sf}")]
    general = [a for a in assets if not a["unit_id"]]
    active_units = [u for u in units if u["status"] != "pasif"] or units
    first = min((_d(a["purchase_date"]) for a in assets), default=today)
    rev = unit_revenue(conn, first, today)["by_unit"]
    by_cat = defaultdict(lambda: ZERO)
    for a in assets:
        by_cat[a["category"]] += D(a["amount"]) * D(a["fx_rate"] or 1)

    def asset_vals(lst, share=ONE):
        cost = acc = ZERO
        for a in lst:
            fx = D(a["fx_rate"] or 1)
            c, s = D(a["amount"]) * fx, D(a["salvage"]) * fx
            cost += c * share
            acc += fin.accumulated_depreciation(c, s, a["life_months"], _d(a["purchase_date"]), today) * share
        return cost, acc

    params, _ = base_scenario(conn)
    sim = fin.simulate(params)
    rows = []
    share = ONE / D(len(active_units)) if active_units else ZERO
    for u in units:
        own = [a for a in assets if a["unit_id"] == u["id"]]
        c1, a1 = asset_vals(own)
        c2, a2 = asset_vals(general, share if u in active_units else ZERO)
        capex, acc = c1 + c2, a1 + a2
        start = min([_d(a["purchase_date"]) for a in own] + [_d(u["start_date"]) if u["start_date"] else today])
        unit_costs = ZERO
        for t in conn.execute("SELECT t.amount, t.kdv_rate, t.fx_rate FROM transactions t JOIN categories c ON c.id = t.category_id "
                              "WHERE t.unit_id = ? AND c.kind IN ('direkt','faaliyet')", (u["id"],)):
            unit_costs += fin.net_from_gross(t["amount"], t["kdv_rate"] or 0) * D(t["fx_rate"] or 1)
        for p in conn.execute("SELECT p.net_amount, p.fx_rate FROM payables p JOIN categories c ON c.id = p.category_id "
                              "WHERE p.unit_id = ? AND c.kind IN ('direkt','faaliyet')", (u["id"],)):
            unit_costs += D(p["net_amount"]) * D(p["fx_rate"] or 1)
        staff = ZERO
        for e in conn.execute("SELECT * FROM employees WHERE unit_id = ?", (u["id"],)):
            for ms, me in fin.iter_months(max(start, _d(e["start_date"])), today):
                r = employee_month(conn, e, ms.strftime("%Y-%m"))
                if r:
                    staff += D(r["total_cost"]) * D(fin.overlap_days(ms, me, ms, min(me, today))) / D(me.day)
        revenue = rev.get(u["id"], ZERO)
        profit = revenue - unit_costs - staff - acc
        months_active = max(fin.month_fraction_in_range(start, today), ONE) if start <= today else ONE
        monthly_cf = (revenue - unit_costs - staff) / months_active
        planned_tco = sim["tco_walk_unit"] if u["type"] == "walk" else sim["tco_moto_unit"]
        rows.append({"unit_id": u["id"], "code": u["code"], "name": u["name"], "type": u["type"], "status": u["status"],
                     "capex": money(capex), "accumulated_depreciation": money(acc), "net_book_value": money(capex - acc),
                     "operating_costs": money(unit_costs), "staff_costs": money(staff), "revenue": money(revenue),
                     "profit": money(profit), "roi_pct": fin.roi_pct(profit, capex),
                     "tco_to_date": money(capex + unit_costs + staff), "planned_tco": planned_tco,
                     "payback_months": fin.payback_months(capex, monthly_cf), "months_active": months_active.quantize(D("0.1"))})
    total_capex = sum((r["capex"] for r in rows), ZERO)
    total_acc = sum((r["accumulated_depreciation"] for r in rows), ZERO)
    t_end = fin.month_end(fin.add_months(today, -1))
    t_start = fin.month_start(fin.add_months(today, -3))
    trailing = pnl(conn, t_start, t_end)
    avg_net = trailing["net_profit"] / D(3)
    avg_dep = trailing["depreciation"] / D(3)
    var_ratio = safe_div(trailing["variable_costs"], trailing["revenue"], ZERO)
    return {
        "rows": rows, "total_capex": total_capex, "total_accumulated_depreciation": total_acc,
        "total_net_book_value": total_capex - total_acc, "by_category": {k: money(v) for k, v in by_cat.items()},
        "trailing": {"start": t_start, "end": t_end, "avg_monthly_revenue": money(trailing["revenue"] / D(3)),
                     "avg_monthly_net": money(avg_net), "avg_monthly_cash_flow": money(avg_net + avg_dep),
                     "payback_months": fin.payback_months(total_capex, avg_net + avg_dep),
                     "roi_annual_pct": fin.roi_pct(avg_net * 12, total_capex),
                     "breakeven_monthly_revenue": fin.breakeven_revenue(trailing["fixed_costs"] / D(3), var_ratio)},
        "plan": {k: sim[k] for k in ("investment_total", "payback_months", "roi_annual_pct", "breakeven_revenue",
                                     "breakeven_occupancy_pct", "tco_walk_unit", "tco_moto_unit", "depreciation")},
    }


def employee_profitability(conn, period: str) -> dict:
    y, m = map(int, period.split("-"))
    ms = date(y, m, 1)
    me = fin.month_end(ms)
    rev = unit_revenue(conn, ms, me)["by_unit"]
    pr = payroll(conn, period)
    hours_by = defaultdict(lambda: defaultdict(lambda: ZERO))
    for l in conn.execute("SELECT employee_id, unit_id, hours FROM work_logs WHERE date BETWEEN ? AND ? AND unit_id IS NOT NULL",
                          (ms.isoformat(), me.isoformat())):
        hours_by[l["unit_id"]][l["employee_id"]] += D(l["hours"])
    assigned = defaultdict(list)
    for r in pr["rows"]:
        if r["unit_id"]:
            assigned[r["unit_id"]].append(r["employee_id"])
    attributed = defaultdict(lambda: ZERO)
    for unit_id, amount in rev.items():
        hb = hours_by.get(unit_id)
        if hb:
            tot = sum(hb.values(), ZERO)
            for emp, h in hb.items():
                attributed[emp] += amount * h / tot
        elif assigned.get(unit_id):
            for emp in assigned[unit_id]:
                attributed[emp] += amount / D(len(assigned[unit_id]))
    rows = []
    for r in pr["rows"]:
        revenue = attributed.get(r["employee_id"], ZERO)
        profit = revenue - D(r["total_cost"])
        rows.append({"employee_id": r["employee_id"], "full_name": r["full_name"], "cost_class": r["cost_class"],
                     "revenue": money(revenue), "cost": r["total_cost"], "profit": money(profit),
                     "margin_pct": fin._margin(profit, revenue) if revenue else None})
    return {"period": period, "rows": rows,
            "note": "Ünite geliri, çalışma kayıtlarındaki saat payına (yoksa ünite ataması) göre personele dağıtılır."}


def customer_profitability(conn) -> list[dict]:
    rows = []
    for c in conn.execute(f"SELECT * FROM customers WHERE 1=1{sample_flag(conn)} ORDER BY name"):
        camps = conn.execute("SELECT net_price, full_cost, status FROM campaigns WHERE customer_id = ?", (c["id"],)).fetchall()
        sold = [x for x in camps if x["status"] in ACTIVE_CAMPAIGN]
        sales = sum((D(x["net_price"]) for x in sold), ZERO)
        cost = sum((D(x["full_cost"]) for x in sold), ZERO)
        invs = [invoice_detail(conn, i) for i in conn.execute("SELECT * FROM invoices WHERE customer_id = ?", (c["id"],))]
        invoiced = sum((D(i["net_amount"]) * D(i["fx_rate"] or 1) for i in invs), ZERO)
        collected = sum((i["paid"] * D(i["fx_rate"] or 1) for i in invs), ZERO)
        outstanding = sum((i["remaining_try"] for i in invs), ZERO)
        commission = sales * pct_setting(conn, "sales_commission_pct")
        profit = sales - cost - commission
        rows.append({"customer_id": c["id"], "name": c["name"], "segment": c["segment"], "campaigns": len(camps),
                     "confirmed_campaigns": len(sold), "sales": money(sales), "cost": money(cost + commission),
                     "profit": money(profit), "margin_pct": fin._margin(profit, sales), "invoiced": money(invoiced),
                     "collected": money(collected), "outstanding": money(outstanding)})
    return rows


def pct_setting(conn, key) -> D:
    return settings_dec(conn, key) / HUNDRED


# ---------------------------------------------------------------------------
# PiXeL FIELD entegrasyonu
# ---------------------------------------------------------------------------


def import_field_logs(conn, records: list[dict], actor: dict) -> dict:
    """PiXeL FIELD'dan gelen doğrulanmış çalışma kayıtlarını idempotent olarak içe alır (external_id ile)."""
    from . import crud

    result = {"created": 0, "updated": 0, "errors": []}
    if not isinstance(records, list) or len(records) > 1000:
        raise HTTPException(422, "records bir liste olmalı (en fazla 1000 kayıt)")
    for i, rec in enumerate(records):
        try:
            if not rec.get("external_id"):
                raise HTTPException(422, "external_id zorunlu")
            if rec.get("verified") is not True:
                raise HTTPException(422, "Yalnızca PiXeL FIELD'da doğrulanmış (verified=true) kayıtlar kabul edilir")
            emp = conn.execute("SELECT id FROM employees WHERE code = ?", (rec.get("employee_code"),)).fetchone()
            if emp is None:
                raise HTTPException(422, f"Personel kodu bulunamadı: {rec.get('employee_code')}")
            unit_id = None
            if rec.get("unit_code"):
                u = conn.execute("SELECT id FROM units WHERE code = ?", (rec["unit_code"],)).fetchone()
                if u is None:
                    raise HTTPException(422, f"Ünite kodu bulunamadı: {rec['unit_code']}")
                unit_id = u["id"]
            payload = {"employee_id": emp["id"], "date": rec.get("date"), "hours": rec.get("hours"),
                       "overtime_hours": rec.get("overtime_hours", 0), "unit_id": unit_id, "source": "field",
                       "external_id": str(rec["external_id"]), "verified": 1, "note": rec.get("note")}
            existing = conn.execute("SELECT id FROM work_logs WHERE external_id = ?", (str(rec["external_id"]),)).fetchone()
            crud.save(conn, "work_logs", payload, actor, existing["id"] if existing else None)
            result["updated" if existing else "created"] += 1
        except HTTPException as exc:
            result["errors"].append({"index": i, "external_id": rec.get("external_id") if isinstance(rec, dict) else None, "error": exc.detail})
    return result
