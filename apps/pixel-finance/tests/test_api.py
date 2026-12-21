"""API, güvenlik ve iş kuralları entegrasyon testleri (geçici veritabanı ile)."""
from decimal import Decimal as Dec

import pytest
from fastapi.testclient import TestClient

H = {"X-PiXeL": "1"}
PW = "Test2026Secure"


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    import os

    d = tmp_path_factory.mktemp("pxdata")
    os.environ.update(PIXEL_DATA_DIR=str(d), PIXEL_ADMIN_PASSWORD=PW, PIXEL_AUTO_BACKUP="0", PIXEL_AUTO_FX="0", PIXEL_SAMPLE_DATA="1")
    os.environ.pop("PIXEL_DB", None)
    from app.main import app

    with TestClient(app) as c:
        r = c.post("/api/auth/login", json={"username": "admin", "password": PW}, headers=H)
        assert r.status_code == 200
        yield c


def ok(r, code=200):
    assert r.status_code == code, r.text
    return r.json()


def test_requires_login(client):
    from app.main import app

    with TestClient(app) as anon:
        assert anon.get("/api/dashboard").status_code == 401
        assert anon.post("/api/auth/login", json={"username": "admin", "password": "yanlis"}, headers=H).status_code == 401


def test_csrf_header_required(client):
    assert client.post("/api/e/customers", json={"name": "X"}).status_code == 403


def test_dashboard_and_reports(client):
    d = ok(client.get("/api/dashboard"))
    assert set(d["periods"]) == {"gunluk", "haftalik", "aylik", "yillik"}
    p = d["month_pnl"]
    assert Dec(p["gross_profit"]) == Dec(p["revenue"]) - Dec(p["direct_costs"])
    assert Dec(p["net_profit"]) == Dec(p["profit_before_tax"]) - Dec(p["tax"])
    for url in ("/api/investment", "/api/payroll", "/api/employee-profit", "/api/customer-profit", "/api/forecast",
                "/api/calendar", "/api/budget", "/api/capacity", "/api/pricing/tariff?unit_type=moto", "/api/series"):
        ok(client.get(url))


def test_crud_validation_and_audit(client):
    c = ok(client.post("/api/e/customers", json={"name": "Test Müşteri A.Ş.", "segment": "kurumsal", "special_discount_pct": "10"}, headers=H))
    assert c["is_sample"] == 0
    assert client.post("/api/e/customers", json={"name": "Test Müşteri A.Ş."}, headers=H).status_code == 409
    assert client.post("/api/e/customers", json={"segment": "kobi"}, headers=H).status_code == 422
    assert client.post("/api/e/accounts", json={"name": "N", "kind": "kasa", "opening_balance": "abc", "opening_date": "2026-01-01"}, headers=H).status_code == 422
    ok(client.put(f"/api/e/customers/{c['id']}", json={"phone": "0212"}, headers=H))
    log = ok(client.get(f"/api/audit?entity=customers&entity_id={c['id']}"))
    assert [x["action"] for x in log][:2] == ["update", "create"]


def test_transaction_direction_rules(client):
    cats = {x["label"]: x["id"] for x in ok(client.get("/api/options/categories"))}
    acc = ok(client.post("/api/e/accounts", json={"name": "Test Banka", "kind": "banka", "currency": "TRY", "opening_balance": "1000", "opening_date": "2026-01-01"}, headers=H))
    bad = client.post("/api/e/transactions", json={"date": "2026-12-01", "account_id": acc["id"], "category_id": cats["Kira"], "direction": "giris", "amount": "100"}, headers=H)
    assert bad.status_code == 422
    ok(client.post("/api/e/transactions", json={"date": "2026-12-01", "account_id": acc["id"], "category_id": cats["Kira"], "direction": "cikis", "amount": "120", "kdv_rate": "20"}, headers=H))
    bal = next(r for r in ok(client.get("/api/balances"))["rows"] if r["id"] == acc["id"])
    assert Dec(bal["balance"]) == Dec("880")


