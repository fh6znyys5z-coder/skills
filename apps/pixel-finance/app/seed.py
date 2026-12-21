"""Başlangıç yapılandırması ve ÖRNEK veriler.

Yapılandırma (kategoriler, bölgeler, zaman dilimleri, paketler, senaryolar) gerçek
kullanım için düzenlenebilir başlangıç değerleridir. Ünite, personel, müşteri,
kampanya, fatura ve hareketler ``is_sample = 1`` ile işaretlenen ÖRNEK kayıtlardır;
gerçek muhasebe kaydı değildir ve Ayarlar ekranından tek tıkla silinebilir.
"""
from __future__ import annotations

import json
from datetime import timedelta

from . import crud, db, finance as fin, services
from .money import D

SYSTEM = {"id": None, "username": "sistem", "role": "admin"}

CATEGORIES = [
    ("Reklam satış geliri", "gelir", "degisken"), ("Diğer gelirler", "gelir", "degisken"),
    ("Yakıt", "direkt", "degisken"), ("Bakım-onarım", "direkt", "degisken"), ("Batarya / şarj", "direkt", "degisken"),
    ("Mobil internet", "direkt", "sabit"), ("Saha sarf malzemesi", "direkt", "degisken"), ("Satış komisyonu", "direkt", "degisken"),
    ("Kira", "faaliyet", "sabit"), ("Muhasebe ve hukuk", "faaliyet", "sabit"), ("Yazılım ve abonelik", "faaliyet", "sabit"),
    ("Pazarlama", "faaliyet", "sabit"), ("Sigorta", "faaliyet", "sabit"), ("Genel yönetim", "faaliyet", "sabit"),
    ("Kredi faizi ve banka masrafı", "finansman", "sabit"), ("Kurumlar vergisi", "vergi", "sabit"),
    ("Müşteri tahsilatı", "tahsilat", "sabit"), ("Tedarikçi ödemesi", "odeme", "sabit"),
    ("Personel ödemeleri (maaş/avans)", "odeme", "sabit"), ("SGK ve vergi ödemeleri", "odeme", "sabit"),
    ("Ekipman alımı", "yatirim", "sabit"), ("Sermaye girişi", "sermaye", "sabit"),
    ("Kredi kullanımı / geri ödeme", "sermaye", "sabit"), ("Hesaplar arası virman", "sermaye", "sabit"),
]


def seed_config(conn) -> None:
    if conn.execute("SELECT count(*) FROM categories").fetchone()[0]:
        return
    for name, kind, beh in CATEGORIES:
        crud.save(conn, "categories", {"name": name, "kind": kind, "behavior": beh}, SYSTEM)
    for name, m in [("Standart bölge", "1"), ("Merkezi iş bölgesi", "1.3"), ("AVM / yoğun yaya bölgesi", "1.2")]:
        crud.save(conn, "regions", {"name": name, "multiplier": m}, SYSTEM)
    bands = {}
    for name, s, e, m, peak in [("Sabah", 8, 12, "0.9", 0), ("Gün içi", 12, 17, "1", 0), ("Akşam yoğun saat", 17, 21, "1.35", 1)]:
        bands[name] = crud.save(conn, "time_bands", {"name": name, "start_hour": s, "end_hour": e, "multiplier": m, "is_peak": peak}, SYSTEM)["id"]
    for name, ut, spot, units, period, qty, band, disc, desc in [
        ("Bronz", "walk", "10", 1, "hafta", "1", None, "0", "1 Walk ünitesi, 10 sn spot, 1 hafta"),
        ("Silver", "walk", "15", 2, "hafta", "2", None, "5", "2 Walk ünitesi, 15 sn spot, 2 hafta"),
        ("Gold", "moto", "15", 2, "ay", "1", None, "8", "2 Moto ünitesi, 15 sn spot, 1 ay"),
        ("Platinum", "moto", "30", 4, "ay", "1", "Akşam yoğun saat", "12", "4 Moto ünitesi, 30 sn spot, akşam yoğun saat, 1 ay"),
    ]:
        crud.save(conn, "packages", {"name": name, "unit_type": ut, "spot_seconds": spot, "units_count": units, "period": period,
                                     "quantity": qty, "band_id": bands.get(band), "discount_pct": disc, "description": desc}, SYSTEM)
    base = dict(fin.SIM_DEFAULTS)
    crud.save(conn, "scenarios", {"name": "Gerçekçi (baz)", "kind": "gercekci", "params": base, "is_base": 1}, SYSTEM)
    for kind, label in [("iyimser", "İyimser"), ("kotumser", "Kötümser")]:
        crud.save(conn, "scenarios", {"name": label, "kind": kind, "params": {k: str(v) for k, v in fin.derive_scenario(base, kind).items()}}, SYSTEM)
    inv = {**base, "moto_units": "7", "moto_staff": "7", "extra_investment": "532180"}
    crud.save(conn, "scenarios", {"name": "Yeni yatırım: +2 Moto", "kind": "yatirim", "params": inv}, SYSTEM)


