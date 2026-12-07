"""SQLite kalıcı veritabanı katmanı."""
from __future__ import annotations

import json
import os
import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from .schema import DEFAULT_SETTINGS, ENTITIES, SYSTEM_TABLES

TZ = ZoneInfo("Europe/Istanbul")
BASE_DIR = Path(__file__).resolve().parent.parent
_lock = threading.RLock()


def data_dir() -> Path:
    p = Path(os.environ.get("PIXEL_DATA_DIR", BASE_DIR / "data"))
    p.mkdir(parents=True, exist_ok=True)
    return p


def db_path() -> Path:
    return Path(os.environ.get("PIXEL_DB", data_dir() / "pixel_finance.db"))


def now_local() -> datetime:
    return datetime.now(TZ)


def now_iso() -> str:
    return now_local().isoformat(timespec="seconds")


def today():
    return now_local().date()


def connect(path: Path | None = None) -> sqlite3.Connection:
    conn = sqlite3.connect(str(path or db_path()), check_same_thread=False, timeout=30, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


@contextmanager
def tx(conn: sqlite3.Connection):
    """Yazma işlemleri için kilitli, atomik işlem bloğu."""
    with _lock:
        try:
            conn.execute("BEGIN IMMEDIATE")
            yield conn
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise


def _col_sql(field: dict) -> str:
    t = "INTEGER" if field["type"] in ("int", "bool", "ref") else "TEXT"
    sql = f'"{field["name"]}" {t}'
    if field["type"] == "ref":
        sql += f' REFERENCES {field["ref"]}(id)'
    return sql


def create_schema(conn: sqlite3.Connection) -> None:
    for name, ent in ENTITIES.items():
        cols = ["id INTEGER PRIMARY KEY"] + [_col_sql(fl) for fl in ent["fields"]]
        cols += ["is_sample INTEGER NOT NULL DEFAULT 0", "created_at TEXT", "updated_at TEXT", "created_by INTEGER"]
        conn.execute(f"CREATE TABLE IF NOT EXISTS {name} ({', '.join(cols)})")
        existing = {r["name"] for r in conn.execute(f"PRAGMA table_info({name})")}
        for fl in ent["fields"]:  # basit ileri göç: yeni alanları ekle
            if fl["name"] not in existing:
                conn.execute(f"ALTER TABLE {name} ADD COLUMN {_col_sql(fl)}")
        for fl in ent["fields"]:
            if fl["unique"]:
                conn.execute(f'CREATE UNIQUE INDEX IF NOT EXISTS ux_{name}_{fl["name"]} ON {name}("{fl["name"]}") '
                             f'WHERE "{fl["name"]}" IS NOT NULL AND "{fl["name"]}" != \'\'')
    conn.executescript(SYSTEM_TABLES)
    for idx in ("transactions(date)", "invoices(date)", "payables(due_date)", "bookings(unit_id, start_date)",
                "work_logs(employee_id, date)", "audit_log(ts)"):
        slug = "".join(ch if ch.isalnum() else "_" for ch in idx)
        conn.execute(f"CREATE INDEX IF NOT EXISTS ix_{slug} ON {idx}")
    for k, v in DEFAULT_SETTINGS.items():
        conn.execute("INSERT OR IGNORE INTO settings(key, value) VALUES (?, ?)", (k, v))
    conn.commit()


def get_settings(conn) -> dict:
    return {r["key"]: r["value"] for r in conn.execute("SELECT key, value FROM settings")}


def get_setting(conn, key: str, default=None):
    row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else default


def json_setting(conn, key: str) -> dict:
    return json.loads(get_setting(conn, key, "{}"))


def audit(conn, user: dict | None, action: str, entity: str | None = None, entity_id=None, before=None, after=None, ip=None):
    conn.execute(
        "INSERT INTO audit_log(ts, user_id, actor, action, entity, entity_id, before_json, after_json, ip) VALUES (?,?,?,?,?,?,?,?,?)",
        (now_iso(), user.get("id") if user else None, (user or {}).get("username", "sistem"), action, entity, entity_id,
         json.dumps(before, ensure_ascii=False, default=str) if before is not None else None,
         json.dumps(after, ensure_ascii=False, default=str) if after is not None else None, ip),
    )


def row_dict(row) -> dict | None:
    return dict(row) if row is not None else None


def include_sample(conn) -> bool:
    return get_setting(conn, "include_sample", "1") == "1"


def sample_filter(conn, alias: str = "") -> str:
    """Örnek veriler raporlardan hariç tutulacaksa ek SQL koşulu döndürür."""
    prefix = f"{alias}." if alias else ""
    return "" if include_sample(conn) else f" AND {prefix}is_sample = 0"


_local = threading.local()


def local_conn() -> sqlite3.Connection:
    """İstek işleyen her iş parçacığı için ayrı bağlantı (WAL ile eşzamanlı okuma, kilitle sıralı yazma)."""
    path = str(db_path())
    conn = getattr(_local, "conn", None)
    if conn is None or getattr(_local, "path", None) != path:
        conn = connect()
        _local.conn, _local.path = conn, path
    return conn