def test_campaign_pricing_booking_capacity(client):
    cust = ok(client.post("/api/e/customers", json={"name": "Kapasite Test Ltd."}, headers=H))
    units = [u for u in ok(client.get("/api/options/units")) if u["type"] == "walk"]
    camp = ok(client.post("/api/e/campaigns", json={"customer_id": cust["id"], "name": "Test kampanya", "status": "onaylandi", "unit_type": "walk",
                                                     "spot_seconds": "30", "period": "gun", "quantity": "2", "units_count": 1,
                                                     "start_date": "2030-01-01", "end_date": "2030-01-02", "discount_pct": "0"}, headers=H))
    assert Dec(camp["net_price"]) > 0 and camp["full_cost"] is not None
    u = units[0]["id"]
    bk = {"campaign_id": camp["id"], "unit_id": u, "start_date": "2030-01-01", "end_date": "2030-01-02", "start_hour": 10, "end_hour": 18, "spot_seconds": 30}
    ok(client.post("/api/e/bookings", json=bk, headers=H))
    # Çifte rezervasyon
    r = client.post("/api/e/bookings", json={**bk, "start_hour": 12, "end_hour": 14}, headers=H)
    assert r.status_code == 409 and "Çifte" in r.json()["detail"]
    # Kapasite: 120 sn döngüye 30 + 30 + 30 + 30 sığar, beşinci 30 sn aşar
    for i in range(3):
        other = ok(client.post("/api/e/campaigns", json={"customer_id": cust["id"], "name": f"Dolgu {i}", "status": "onaylandi", "unit_type": "walk",
                                                          "spot_seconds": "30", "period": "gun", "quantity": "1", "units_count": 1,
                                                          "start_date": "2030-01-01", "end_date": "2030-01-02"}, headers=H))
        ok(client.post("/api/e/bookings", json={**bk, "campaign_id": other["id"]}, headers=H))
    last = ok(client.post("/api/e/campaigns", json={"customer_id": cust["id"], "name": "Taşan", "status": "teklif", "unit_type": "walk",
                                                     "spot_seconds": "10", "period": "gun", "quantity": "1", "units_count": 1,
                                                     "start_date": "2030-01-01", "end_date": "2030-01-01"}, headers=H))
    r = client.post("/api/e/bookings", json={**bk, "campaign_id": last["id"], "spot_seconds": 10, "end_date": "2030-01-01"}, headers=H)
    assert r.status_code == 409 and "Kapasite aşımı" in r.json()["detail"]
    # Farklı saat diliminde sorun yok
    ok(client.post("/api/e/bookings", json={**bk, "campaign_id": last["id"], "spot_seconds": 10, "start_hour": 18, "end_hour": 20, "end_date": "2030-01-01"}, headers=H))
    # Moto kampanyası Walk ünitesine rezerve edilemez
    moto = ok(client.post("/api/e/campaigns", json={"customer_id": cust["id"], "name": "Moto", "unit_type": "moto", "spot_seconds": "10",
                                                     "period": "gun", "quantity": "1", "units_count": 1, "start_date": "2030-02-01", "end_date": "2030-02-01"}, headers=H))
    assert client.post("/api/e/bookings", json={**bk, "campaign_id": moto["id"], "start_date": "2030-02-01", "end_date": "2030-02-01"}, headers=H).status_code == 409


def test_discount_recalculates_and_warns(client):
    base = ok(client.post("/api/pricing/quote", json={"unit_type": "moto", "spot_seconds": "15", "period": "ay", "quantity": 1, "units_count": 2}, headers=H))
    disc = ok(client.post("/api/pricing/quote", json={"unit_type": "moto", "spot_seconds": "15", "period": "ay", "quantity": 1, "units_count": 2, "discount_pct": 90}, headers=H))
    assert Dec(disc["net_price"]) == (Dec(base["net_price"]) * Dec("0.1")).quantize(Dec("0.01"))
    assert Dec(disc["profit"]) < Dec(base["profit"])
    assert disc["warnings"] and disc["warnings"][0]["level"] in ("critical", "serious")
    assert client.post("/api/pricing/quote", json={"unit_type": "walk", "spot_seconds": "7", "period": "ay"}, headers=H).status_code == 422


