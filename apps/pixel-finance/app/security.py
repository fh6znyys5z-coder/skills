"""Kimlik doğrulama, oturum, rol yetkilendirme ve API anahtarları."""
from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta

from fastapi import Depends, HTTPException, Request

from . import db
from .schema import ADMIN, ROLES

SESSION_HOURS = 12
MAX_FAILED = 5
LOCK_MINUTES = 15
COOKIE = "pixel_session"
_SCRYPT = {"n": 2 ** 14, "r": 8, "p": 1, "dklen": 32}


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    dk = hashlib.scrypt(password.encode(), salt=salt, **_SCRYPT)
    return "scrypt$" + base64.b64encode(salt).decode() + "$" + base64.b64encode(dk).decode()


def verify_password(password: str, stored: str) -> bool:
    try:
        _, salt_b64, dk_b64 = stored.split("$")
        dk = hashlib.scrypt(password.encode(), salt=base64.b64decode(salt_b64), **_SCRYPT)
        return hmac.compare_digest(dk, base64.b64decode(dk_b64))
    except Exception:
        return False


def validate_password_strength(pw: str) -> None:
    if len(pw) < 10 or pw.lower() == pw or pw.upper() == pw or not any(c.isdigit() for c in pw):
        raise HTTPException(400, "Şifre en az 10 karakter olmalı; büyük harf, küçük harf ve rakam içermelidir.")


def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_user(conn, username: str, password: str, role: str, full_name: str = "", must_change=False) -> int:
    if role not in ROLES:
        raise HTTPException(400, "Geçersiz rol")
    cur = conn.execute(
        "INSERT INTO users(username, full_name, role, pw_hash, must_change, created_at) VALUES (?,?,?,?,?,?)",
        (username.strip().lower(), full_name, role, hash_password(password), 1 if must_change else 0, db.now_iso()))
    return cur.lastrowid


def login(conn, username: str, password: str, ip: str | None):
    user = conn.execute("SELECT * FROM users WHERE username = ?", ((username or "").strip().lower(),)).fetchone()
    now = db.now_local()
    if user is None:
        verify_password(password, hash_password("zamanlama-esitleme"))
        raise HTTPException(401, "Kullanıcı adı veya şifre hatalı")
    if not user["active"]:
        raise HTTPException(403, "Kullanıcı pasif")
    if user["locked_until"] and datetime.fromisoformat(user["locked_until"]) > now:
        raise HTTPException(429, "Çok sayıda hatalı deneme. Hesap geçici olarak kilitlendi; 15 dakika sonra tekrar deneyin.")
    if not verify_password(password, user["pw_hash"]):
        with db.tx(conn):
            fails = user["failed_attempts"] + 1
            locked = (now + timedelta(minutes=LOCK_MINUTES)).isoformat() if fails >= MAX_FAILED else None
            conn.execute("UPDATE users SET failed_attempts = ?, locked_until = ? WHERE id = ?",
                         (0 if locked else fails, locked, user["id"]))
            db.audit(conn, {"id": user["id"], "username": user["username"]}, "login_failed", ip=ip)
        raise HTTPException(401, "Kullanıcı adı veya şifre hatalı")
    token = secrets.token_urlsafe(32)
    with db.tx(conn):
        conn.execute("UPDATE users SET failed_attempts = 0, locked_until = NULL WHERE id = ?", (user["id"],))
        conn.execute("DELETE FROM sessions WHERE expires_at < ?", (now.isoformat(),))
        conn.execute("INSERT INTO sessions(token_hash, user_id, created_at, expires_at) VALUES (?,?,?,?)",
                     (_token_hash(token), user["id"], now.isoformat(), (now + timedelta(hours=SESSION_HOURS)).isoformat()))
        db.audit(conn, dict(user), "login", ip=ip)
    return token, user


def logout(conn, token: str | None):
    if token:
        with db.tx(conn):
            conn.execute("DELETE FROM sessions WHERE token_hash = ?", (_token_hash(token),))


def get_conn(request: Request):
    return db.local_conn()


def current_user(request: Request) -> dict:
    token = request.cookies.get(COOKIE)
    if not token:
        raise HTTPException(401, "Oturum açmanız gerekiyor")
    conn = db.local_conn()
    row = conn.execute(
        "SELECT u.*, s.expires_at FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token_hash = ?",
        (_token_hash(token),)).fetchone()
    if row is None or datetime.fromisoformat(row["expires_at"]) < db.now_local() or not row["active"]:
        raise HTTPException(401, "Oturum süresi doldu")
    user = {k: row[k] for k in ("id", "username", "full_name", "role", "must_change")}
    request.state.user = user
    return user


def require(*roles):
    """Belirtilen rollerden birine sahip kullanıcı ister. Yönetici her zaman yetkilidir."""
    def dep(user: dict = Depends(current_user)) -> dict:
        if user.get("must_change"):
            raise HTTPException(403, "Devam etmek için geçici şifrenizi değiştirin")
        if user["role"] != ADMIN and user["role"] not in roles:
            raise HTTPException(403, "Bu işlem için yetkiniz yok")
        return user
    return dep


# --- PiXeL FIELD gibi sistemler için API anahtarları ---------------------------------

def create_api_key(conn, name: str, scopes: str = "field:write") -> str:
    raw = "pxf_" + secrets.token_urlsafe(32)
    conn.execute("INSERT INTO api_keys(name, prefix, key_hash, scopes, created_at) VALUES (?,?,?,?,?)",
                 (name, raw[:10], _token_hash(raw), scopes, db.now_iso()))
    return raw


def api_key_auth(scope: str):
    def dep(request: Request) -> dict:
        key = request.headers.get("X-API-Key", "")
        conn = db.local_conn()
        row = conn.execute("SELECT * FROM api_keys WHERE key_hash = ? AND active = 1", (_token_hash(key),)).fetchone() if key else None
        if row is None or scope not in row["scopes"].split(","):
            raise HTTPException(401, "Geçersiz veya yetkisiz API anahtarı")
        with db.tx(conn):
            conn.execute("UPDATE api_keys SET last_used = ? WHERE id = ?", (db.now_iso(), row["id"]))
        return {"id": None, "username": f"api:{row['name']}", "role": "api"}
    return dep
