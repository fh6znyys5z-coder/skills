'use strict';
// Kalıcı veritabanı: Node.js yerleşik SQLite (node:sqlite). Harici sunucu gerektirmez.
// Üretimde PostgreSQL + PostGIS önerilir (bkz. docs/MIMARI.md); şema buna birebir taşınabilir.
const fs = require('node:fs');
const path = require('node:path');
const { DatabaseSync } = require('node:sqlite');

const DATA_DIR = process.env.PIXEL_DATA_DIR || path.join(__dirname, '..', 'data');
const DB_FILE = process.env.PIXEL_DB || path.join(DATA_DIR, 'pixel-field.db');

const SCHEMA = `
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
  id            INTEGER PRIMARY KEY,
  staff_no      TEXT NOT NULL UNIQUE,
  name          TEXT NOT NULL,
  role          TEXT NOT NULL CHECK (role IN ('admin','manager','staff')),
  unit_type     TEXT CHECK (unit_type IN ('walk','moto')),
  phone         TEXT,
  password_hash TEXT NOT NULL,
  active        INTEGER NOT NULL DEFAULT 1,
  base_salary   REAL NOT NULL DEFAULT 0,
  zone_id       INTEGER REFERENCES zones(id),
  hired_on      TEXT,
  kvkk_ack_at   TEXT,
  created_at    TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  is_demo       INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS auth_tokens (
  token_hash TEXT PRIMARY KEY,
  user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created_at TEXT NOT NULL,
  expires_at TEXT NOT NULL,
  user_agent TEXT
);

-- Operasyon bölgeleri (geofence). Daire biçiminde: merkez + yarıçap.
CREATE TABLE IF NOT EXISTS zones (
  id       INTEGER PRIMARY KEY,
  name     TEXT NOT NULL,
  lat      REAL NOT NULL,
  lng      REAL NOT NULL,
  radius_m REAL NOT NULL,
  color    TEXT,
  active   INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS vehicles (
  id               INTEGER PRIMARY KEY,
  code             TEXT NOT NULL UNIQUE,
  type             TEXT NOT NULL CHECK (type IN ('walk','moto')),
  label            TEXT NOT NULL,
  status           TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','maintenance','passive')),
  assigned_user_id INTEGER REFERENCES users(id),
  notes            TEXT
);

-- Cihaz kaydı. source: 'hardware' = gerçek cihaz, 'simulation' = simülatör.
-- Bir cihazın kaynağı sonradan değiştirilemez (trigger).
CREATE TABLE IF NOT EXISTS devices (
  id           INTEGER PRIMARY KEY,
  code         TEXT NOT NULL UNIQUE,
  kind         TEXT NOT NULL CHECK (kind IN ('player','battery','gps')),
  vehicle_id   INTEGER REFERENCES vehicles(id),
  source       TEXT NOT NULL CHECK (source IN ('hardware','simulation')),
  api_key_hash TEXT,
  status       TEXT NOT NULL DEFAULT 'unknown',
  last_seen_at TEXT
);

CREATE TRIGGER IF NOT EXISTS devices_source_immutable
BEFORE UPDATE OF source ON devices WHEN NEW.source <> OLD.source
BEGIN SELECT RAISE(ABORT, 'device source is immutable'); END;

-- Cihaz telemetrisi. Kaynağı, cihazın kaynağıyla aynı olmak ZORUNDA (trigger).
CREATE TABLE IF NOT EXISTS device_telemetry (
  id            INTEGER PRIMARY KEY,
  device_id     INTEGER NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
  source        TEXT NOT NULL CHECK (source IN ('hardware','simulation')),
  recorded_at   TEXT NOT NULL,
  battery_pct   REAL,
  voltage       REAL,
  temperature_c REAL,
  screen_status TEXT,
  player_status TEXT,
  campaign      TEXT,
  payload       TEXT
);
CREATE INDEX IF NOT EXISTS idx_telemetry_device ON device_telemetry(device_id, recorded_at);

CREATE TRIGGER IF NOT EXISTS telemetry_source_match
BEFORE INSERT ON device_telemetry
WHEN NEW.source <> (SELECT source FROM devices WHERE id = NEW.device_id)
BEGIN SELECT RAISE(ABORT, 'telemetry source does not match device source'); END;

CREATE TABLE IF NOT EXISTS shift_plans (
  id         INTEGER PRIMARY KEY,
  user_id    INTEGER NOT NULL REFERENCES users(id),
  date       TEXT NOT NULL,          -- YYYY-MM-DD (Europe/Istanbul)
  start_time TEXT NOT NULL,          -- HH:MM
  end_time   TEXT NOT NULL,
  zone_id    INTEGER REFERENCES zones(id),
  note       TEXT,
  UNIQUE (user_id, date)
);

CREATE TABLE IF NOT EXISTS shifts (
  id              INTEGER PRIMARY KEY,
  client_id       TEXT UNIQUE,
  user_id         INTEGER NOT NULL REFERENCES users(id),
  vehicle_id      INTEGER REFERENCES vehicles(id),
  start_at        TEXT NOT NULL,
  end_at          TEXT,
  start_lat       REAL, start_lng REAL, start_accuracy REAL,
  end_lat         REAL, end_lng REAL,
  start_zone_id   INTEGER REFERENCES zones(id),
  start_in_zone   INTEGER,
  end_in_zone     INTEGER,
  location_source TEXT NOT NULL CHECK (location_source IN ('gps','simulation','none')),
  plan_id         INTEGER REFERENCES shift_plans(id),
  late_minutes    INTEGER NOT NULL DEFAULT 0,
  created_offline INTEGER NOT NULL DEFAULT 0,
  note            TEXT
);
CREATE INDEX IF NOT EXISTS idx_shifts_user ON shifts(user_id, start_at);

CREATE TABLE IF NOT EXISTS breaks (
  id       INTEGER PRIMARY KEY,
  shift_id INTEGER NOT NULL REFERENCES shifts(id) ON DELETE CASCADE,
  start_at TEXT NOT NULL,
  end_at   TEXT
);

-- Konum noktaları. Yalnızca aktif mesai sırasında kabul edilir (API katmanı).
-- source: 'gps' = gerçek cihaz/telefon GPS'i, 'simulation' = simülatör.
CREATE TABLE IF NOT EXISTS locations (
  id          INTEGER PRIMARY KEY,
  user_id     INTEGER NOT NULL REFERENCES users(id),
  shift_id    INTEGER NOT NULL REFERENCES shifts(id) ON DELETE CASCADE,
  lat         REAL NOT NULL,
  lng         REAL NOT NULL,
  accuracy_m  REAL,
  speed_kmh   REAL,
  recorded_at TEXT NOT NULL,
  source      TEXT NOT NULL CHECK (source IN ('gps','simulation')),
  in_zone     INTEGER
);
CREATE INDEX IF NOT EXISTS idx_locations_shift ON locations(shift_id, recorded_at);
CREATE INDEX IF NOT EXISTS idx_locations_time ON locations(recorded_at);

CREATE TRIGGER IF NOT EXISTS locations_source_match_shift
BEFORE INSERT ON locations
WHEN (SELECT location_source FROM shifts WHERE id = NEW.shift_id) IN ('gps','simulation')
 AND NEW.source <> (SELECT location_source FROM shifts WHERE id = NEW.shift_id)
BEGIN SELECT RAISE(ABORT, 'location source does not match shift source'); END;

CREATE TABLE IF NOT EXISTS routes (
  id      INTEGER PRIMARY KEY,
  name    TEXT NOT NULL,
  zone_id INTEGER REFERENCES zones(id),
  points  TEXT NOT NULL,             -- JSON [[lat,lng],...]
  unit_type TEXT CHECK (unit_type IN ('walk','moto'))
);

CREATE TABLE IF NOT EXISTS tasks (
  id               INTEGER PRIMARY KEY,
  title            TEXT NOT NULL,
  description      TEXT,
  period           TEXT NOT NULL CHECK (period IN ('daily','weekly','monthly','once')),
  assigned_user_id INTEGER NOT NULL REFERENCES users(id),
  vehicle_id       INTEGER REFERENCES vehicles(id),
  route_id         INTEGER REFERENCES routes(id),
  due_date         TEXT NOT NULL,     -- YYYY-MM-DD
  status           TEXT NOT NULL DEFAULT 'assigned' CHECK (status IN ('assigned','in_progress','done','cancelled')),
  started_at       TEXT,
  completed_at     TEXT,
  completion_note  TEXT,
  created_by       INTEGER REFERENCES users(id),
  created_at       TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_tasks_user ON tasks(assigned_user_id, due_date);

CREATE TABLE IF NOT EXISTS field_reports (
  id         INTEGER PRIMARY KEY,
  client_id  TEXT UNIQUE,
  user_id    INTEGER NOT NULL REFERENCES users(id),
  task_id    INTEGER REFERENCES tasks(id),
  note       TEXT NOT NULL,
  photo      TEXT,
  lat REAL, lng REAL,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS battery_swaps (
  id            INTEGER PRIMARY KEY,
  client_id     TEXT UNIQUE,
  user_id       INTEGER NOT NULL REFERENCES users(id),
  vehicle_id    INTEGER NOT NULL REFERENCES vehicles(id),
  old_level_pct REAL,
  battery_code  TEXT,
  note          TEXT,
  created_at    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS faults (
  id          INTEGER PRIMARY KEY,
  client_id   TEXT UNIQUE,
  user_id     INTEGER NOT NULL REFERENCES users(id),
  vehicle_id  INTEGER REFERENCES vehicles(id),
  device_id   INTEGER REFERENCES devices(id),
  category    TEXT NOT NULL CHECK (category IN ('screen','player','battery','vehicle','gps','other')),
  severity    TEXT NOT NULL CHECK (severity IN ('low','medium','high','critical')),
  description TEXT NOT NULL,
  photo       TEXT,
  status      TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open','in_progress','resolved')),
  assigned_to TEXT,
  resolution  TEXT,
  created_at  TEXT NOT NULL,
  updated_at  TEXT,
  resolved_at TEXT
);

CREATE TABLE IF NOT EXISTS maintenance (
  id           INTEGER PRIMARY KEY,
  vehicle_id   INTEGER NOT NULL REFERENCES vehicles(id),
  fault_id     INTEGER REFERENCES faults(id),
  kind         TEXT NOT NULL,
  scheduled_on TEXT NOT NULL,
  done_on      TEXT,
  cost         REAL,
  note         TEXT
);

CREATE TABLE IF NOT EXISTS leave_requests (
  id            INTEGER PRIMARY KEY,
  client_id     TEXT UNIQUE,
  user_id       INTEGER NOT NULL REFERENCES users(id),
  type          TEXT NOT NULL CHECK (type IN ('annual','sick','excuse','unpaid')),
  start_date    TEXT NOT NULL,
  end_date      TEXT NOT NULL,
  reason        TEXT,
  status        TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','approved','rejected','cancelled')),
  decided_by    INTEGER REFERENCES users(id),
  decided_at    TEXT,
  decision_note TEXT,
  created_at    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS advances (
  id         INTEGER PRIMARY KEY,
  user_id    INTEGER NOT NULL REFERENCES users(id),
  period     TEXT NOT NULL,          -- YYYY-MM
  amount     REAL NOT NULL CHECK (amount > 0),
  note       TEXT,
  created_by INTEGER REFERENCES users(id),
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS bonus_adjustments (
  id         INTEGER PRIMARY KEY,
  user_id    INTEGER NOT NULL REFERENCES users(id),
  period     TEXT NOT NULL,
  amount     REAL NOT NULL,
  reason     TEXT NOT NULL,
  created_by INTEGER REFERENCES users(id),
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS payroll_records (
  id                INTEGER PRIMARY KEY,
  user_id           INTEGER NOT NULL REFERENCES users(id),
  period            TEXT NOT NULL,
  data              TEXT NOT NULL,    -- hesap dökümü (JSON)
  net_amount        REAL NOT NULL,
  status            TEXT NOT NULL CHECK (status IN ('approved')),
  approved_by       INTEGER REFERENCES users(id),
  approved_at       TEXT NOT NULL,
  UNIQUE (user_id, period)
);

CREATE TABLE IF NOT EXISTS announcements (
  id         INTEGER PRIMARY KEY,
  title      TEXT NOT NULL,
  body       TEXT NOT NULL,
  audience   TEXT NOT NULL DEFAULT 'all' CHECK (audience IN ('all','walk','moto')),
  pinned     INTEGER NOT NULL DEFAULT 0,
  created_by INTEGER REFERENCES users(id),
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS notifications (
  id         INTEGER PRIMARY KEY,
  user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  title      TEXT NOT NULL,
  body       TEXT,
  kind       TEXT NOT NULL DEFAULT 'info',
  read_at    TEXT,
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications(user_id, created_at);

-- Personel <-> yönetim mesaj kanalı (her personel için tek konuşma).
CREATE TABLE IF NOT EXISTS messages (
  id             INTEGER PRIMARY KEY,
  client_id      TEXT UNIQUE,
  staff_id       INTEGER NOT NULL REFERENCES users(id),
  sender_id      INTEGER NOT NULL REFERENCES users(id),
  body           TEXT NOT NULL,
  created_at     TEXT NOT NULL,
  read_by_staff  INTEGER NOT NULL DEFAULT 0,
  read_by_mgmt   INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_messages_staff ON messages(staff_id, created_at);

CREATE TABLE IF NOT EXISTS sos_alerts (
  id         INTEGER PRIMARY KEY,
  client_id  TEXT UNIQUE,
  user_id    INTEGER NOT NULL REFERENCES users(id),
  lat REAL, lng REAL,
  note       TEXT,
  status     TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open','acknowledged','closed')),
  created_at TEXT NOT NULL,
  acked_by   INTEGER REFERENCES users(id),
  acked_at   TEXT,
  closed_at  TEXT
);

CREATE TABLE IF NOT EXISTS audit_log (
  id         INTEGER PRIMARY KEY,
  user_id    INTEGER REFERENCES users(id),
  action     TEXT NOT NULL,
  entity     TEXT,
  entity_id  INTEGER,
  detail     TEXT,
  ip         TEXT,
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_audit_time ON audit_log(created_at);

-- Çevrimdışı senkronizasyon: işlenmiş işlem kimlikleri (idempotency).
CREATE TABLE IF NOT EXISTS sync_ops (
  op_id        TEXT PRIMARY KEY,
  user_id      INTEGER NOT NULL REFERENCES users(id),
  type         TEXT NOT NULL,
  result       TEXT,
  processed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS api_keys (
  id          INTEGER PRIMARY KEY,
  name        TEXT NOT NULL,
  key_hash    TEXT NOT NULL UNIQUE,
  scopes      TEXT NOT NULL,
  created_at  TEXT NOT NULL,
  revoked_at  TEXT
);


-- ===== Saha kontrol altyapısı =====
-- Sefer tarifesi: hangi ekran (araç) hangi günlerde, hangi saat aralığında, hangi güzergâhta olmalı.
CREATE TABLE IF NOT EXISTS timetable_entries (
  id          INTEGER PRIMARY KEY,
  vehicle_id  INTEGER NOT NULL REFERENCES vehicles(id) ON DELETE CASCADE,
  route_id    INTEGER REFERENCES routes(id) ON DELETE SET NULL,
  title       TEXT,
  weekdays    TEXT NOT NULL,          -- ISO gün numaraları: "1,2,3,4,5,6" (1 = Pazartesi)
  start_time  TEXT NOT NULL,          -- HH:MM (Europe/Istanbul)
  end_time    TEXT NOT NULL,
  valid_from  TEXT NOT NULL,          -- YYYY-MM-DD
  valid_to    TEXT,                   -- boşsa süresiz
  corridor_m  REAL,                   -- güzergâha izin verilen uzaklık; boşsa ayardaki değer
  active      INTEGER NOT NULL DEFAULT 1,
  note        TEXT,
  created_by  INTEGER REFERENCES users(id),
  created_at  TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_timetable_vehicle ON timetable_entries(vehicle_id);

-- Ekran kontrol listesi (personel doldurur). items: {"screen_on":"ok"|"fail"|"na", ...}
CREATE TABLE IF NOT EXISTS screen_checks (
  id           INTEGER PRIMARY KEY,
  client_id    TEXT UNIQUE,
  user_id      INTEGER NOT NULL REFERENCES users(id),
  vehicle_id   INTEGER REFERENCES vehicles(id),
  shift_id     INTEGER REFERENCES shifts(id),
  kind         TEXT NOT NULL CHECK (kind IN ('shift_start','periodic','shift_end')),
  items        TEXT NOT NULL,
  failed_count INTEGER NOT NULL DEFAULT 0,
  battery_pct  REAL,
  note         TEXT,
  photo        TEXT,
  lat REAL, lng REAL,
  fault_id     INTEGER REFERENCES faults(id),
  created_at   TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_checks_vehicle ON screen_checks(vehicle_id, created_at);

-- Aksaklıklar: sahada yayını ya da seferi etkileyen olaylar (hava, zabıta, yol kapalı, araç, ekran…).
-- affects_broadcast = 1 ise başlangıç–bitiş arası "yayın kesintisi" sayılır.
CREATE TABLE IF NOT EXISTS incidents (
  id                INTEGER PRIMARY KEY,
  client_id         TEXT UNIQUE,
  user_id           INTEGER REFERENCES users(id),
  created_by        INTEGER REFERENCES users(id),
  vehicle_id        INTEGER REFERENCES vehicles(id),
  category          TEXT NOT NULL CHECK (category IN ('weather','authority','route_blocked','traffic','vehicle','screen','content','power','health','other')),
  affects_broadcast INTEGER NOT NULL DEFAULT 1,
  description       TEXT NOT NULL,
  photo             TEXT,
  lat REAL, lng REAL,
  started_at        TEXT NOT NULL,
  ended_at          TEXT,
  status            TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open','closed')),
  resolution        TEXT,
  closed_by         INTEGER REFERENCES users(id),
  created_at        TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_incidents_vehicle ON incidents(vehicle_id, started_at);

CREATE TABLE IF NOT EXISTS settings (
  key   TEXT PRIMARY KEY,
  value TEXT NOT NULL
);
`;