def test_invoice_installments_payments_and_receivables(client):
    cust = ok(client.post("/api/e/customers", json={"name": "Fatura Test A.Ş."}, headers=H))
    acc = ok(client.get("/api/options/accounts"))[0]["id"]
    inv = ok(client.post("/api/e/invoices", json={"number": "T-0001", "customer_id": cust["id"], "date": "2026-11-01", "due_date": "2026-11-15",
                                                  "net_amount": "1000", "kdv_rate": "20", "installments": 3}, headers=H))
    det = ok(client.get(f"/api/invoices/{inv['id']}"))
    assert Dec(det["gross"]) == Dec("1200.00")
    assert [Dec(i["amount"]) for i in det["installment_plan"]] == [Dec("400.00")] * 3
    ok(client.post(f"/api/invoices/{inv['id']}/payments", json={"amount": "500", "kind": "kapora", "account_id": acc, "date": "2026-11-02"}, headers=H))
    assert client.post(f"/api/invoices/{inv['id']}/payments", json={"amount": "800", "kind": "kismi", "account_id": acc}, headers=H).status_code == 422
    det = ok(client.get(f"/api/invoices/{inv['id']}"))
    assert Dec(det["remaining"]) == Dec("700.00") and det["status"] == "kismi"
    assert Dec(det["installment_plan"][1]["remaining"]) == Dec("300.00")
    ok(client.post(f"/api/invoices/{inv['id']}/payments", json={"kind": "tam", "account_id": acc}, headers=H))
    assert ok(client.get(f"/api/invoices/{inv['id']}"))["status"] == "odendi"
    # Tahsilat hareketi gelir tablosuna girmez; fatura KDV hariç gelirdir
    p = ok(client.get("/api/pnl?start=2026-11-01&end=2026-11-30"))
    assert any(l["name"] == "Reklam satış geliri" for l in p["lines"])
    # Tahsilata bağlı hareket doğrudan silinemez
    tx = [t for t in ok(client.get("/api/e/transactions")) if t["description"] and "T-0001" in t["description"]]
    assert tx and client.delete(f"/api/e/transactions/{tx[0]['id']}", headers=H).status_code == 409


def test_payable_payment(client):
    cats = {x["label"]: x["id"] for x in ok(client.get("/api/options/categories"))}
    acc = ok(client.get("/api/options/accounts"))[0]["id"]
    p = ok(client.post("/api/e/payables", json={"supplier": "Servis", "description": "Bakım", "category_id": cats["Bakım-onarım"], "date": "2026-12-01",
                                                "due_date": "2026-12-20", "net_amount": "1000", "kdv_rate": "20"}, headers=H))
    ok(client.post(f"/api/payables/{p['id']}/payments", json={"amount": "200", "account_id": acc}, headers=H))
    assert Dec(ok(client.get(f"/api/payables/{p['id']}"))["remaining"]) == Dec("1000.00")
    bad = client.post("/api/e/payables", json={"supplier": "X", "description": "Y", "category_id": cats["Müşteri tahsilatı"], "date": "2026-12-01",
                                               "due_date": "2026-12-01", "net_amount": "1"}, headers=H)
    assert bad.status_code == 422


