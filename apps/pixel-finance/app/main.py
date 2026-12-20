"""PiXeL FINANCE – FastAPI uygulaması."""
from __future__ import annotations

import json
import os
from contextlib import asynccontextmanager
from datetime import date
from typing import Any

from fastapi import Body, Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from . import __version__, backup, catalog, crud, db, exports, finance as fin, fx, security, seed, services
from .money import D, jsonable
from .schema import ADMIN, CATEGORY_KINDS, ENTITIES, FINANCE, ROLES, SALES, VIEWER

STATIC = db.BASE_DIR / "static"
ANY = security.require(FINANCE, SALES, VIEWER)
FIN = security.require(FINANCE)
ADM = security.require(ADMIN)

SETTING_RULES = {  # anahtar: (izinli roller, tip)
    "company_name": (FIN, "str"), "usd_try": (FIN, "dec"), "display_currency": (ANY, "cur"), "default_kdv": (FIN, "dec"),
    "corporate_tax_pct": (FIN, "dec"), "monthly_hours_divisor": (FIN, "dec"), "hours_per_day": (FIN, "dec"),
    "weekly_days": (FIN, "dec"), "monthly_days": (FIN, "dec"), "base_price_walk_10s_hour": (FIN, "dec"),
    "base_price_moto_10s_hour": (FIN, "dec"), "duration_multipliers": (FIN, "json"), "period_factors": (FIN, "json"),
    "target_margin_pct": (FIN, "dec"), "target_occupancy_pct": (FIN, "dec"), "sales_commission_pct": (FIN, "dec"),
    "include_sample": (FIN, "bool"), "backup_hour": (ADM, "int"), "backup_keep": (ADM, "int"), "payroll_day": (FIN, "int"),
    "quote_validity": (FIN, "str"), "contact_email": (FIN, "str"), "contact_web": (FIN, "str"),
    "contact_instagram": (FIN, "str"), "brand_tagline": (FIN, "str"), "usd_auto_update": (FIN, "bool"),
    "contact_info_email": (FIN, "str"), "quote_payment_terms": (FIN, "str"), "rental_note": (FIN, "str"),
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    conn = db.connect()
    db.create_schema(conn)
    seed.seed_config(conn)
    catalog.seed_catalog(conn)
    seed.ensure_admin(conn)
    if os.environ.get("PIXEL_SAMPLE_DATA", "1") == "1":
        seed.seed_sample(conn)
    app.state.conn = conn
    workers = []
    if os.environ.get("PIXEL_AUTO_BACKUP", "1") == "1":
        workers.append(backup.AutoBackup(conn))
    if os.environ.get("PIXEL_AUTO_FX", "1") == "1":
        workers.append(fx.AutoFx(conn))
    for w in workers:
        w.start()
    yield
    for w in workers:
        w.stop_event.set()
    try:  # kapanışta WAL günlüğünü ana dosyaya yaz: veritabanı tek dosya olarak kopyalanabilir kalsın
        conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    except Exception as exc:  # kapanışı engellememeli
        print(f"[kapanış] {exc}")
    conn.close()


app = FastAPI(title="PiXeL FINANCE API", version=__version__, lifespan=lifespan,
              description="PiXeL Digital Display Network finansal yönetim ve planlama API'si. "
                          "PiXeL FIELD entegrasyonu için /api/v1/field uçlarını X-API-Key ile kullanın.")


@app.middleware("http")
async def security_headers(request: Request, call_next):
    if request.method in ("POST", "PUT", "DELETE", "PATCH") and request.url.path.startswith("/api/") \
            and not request.url.path.startswith("/api/v1/field") and request.headers.get("X-PiXeL") != "1":
        return JSONResponse({"detail": "Geçersiz istek kaynağı (CSRF koruması)"}, status_code=403)
    resp = await call_next(request)
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "no-referrer"
    if not request.url.path.startswith(("/docs", "/redoc")):
        resp.headers["Content-Security-Policy"] = ("default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
                                                   "script-src 'self'; frame-ancestors 'none'")
    if request.url.path.startswith("/api/"):
        resp.headers["Cache-Control"] = "no-store"
    return resp


def J(obj) -> JSONResponse:
    return JSONResponse(jsonable(_dates(obj)))


def _dates(o):
    if isinstance(o, date):
        return o.isoformat()
    if isinstance(o, dict):
        return {k: _dates(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_dates(v) for v in o]
    return o


def C(request: Request):
    return db.local_conn()


def ip(request: Request):
    return request.client.host if request.client else None


def pdate(s: str | None, default: date) -> date:
    try:
        return date.fromisoformat(s) if s else default
    except ValueError:
        raise HTTPException(422, "Tarih YYYY-AA-GG biçiminde olmalı")


def pperiod(s: str | None) -> str:
    s = s or db.today().strftime("%Y-%m")
    try:
        date.fromisoformat(s + "-01")
    except ValueError:
        raise HTTPException(422, "Dönem YYYY-AA biçiminde olmalı")
    return s


# --- Kimlik doğrulama -------------------------------------------------------------------------

@app.post("/api/auth/login")
def login(request: Request, body: dict = Body(...)):
    token, user = security.login(C(request), body.get("username", ""), body.get("password", ""), ip(request))
    resp = J({"username": user["username"], "role": user["role"], "must_change": bool(user["must_change"])})
    resp.set_cookie(security.COOKIE, token, httponly=True, samesite="strict", max_age=security.SESSION_HOURS * 3600,
                    secure=os.environ.get("PIXEL_SECURE_COOKIE", "0") == "1", path="/")
    return resp


@app.post("/api/auth/logout")
def logout(request: Request):
    security.logout(C(request), request.cookies.get(security.COOKIE))
    resp = J({"ok": True})
    resp.delete_cookie(security.COOKIE, path="/")
    return resp


@app.get("/api/auth/me")
def me(user=Depends(security.current_user)):
    return J({**user, "role_label": ROLES.get(user["role"])})


@app.post("/api/auth/change-password")
def change_password(request: Request, body: dict = Body(...), user=Depends(security.current_user)):
    conn = C(request)
    row = conn.execute("SELECT pw_hash FROM users WHERE id = ?", (user["id"],)).fetchone()
    if not security.verify_password(body.get("current", ""), row["pw_hash"]):
        raise HTTPException(400, "Mevcut şifre hatalı")
    security.validate_password_strength(body.get("new", ""))
    with db.tx(conn):
        conn.execute("UPDATE users SET pw_hash = ?, must_change = 0 WHERE id = ?", (security.hash_password(body["new"]), user["id"]))
        conn.execute("DELETE FROM sessions WHERE user_id = ? AND token_hash != ?",
                     (user["id"], security._token_hash(request.cookies.get(security.COOKIE, ""))))
        db.audit(conn, user, "change_password", "users", user["id"], ip=ip(request))
    return J({"ok": True})


# --- Meta ve ayarlar --------------------------------------------------------------------------

@app.get("/api/meta")
def meta(request: Request, user=Depends(ANY)):
    conn = C(request)
    return J({"version": __version__, "user": user, "roles": ROLES, "entities": ENTITIES, "category_kinds": CATEGORY_KINDS,
              "settings": db.get_settings(conn), "sim": {"defaults": fin.SIM_DEFAULTS, "labels": fin.SIM_LABELS, "groups": fin.SIM_GROUPS},
              "today": db.today(), "sample_count": seed.sample_count(conn)})


@app.post("/api/fx/update")
def fx_update(request: Request, user=Depends(FIN)):
    """USD/TRY kurunu TCMB'den günceller."""
    try:
        fx.update_usd(C(request), user, ip(request))
    except fx.FxError as exc:
        raise HTTPException(502, str(exc))
    return J(db.get_settings(C(request)))


@app.put("/api/settings")
def update_settings(request: Request, body: dict = Body(...), user=Depends(ANY)):
    conn = C(request)
    clean = {}
    for k, v in body.items():
        if k not in SETTING_RULES:
            raise HTTPException(422, f"Bilinmeyen ayar: {k}")
        dep, typ = SETTING_RULES[k]
        if dep is ADM and user["role"] != ADMIN or dep is FIN and user["role"] not in (ADMIN, FINANCE):
            raise HTTPException(403, "Bu ayarı değiştirme yetkiniz yok")
        try:
            if typ == "dec":
                if D(v) < 0 or (k == "usd_try" and D(v) == 0):
                    raise ValueError
                v = str(D(v))
            elif typ == "int":
                v = str(int(v))
            elif typ == "bool":
                v = "1" if v in (True, 1, "1", "true") else "0"
            elif typ == "cur":
                if v not in ("TRY", "USD"):
                    raise ValueError
            elif typ == "json":
                obj = v if isinstance(v, dict) else json.loads(v)
                v = json.dumps({str(a): str(D(b)) for a, b in obj.items()})
            else:
                v = str(v)[:200]
        except (ValueError, TypeError, ArithmeticError):
            raise HTTPException(422, f"Geçersiz değer: {k}")
        clean[k] = v
    if "usd_try" in clean and clean["usd_try"] != db.get_setting(conn, "usd_try"):
        clean.update(usd_try_date=db.today().isoformat(), usd_try_source="Elle girildi")
    with db.tx(conn):
        before = db.get_settings(conn)
        for k, v in clean.items():
            conn.execute("INSERT OR REPLACE INTO settings(key, value) VALUES (?, ?)", (k, v))
        db.audit(conn, user, "settings", "settings", None, {k: before.get(k) for k in clean}, clean, ip(request))
    return J(db.get_settings(conn))


# --- Genel CRUD -------------------------------------------------------------------------------

def _entity(name: str) -> dict:
    if name not in ENTITIES:
        raise HTTPException(404, "Bilinmeyen kayıt türü")
    return ENTITIES[name]


@app.get("/api/e/{entity}")
def list_entity(entity: str, request: Request, user=Depends(ANY)):
    _entity(entity)
    filters = {k: v for k, v in request.query_params.items()}
    return J(crud.list_rows(C(request), entity, filters))


@app.get("/api/e/{entity}/{rid}")
def get_entity(entity: str, rid: int, request: Request, user=Depends(ANY)):
    _entity(entity)
    return J(crud.get(C(request), entity, rid))


def _can_write(entity: str, user: dict):
    if user["role"] not in _entity(entity)["write"] and user["role"] != ADMIN:
        raise HTTPException(403, "Bu kayıt türünde değişiklik yetkiniz yok")


@app.post("/api/e/{entity}")
def create_entity(entity: str, request: Request, body: dict = Body(...), user=Depends(ANY)):
    _can_write(entity, user)
    return J(crud.save(C(request), entity, body, user, ip=ip(request)))


@app.put("/api/e/{entity}/{rid}")
def update_entity(entity: str, rid: int, request: Request, body: dict = Body(...), user=Depends(ANY)):
    _can_write(entity, user)
    return J(crud.save(C(request), entity, body, user, rid=rid, ip=ip(request)))


@app.delete("/api/e/{entity}/{rid}")
def delete_entity(entity: str, rid: int, request: Request, user=Depends(ANY)):
    _can_write(entity, user)
    crud.delete(C(request), entity, rid, user, ip(request))
    return J({"ok": True})


@app.get("/api/options/{table}")
def options(table: str, request: Request, user=Depends(ANY)):
    _entity(table)
    return J(crud.options(C(request), table))


# --- Finans kontrol merkezi -------------------------------------------------------------------

@app.get("/api/dashboard")
def dashboard(request: Request, anchor: str | None = None, user=Depends(ANY)):
    return J(services.dashboard(C(request), pdate(anchor, db.today())))


@app.get("/api/pnl")
def pnl(request: Request, start: str | None = None, end: str | None = None, user=Depends(ANY)):
    t = db.today()
    s, e = pdate(start, fin.month_start(t)), pdate(end, fin.month_end(t))
    if e < s:
        raise HTTPException(422, "Bitiş başlangıçtan önce olamaz")
    return J(services.pnl(C(request), s, e))


@app.get("/api/series")
def series(request: Request, months: int = 12, user=Depends(ANY)):
    return J(services.monthly_series(C(request), max(1, min(months, 36))))


@app.get("/api/balances")
def balances(request: Request, user=Depends(ANY)):
    return J(services.account_balances(C(request)))


@app.get("/api/receivables")
def receivables(request: Request, user=Depends(ANY)):
    return J(services.receivables(C(request)))


@app.get("/api/payables-report")
def payables_report(request: Request, user=Depends(ANY)):
    return J(services.payables_report(C(request)))


@app.get("/api/calendar")
def calendar(request: Request, days: int = 90, user=Depends(ANY)):
    return J(services.calendar_events(C(request), max(1, min(days, 366))))


@app.get("/api/forecast")
def forecast(request: Request, weeks: int = 13, user=Depends(ANY)):
    return J(services.cash_forecast(C(request), max(1, min(weeks, 52))))


@app.get("/api/budget")
def budget(request: Request, period: str | None = None, user=Depends(ANY)):
    return J(services.budget_vs_actual(C(request), pperiod(period)))


# --- Faturalar, tahsilat, borç ödeme ----------------------------------------------------------

@app.get("/api/invoices/{iid}")
def invoice(iid: int, request: Request, user=Depends(ANY)):
    return J(services.invoice_detail(C(request), crud.get(C(request), "invoices", iid)))


@app.post("/api/invoices/{iid}/payments")
def invoice_payment(iid: int, request: Request, body: dict = Body(...), user=Depends(FIN)):
    return J(services.record_invoice_payment(C(request), iid, body, user, ip(request)))


@app.delete("/api/invoice-payments/{pid}")
def invoice_payment_delete(pid: int, request: Request, user=Depends(FIN)):
    services.delete_invoice_payment(C(request), pid, user, ip(request))
    return J({"ok": True})


@app.get("/api/payables/{pid}")
def payable(pid: int, request: Request, user=Depends(ANY)):
    return J(services.payable_detail(C(request), crud.get(C(request), "payables", pid)))


@app.post("/api/payables/{pid}/payments")
def payable_payment(pid: int, request: Request, body: dict = Body(...), user=Depends(FIN)):
    return J(services.record_payable_payment(C(request), pid, body, user, ip(request)))


@app.delete("/api/payable-payments/{pid}")
def payable_payment_delete(pid: int, request: Request, user=Depends(FIN)):
    services.delete_payable_payment(C(request), pid, user, ip(request))
    return J({"ok": True})


# --- Yatırım, personel, müşteri ---------------------------------------------------------------

@app.get("/api/investment")
def investment(request: Request, user=Depends(ANY)):
    return J(services.investment_report(C(request)))


@app.get("/api/payroll")
def payroll(request: Request, period: str | None = None, user=Depends(ANY)):
    return J(services.payroll(C(request), pperiod(period)))


@app.get("/api/employee-profit")
def employee_profit(request: Request, period: str | None = None, user=Depends(ANY)):
    return J(services.employee_profitability(C(request), pperiod(period)))


@app.get("/api/customer-profit")
def customer_profit(request: Request, user=Depends(ANY)):
    return J(services.customer_profitability(C(request)))


# --- Fiyatlandırma ve kapasite ----------------------------------------------------------------

@app.get("/api/pricing/context")
def pricing_context(request: Request, user=Depends(ANY)):
    return J(services.pricing_context(C(request)))


@app.post("/api/pricing/quote")
def pricing_quote(request: Request, body: dict = Body(...), user=Depends(ANY)):
    return J(services.quote(C(request), body))


@app.get("/api/pricing/tariff")
def pricing_tariff(request: Request, unit_type: str = "walk", user=Depends(ANY)):
    """Dönem × spot süresi liste fiyatı matrisi (1 ünite, 1 dönem, indirimsiz)."""
    conn = C(request)
    rows = []
    for period in fin.PERIODS:
        cells = {}
        for spot in ("5", "10", "15", "20", "30"):
            q = services.quote(conn, {"unit_type": unit_type, "spot_seconds": spot, "period": period, "quantity": 1, "units_count": 1})
            cells[spot] = {"list_price": q["list_price"], "min_price": q["min_price"], "full_cost": q["full_cost"]}
        rows.append({"period": period, "cells": cells})
    return J({"unit_type": unit_type, "rows": rows})


@app.post("/api/pricing/check-booking")
def check_booking(request: Request, body: dict = Body(...), user=Depends(ANY)):
    conn = C(request)
    data = crud.validate(conn, "bookings", body, None)
    return J(services.check_capacity(conn, data, body.get("id")))


@app.get("/api/capacity")
def capacity(request: Request, start: str | None = None, end: str | None = None, user=Depends(ANY)):
    t = db.today()
    s, e = pdate(start, fin.month_start(t)), pdate(end, fin.month_end(t))
    if e < s or (e - s).days > 400:
        raise HTTPException(422, "Geçersiz tarih aralığı")
    return J(services.capacity_report(C(request), s, e))


@app.get("/api/campaigns/{cid}/quote")
def campaign_quote(cid: int, request: Request, user=Depends(ANY)):
    conn = C(request)
    return J(services.quote(conn, crud.get(conn, "campaigns", cid)))


@app.get("/api/campaigns/{cid}/quote.pdf")
def campaign_pdf(cid: int, request: Request, user=Depends(ANY)):
    pdf = exports.quote_pdf(C(request), cid)
    return Response(pdf, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="PiXeL_teklif_{cid}.pdf"'})


# --- Katalog teklifleri (LED satış, kiralama, ajans) ----------------------------------------------

@app.post("/api/quotes/preview")
def quote_preview(request: Request, body: dict = Body(...), user=Depends(ANY)):
    """Kaydetmeden teklif toplamlarını hesaplar (formdaki canlı özet için)."""
    return J(catalog.compute(C(request), body))


@app.post("/api/quotes/{qid}/invoice")
def quote_invoice(qid: int, request: Request, user=Depends(FIN)):
    return J(catalog.to_invoice(C(request), qid, user, ip(request)))


@app.get("/api/quotes/{qid}/quote.pdf")
def quote_doc_pdf(qid: int, request: Request, user=Depends(ANY)):
    q = crud.get(C(request), "quotes", qid)
    pdf = exports.catalog_quote_pdf(C(request), qid)
    return Response(pdf, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="PiXeL_{q["number"]}.pdf"'})


# --- Simülasyon -------------------------------------------------------------------------------

def _sim(params):
    try:
        return fin.simulate(params or {})
    except (ValueError, ArithmeticError) as exc:
        raise HTTPException(422, f"Simülasyon girdisi geçersiz: {exc}")


@app.post("/api/simulate")
def simulate(body: dict = Body(...), user=Depends(ANY)):
    return J(_sim(body.get("params")))


@app.post("/api/simulate/compare")
def simulate_compare(body: dict = Body(...), user=Depends(ANY)):
    a, b = _sim(body.get("a")), _sim(body.get("b"))
    return J({"a": a, "b": b, "rows": fin.compare(a, b)})


@app.post("/api/simulate/derive")
def simulate_derive(body: dict = Body(...), user=Depends(ANY)):
    if body.get("kind") not in fin.SCENARIO_PRESETS:
        raise HTTPException(422, "Senaryo türü iyimser/gercekci/kotumser olmalı")
    return J(fin.derive_scenario(body.get("params") or {}, body["kind"]))


# --- Dışa aktarma -----------------------------------------------------------------------------

@app.get("/api/export.xlsx")
def export_xlsx(request: Request, start: str | None = None, end: str | None = None, user=Depends(ANY)):
    t = db.today()
    s, e = pdate(start, date(t.year, 1, 1)), pdate(end, t)
    data = exports.workbook(C(request), s, e)
    return Response(data, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": f'attachment; filename="PiXeL_FINANCE_{s}_{e}.xlsx"'})


# --- Yönetim: kullanıcılar, API anahtarları, denetim, yedek, örnek veri ----------------------

@app.get("/api/users")
def users(request: Request, user=Depends(ADM)):
    return J([dict(r) for r in C(request).execute(
        "SELECT id, username, full_name, role, active, must_change, created_at FROM users ORDER BY username")])


@app.post("/api/users")
def create_user(request: Request, body: dict = Body(...), user=Depends(ADM)):
    conn = C(request)
    security.validate_password_strength(body.get("password", ""))
    if not body.get("username"):
        raise HTTPException(422, "Kullanıcı adı zorunlu")
    if conn.execute("SELECT 1 FROM users WHERE username = ?", (body["username"].strip().lower(),)).fetchone():
        raise HTTPException(409, "Bu kullanıcı adı zaten var")
    with db.tx(conn):
        uid = security.create_user(conn, body["username"], body["password"], body.get("role", VIEWER), body.get("full_name", ""), must_change=True)
        db.audit(conn, user, "create", "users", uid, None, {"username": body["username"], "role": body.get("role")}, ip(request))
    return J({"id": uid})


@app.put("/api/users/{uid}")
def update_user(uid: int, request: Request, body: dict = Body(...), user=Depends(ADM)):
    conn = C(request)
    target = conn.execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()
    if target is None:
        raise HTTPException(404, "Kullanıcı bulunamadı")
    with db.tx(conn):
        if "role" in body:
            if body["role"] not in ROLES:
                raise HTTPException(422, "Geçersiz rol")
            if uid == user["id"] and body["role"] != ADMIN:
                raise HTTPException(422, "Kendi yönetici yetkinizi kaldıramazsınız")
            conn.execute("UPDATE users SET role = ? WHERE id = ?", (body["role"], uid))
        if "active" in body:
            if uid == user["id"] and not body["active"]:
                raise HTTPException(422, "Kendi hesabınızı pasifleştiremezsiniz")
            conn.execute("UPDATE users SET active = ? WHERE id = ?", (1 if body["active"] else 0, uid))
            conn.execute("DELETE FROM sessions WHERE user_id = ?", (uid,)) if not body["active"] else None
        if body.get("password"):
            security.validate_password_strength(body["password"])
            conn.execute("UPDATE users SET pw_hash = ?, must_change = 1, failed_attempts = 0, locked_until = NULL WHERE id = ?",
                         (security.hash_password(body["password"]), uid))
            conn.execute("DELETE FROM sessions WHERE user_id = ?", (uid,))
        if "full_name" in body:
            conn.execute("UPDATE users SET full_name = ? WHERE id = ?", (str(body["full_name"])[:120], uid))
        db.audit(conn, user, "update", "users", uid, {"role": target["role"], "active": target["active"]},
                 {k: v for k, v in body.items() if k != "password"}, ip(request))
    return J({"ok": True})


@app.get("/api/api-keys")
def api_keys(request: Request, user=Depends(ADM)):
    return J([dict(r) for r in C(request).execute("SELECT id, name, prefix, scopes, active, created_at, last_used FROM api_keys ORDER BY id DESC")])


@app.post("/api/api-keys")
def create_api_key(request: Request, body: dict = Body(...), user=Depends(ADM)):
    conn = C(request)
    with db.tx(conn):
        key = security.create_api_key(conn, (body.get("name") or "PiXeL FIELD")[:80], "field:write,field:read")
        db.audit(conn, user, "create_api_key", "api_keys", None, None, {"name": body.get("name")}, ip(request))
    return J({"key": key, "note": "Anahtar yalnızca bir kez gösterilir; güvenli bir yerde saklayın."})


@app.delete("/api/api-keys/{kid}")
def revoke_api_key(kid: int, request: Request, user=Depends(ADM)):
    conn = C(request)
    with db.tx(conn):
        conn.execute("UPDATE api_keys SET active = 0 WHERE id = ?", (kid,))
        db.audit(conn, user, "revoke_api_key", "api_keys", kid, ip=ip(request))
    return J({"ok": True})


@app.get("/api/audit")
def audit(request: Request, entity: str | None = None, entity_id: int | None = None, limit: int = 300, user=Depends(FIN)):
    q, args = "SELECT * FROM audit_log WHERE 1=1", []
    if entity:
        q += " AND entity = ?"
        args.append(entity)
    if entity_id:
        q += " AND entity_id = ?"
        args.append(entity_id)
    q += " ORDER BY id DESC LIMIT ?"
    args.append(max(1, min(limit, 2000)))
    return J([dict(r) for r in C(request).execute(q, args)])


@app.get("/api/backups")
def backups(user=Depends(ADM)):
    return J(backup.list_backups())


@app.post("/api/backups")
def make_backup(request: Request, user=Depends(ADM)):
    p = backup.make_backup(C(request), "manuel")
    with db.tx(C(request)):
        db.audit(C(request), user, "backup", None, None, None, {"file": p.name}, ip(request))
    return J({"name": p.name})


@app.get("/api/backups/{name}")
def download_backup(name: str, user=Depends(ADM)):
    try:
        return FileResponse(backup.resolve(name), filename=name, media_type="application/octet-stream")
    except (ValueError, FileNotFoundError):
        raise HTTPException(404, "Yedek bulunamadı")


@app.post("/api/backups/{name}/restore")
def restore_backup(name: str, request: Request, user=Depends(ADM)):
    try:
        backup.restore(C(request), name)
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(422, f"Geri yükleme başarısız: {exc}")
    with db.tx(C(request)):
        db.audit(C(request), user, "restore", None, None, None, {"file": name}, ip(request))
    return J({"ok": True})


@app.post("/api/sample/delete")
def delete_sample(request: Request, user=Depends(ADM)):
    return J(seed.delete_sample(C(request), user))


# --- PiXeL FIELD entegrasyon API'si (X-API-Key) ----------------------------------------------

@app.get("/api/v1/field/health")
def field_health(actor=Depends(security.api_key_auth("field:read"))):
    return J({"status": "ok", "service": "PiXeL FINANCE", "version": __version__, "time": db.now_iso()})


@app.get("/api/v1/field/employees")
def field_employees(request: Request, actor=Depends(security.api_key_auth("field:read"))):
    return J([dict(r) for r in C(request).execute("SELECT code, full_name, unit_id FROM employees WHERE end_date IS NULL OR end_date >= date('now')")])


@app.get("/api/v1/field/units")
def field_units(request: Request, actor=Depends(security.api_key_auth("field:read"))):
    return J([dict(r) for r in C(request).execute("SELECT code, name, type, status FROM units ORDER BY code")])


@app.post("/api/v1/field/work-logs")
def field_work_logs(request: Request, body: dict[str, Any] = Body(...), actor=Depends(security.api_key_auth("field:write"))):
    return J(services.import_field_logs(C(request), body.get("records"), actor))


# --- Arayüz -----------------------------------------------------------------------------------

app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")