const DEFAULT_SETTINGS = {
  late_tolerance_min: '10',
  weekly_hours_limit: '45',            // İş Kanunu md. 63: haftalık 45 saat
  overtime_multiplier: '1.5',          // İş Kanunu md. 41: %50 zamlı
  monthly_hours_divisor: '225',        // aylık ücretten saatlik ücrete
  task_bonus_tl: '100',                // tamamlanan görev başına prim (örnek değer)
  punctuality_bonus_tl: '1000',        // ayda hiç geç kalmama primi (örnek değer)
  moto_km_bonus_tl: '1.5',             // motosiklet km primi (örnek değer)
  location_retention_days: '90',       // KVKK saklama süresi: konum
  telemetry_retention_days: '180',
  message_retention_days: '365',
  audit_retention_days: '730',
  offline_after_min: '10',             // bu süre konum gelmezse "çevrim dışı"
  moto_motion_lock_kmh: '8',           // bu hızın üzerinde motosiklet ekranı kilitlenir
  simulation_enabled: '1',
  route_corridor_m: '150',             // sefer uyumu: güzergâha en fazla bu kadar uzak konum "güzergâhta" sayılır
  check_interval_hours: '4',           // mesai içinde ekran kontrolü bu kadar saatte bir istenir
  compliance_ok_pct: '80',             // sefer "uyumlu" sayılması için güzergâhta/yayında kalma oranı (%)
  demo_mode: '1'                       // 0: demo verileri temizlendi, gerçek kullanım
};