def test_roles_and_users(client):
    ok(client.post("/api/users", json={"username": "izleyici1", "password": "Izleyici2026x", "role": "izleyici"}, headers=H))
    from app.main import app

    with TestClient(app) as v:
        ok(v.post("/api/auth/login", json={"username": "izleyici1", "password": "Izleyici2026x"}, headers=H))
        assert v.get("/api/dashboard").status_code == 403  # önce şifre değişmeli
        ok(v.post("/api/auth/change-password", json={"current": "Izleyici2026x", "new": "YeniSifre2026z"}, headers=H))
        assert v.get("/api/dashboard").status_code == 200
        assert v.post("/api/e/customers", json={"name": "Yetkisiz"}, headers=H).status_code == 403
        assert v.get("/api/users").status_code == 403
        assert v.post("/api/backups", headers=H).status_code == 403
    assert client.post("/api/users", json={"username": "zayif", "password": "123", "role": "finans"}, headers=H).status_code == 400


def test_login_lockout(client):
    from app.main import app

    with TestClient(app) as a:
        ok(a.post("/api/auth/login", json={"username": "admin", "password": PW}, headers=H))
        ok(a.post("/api/users", json={"username": "kilit", "password": "Kilit2026abc", "role": "finans"}, headers=H))
    with TestClient(app) as c:
        for _ in range(5):
            assert c.post("/api/auth/login", json={"username": "kilit", "password": "yanlis"}, headers=H).status_code == 401
        assert c.post("/api/auth/login", json={"username": "kilit", "password": "Kilit2026abc"}, headers=H).status_code == 429


def test_field_api(client):
    key = ok(client.post("/api/api-keys", json={"name": "FIELD test"}, headers=H))["key"]
    assert client.post("/api/v1/field/work-logs", json={"records": []}).status_code == 401
    hk = {"X-API-Key": key}
    ok(client.get("/api/v1/field/health", headers=hk))
    rec = {"external_id": "T-FIELD-1", "employee_code": "P-W01", "unit_code": "W01", "date": "2026-12-01", "hours": 8, "overtime_hours": 1, "verified": True}
    r = ok(client.post("/api/v1/field/work-logs", json={"records": [rec, {**rec, "external_id": "T-FIELD-2", "verified": False},
                                                                    {**rec, "external_id": "T-FIELD-3", "employee_code": "YOK"}]}, headers=hk))
    assert r["created"] == 1 and len(r["errors"]) == 2
    r = ok(client.post("/api/v1/field/work-logs", json={"records": [{**rec, "hours": 7}]}, headers=hk))
    assert r["updated"] == 1 and r["created"] == 0
    logs = ok(client.get("/api/e/work_logs"))
    assert [l["hours"] for l in logs if l["external_id"] == "T-FIELD-1"] == ["7"]


def test_simulation_endpoints(client):
    r = ok(client.post("/api/simulate", json={"params": {"walk_units": 8}}, headers=H))
    assert Dec(r["revenue_walk"]) > 0
    cmp = ok(client.post("/api/simulate/compare", json={"a": {}, "b": {"moto_units": 7}}, headers=H))
    assert cmp["rows"][0]["key"] == "revenue" and Dec(cmp["rows"][0]["diff"]) > 0
    assert client.post("/api/simulate", json={"params": {"loop_seconds": 0}}, headers=H).status_code == 422


def test_exports(client):
    r = client.get("/api/export.xlsx")
    assert r.status_code == 200 and r.content[:2] == b"PK"
    camp = ok(client.get("/api/e/campaigns"))[0]
    pdf = client.get(f"/api/campaigns/{camp['id']}/quote.pdf")
    assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF"


def test_quote_pdf_brand_and_editable_contact(client):
    """Teklif PDF'i kurumsal yazı tipini gömer; geçerlilik ve iletişim Ayarlar'dan değişir."""
    st = ok(client.put("/api/settings", json={"quote_validity": "5 iş günü", "contact_email": "teklif@ornek.test"}, headers=H))
    assert st["quote_validity"] == "5 iş günü" and st["contact_web"] == "www.pixelxnetwork.com"
    camp = ok(client.get("/api/e/campaigns"))[0]
    raw = client.get(f"/api/campaigns/{camp['id']}/quote.pdf").content
    assert raw[:4] == b"%PDF" and b"Poppins-Bold" in raw and b"Poppins-Regular" in raw
    ok(client.put("/api/settings", json={"quote_validity": "3 iş günü", "contact_email": "sales@pixelxnetwork.com"}, headers=H))