def _save(conn, entity, payload):
    return crud.save(conn, entity, payload, SYSTEM, is_sample=1)


def seed_sample(conn) -> None:
    """Uygulamanın tüm ekranlarını göstermek için ÖRNEK veri (is_sample=1)."""
    if db.get_setting(conn, "sample_seeded") == "1":
        return
    if sample_count(conn):  # örnekler zaten var (ör. bayrak kaybolmuş bir kopya): tekrar yükleme
        with db.tx(conn):
            conn.execute("INSERT OR REPLACE INTO settings(key, value) VALUES ('sample_seeded', '1')")
        return
    today = db.today()
    start = fin.add_months(fin.month_start(today), -4)
    cat = {r["name"]: r["id"] for r in conn.execute("SELECT id, name FROM categories")}
    br = _save(conn, "branches", {"name": "Merkez (ÖRNEK)", "city": "Örnek şehir", "kind": "merkez"})["id"]

    units = {}
    for i in range(1, 7):
        units[f"W0{i}"] = _save(conn, "units", {"code": f"W0{i}", "name": f"Walk ünitesi {i}", "type": "walk", "branch_id": br,
                                                 "loop_seconds": 120, "start_date": start.isoformat()})["id"]
    for i in range(1, 6):
        units[f"M0{i}"] = _save(conn, "units", {"code": f"M0{i}", "name": f"Moto LED Box {i}", "type": "moto", "branch_id": br,
                                                 "loop_seconds": 120, "start_date": start.isoformat()})["id"]
    # Yatırım varsayımları: Walk ağı toplam 292.000 TL, Moto ağı toplam 1.330.450 TL (planlama varsayımı)
    for i in range(1, 7):
        u = units[f"W0{i}"]
        for c, desc, amt in [("led", "Taşınabilir LED ekran", 32000), ("batarya", "Batarya seti", 9000),
                             ("baglanti", "Medya oynatıcı ve bağlantı", 4000), ("montaj", "Taşıma aparatı ve montaj", 7000 if i == 1 else 3000)]:
            _save(conn, "assets", {"unit_id": u, "category": c, "description": desc, "amount": amt, "purchase_date": start.isoformat(),
                                   "life_months": 36, "salvage": D(amt) * D("0.1")})
    for i in range(1, 6):
        u = units[f"M0{i}"]
        for c, desc, amt in [("motosiklet", "Motosiklet", 165000), ("led", "LED Box ekran", 70000), ("batarya", "Batarya ve invertör", 18000),
                             ("baglanti", "Medya oynatıcı ve bağlantı", 6000), ("montaj", "Box montajı", 7450 if i == 1 else 7000)]:
            _save(conn, "assets", {"unit_id": u, "category": c, "description": desc, "amount": amt, "purchase_date": start.isoformat(),
                                   "life_months": 36, "salvage": D(amt) * D("0.1")})

    kasa = _save(conn, "accounts", {"name": "Merkez kasa (ÖRNEK)", "kind": "kasa", "currency": "TRY", "opening_balance": 150000, "opening_date": start.isoformat()})["id"]
    bank = _save(conn, "accounts", {"name": "Banka TL (ÖRNEK)", "kind": "banka", "currency": "TRY", "opening_balance": 450000, "opening_date": start.isoformat()})["id"]
    _save(conn, "accounts", {"name": "Banka USD (ÖRNEK)", "kind": "banka", "currency": "USD", "opening_balance": 2000, "opening_date": start.isoformat()})

    emps = []
    for i in range(1, 7):
        hourly = i == 6
        emps.append(_save(conn, "employees", {
            "code": f"P-W0{i}", "full_name": f"Walk saha personeli {i} (ÖRNEK)", "title": "Yürüyen reklam personeli", "branch_id": br,
            "unit_id": units[f"W0{i}"], "cost_class": "direkt", "wage_model": "saatlik" if hourly else "aylik",
            "monthly_salary": 0 if hourly else 28000, "hourly_rate": 150 if hourly else 0, "meal_daily": 250, "transport_daily": 150,
            "start_date": start.isoformat()}))
    for i in range(1, 6):
        emps.append(_save(conn, "employees", {
            "code": f"P-M0{i}", "full_name": f"Moto sürücü {i} (ÖRNEK)", "title": "Motosikletli reklam sürücüsü", "branch_id": br,
            "unit_id": units[f"M0{i}"], "cost_class": "direkt", "wage_model": "aylik", "monthly_salary": 32000,
            "meal_daily": 250, "transport_daily": 150, "start_date": start.isoformat()}))
    emps.append(_save(conn, "employees", {
        "code": "P-OF01", "full_name": "Operasyon sorumlusu (ÖRNEK)", "title": "Operasyon / satış", "branch_id": br,
        "cost_class": "faaliyet", "wage_model": "aylik", "monthly_salary": 45000, "meal_daily": 250, "transport_daily": 150,
        "start_date": start.isoformat()}))

    custs = []
    for name, seg, disc, contact in [("Örnek Kurumsal Perakende A.Ş.", "kurumsal", "10", "Satın alma birimi"),
                                     ("Örnek Kafe Zinciri Ltd.", "kobi", "0", "İşletme sahibi"),
                                     ("Örnek Reklam Ajansı", "ajans", "5", "Medya planlama"),
                                     ("Örnek Eğitim Kurumu", "kobi", "0", "Pazarlama sorumlusu"),
                                     ("Örnek Otomotiv Bayi", "kurumsal", "8", "Bayi müdürü")]:
        custs.append(_save(conn, "customers", {"name": name, "segment": seg, "special_discount_pct": disc, "contact": contact,
                                               "payment_terms_days": 30, "tax_office": "Örnek VD", "tax_no": "0000000000"})["id"])

    band_peak = conn.execute("SELECT id FROM time_bands WHERE is_peak = 1").fetchone()["id"]
    region_cbd = conn.execute("SELECT id FROM regions WHERE name = 'Merkezi iş bölgesi'").fetchone()["id"]
    cap = _save(conn, "transactions", {"date": start.isoformat(), "account_id": bank, "category_id": cat["Sermaye girişi"], "direction": "giris",
                                       "amount": 2300000, "description": "Ortak sermaye girişi (örnek)"})
    _save(conn, "transactions", {"date": start.isoformat(), "account_id": bank, "category_id": cat["Ekipman alımı"], "direction": "cikis",
                                 "amount": 1622450, "description": "Walk + Moto ağı ekipman alımı (KDV hariç, örnek)"})
    walk_codes = [f"W0{i}" for i in range(1, 7)]
    moto_codes = [f"M0{i}" for i in range(1, 6)]
    month_list = list(fin.iter_months(start, fin.add_months(today, 1)))
    camp_ids, n = [], 0
    for mi, (ms, me) in enumerate(month_list):
        for ut, codes in (("walk", walk_codes), ("moto", moto_codes)):
            for j, spot in enumerate(("15", "15", "20")):
                n += 1
                if ms > fin.month_start(today) and j > 1:
                    continue  # gelecek ay için yalnızca 2 onaylı kampanya
                status = "tamamlandi" if me < today else ("aktif" if ms <= today else "onaylandi")
                band = band_peak if (j == 2 and ut == "moto") else None
                c = _save(conn, "campaigns", {
                    "customer_id": custs[(n + j) % len(custs)], "name": f"{'Walk' if ut == 'walk' else 'Moto'} yayını {ms.strftime('%m/%Y')} #{j + 1}",
                    "status": status, "unit_type": ut, "spot_seconds": spot, "period": "ay", "quantity": "1", "units_count": len(codes),
                    "region_id": region_cbd if j == 0 else None, "band_id": band, "start_date": ms.isoformat(), "end_date": me.isoformat(),
                    "discount_pct": "0"})
                camp_ids.append(c)
                sh, eh = (17, 21) if band else (10, 18)
                for code in codes:
                    _save(conn, "bookings", {"campaign_id": c["id"], "unit_id": units[code], "start_date": ms.isoformat(),
                                             "end_date": me.isoformat(), "start_hour": sh, "end_hour": eh, "spot_seconds": int(spot)})
    nxt = fin.add_months(fin.month_start(today), 1)
    t = _save(conn, "campaigns", {"customer_id": custs[1], "name": "Hafta sonu kampanyası (teklif)", "status": "teklif", "unit_type": "walk",
                                  "spot_seconds": "10", "period": "gun", "quantity": "3", "units_count": 1, "start_date": (nxt + timedelta(days=4)).isoformat(),
                                  "end_date": (nxt + timedelta(days=6)).isoformat(), "discount_pct": "35",
                                  "notes": "Yüksek indirim nedeniyle zarar uyarısı örneği"})
    _save(conn, "bookings", {"campaign_id": t["id"], "unit_id": units["W06"], "start_date": t["start_date"], "end_date": t["end_date"],
                             "start_hour": 12, "end_hour": 17, "spot_seconds": 10})

    for k, c in enumerate(camp_ids):
        d = fin.date.fromisoformat(c["start_date"])
        if d > today:
            continue
        inv = _save(conn, "invoices", {"number": f"ORN-{d.year}-{k + 1:04d}", "customer_id": c["customer_id"], "campaign_id": c["id"],
                                       "date": d.isoformat(), "due_date": (d + timedelta(days=30)).isoformat(), "net_amount": c["net_price"],
                                       "kdv_rate": 20, "installments": 3 if k % 7 == 0 else 1})
        gross = services.invoice_gross(inv)
        days_old = (today - d).days
        if c["status"] == "tamamlandi" and k % 5 != 2 and days_old > 45:
            services.record_invoice_payment(conn, inv["id"], {"kind": "tam", "date": min(today, d + timedelta(days=28)).isoformat(), "account_id": bank}, SYSTEM)
        elif c["status"] == "tamamlandi":
            services.record_invoice_payment(conn, inv["id"], {"amount": str((gross * D("0.5")).quantize(D("0.01"))), "kind": "kismi",
                                                               "date": min(today, d + timedelta(days=15)).isoformat(), "account_id": bank}, SYSTEM)
        else:
            services.record_invoice_payment(conn, inv["id"], {"amount": str((gross * D("0.3")).quantize(D("0.01"))), "kind": "kapora",
                                                               "date": d.isoformat(), "account_id": bank}, SYSTEM)

    for ms, me in fin.iter_months(start, today):
        dd = lambda day: min(ms.replace(day=min(day, me.day)), today).isoformat()
        for cname, amount, kdv, acc, desc, day, unit in [
            ("Yakıt", 30000, 20, bank, "Moto yakıt kartı yüklemesi", 3, None), ("Mobil internet", 4950, 20, bank, "11 ünite mobil hat", 10, None),
            ("Batarya / şarj", 8100, 20, kasa, "Şarj ve batarya gideri", 12, None), ("Kira", 20000, 20, bank, "Ofis / depo kirası", 1, None),
            ("Muhasebe ve hukuk", 6000, 20, bank, "Mali müşavirlik", 15, None), ("Yazılım ve abonelik", 3500, 20, bank, "Yayın yönetim yazılımı", 5, None),
            ("Bakım-onarım", 6500, 20, kasa, "M02 periyodik bakım", 18, units["M02"]), ("Bakım-onarım", 1800, 20, kasa, "W03 aparat onarımı", 20, units["W03"]),
            ("Pazarlama", 7500, 20, bank, "Dijital pazarlama", 8, None), ("Kredi faizi ve banka masrafı", 650, 0, bank, "Banka masrafları", 28, None),
        ]:
            if fin.date.fromisoformat(dd(day)) < ms:
                continue
            _save(conn, "transactions", {"date": dd(day), "account_id": acc, "category_id": cat[cname], "direction": "cikis",
                                         "amount": amount, "kdv_rate": kdv, "description": desc, "unit_id": unit, "branch_id": br})
        period = ms.strftime("%Y-%m")
        if me < today:
            for e in emps:
                r = services.employee_month(conn, conn.execute("SELECT * FROM employees WHERE id = ?", (e["id"],)).fetchone(), period)
                net_approx = (D(r["gross"]) * D("0.71")).quantize(D("0.01"))  # yaklaşık net ödeme (örnek)
                _save(conn, "payroll_items", {"employee_id": e["id"], "period": period, "kind": "maas", "amount": net_approx,
                                              "date": fin.add_months(ms, 1).replace(day=5).isoformat(), "account_id": bank,
                                              "note": "Örnek net maaş ödemesi"})
            sgk = sum((D(services.employee_month(conn, conn.execute("SELECT * FROM employees WHERE id = ?", (e["id"],)).fetchone(), period)["gross"]) for e in emps), D(0))
            pay_date = fin.add_months(ms, 1).replace(day=26)
            if pay_date <= today:
                _save(conn, "transactions", {"date": pay_date.isoformat(), "account_id": bank, "category_id": cat["SGK ve vergi ödemeleri"],
                                             "direction": "cikis", "amount": (sgk * D("0.5")).quantize(D("0.01")),
                                             "description": f"SGK + muhtasar {period} (örnek)", "branch_id": br})
    _save(conn, "payroll_items", {"employee_id": emps[0]["id"], "period": today.strftime("%Y-%m"), "kind": "prim", "amount": 2500,
                                  "date": today.isoformat(), "note": "Satış hedefi primi"})
    _save(conn, "payroll_items", {"employee_id": emps[7]["id"], "period": today.strftime("%Y-%m"), "kind": "avans", "amount": 5000,
                                  "date": today.isoformat(), "account_id": kasa})

    # PiXeL FIELD'dan gelmiş gibi doğrulanmış çalışma kayıtları + manuel kayıt
    d = fin.month_start(today)
    k = 0
    while d <= today:
        if d.weekday() < 6:
            for e, code in [(emps[5], "W06"), (emps[6], "M01")]:
                k += 1
                _save(conn, "work_logs", {"employee_id": e["id"], "date": d.isoformat(), "hours": 8, "overtime_hours": 1 if d.weekday() == 4 else 0,
                                          "unit_id": units[code], "source": "field", "external_id": f"FIELD-ORN-{k:05d}", "verified": 1})
        d += timedelta(days=1)

    _save(conn, "payables", {"supplier": "Örnek Moto Servis", "description": "Lastik ve fren bakımı", "category_id": cat["Bakım-onarım"],
                             "date": today.isoformat(), "due_date": (today + timedelta(days=12)).isoformat(), "net_amount": 14500,
                             "kdv_rate": 20, "unit_id": units["M04"]})
    _save(conn, "payables", {"supplier": "Örnek Sigorta", "description": "Ünite sigortası (yıllık)", "category_id": cat["Sigorta"],
                             "date": (today - timedelta(days=20)).isoformat(), "due_date": (today - timedelta(days=3)).isoformat(),
                             "net_amount": 18000, "kdv_rate": 0})
    _save(conn, "payables", {"supplier": "Örnek LED Tedarikçisi", "description": "Yedek LED modül", "category_id": cat["Bakım-onarım"],
                             "date": today.isoformat(), "due_date": (today + timedelta(days=40)).isoformat(), "net_amount": 600,
                             "kdv_rate": 20, "currency": "USD"})
    for name, cname, amount, day in [("Ofis / depo kirası", "Kira", 24000, 1), ("Mobil hatlar", "Mobil internet", 5940, 10),
                                     ("Mali müşavirlik", "Muhasebe ve hukuk", 7200, 15)]:
        _save(conn, "recurring", {"name": name, "category_id": cat[cname], "amount": amount, "day_of_month": day})
    period = today.strftime("%Y-%m")
    for cname, amount in [("Reklam satış geliri", 750000), ("Yakıt", 30000), ("Bakım-onarım", 12000), ("Mobil internet", 4950),
                          ("Batarya / şarj", 8100), ("Kira", 20000), ("Pazarlama", 10000), ("Muhasebe ve hukuk", 6000)]:
        _save(conn, "budgets", {"period": period, "category_id": cat[cname], "amount": amount})
    conn.execute("INSERT OR REPLACE INTO settings(key, value) VALUES ('sample_seeded', '1')")
    conn.commit()


