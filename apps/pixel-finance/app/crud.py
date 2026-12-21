"""Şema güdümlü genel CRUD katmanı: doğrulama, kayıt, silme, denetim izi."""
from __future__ import annotations

import json
import re
import sqlite3
from datetime import date

from fastapi import HTTPException

from . import db
from .money import D, money, to_str
from .schema import ENTITIES

LABEL_COLS = ("name", "full_name", "number", "code")
NEGATIVE_OK = {"opening_balance"}


def label_expr(table: str) -> str:
    names = [fl["name"] for fl in ENTITIES[table]["fields"]]
    if table == "units":
        return "code || ' · ' || name"
    if table == "employees":
        return "full_name"
    for c in LABEL_COLS:
        if c in names:
            return c
    return "id"


def coerce(field: dict, value):
    t, name, label = field["type"], field["name"], field["label"]
    if value is None or value == "" or (t == "ref" and value in (0, "0")):
        if field["required"]:
            raise HTTPException(422, f"'{label}' zorunlu")
        return None
    try:
        if t in ("str", "text"):
            v = str(value).strip()
            if len(v) > (5000 if t == "text" else 500):
                raise ValueError("çok uzun")
            return v
        if t == "int":
            return int(D(value))
        if t == "bool":
            return 1 if value in (True, 1, "1", "true", "on", "evet") else 0
        if t == "money":
            v = money(value)
            if v < 0 and name not in NEGATIVE_OK:
                raise ValueError("negatif olamaz")
            return to_str(v)
        if t == "dec":
            v = D(value)
            if v < 0:
                raise ValueError("negatif olamaz")
            return to_str(v)
        if t == "date":
            return date.fromisoformat(str(value)[:10]).isoformat()
        if t == "month":
            if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", str(value)):
                raise ValueError("YYYY-AA biçiminde olmalı")
            return str(value)
        if t == "enum":
            if str(value) not in field["options"]:
                raise ValueError("geçersiz seçim")
            return str(value)
        if t == "ref":
            return int(value)
        if t == "json":
            obj = value if isinstance(value, (dict, list)) else json.loads(value)
            return json.dumps(obj, ensure_ascii=False)
    except HTTPException:
        raise
    except (ValueError, TypeError, json.JSONDecodeError) as exc:
        raise HTTPException(422, f"'{label}' geçersiz: {exc}")
    raise HTTPException(500, f"Bilinmeyen alan tipi {t}")


def validate(conn, entity: str, payload: dict, existing: dict | None) -> dict:
    ent = ENTITIES[entity]
    data = {}
    for fl in ent["fields"]:
        if fl["computed"]:
            continue
        if fl["name"] in payload:
            data[fl["name"]] = coerce(fl, payload[fl["name"]])
        elif existing is not None:
            data[fl["name"]] = existing.get(fl["name"])
        else:
            data[fl["name"]] = coerce(fl, fl["default"]) if fl["default"] is not None else coerce(fl, None)
        if fl["type"] == "ref" and data[fl["name"]] is not None:
            if conn.execute(f"SELECT 1 FROM {fl['ref']} WHERE id = ?", (data[fl["name"]],)).fetchone() is None:
                raise HTTPException(422, f"'{fl['label']}' kaydı bulunamadı")
    return data


def get(conn, entity: str, rid: int) -> dict:
    row = conn.execute(f"SELECT * FROM {entity} WHERE id = ?", (rid,)).fetchone()
    if row is None:
        raise HTTPException(404, "Kayıt bulunamadı")
    return dict(row)


def list_rows(conn, entity: str, filters: dict | None = None, limit: int = 1000) -> list[dict]:
    ent = ENTITIES[entity]
    where, args = ["1=1"], []
    names = {fl["name"] for fl in ent["fields"]}
    for k, v in (filters or {}).items():
        if k in names and v not in (None, ""):
            where.append(f'"{k}" = ?')
            args.append(v)
    if ent["sample"] and not db.include_sample(conn):
        where.append("is_sample = 0")
    rows = [dict(r) for r in conn.execute(
        f"SELECT * FROM {entity} WHERE {' AND '.join(where)} ORDER BY {ent['order']} LIMIT ?", (*args, limit))]
    for fl in ent["fields"]:
        if fl["type"] == "ref":
            ids = {r[fl["name"]] for r in rows if r[fl["name"]]}
            if ids:
                labels = {r["id"]: r["l"] for r in conn.execute(
                    f"SELECT id, {label_expr(fl['ref'])} AS l FROM {fl['ref']} WHERE id IN ({','.join('?' * len(ids))})", tuple(ids))}
                for r in rows:
                    r.setdefault("_labels", {})[fl["name"]] = labels.get(r[fl["name"]])
    return rows


def options(conn, table: str) -> list[dict]:
    extra = ", type" if table == "units" else ""
    return [dict(r) for r in conn.execute(f"SELECT id, {label_expr(table)} AS label{extra} FROM {table} ORDER BY 2")]


def save(conn, entity: str, payload: dict, user: dict, rid: int | None = None, ip=None, is_sample=0, hooks=None) -> dict:
    from . import services  # döngüsel içe aktarmayı önlemek için

    existing = get(conn, entity, rid) if rid else None
    with db.tx(conn):
        data = validate(conn, entity, payload, existing)
        hook = services.BEFORE_SAVE.get(entity)
        if hook:
            data = hook(conn, data, existing) or data
        stamp = db.now_iso()
        try:
            if existing:
                sets = ", ".join(f'"{k}" = ?' for k in data)
                conn.execute(f"UPDATE {entity} SET {sets}, updated_at = ? WHERE id = ?", (*data.values(), stamp, rid))
            else:
                cols = ", ".join(f'"{k}"' for k in data)
                cur = conn.execute(
                    f"INSERT INTO {entity} ({cols}, is_sample, created_at, updated_at, created_by) VALUES ({','.join('?' * len(data))}, ?, ?, ?, ?)",
                    (*data.values(), is_sample, stamp, stamp, user.get("id")))
                rid = cur.lastrowid
        except sqlite3.IntegrityError as exc:
            raise HTTPException(409, _integrity_msg(entity, exc))
        after_hook = services.AFTER_SAVE.get(entity)
        if after_hook:
            after_hook(conn, rid, user)
        saved = get(conn, entity, rid)
        db.audit(conn, user, "update" if existing else "create", entity, rid, existing, saved, ip)
    return saved


def delete(conn, entity: str, rid: int, user: dict, ip=None) -> None:
    from . import services

    existing = get(conn, entity, rid)
    with db.tx(conn):
        hook = services.BEFORE_DELETE.get(entity)
        if hook:
            hook(conn, existing)
        try:
            conn.execute(f"DELETE FROM {entity} WHERE id = ?", (rid,))
        except sqlite3.IntegrityError:
            raise HTTPException(409, "Bu kayıt başka kayıtlarda kullanıldığı için silinemez. Önce bağlı kayıtları kaldırın.")
        db.audit(conn, user, "delete", entity, rid, existing, None, ip)


def _integrity_msg(entity, exc) -> str:
    text = str(exc)
    if "UNIQUE" in text:
        col = text.split(".")[-1]
        label = next((fl["label"] for fl in ENTITIES[entity]["fields"] if fl["name"] == col), col)
        return f"'{label}' değeri zaten kullanılıyor"
    return "Veri bütünlüğü hatası: " + text