def test_sample_toggle_and_delete_and_backup_restore(client):
    before = len(ok(client.get("/api/e/customers")))
    ok(client.put("/api/settings", json={"include_sample": "0"}, headers=H))
    real_only = ok(client.get("/api/e/customers"))
    assert all(c["is_sample"] == 0 for c in real_only) and len(real_only) < before
    ok(client.put("/api/settings", json={"include_sample": "1"}, headers=H))
    b = ok(client.post("/api/backups", headers=H))["name"]
    assert any(x["name"] == b for x in ok(client.get("/api/backups")))
    # Örnek veriye bağlı gerçek kayıt yoksa silinir; bu testte gerçek kayıtlar örnek ünitelere bağlı olduğundan 409 da kabul edilir
    r = client.post("/api/sample/delete", headers=H)
    assert r.status_code in (200, 409)
    ok(client.post(f"/api/backups/{b}/restore", headers=H))
    assert len(ok(client.get("/api/e/customers"))) == before
    assert client.post("/api/backups/../../etc/passwd/restore", headers=H).status_code in (404, 422)


def test_settings_validation(client):
    assert client.put("/api/settings", json={"usd_try": "0"}, headers=H).status_code == 422
    assert client.put("/api/settings", json={"bilinmeyen": "1"}, headers=H).status_code == 422
    s = ok(client.put("/api/settings", json={"usd_try": "35.10"}, headers=H))
    assert s["usd_try"] == "35.10"


TCMB_XML = """<?xml version="1.0" encoding="UTF-8"?>
<Tarih_Date Tarih="19.12.2026" Date="12/19/2026" Bulten_No="2026/240">
  <Currency CrossOrder="0" Kod="USD" CurrencyCode="USD"><Unit>1</Unit><Isim>ABD DOLARI</Isim>
    <ForexBuying>42.5012</ForexBuying><ForexSelling>42.5778</ForexSelling></Currency>
  <Currency CrossOrder="9" Kod="JPY" CurrencyCode="JPY"><Unit>100</Unit><ForexSelling>27.1000</ForexSelling></Currency>
</Tarih_Date>""".encode()


def test_tcmb_parse_and_update(client, monkeypatch):
    from app import fx
    rate, day = fx.parse_tcmb(TCMB_XML)
    assert str(rate) == "42.5778" and day == "2026-12-19"
    assert str(fx.parse_tcmb(TCMB_XML, "JPY")[0]) == "0.2710"  # 100 birim üzerinden bölünür
    monkeypatch.setattr(fx, "fetch_tcmb", lambda timeout=10: fx.parse_tcmb(TCMB_XML))
    monkeypatch.setattr(fx.update_usd, "__defaults__", (None, None, fx.fetch_tcmb))
    st = ok(client.post("/api/fx/update", headers=H))
    assert st["usd_try"] == "42.5778" and st["usd_try_date"] == "2026-12-19" and st["usd_try_source"] == "TCMB döviz satış"

    def boom(timeout=10):
        raise fx.FxError("TCMB'ye bağlanılamadı")
    monkeypatch.setattr(fx.update_usd, "__defaults__", (None, None, boom))
    r = client.post("/api/fx/update", headers=H)
    assert r.status_code == 502 and "TCMB" in r.json()["detail"]
    assert ok(client.get("/api/meta"))["settings"]["usd_try"] == "42.5778"  # hata halinde kur korunur
    st = ok(client.put("/api/settings", json={"usd_try": "43.10"}, headers=H))
    assert st["usd_try_source"] == "Elle girildi"


