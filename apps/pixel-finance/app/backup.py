"""Otomatik ve manuel veritabanı yedekleme (SQLite çevrimiçi yedekleme API'si)."""
from __future__ import annotations

import re
import sqlite3
import threading
import time
from pathlib import Path

from . import db

NAME_RE = re.compile(r"^pixel_finance_\d{8}_\d{6}_(manuel|otomatik|geri_yukleme_oncesi)\.db$")


def backup_dir() -> Path:
    p = db.data_dir() / "backups"
    p.mkdir(parents=True, exist_ok=True)
    return p


def make_backup(conn: sqlite3.Connection, kind: str = "manuel") -> Path:
    target = backup_dir() / f"pixel_finance_{db.now_local().strftime('%Y%m%d_%H%M%S')}_{kind}.db"
    while target.exists():  # aynı saniyede ikinci yedek: bir saniye bekle
        time.sleep(1)
        target = backup_dir() / f"pixel_finance_{db.now_local().strftime('%Y%m%d_%H%M%S')}_{kind}.db"
    with db._lock:
        dest = sqlite3.connect(str(target))
        try:
            conn.backup(dest)
        finally:
            dest.close()
    prune(int(db.get_setting(conn, "backup_keep", "14")))
    return target


def list_backups() -> list[dict]:
    out = []
    for p in sorted(backup_dir().glob("pixel_finance_*.db"), reverse=True):
        if NAME_RE.match(p.name):
            out.append({"name": p.name, "size": p.stat().st_size,
                        "created": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(p.stat().st_mtime))})
    return out


def prune(keep: int) -> None:
    autos = sorted(backup_dir().glob("pixel_finance_*_otomatik.db"), reverse=True)
    for p in autos[max(keep, 1):]:
        p.unlink(missing_ok=True)


def resolve(name: str) -> Path:
    if not NAME_RE.match(name or ""):
        raise ValueError("Geçersiz yedek adı")
    p = backup_dir() / name
    if not p.exists():
        raise FileNotFoundError(name)
    return p


def restore(conn: sqlite3.Connection, name: str) -> None:
    """Seçilen yedeği canlı veritabanına geri yükler. Önce mevcut durumun yedeğini alır."""
    src_path = resolve(name)
    check = sqlite3.connect(str(src_path))
    try:
        if check.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ValueError("Yedek dosyası bütünlük kontrolünden geçmedi")
        check.execute("SELECT count(*) FROM users").fetchone()
    finally:
        check.close()
    make_backup(conn, "geri_yukleme_oncesi")
    with db._lock:
        src = sqlite3.connect(str(src_path))
        try:
            src.backup(conn)
        finally:
            src.close()


class AutoBackup(threading.Thread):
    """Her gün ayarlardaki saatte (Europe/Istanbul) otomatik yedek alır; son yedek 24 saatten eskiyse başlangıçta da alır."""

    def __init__(self, conn):
        super().__init__(daemon=True, name="pixel-auto-backup")
        self.conn = conn
        self.stop_event = threading.Event()

    def last_auto_age_hours(self) -> float:
        autos = sorted(backup_dir().glob("pixel_finance_*_otomatik.db"))
        if not autos:
            return 1e9
        return (time.time() - autos[-1].stat().st_mtime) / 3600

    def run(self):
        while not self.stop_event.is_set():
            try:
                hour = int(db.get_setting(self.conn, "backup_hour", "3"))
                now = db.now_local()
                if self.last_auto_age_hours() >= 24 or (now.hour == hour and self.last_auto_age_hours() > 1):
                    make_backup(self.conn, "otomatik")
            except Exception as exc:  # yedekleme hatası uygulamayı durdurmamalı
                print(f"[otomatik yedek] hata: {exc}")
            self.stop_event.wait(600)