let db = null;

function open(file = DB_FILE) {
  if (file !== ':memory:') fs.mkdirSync(path.dirname(file), { recursive: true });
  db = new DatabaseSync(file);
  db.exec('PRAGMA journal_mode = WAL; PRAGMA busy_timeout = 5000;');
  db.exec(SCHEMA);
  const ins = db.prepare('INSERT OR IGNORE INTO settings(key, value) VALUES (?, ?)');
  for (const [k, v] of Object.entries(DEFAULT_SETTINGS)) ins.run(k, v);
  return db;
}

function get() {
  if (!db) open();
  return db;
}

function close() {
  if (db) { db.close(); db = null; }
}

function tx(fn) {
  const d = get();
  d.exec('BEGIN IMMEDIATE');
  try {
    const r = fn(d);
    d.exec('COMMIT');
    return r;
  } catch (e) {
    d.exec('ROLLBACK');
    throw e;
  }
}

function setting(key) {
  const row = get().prepare('SELECT value FROM settings WHERE key = ?').get(key);
  return row ? row.value : DEFAULT_SETTINGS[key];
}
function settingNum(key) { return Number(setting(key)); }

module.exports = { open, get, close, tx, setting, settingNum, DB_FILE, DATA_DIR, SCHEMA, DEFAULT_SETTINGS };