def test_catalog_seeded_from_documents(client):
    items = ok(client.get("/api/e/catalog_items"))
    by = {i["name"]: i for i in items}
    assert len(items) >= 40
    assert Dec(by["Indoor P1.86 GOB LED Poster 192×64"]["price"]) == Dec("2300.00") and by["Indoor P1.86 GOB LED Poster 192×64"]["currency"] == "USD"
    assert Dec(by["Outdoor P3 A Duba LED Poster 96×64"]["price"]) == Dec("1560.00")
    assert Dec(by["Kiralık LED Poster · Katlanabilir / birleştirilebilir (P1.86 GOB)"]["price"]) == Dec("12000.00")
    assert Dec(by["Sosyal medya Paket D"]["price"]) == Dec("67500.00")
    assert Dec(by["Kurumsal e-ticaret web sitesi"]["price"]) == Dec("60000.00")
    assert all(i["is_sample"] == 0 for i in items)  # gerçek fiyatlar; örnek veri silinince kaybolmaz


def test_catalog_quote_rental_sale_agency_to_invoice(client):
    from datetime import date
    items = {i["name"]: i for i in ok(client.get("/api/e/catalog_items"))}
    cust = ok(client.post("/api/e/customers", json={"name": "Etkinlik Müşterisi A.Ş."}, headers=H))
    ok(client.put("/api/settings", json={"usd_try": "50"}, headers=H))
    rent = items["Kiralık LED Poster · Tekli düz (P1.86 GOB)"]
    sale = items["Outdoor P3 LED Poster 192×64"]
    agency = items["Sosyal medya Paket A"]
    body = {"customer_id": cust["id"], "date": "2026-12-18", "currency": "TRY", "event_start": "2026-12-24", "event_end": "2026-12-26",
            "discount_pct": "10", "lines": [{"item_id": rent["id"], "qty": "2"}, {"item_id": sale["id"], "qty": "1"},
                                            {"item_id": agency["id"], "qty": "1", "discount_pct": "20"}]}
    pv = ok(client.post("/api/quotes/preview", json=body, headers=H))
    # 2 adet × 3 gün × 10.000 = 60.000 ; 1 × 2.000 USD × 50 = 100.000 ; 37.500 × 0,8 = 30.000
    assert Dec(pv["subtotal"]) == Dec("190000.00") and Dec(pv["discount"]) == Dec("19000.00") and Dec(pv["net"]) == Dec("171000.00")
    assert Dec(pv["kdv"]) == Dec("34200.00") and Dec(pv["total"]) == Dec("205200.00") and pv["kind"] == "karma" and pv["days"] == 3
    q = ok(client.post("/api/e/quotes", json=body, headers=H))
    assert q["number"].startswith("TKL-2026-") and Dec(q["total_amount"]) == Dec("205200.00")
    assert q["valid_until"] == "2026-12-23"  # 3 iş günü: Cuma + Pzt, Salı, Çarşamba
    pdf = client.get(f"/api/quotes/{q['id']}/quote.pdf")
    assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF"
    inv = ok(client.post(f"/api/quotes/{q['id']}/invoice", headers=H))
    assert Dec(inv["net_amount"]) == Dec("171000") and Dec(inv["kdv_rate"]) == Dec("20")
    assert client.post(f"/api/quotes/{q['id']}/invoice", headers=H).status_code == 409
    q2 = ok(client.get("/api/e/quotes"))
    assert next(x for x in q2 if x["id"] == q["id"])["status"] == "faturalandi"
    edit = client.put(f"/api/e/quotes/{q['id']}", json={**body, "discount_pct": "0"}, headers=H)
    assert edit.status_code == 409  # faturalanmış teklifin tutarı değişmez
    today = date.today().isoformat()
    pnl = ok(client.get(f"/api/pnl?start={today}&end={today}"))
    names = {ln["name"] for ln in pnl["lines"]}
    assert "LED ekran satış geliri" in names  # en büyük pay (100.000 TL) satış
    bad = client.post("/api/quotes/preview", json={**body, "lines": []}, headers=H)
    assert bad.status_code == 422
