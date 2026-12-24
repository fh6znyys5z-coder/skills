'use strict';
// KVKK saklama süreleri ve veri yedekleme/geri yükleme.
const fs = require('node:fs');
const path = require('node:path');
const { DatabaseSync } = require('node:sqlite');
const db = require('../db');
const { nowIso } = require('../util');

const REQUIRED_TABLES = ['users', 'shifts', 'tasks', 'locations', 'settings'];

function cutoff(days) { return new Date(Date.now() - days * 86400000).toISOString(); }

// Saklama süresi dolan kişisel verileri siler. Silinen kayıt sayıları denetim kaydına yazılır.
function purgeExpired() {
  const d = db.get();
  const res = {
    locations: d.prepare('DELETE FROM locations WHERE recorded_at < ?').run(cutoff(db.settingNum('location_retention_days'))).changes,
    telemetry: d.prepare('DELETE FROM device_telemetry WHERE recorded_at < ?').run(cutoff(db.settingNum('telemetry_retention_days'))).changes,
    messages: d.prepare('DELETE FROM messages WHERE created_at < ?').run(cutoff(db.settingNum('message_retention_days'))).changes,
    audit: d.prepare('DELETE FROM audit_log WHERE created_at < ?').run(cutoff(db.settingNum('audit_retention_days'))).changes,
    tokens: d.prepare('DELETE FROM auth_tokens WHERE expires_at < ?').run(nowIso()).changes,
    sync_ops: d.prepare('DELETE FROM sync_ops WHERE processed_at < ?').run(cutoff(30)).changes,
    notifications: d.prepare('DELETE FROM notifications WHERE read_at IS NOT NULL AND created_at < ?').run(cutoff(90)).changes
  };
  return res;
}

function backupDir() {
  const dir = path.join(path.dirname(db.DB_FILE), 'backups');
  fs.mkdirSync(dir, { recursive: true });
  return dir;
}

function backupNow(label = 'manual') {
  const stamp = new Date().toISOString().replace(/[-:]/g, '').replace(/\..+/, '').replace('T', '-');
  const file = path.join(backupDir(), `pixel-field-${stamp}-${label}.db`);
  db.get().exec(`VACUUM INTO '${file.replace(/'/g, "''")}'`);
  // Otomatik yedeklerden son 14 tanesi tutulur.
  const autos = listBackups().filter(b => b.name.includes('-auto')).slice(14);
  for (const b of autos) fs.rmSync(path.join(backupDir(), b.name), { force: true });
  copyToMirror(file);
  return { name: path.basename(file), size: fs.statSync(file).size };
}

// İkinci kopya (ör. iCloud Drive klasörü): PIXEL_BACKUP_COPY_DIR. Son 30 kopya tutulur.
// Kopyalanamazsa (izin, disk) uygulama çalışmaya devam eder; hata Ayarlar'da gösterilir.
const mirror = { last_copy_at: null, last_error: null };
function copyDir() { return process.env.PIXEL_BACKUP_COPY_DIR || null; }
function copyToMirror(file) {
  const dir = copyDir();
  if (!dir) return;
  try {
    fs.mkdirSync(dir, { recursive: true });
    fs.copyFileSync(file, path.join(dir, path.basename(file)));
    const old = fs.readdirSync(dir).filter(f => /^pixel-field-.*\.db$/.test(f)).sort().reverse().slice(30);
    for (const f of old) fs.rmSync(path.join(dir, f), { force: true });
    mirror.last_copy_at = nowIso(); mirror.last_error = null;
  } catch (e) {
    mirror.last_error = e.code === 'EPERM' || e.code === 'EACCES' ? 'İzin verilmedi (macOS gizlilik ayarı). Ayrıntı: ' + e.message : e.message;
    console.error('[yedek kopyası]', mirror.last_error);
  }
}
function copyInfo() { return { dir: copyDir(), ...mirror }; }

// Bilgisayar kapalı/uykudayken atlanan günlük yedeği telafi eder: son otomatik yedek 20 saatten eskiyse alır.
function backupIfDue() {
  const last = listBackups().find(b => b.name.includes('-auto'));
  if (!last || Date.now() - new Date(last.created_at).getTime() > 20 * 3600000) return backupNow('auto');
  return null;
}

function listBackups() {
  const dir = backupDir();
  return fs.readdirSync(dir).filter(f => f.endsWith('.db')).map(name => {
    const st = fs.statSync(path.join(dir, name));
    return { name, size: st.size, created_at: st.mtime.toISOString() };
  }).sort((a, b) => b.name.localeCompare(a.name));
}

function backupPath(name) {
  if (!/^pixel-field-[\w-]+\.db$/.test(name)) return null;
  const p = path.join(backupDir(), name);
  return fs.existsSync(p) ? p : null;
}

// Yüklenen yedeği doğrular (bütünlük + şema), mevcut veritabanının güvenlik yedeğini
// alır ve sonra değiştirir.
function restoreFromBuffer(buf) {
  if (!buf || buf.length < 100 || buf.subarray(0, 15).toString() !== 'SQLite format 3') {
    throw Object.assign(new Error('Geçerli bir PiXeL FIELD yedek dosyası değil.'), { status: 400 });
  }
  const tmp = path.join(backupDir(), `.restore-${Date.now()}.db`);
  fs.writeFileSync(tmp, buf);
  try {
    const t = new DatabaseSync(tmp);
    const ok = t.prepare('PRAGMA integrity_check').get();
    const tables = t.prepare("SELECT name FROM sqlite_master WHERE type='table'").all().map(r => r.name);
    t.close();
    if (Object.values(ok)[0] !== 'ok') throw new Error('Yedek dosyası bozuk (integrity_check).');
    const missing = REQUIRED_TABLES.filter(x => !tables.includes(x));
    if (missing.length) throw new Error('Yedekte eksik tablolar: ' + missing.join(', '));
  } catch (e) {
    fs.rmSync(tmp, { force: true });
    throw Object.assign(e, { status: 400 });
  }
  const safety = backupNow('pre-restore');
  db.close();
  for (const ext of ['-wal', '-shm']) fs.rmSync(db.DB_FILE + ext, { force: true });
  fs.renameSync(tmp, db.DB_FILE);
  db.open(db.DB_FILE);
  return { restored: true, safety_backup: safety.name };
}

let timers = [];
function startScheduler() {
  stopScheduler();
  const hourly = setInterval(() => { try { purgeExpired(); } catch (e) { console.error('[purge]', e.message); } }, 3600000);
  const daily = setInterval(() => { try { backupIfDue(); } catch (e) { console.error('[backup]', e.message); } }, 3600000);
  const first = setTimeout(() => { try { backupIfDue(); } catch (e) { console.error('[backup]', e.message); } }, 60000);
  timers = [hourly, daily, first];
  for (const t of timers) t.unref?.();
}
function stopScheduler() { for (const t of timers) { clearInterval(t); clearTimeout(t); } timers = []; }

module.exports = { purgeExpired, backupNow, backupIfDue, copyInfo, listBackups, backupPath, restoreFromBuffer, startScheduler, stopScheduler };