SAMPLE_TABLES = ["work_logs", "payroll_items", "bookings", "invoice_payments", "payable_payments", "transactions", "invoices",
                 "payables", "campaigns", "budgets", "recurring", "employees", "assets", "customers", "units", "accounts", "branches"]


def sample_count(conn) -> int:
    """Veritabanında kalan ÖRNEK kayıt sayısı (arayüzdeki örnek veri göstergeleri için)."""
    return sum(conn.execute(f"SELECT count(*) FROM {t} WHERE is_sample = 1").fetchone()[0] for t in SAMPLE_TABLES)


def delete_sample(conn, user) -> dict:
    """Tüm ÖRNEK kayıtları siler; gerçek kayıtlara dokunmaz."""
    import sqlite3

    from fastapi import HTTPException

    counts = {}
    try:
        _delete_sample(conn, user, counts)
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Örnek kayıtlara bağlı gerçek kayıtlar var (ör. örnek hesaba girilmiş gerçek hareket). Önce onları taşıyın.")
    return counts


def _delete_sample(conn, user, counts):
    with db.tx(conn):
        for t in SAMPLE_TABLES:
            if t == "invoices":
                conn.execute("DELETE FROM invoice_installments WHERE invoice_id IN (SELECT id FROM invoices WHERE is_sample = 1)")
            counts[t] = conn.execute(f"DELETE FROM {t} WHERE is_sample = 1").rowcount
        conn.execute("INSERT OR REPLACE INTO settings(key, value) VALUES ('sample_seeded', '1')")
        db.audit(conn, user, "delete_sample_data", None, None, None, counts)


def ensure_admin(conn) -> str | None:
    """İlk çalıştırmada yönetici oluşturur. Şifre PIXEL_ADMIN_PASSWORD'dan alınır veya rastgele üretilir."""
    import os
    import secrets

    from . import security

    if conn.execute("SELECT count(*) FROM users").fetchone()[0]:
        return None
    pw = os.environ.get("PIXEL_ADMIN_PASSWORD") or ("Px" + secrets.token_urlsafe(12) + "9a")
    with db.tx(conn):
        security.create_user(conn, "admin", pw, "admin", "Sistem Yöneticisi", must_change=not os.environ.get("PIXEL_ADMIN_PASSWORD"))
        db.audit(conn, None, "create_admin", "users")
    if not os.environ.get("PIXEL_ADMIN_PASSWORD"):
        path = db.data_dir() / "ILK_YONETICI_SIFRESI.txt"
        path.write_text(f"Kullanıcı: admin\nGeçici şifre: {pw}\nİlk girişte değiştirin ve bu dosyayı silin.\n", encoding="utf-8")
        os.chmod(path, 0o600)
        print(f"[PiXeL FINANCE] İlk yönetici oluşturuldu. Geçici şifre: {path}")
    return pw
