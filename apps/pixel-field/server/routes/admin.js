'use strict';
// Yönetici paneli API'si. Roller: admin (tam yetki), manager (operasyon + onaylar).
// Sistem ayarları, yedekleme/geri yükleme, API anahtarları ve onaylı bordroyu geri açma yalnızca admin içindir.
const express = require('express');
const db = require('../db');
const hr = require('../services/hr');
const live = require('../services/live');
const shifts = require('../services/shifts');
const reports = require('../services/reports');
const maint = require('../services/maintenance');
const { requireAuth, requireRole, hashPassword, validatePasswordStrength, publicUser, audit, createApiKey } = require('../auth');
const { localDate, localMonth, addDays, nowIso, randomToken, sha256, pathDistanceM, HttpError } = require('../util');

const r = express.Router();
r.use(requireAuth, requireRole('admin', 'manager'));
const adminOnly = requireRole('admin');

const A = (req, action, entity, id, detail) => audit(req.user.id, action, entity, id, detail, req.ip);
const reqStr = (v, field, max = 200) => {
  if (v == null || String(v).trim() === '') throw new HttpError(400, `${field} zorunludur.`);
  return String(v).trim().slice(0, max);
};
const optStr = (v, max = 500) => (v == null || String(v).trim() === '' ? null : String(v).trim().slice(0, max));
const isDate = s => /^\d{4}-\d{2}-\d{2}$/.test(s || '');
const isTime = s => /^([01]\d|2[0-3]):[0-5]\d$/.test(s || '');
const isPeriod = s => /^\d{4}-\d{2}$/.test(s || '');
const one = (sql, ...a) => db.get().prepare(sql).get(...a);
const all = (sql, ...a) => db.get().prepare(sql).all(...a);
const run = (sql, ...a) => db.get().prepare(sql).run(...a);

// ---------- Genel bakış ve canlı harita ----------
r.get('/overview', (req, res) => {
  const today = localDate(new Date());
  const staff = live.liveStaff();
  const counts = staff.reduce((m, s) => (m[s.status] = (m[s.status] || 0) + 1, m), {});
  const att = hr.attendance(today, today);
  res.json({
    today, counts, total_staff: staff.length,
    late_today: att.filter(a => a.status === 'late').length,
    absent_today: att.filter(a => ['absent', 'not_started'].includes(a.status)).length,
    tasks_today: one(`SELECT COUNT(*) total, SUM(status='done') done FROM tasks WHERE due_date = ? AND status <> 'cancelled'`, today),
    open_faults: one("SELECT COUNT(*) n FROM faults WHERE status <> 'resolved'").n,
    pending_leaves: one("SELECT COUNT(*) n FROM leave_requests WHERE status = 'pending'").n,
    open_incidents: one("SELECT COUNT(*) n FROM incidents WHERE status = 'open'").n,
    open_sos: all(`SELECT s.*, u.name, u.staff_no FROM sos_alerts s JOIN users u ON u.id = s.user_id WHERE s.status <> 'closed' ORDER BY s.created_at DESC`),
    unread_messages: one('SELECT COUNT(*) n FROM messages WHERE read_by_mgmt = 0').n,
    vehicles: one(`SELECT COUNT(*) total, SUM(status='active') active, SUM(status='maintenance') maintenance FROM vehicles`),
    recent_faults: all(`SELECT f.id, f.category, f.severity, f.status, f.description, f.created_at, v.code vehicle_code, u.name FROM faults f
      LEFT JOIN vehicles v ON v.id = f.vehicle_id JOIN users u ON u.id = f.user_id ORDER BY f.created_at DESC LIMIT 5`)
  });
});

r.get('/live', (req, res) => {
  res.json({
    generated_at: nowIso(),
    staff: live.liveStaff(),
    zones: all('SELECT * FROM zones WHERE active = 1'),
    sos: all(`SELECT s.*, u.name, u.staff_no FROM sos_alerts s JOIN users u ON u.id = s.user_id WHERE s.status <> 'closed'`),
    simulation_enabled: db.setting('simulation_enabled') === '1'
  });
});

r.get('/devices', (req, res) => res.json(live.deviceStatus()));

r.post('/devices', adminOnly, (req, res) => {
  const b = req.body || {};
  if (!['player', 'battery', 'gps'].includes(b.kind)) throw new HttpError(400, 'Cihaz türü geçersiz.');
  if (!['hardware', 'simulation'].includes(b.source)) throw new HttpError(400, 'Cihaz kaynağı (gerçek donanım/simülasyon) seçilmeli.');
  const code = reqStr(b.code, 'Cihaz kodu', 40).toUpperCase();
  let apiKey = null;
  if (b.source === 'hardware') apiKey = 'pxd_' + randomToken(24);
  const x = run('INSERT INTO devices(code, kind, vehicle_id, source, api_key_hash) VALUES (?,?,?,?,?)', code, b.kind, b.vehicle_id || null, b.source, apiKey ? sha256(apiKey) : null);
  A(req, 'device_create', 'device', Number(x.lastInsertRowid), { code, source: b.source });
  res.json({ id: Number(x.lastInsertRowid), code, api_key: apiKey, note: apiKey ? 'Bu anahtar yalnızca bir kez gösterilir. Cihaz yazılımına X-Device-Key başlığı olarak girin.' : null });
});

r.post('/devices/:id/rotate-key', adminOnly, (req, res) => {
  const dv = one('SELECT * FROM devices WHERE id = ?', req.params.id);
  if (!dv) throw new HttpError(404, 'Cihaz bulunamadı.');
  if (dv.source !== 'hardware') throw new HttpError(400, 'Simülasyon cihazlarına API anahtarı verilmez.');
  const key = 'pxd_' + randomToken(24);
  run('UPDATE devices SET api_key_hash = ? WHERE id = ?', sha256(key), dv.id);
  A(req, 'device_key_rotate', 'device', dv.id);
  res.json({ api_key: key });
});

r.get('/devices/:id/telemetry', (req, res) => {
  res.json(all('SELECT * FROM device_telemetry WHERE device_id = ? ORDER BY recorded_at DESC LIMIT 200', req.params.id));
});

// ---------- Personel ----------
r.get('/users', (req, res) => {
  const rows = all(`SELECT u.*, v.code vehicle_code, v.id vehicle_id, z.name zone_name FROM users u
    LEFT JOIN vehicles v ON v.assigned_user_id = u.id LEFT JOIN zones z ON z.id = u.zone_id ORDER BY u.role, u.staff_no`);
  res.json(rows.map(u => ({ ...publicUser(u), vehicle_code: u.vehicle_code, vehicle_id: u.vehicle_id, zone_name: u.zone_name, last_login: (one("SELECT created_at FROM audit_log WHERE user_id = ? AND action = 'login' ORDER BY created_at DESC LIMIT 1", u.id) || {}).created_at || null })));
});

function nextStaffNo(unit) {
  const prefix = unit === 'moto' ? 'PM' : unit === 'walk' ? 'PW' : 'PY';
  const rows = all('SELECT staff_no FROM users WHERE staff_no LIKE ?', prefix + '%');
  const max = rows.reduce((m, x) => Math.max(m, Number(x.staff_no.replace(/\D/g, '')) || 0), 0);
  return `${prefix}${String(max + 1).padStart(3, '0')}`;
}

r.post('/users', (req, res) => {
  const b = req.body || {};
  const role = b.role || 'staff';
  if (!['staff', 'manager', 'admin'].includes(role)) throw new HttpError(400, 'Geçersiz rol.');
  if (role !== 'staff' && req.user.role !== 'admin') throw new HttpError(403, 'Yönetici hesabını yalnızca sistem yöneticisi oluşturabilir.');
  if (role === 'staff' && !['walk', 'moto'].includes(b.unit_type)) throw new HttpError(400, 'Birim (PiXeL Walk / PiXeL Moto) seçilmeli.');
  const name = reqStr(b.name, 'Ad soyad', 80);
  const staffNo = (optStr(b.staff_no, 12) || nextStaffNo(role === 'staff' ? b.unit_type : null)).toUpperCase();
  if (one('SELECT id FROM users WHERE staff_no = ?', staffNo)) throw new HttpError(409, 'Bu personel numarası kullanılıyor.');
  let pw = b.password;
  let generated = false;
  if (!pw) { pw = 'Px' + randomToken(6) + '7'; generated = true; }
  const weak = validatePasswordStrength(pw);
  if (weak) throw new HttpError(400, weak);
  const salary = Number(b.base_salary || 0);
  if (!(salary >= 0)) throw new HttpError(400, 'Temel ücret geçersiz.');
  const x = run(`INSERT INTO users(staff_no, name, role, unit_type, phone, password_hash, base_salary, zone_id, hired_on)
    VALUES (?,?,?,?,?,?,?,?,?)`, staffNo, name, role, role === 'staff' ? b.unit_type : null, optStr(b.phone, 20), hashPassword(pw), salary, b.zone_id || null, b.hired_on || localDate(new Date()));
  A(req, 'user_create', 'user', Number(x.lastInsertRowid), { staffNo, role });
  res.json({ id: Number(x.lastInsertRowid), staff_no: staffNo, initial_password: generated ? pw : undefined });
});

r.put('/users/:id', (req, res) => {
  const u = one('SELECT * FROM users WHERE id = ?', req.params.id);
  if (!u) throw new HttpError(404, 'Personel bulunamadı.');
  if (u.role !== 'staff' && req.user.role !== 'admin') throw new HttpError(403, 'Yönetici hesaplarını yalnızca sistem yöneticisi düzenleyebilir.');
  const b = req.body || {};
  const fields = {
    name: b.name != null ? reqStr(b.name, 'Ad soyad', 80) : u.name,
    phone: b.phone !== undefined ? optStr(b.phone, 20) : u.phone,
    unit_type: u.role === 'staff' && ['walk', 'moto'].includes(b.unit_type) ? b.unit_type : u.unit_type,
    base_salary: b.base_salary != null ? Number(b.base_salary) : u.base_salary,
    zone_id: b.zone_id !== undefined ? (b.zone_id || null) : u.zone_id
  };
  if (!(fields.base_salary >= 0)) throw new HttpError(400, 'Temel ücret geçersiz.');
  run('UPDATE users SET name = ?, phone = ?, unit_type = ?, base_salary = ?, zone_id = ? WHERE id = ?', fields.name, fields.phone, fields.unit_type, fields.base_salary, fields.zone_id, u.id);
  A(req, 'user_update', 'user', u.id, Object.fromEntries(Object.entries(fields).filter(([k, v]) => v !== u[k])));
  res.json({ ok: true });
});

r.post('/users/:id/status', (req, res) => {
  const u = one('SELECT * FROM users WHERE id = ?', req.params.id);
  if (!u) throw new HttpError(404, 'Personel bulunamadı.');
  if (u.id === req.user.id) throw new HttpError(400, 'Kendi hesabınızı pasifleştiremezsiniz.');
  if (u.role !== 'staff' && req.user.role !== 'admin') throw new HttpError(403, 'Yetkiniz yok.');
  const active = req.body?.active ? 1 : 0;
  db.tx(() => {
    run('UPDATE users SET active = ? WHERE id = ?', active, u.id);
    if (!active) {
      run('DELETE FROM auth_tokens WHERE user_id = ?', u.id);
      run('UPDATE vehicles SET assigned_user_id = NULL WHERE assigned_user_id = ?', u.id);
      const s = shifts.activeShift(u.id);
      if (s) run('UPDATE shifts SET end_at = ?, note = COALESCE(note, ?) WHERE id = ?', nowIso(), 'Hesap pasifleştirildiği için yönetici tarafından kapatıldı', s.id);
    }
  });
  A(req, active ? 'user_activate' : 'user_deactivate', 'user', u.id);
  res.json({ ok: true });
});

r.post('/users/:id/reset-password', (req, res) => {
  const u = one('SELECT * FROM users WHERE id = ?', req.params.id);
  if (!u) throw new HttpError(404, 'Personel bulunamadı.');
  if (u.role !== 'staff' && req.user.role !== 'admin') throw new HttpError(403, 'Yetkiniz yok.');
  const pw = 'Px' + randomToken(6) + '7';
  run('UPDATE users SET password_hash = ? WHERE id = ?', hashPassword(pw), u.id);
  run('DELETE FROM auth_tokens WHERE user_id = ?', u.id);
  A(req, 'password_reset', 'user', u.id);
  res.json({ temporary_password: pw });
});

// ---------- Araçlar ----------
r.get('/vehicles', (req, res) => {
  res.json(all(`SELECT v.*, u.name user_name, u.staff_no,
    (SELECT COUNT(*) FROM faults f WHERE f.vehicle_id = v.id AND f.status <> 'resolved') open_faults
    FROM vehicles v LEFT JOIN users u ON u.id = v.assigned_user_id ORDER BY v.type DESC, v.code`));
});

r.post('/vehicles', (req, res) => {
  const b = req.body || {};
  if (!['walk', 'moto'].includes(b.type)) throw new HttpError(400, 'Araç türü seçilmeli.');
  const prefix = b.type === 'moto' ? 'MOTO' : 'WALK';
  const n = all('SELECT code FROM vehicles WHERE type = ?', b.type).reduce((m, x) => Math.max(m, Number(x.code.replace(/\D/g, '')) || 0), 0) + 1;
  const code = (optStr(b.code, 20) || `${prefix}-${String(n).padStart(2, '0')}`).toUpperCase();
  if (one('SELECT id FROM vehicles WHERE code = ?', code)) throw new HttpError(409, 'Bu araç kodu kullanılıyor.');
  const label = optStr(b.label, 80) || (b.type === 'moto' ? `PiXeL Moto ${String(n).padStart(2, '0')}` : `PiXeL Walk ${String(n).padStart(2, '0')}`);
  const sim = b.source === 'simulation';
  const id = db.tx(() => {
    const x = run('INSERT INTO vehicles(code, type, label) VALUES (?,?,?)', code, b.type, label);
    const vid = Number(x.lastInsertRowid);
    // Her ünite için cihaz kayıtları oluşturulur. Varsayılan: gerçek donanım (veri gelene kadar "bilinmiyor").
    for (const kind of ['player', 'battery', 'gps']) {
      run('INSERT INTO devices(code, kind, vehicle_id, source) VALUES (?,?,?,?)', `${code}-${kind.toUpperCase()}`, kind, vid, sim ? 'simulation' : 'hardware');
    }
    return vid;
  });
  A(req, 'vehicle_create', 'vehicle', id, { code });
  res.json({ id, code });
});

r.put('/vehicles/:id', (req, res) => {
  const v = one('SELECT * FROM vehicles WHERE id = ?', req.params.id);
  if (!v) throw new HttpError(404, 'Araç bulunamadı.');
  const b = req.body || {};
  const status = b.status && ['active', 'maintenance', 'passive'].includes(b.status) ? b.status : v.status;
  let uid = v.assigned_user_id;
  if (b.assigned_user_id !== undefined) {
    uid = b.assigned_user_id ? Number(b.assigned_user_id) : null;
    if (uid) {
      const u = one('SELECT * FROM users WHERE id = ? AND role = ? AND active = 1', uid, 'staff');
      if (!u) throw new HttpError(400, 'Atanacak personel bulunamadı ya da pasif.');
      if (u.unit_type !== v.type) throw new HttpError(400, `Bu araç ${v.type === 'moto' ? 'PiXeL Moto' : 'PiXeL Walk'} personeline atanabilir.`);
    }
  }
  if (status === 'passive') uid = null;
  db.tx(() => {
    if (uid) run('UPDATE vehicles SET assigned_user_id = NULL WHERE assigned_user_id = ? AND id <> ?', uid, v.id);
    run('UPDATE vehicles SET status = ?, assigned_user_id = ?, label = ?, notes = ? WHERE id = ?', status, uid, optStr(b.label, 80) || v.label, b.notes !== undefined ? optStr(b.notes) : v.notes, v.id);
  });
  if (uid && uid !== v.assigned_user_id) hr.notify(uid, 'Araç ataması', `${v.label} (${v.code}) size atandı.`, 'info');
  A(req, 'vehicle_update', 'vehicle', v.id, { status, assigned_user_id: uid });
  res.json({ ok: true });
});

// ---------- Bölgeler ve güzergâhlar ----------
r.get('/zones', (req, res) => res.json(all('SELECT * FROM zones ORDER BY name')));
r.post('/zones', (req, res) => {
  const b = req.body || {};
  const lat = Number(b.lat), lng = Number(b.lng), rad = Number(b.radius_m);
  if (!(Math.abs(lat) <= 90 && Math.abs(lng) <= 180 && rad >= 50 && rad <= 20000)) throw new HttpError(400, 'Koordinat veya yarıçap (50–20000 m) geçersiz.');
  const x = run('INSERT INTO zones(name, lat, lng, radius_m, color) VALUES (?,?,?,?,?)', reqStr(b.name, 'Bölge adı', 60), lat, lng, rad, optStr(b.color, 9) || '#168BFF');
  A(req, 'zone_create', 'zone', Number(x.lastInsertRowid));
  res.json({ id: Number(x.lastInsertRowid) });
});
r.put('/zones/:id', (req, res) => {
  const z = one('SELECT * FROM zones WHERE id = ?', req.params.id);
  if (!z) throw new HttpError(404, 'Bölge bulunamadı.');
  const b = req.body || {};
  const rad = b.radius_m != null ? Number(b.radius_m) : z.radius_m;
  if (!(rad >= 50 && rad <= 20000)) throw new HttpError(400, 'Yarıçap 50–20000 m olmalı.');
  run('UPDATE zones SET name = ?, radius_m = ?, active = ?, lat = ?, lng = ? WHERE id = ?', optStr(b.name, 60) || z.name, rad,
    b.active === undefined ? z.active : (b.active ? 1 : 0), b.lat != null ? Number(b.lat) : z.lat, b.lng != null ? Number(b.lng) : z.lng, z.id);
  A(req, 'zone_update', 'zone', z.id);
  res.json({ ok: true });
});

r.get('/routes', (req, res) => res.json(all('SELECT r.*, z.name zone_name FROM routes r LEFT JOIN zones z ON z.id = r.zone_id ORDER BY r.name').map(x => ({ ...x, points: JSON.parse(x.points) }))));
r.post('/routes', (req, res) => {
  const b = req.body || {};
  const pts = b.points;
  if (!Array.isArray(pts) || pts.length < 2 || pts.length > 500 || !pts.every(p => Array.isArray(p) && Math.abs(p[0]) <= 90 && Math.abs(p[1]) <= 180)) {
    throw new HttpError(400, 'Güzergâh en az 2 noktadan oluşmalı (haritaya tıklayarak ekleyin).');
  }
  const x = run('INSERT INTO routes(name, zone_id, points, unit_type) VALUES (?,?,?,?)', reqStr(b.name, 'Güzergâh adı', 80), b.zone_id || null,
    JSON.stringify(pts.map(p => [Number(p[0]), Number(p[1])])), ['walk', 'moto'].includes(b.unit_type) ? b.unit_type : null);
  A(req, 'route_create', 'route', Number(x.lastInsertRowid));
  res.json({ id: Number(x.lastInsertRowid) });
});

// ---------- Görevler ----------
r.get('/tasks', (req, res) => {
  const q = req.query;
  const where = ['1=1'], args = [];
  if (q.user_id) { where.push('t.assigned_user_id = ?'); args.push(q.user_id); }
  if (q.status) { where.push('t.status = ?'); args.push(q.status); }
  if (isDate(q.from)) { where.push('t.due_date >= ?'); args.push(q.from); }
  if (isDate(q.to)) { where.push('t.due_date <= ?'); args.push(q.to); }
  res.json(all(`SELECT t.*, u.name user_name, u.staff_no, u.unit_type, r.name route_name, v.code vehicle_code FROM tasks t
    JOIN users u ON u.id = t.assigned_user_id LEFT JOIN routes r ON r.id = t.route_id LEFT JOIN vehicles v ON v.id = t.vehicle_id
    WHERE ${where.join(' AND ')} ORDER BY t.due_date DESC, t.id DESC LIMIT 500`, ...args));
});

// Görev oluşturma. Birden fazla personele aynı anda atanabilir; tekrarlı görevlerde
// (günlük/haftalık/aylık) "repeat_until" tarihine kadar ayrı görev kayıtları üretilir.
r.post('/tasks', (req, res) => {
  const b = req.body || {};
  const title = reqStr(b.title, 'Görev başlığı', 120);
  if (!['daily', 'weekly', 'monthly', 'once'].includes(b.period)) throw new HttpError(400, 'Görev periyodu seçilmeli.');
  if (!isDate(b.due_date)) throw new HttpError(400, 'Görev tarihi zorunludur.');
  const userIds = [].concat(b.user_ids || b.assigned_user_id || []).map(Number).filter(Boolean);
  if (!userIds.length) throw new HttpError(400, 'En az bir personel seçin.');
  const until = isDate(b.repeat_until) ? b.repeat_until : b.due_date;
  if (until < b.due_date) throw new HttpError(400, 'Tekrar bitiş tarihi görev tarihinden önce olamaz.');
  const dates = [];
  for (let d = b.due_date; d <= until && dates.length < 62;) {
    dates.push(d);
    if (b.period === 'daily') d = addDays(d, 1);
    else if (b.period === 'weekly') d = addDays(d, 7);
    else if (b.period === 'monthly') { const [y, m, dd] = d.split('-').map(Number); const n = new Date(Date.UTC(y, m, dd)); d = n.toISOString().slice(0, 10); }
    else break;
  }
  const route = b.route_id ? one('SELECT * FROM routes WHERE id = ?', b.route_id) : null;
  if (b.route_id && !route) throw new HttpError(400, 'Güzergâh bulunamadı.');
  const created = db.tx(() => {
    const ids = [];
    for (const uid of userIds) {
      const u = one("SELECT * FROM users WHERE id = ? AND role = 'staff' AND active = 1", uid);
      if (!u) throw new HttpError(400, 'Seçilen personellerden biri bulunamadı veya pasif.');
      const v = one('SELECT id FROM vehicles WHERE assigned_user_id = ?', uid);
      for (const d of dates) {
        const x = run(`INSERT INTO tasks(title, description, period, assigned_user_id, vehicle_id, route_id, due_date, created_by, created_at)
          VALUES (?,?,?,?,?,?,?,?,?)`, title, optStr(b.description, 2000), b.period, uid, v ? v.id : null, route ? route.id : null, d, req.user.id, nowIso());
        ids.push(Number(x.lastInsertRowid));
      }
      hr.notify(uid, 'Yeni görev', `${title} · ${dates.length > 1 ? `${dates.length} tekrar, ilk: ${dates[0]}` : dates[0]}`, 'info');
    }
    return ids;
  });
  A(req, 'task_create', 'task', created[0], { count: created.length, users: userIds });
  res.json({ created: created.length, ids: created });
});

r.put('/tasks/:id', (req, res) => {
  const t = one('SELECT * FROM tasks WHERE id = ?', req.params.id);
  if (!t) throw new HttpError(404, 'Görev bulunamadı.');
  const b = req.body || {};
  if (b.status === 'cancelled') {
    run("UPDATE tasks SET status = 'cancelled' WHERE id = ?", t.id);
    hr.notify(t.assigned_user_id, 'Görev iptal edildi', t.title, 'warning');
    A(req, 'task_cancel', 'task', t.id);
    return res.json({ ok: true });
  }
  let uid = t.assigned_user_id;
  if (b.assigned_user_id && Number(b.assigned_user_id) !== uid) {
    const u = one("SELECT * FROM users WHERE id = ? AND role = 'staff' AND active = 1", b.assigned_user_id);
    if (!u) throw new HttpError(400, 'Personel bulunamadı.');
    uid = u.id;
    hr.notify(uid, 'Görev size devredildi', t.title, 'info');
  }
  run('UPDATE tasks SET title = ?, description = ?, due_date = ?, route_id = ?, assigned_user_id = ? WHERE id = ?',
    optStr(b.title, 120) || t.title, b.description !== undefined ? optStr(b.description, 2000) : t.description,
    isDate(b.due_date) ? b.due_date : t.due_date, b.route_id !== undefined ? (b.route_id || null) : t.route_id, uid, t.id);
  A(req, 'task_update', 'task', t.id);
  res.json({ ok: true });
});

// ---------- Vardiya planlama ----------
r.get('/shift-plans', (req, res) => {
  const from = isDate(req.query.from) ? req.query.from : localDate(new Date());
  const to = isDate(req.query.to) ? req.query.to : addDays(from, 6);
  res.json(all(`SELECT p.*, u.name, u.staff_no, u.unit_type, z.name zone_name FROM shift_plans p JOIN users u ON u.id = p.user_id
    LEFT JOIN zones z ON z.id = p.zone_id WHERE p.date BETWEEN ? AND ? ORDER BY p.date, u.staff_no`, from, to));
});

r.post('/shift-plans', (req, res) => {
  const b = req.body || {};
  const users = [].concat(b.user_ids || b.user_id || []).map(Number).filter(Boolean);
  const dates = [].concat(b.dates || b.date || []).filter(isDate);
  if (!users.length || !dates.length) throw new HttpError(400, 'Personel ve tarih seçin.');
  if (!isTime(b.start_time) || !isTime(b.end_time)) throw new HttpError(400, 'Başlangıç ve bitiş saati SS:DD biçiminde olmalı.');
  if (b.end_time <= b.start_time) throw new HttpError(400, 'Bitiş saati başlangıçtan sonra olmalı.');
  let n = 0;
  db.tx(() => {
    for (const uid of users) for (const d of dates) {
      run(`INSERT INTO shift_plans(user_id, date, start_time, end_time, zone_id, note) VALUES (?,?,?,?,?,?)
        ON CONFLICT(user_id, date) DO UPDATE SET start_time = excluded.start_time, end_time = excluded.end_time, zone_id = excluded.zone_id, note = excluded.note`,
        uid, d, b.start_time, b.end_time, b.zone_id || null, optStr(b.note, 200));
      n++;
    }
  });
  for (const uid of users) hr.notify(uid, 'Vardiya planı güncellendi', `${dates.length} gün · ${b.start_time}–${b.end_time}`, 'info');
  A(req, 'shift_plan_upsert', 'shift_plan', null, { users, dates, start: b.start_time, end: b.end_time });
  res.json({ saved: n });
});

r.delete('/shift-plans/:id', (req, res) => {
  const p = one('SELECT * FROM shift_plans WHERE id = ?', req.params.id);
  if (!p) throw new HttpError(404, 'Plan bulunamadı.');
  run('DELETE FROM shift_plans WHERE id = ?', p.id);
  A(req, 'shift_plan_delete', 'shift_plan', p.id, { user_id: p.user_id, date: p.date });
  res.json({ ok: true });
});

// ---------- Mesai kayıtları, GPS geçmişi ----------
r.get('/shifts', (req, res) => {
  const to = isDate(req.query.to) ? req.query.to : localDate(new Date());
  const from = isDate(req.query.from) ? req.query.from : addDays(to, -7);
  const list = shifts.shiftsInRange(req.query.user_id ? Number(req.query.user_id) : null, from, to);
  const names = Object.fromEntries(all('SELECT id, name, staff_no, unit_type FROM users').map(u => [u.id, u]));
  res.json(list.reverse().map(s => {
    const br = shifts.breaksOf(s.id);
    return { ...s, user: names[s.user_id], break_count: br.length, break_min: Math.round(br.reduce((m, b) => m + ((b.end_at ? new Date(b.end_at) : new Date()) - new Date(b.start_at)), 0) / 60000), worked_ms: shifts.shiftWorkedMs(s, br) };
  }));
});

r.get('/shifts/:id/track', (req, res) => {
  const s = one('SELECT s.*, u.name, u.staff_no FROM shifts s JOIN users u ON u.id = s.user_id WHERE s.id = ?', req.params.id);
  if (!s) throw new HttpError(404, 'Mesai bulunamadı.');
  const pts = all('SELECT lat, lng, speed_kmh, accuracy_m, recorded_at, source, in_zone FROM locations WHERE shift_id = ? ORDER BY recorded_at', s.id);
  A(req, 'gps_history_view', 'shift', s.id, { user_id: s.user_id });
  res.json({ shift: s, points: pts, breaks: shifts.breaksOf(s.id), source: s.location_source, distance_km: Math.round(pathDistanceM(pts) / 10) / 100 });
});

r.get('/attendance', (req, res) => {
  const to = isDate(req.query.to) ? req.query.to : localDate(new Date());
  const from = isDate(req.query.from) ? req.query.from : addDays(to, -30);
  res.json(hr.attendance(from, to, req.query.user_id ? Number(req.query.user_id) : null).filter(x => x.status !== 'upcoming').reverse());
});

r.get('/performance', (req, res) => {
  const to = isDate(req.query.to) ? req.query.to : localDate(new Date());
  const from = isDate(req.query.from) ? req.query.from : addDays(to, -30);
  res.json({ from, to, rows: hr.performance(from, to) });
});

// ---------- Hak ediş / prim ----------
r.get('/payroll', (req, res) => {
  const period = isPeriod(req.query.period) ? req.query.period : localMonth(new Date());
  const users = all("SELECT id FROM users WHERE role = 'staff' ORDER BY active DESC, staff_no");
  res.json({ period, rows: users.map(u => hr.computePayroll(u.id, period)), settings: Object.fromEntries(all("SELECT * FROM settings WHERE key IN ('task_bonus_tl','punctuality_bonus_tl','moto_km_bonus_tl','overtime_multiplier','weekly_hours_limit','monthly_hours_divisor')").map(x => [x.key, x.value])) });
});

r.get('/payroll/:userId', (req, res) => {
  const period = isPeriod(req.query.period) ? req.query.period : localMonth(new Date());
  res.json({ ...hr.computePayroll(Number(req.params.userId), period), advances: all('SELECT * FROM advances WHERE user_id = ? AND period = ?', req.params.userId, period), adjustments: all('SELECT * FROM bonus_adjustments WHERE user_id = ? AND period = ?', req.params.userId, period) });
});

r.post('/payroll/approve', (req, res) => {
  const period = req.body?.period;
  if (!isPeriod(period)) throw new HttpError(400, 'Dönem (YYYY-AA) zorunlu.');
  const ids = [].concat(req.body.user_ids || []).map(Number).filter(Boolean);
  const targets = ids.length ? ids : all("SELECT id FROM users WHERE role = 'staff'").map(x => x.id);
  let n = 0;
  db.tx(() => {
    for (const uid of targets) {
      if (one('SELECT id FROM payroll_records WHERE user_id = ? AND period = ?', uid, period)) continue;
      const p = hr.computePayroll(uid, period);
      if (!p.stats.shift_count && !p.lines.some(l => l.code === 'advance')) continue;
      run(`INSERT INTO payroll_records(user_id, period, data, net_amount, status, approved_by, approved_at) VALUES (?,?,?,?, 'approved', ?, ?)`,
        uid, period, JSON.stringify({ lines: p.lines, gross: p.gross, deductions: p.deductions, net: p.net, stats: p.stats }), p.net, req.user.id, nowIso());
      hr.notify(uid, 'Hak ediş onaylandı', `${period} dönemi net hak edişiniz: ${p.net.toLocaleString('tr-TR')} TL`, 'success');
      n++;
    }
  });
  A(req, 'payroll_approve', 'payroll', null, { period, count: n });
  res.json({ approved: n });
});

r.post('/payroll/reopen', adminOnly, (req, res) => {
  const { period, user_id } = req.body || {};
  if (!isPeriod(period) || !user_id) throw new HttpError(400, 'Dönem ve personel zorunlu.');
  const x = run('DELETE FROM payroll_records WHERE user_id = ? AND period = ?', user_id, period);
  A(req, 'payroll_reopen', 'payroll', Number(user_id), { period });
  res.json({ reopened: x.changes });
});

const lockedCheck = (uid, period) => {
  if (one('SELECT id FROM payroll_records WHERE user_id = ? AND period = ?', uid, period)) {
    throw new HttpError(409, 'Bu dönemin hak edişi onaylanmış. Değişiklik için önce sistem yöneticisi dönemi yeniden açmalı.');
  }
};

r.post('/advances', (req, res) => {
  const b = req.body || {};
  const amount = Number(b.amount);
  if (!(amount > 0 && amount <= 1000000)) throw new HttpError(400, 'Avans tutarı geçersiz.');
  const period = isPeriod(b.period) ? b.period : localMonth(new Date());
  if (!one("SELECT id FROM users WHERE id = ? AND role = 'staff'", b.user_id)) throw new HttpError(400, 'Personel bulunamadı.');
  lockedCheck(b.user_id, period);
  const x = run('INSERT INTO advances(user_id, period, amount, note, created_by, created_at) VALUES (?,?,?,?,?,?)', b.user_id, period, amount, optStr(b.note, 200), req.user.id, nowIso());
  hr.notify(Number(b.user_id), 'Avans kaydı', `${amount.toLocaleString('tr-TR')} TL avans ${period} hak edişinizden mahsup edilecek.`, 'info');
  A(req, 'advance_create', 'advance', Number(x.lastInsertRowid), { user_id: b.user_id, amount, period });
  res.json({ id: Number(x.lastInsertRowid) });
});

r.post('/bonus-adjustments', (req, res) => {
  const b = req.body || {};
  const amount = Number(b.amount);
  if (!amount || Math.abs(amount) > 1000000) throw new HttpError(400, 'Tutar geçersiz.');
  const period = isPeriod(b.period) ? b.period : localMonth(new Date());
  if (!one("SELECT id FROM users WHERE id = ? AND role = 'staff'", b.user_id)) throw new HttpError(400, 'Personel bulunamadı.');
  lockedCheck(b.user_id, period);
  const x = run('INSERT INTO bonus_adjustments(user_id, period, amount, reason, created_by, created_at) VALUES (?,?,?,?,?,?)', b.user_id, period, amount, reqStr(b.reason, 'Gerekçe', 200), req.user.id, nowIso());
  A(req, 'bonus_adjustment', 'bonus', Number(x.lastInsertRowid), { user_id: b.user_id, amount, period });
  res.json({ id: Number(x.lastInsertRowid) });
});

// ---------- Arıza ve bakım ----------
r.get('/faults', (req, res) => {
  const where = req.query.status ? 'WHERE f.status = ?' : '';
  res.json(all(`SELECT f.*, u.name user_name, u.staff_no, v.code vehicle_code, v.label vehicle_label, dv.code device_code FROM faults f
    JOIN users u ON u.id = f.user_id LEFT JOIN vehicles v ON v.id = f.vehicle_id LEFT JOIN devices dv ON dv.id = f.device_id
    ${where} ORDER BY CASE f.status WHEN 'open' THEN 0 WHEN 'in_progress' THEN 1 ELSE 2 END, f.created_at DESC LIMIT 300`, ...(req.query.status ? [req.query.status] : [])));
});

r.put('/faults/:id', (req, res) => {
  const f = one('SELECT * FROM faults WHERE id = ?', req.params.id);
  if (!f) throw new HttpError(404, 'Arıza kaydı bulunamadı.');
  const b = req.body || {};
  const status = ['open', 'in_progress', 'resolved'].includes(b.status) ? b.status : f.status;
  if (status === 'resolved' && !optStr(b.resolution ?? f.resolution)) throw new HttpError(400, 'Çözüm açıklaması girilmeli.');
  const now = nowIso();
  db.tx(() => {
    run('UPDATE faults SET status = ?, assigned_to = ?, resolution = ?, updated_at = ?, resolved_at = ? WHERE id = ?', status,
      b.assigned_to !== undefined ? optStr(b.assigned_to, 80) : f.assigned_to, b.resolution !== undefined ? optStr(b.resolution, 1000) : f.resolution,
      now, status === 'resolved' ? (f.resolved_at || now) : null, f.id);
    if (f.vehicle_id && b.vehicle_to_maintenance) run("UPDATE vehicles SET status = 'maintenance' WHERE id = ?", f.vehicle_id);
    if (f.vehicle_id && status === 'resolved' && b.vehicle_back_active) run("UPDATE vehicles SET status = 'active' WHERE id = ?", f.vehicle_id);
  });
  if (status !== f.status) hr.notify(f.user_id, `Arıza #${f.id} güncellendi`, { open: 'Açık', in_progress: 'İşleme alındı', resolved: 'Çözüldü' }[status], status === 'resolved' ? 'success' : 'info');
  A(req, 'fault_update', 'fault', f.id, { from: f.status, to: status });
  res.json({ ok: true });
});

r.get('/maintenance', (req, res) => res.json(all(`SELECT m.*, v.code vehicle_code, v.label vehicle_label FROM maintenance m JOIN vehicles v ON v.id = m.vehicle_id ORDER BY COALESCE(m.done_on, '9999'), m.scheduled_on DESC LIMIT 200`)));
r.post('/maintenance', (req, res) => {
  const b = req.body || {};
  if (!one('SELECT id FROM vehicles WHERE id = ?', b.vehicle_id)) throw new HttpError(400, 'Araç seçilmeli.');
  if (!isDate(b.scheduled_on)) throw new HttpError(400, 'Planlanan tarih zorunlu.');
  const x = run('INSERT INTO maintenance(vehicle_id, fault_id, kind, scheduled_on, note) VALUES (?,?,?,?,?)', b.vehicle_id, b.fault_id || null, reqStr(b.kind, 'Bakım türü', 80), b.scheduled_on, optStr(b.note));
  A(req, 'maintenance_create', 'maintenance', Number(x.lastInsertRowid));
  res.json({ id: Number(x.lastInsertRowid) });
});
r.put('/maintenance/:id', (req, res) => {
  const m = one('SELECT * FROM maintenance WHERE id = ?', req.params.id);
  if (!m) throw new HttpError(404, 'Bakım kaydı bulunamadı.');
  const b = req.body || {};
  run('UPDATE maintenance SET done_on = ?, cost = ?, note = ? WHERE id = ?', isDate(b.done_on) ? b.done_on : m.done_on, b.cost != null ? Number(b.cost) : m.cost, b.note !== undefined ? optStr(b.note) : m.note, m.id);
  A(req, 'maintenance_update', 'maintenance', m.id);
  res.json({ ok: true });
});

// ---------- İzinler ----------
r.get('/leaves', (req, res) => {
  const where = req.query.status ? 'WHERE l.status = ?' : '';
  res.json(all(`SELECT l.*, u.name, u.staff_no, u.unit_type, d.name decided_by_name FROM leave_requests l JOIN users u ON u.id = l.user_id
    LEFT JOIN users d ON d.id = l.decided_by ${where} ORDER BY CASE l.status WHEN 'pending' THEN 0 ELSE 1 END, l.start_date DESC LIMIT 300`, ...(req.query.status ? [req.query.status] : [])));
});

r.post('/leaves/:id/decide', (req, res) => {
  const l = one('SELECT * FROM leave_requests WHERE id = ?', req.params.id);
  if (!l) throw new HttpError(404, 'İzin talebi bulunamadı.');
  if (l.status !== 'pending') throw new HttpError(409, 'Bu talep zaten sonuçlandırılmış.');
  const decision = req.body?.decision;
  if (!['approved', 'rejected'].includes(decision)) throw new HttpError(400, 'Karar onay veya ret olmalı.');
  const note = optStr(req.body?.note, 300);
  if (decision === 'rejected' && !note) throw new HttpError(400, 'Ret gerekçesi yazılmalı.');
  run('UPDATE leave_requests SET status = ?, decided_by = ?, decided_at = ?, decision_note = ? WHERE id = ?', decision, req.user.id, nowIso(), note, l.id);
  hr.notify(l.user_id, decision === 'approved' ? 'İzin talebiniz onaylandı' : 'İzin talebiniz reddedildi',
    `${l.start_date} – ${l.end_date}${note ? ' · ' + note : ''}`, decision === 'approved' ? 'success' : 'warning');
  A(req, 'leave_' + decision, 'leave', l.id);
  res.json({ ok: true });
});

// ---------- Duyuru, bildirim, mesaj, acil durum ----------
r.get('/announcements', (req, res) => res.json(all('SELECT a.*, u.name author FROM announcements a LEFT JOIN users u ON u.id = a.created_by ORDER BY a.created_at DESC LIMIT 100')));
r.post('/announcements', (req, res) => {
  const b = req.body || {};
  const audience = ['all', 'walk', 'moto'].includes(b.audience) ? b.audience : 'all';
  const x = run('INSERT INTO announcements(title, body, audience, pinned, created_by, created_at) VALUES (?,?,?,?,?,?)', reqStr(b.title, 'Başlık', 120), reqStr(b.body, 'Duyuru metni', 4000), audience, b.pinned ? 1 : 0, req.user.id, nowIso());
  const targets = all(`SELECT id FROM users WHERE role = 'staff' AND active = 1 ${audience === 'all' ? '' : 'AND unit_type = ?'}`, ...(audience === 'all' ? [] : [audience])).map(u => u.id);
  hr.notify(targets, 'Yeni duyuru', b.title, 'info');
  A(req, 'announcement_create', 'announcement', Number(x.lastInsertRowid), { audience });
  res.json({ id: Number(x.lastInsertRowid), notified: targets.length });
});
r.delete('/announcements/:id', (req, res) => {
  run('DELETE FROM announcements WHERE id = ?', req.params.id);
  A(req, 'announcement_delete', 'announcement', Number(req.params.id));
  res.json({ ok: true });
});

r.post('/notifications/broadcast', (req, res) => {
  const b = req.body || {};
  const title = reqStr(b.title, 'Başlık', 120);
  let targets;
  if (b.audience === 'users') targets = [].concat(b.user_ids || []).map(Number).filter(Boolean);
  else if (b.audience === 'on_duty') targets = all("SELECT DISTINCT user_id id FROM shifts WHERE end_at IS NULL").map(x => x.id);
  else targets = all(`SELECT id FROM users WHERE role = 'staff' AND active = 1 ${['walk', 'moto'].includes(b.audience) ? 'AND unit_type = ?' : ''}`, ...(['walk', 'moto'].includes(b.audience) ? [b.audience] : [])).map(u => u.id);
  if (!targets.length) throw new HttpError(400, 'Alıcı bulunamadı.');
  hr.notify(targets, title, optStr(b.body, 1000), ['info', 'warning', 'danger', 'success'].includes(b.kind) ? b.kind : 'info');
  A(req, 'notification_broadcast', 'notification', null, { audience: b.audience, count: targets.length });
  res.json({ sent: targets.length });
});

r.get('/messages', (req, res) => {
  res.json(all(`SELECT u.id staff_id, u.name, u.staff_no, u.unit_type,
      (SELECT body FROM messages m WHERE m.staff_id = u.id ORDER BY created_at DESC LIMIT 1) last_body,
      (SELECT created_at FROM messages m WHERE m.staff_id = u.id ORDER BY created_at DESC LIMIT 1) last_at,
      (SELECT COUNT(*) FROM messages m WHERE m.staff_id = u.id AND read_by_mgmt = 0) unread
    FROM users u WHERE u.role = 'staff' ORDER BY last_at IS NULL, last_at DESC, u.staff_no`));
});
r.get('/messages/:staffId', (req, res) => {
  run('UPDATE messages SET read_by_mgmt = 1 WHERE staff_id = ? AND read_by_mgmt = 0', req.params.staffId);
  res.json(all(`SELECT m.*, u.name sender_name, u.role sender_role FROM messages m JOIN users u ON u.id = m.sender_id
    WHERE staff_id = ? ORDER BY created_at DESC LIMIT 200`, req.params.staffId).reverse());
});
r.post('/messages/:staffId', (req, res) => {
  const s = one("SELECT * FROM users WHERE id = ? AND role = 'staff'", req.params.staffId);
  if (!s) throw new HttpError(404, 'Personel bulunamadı.');
  const x = run('INSERT INTO messages(staff_id, sender_id, body, created_at, read_by_staff, read_by_mgmt) VALUES (?,?,?,?,0,1)', s.id, req.user.id, reqStr(req.body?.body, 'Mesaj', 2000), nowIso());
  hr.notify(s.id, 'Yönetimden mesaj', req.body.body.slice(0, 80), 'info');
  res.json({ id: Number(x.lastInsertRowid) });
});

r.post('/sos/:id/:action', (req, res) => {
  const s = one('SELECT * FROM sos_alerts WHERE id = ?', req.params.id);
  if (!s) throw new HttpError(404, 'Kayıt bulunamadı.');
  if (req.params.action === 'ack') {
    run("UPDATE sos_alerts SET status = 'acknowledged', acked_by = ?, acked_at = ? WHERE id = ?", req.user.id, nowIso(), s.id);
    hr.notify(s.user_id, 'Yardım çağrınız alındı', `${req.user.name} ilgileniyor. Güvenli bir yerde bekleyin.`, 'success');
  } else if (req.params.action === 'close') {
    run("UPDATE sos_alerts SET status = 'closed', closed_at = ? WHERE id = ?", nowIso(), s.id);
  } else throw new HttpError(400, 'Geçersiz işlem.');
  A(req, 'sos_' + req.params.action, 'sos', s.id);
  res.json({ ok: true });
});

// ---------- Raporlar ----------
r.get('/reports/:type', async (req, res) => {
  const to = isDate(req.query.to) ? req.query.to : localDate(new Date());
  const from = isDate(req.query.from) ? req.query.from : addDays(to, -30);
  if (req.params.type === 'audit' && req.user.role !== 'admin') throw new HttpError(403, 'Denetim kayıtları raporunu yalnızca sistem yöneticisi alabilir.');
  const rep = reports.build(req.params.type, from, to);
  const fmt = req.query.format || 'json';
  A(req, 'report_export', 'report', null, { type: req.params.type, format: fmt, from, to });
  const fname = `pixel-field-${req.params.type}-${from}_${to}`;
  if (fmt === 'xlsx') {
    const buf = await reports.toXlsx(rep);
    res.setHeader('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');
    res.setHeader('Content-Disposition', `attachment; filename="${fname}.xlsx"`);
    return res.send(buf);
  }
  if (fmt === 'pdf') {
    const buf = await reports.toPdf(rep);
    res.setHeader('Content-Type', 'application/pdf');
    res.setHeader('Content-Disposition', `attachment; filename="${fname}.pdf"`);
    return res.send(buf);
  }
  res.json({ ...rep, columns: rep.columns.map(c => ({ key: c.key, label: c.label, num: !!c.num, money: !!c.money })), rows: rep.rows.map(row => Object.fromEntries(rep.columns.map(c => [c.key, c.map ? c.map(row[c.key], row) : row[c.key]]))) });
});

r.get('/audit', adminOnly, (req, res) => {
  const where = [], args = [];
  if (req.query.user_id) { where.push('a.user_id = ?'); args.push(req.query.user_id); }
  if (req.query.action) { where.push('a.action LIKE ?'); args.push(`%${req.query.action}%`); }
  res.json(all(`SELECT a.*, u.name, u.staff_no FROM audit_log a LEFT JOIN users u ON u.id = a.user_id
    ${where.length ? 'WHERE ' + where.join(' AND ') : ''} ORDER BY a.created_at DESC LIMIT 300`, ...args));
});

// ---------- Sistem (yalnızca admin) ----------
r.get('/settings', (req, res) => res.json(Object.fromEntries(all('SELECT * FROM settings').map(x => [x.key, x.value]))));
r.put('/settings', adminOnly, (req, res) => {
  const b = req.body || {};
  const changed = {};
  for (const [k, v] of Object.entries(b)) {
    if (!(k in db.DEFAULT_SETTINGS) || k === 'demo_mode') continue;
    if (k !== 'simulation_enabled' && !(Number(v) >= 0)) throw new HttpError(400, `${k} için geçersiz değer.`);
    if (k.endsWith('_retention_days') && Number(v) < 1) throw new HttpError(400, 'Saklama süresi en az 1 gün olmalı.');
    run('UPDATE settings SET value = ? WHERE key = ?', String(v), k);
    changed[k] = String(v);
  }
  A(req, 'settings_update', 'settings', null, changed);
  res.json({ ok: true, changed });
});

r.post('/retention/purge', adminOnly, (req, res) => {
  const out = maint.purgeExpired();
  A(req, 'retention_purge', 'system', null, out);
  res.json(out);
});

r.get('/backups', adminOnly, (req, res) => res.json(maint.listBackups()));
r.post('/backups', adminOnly, (req, res) => {
  const b = maint.backupNow('manual');
  A(req, 'backup_create', 'system', null, b);
  res.json(b);
});
r.get('/backups/:name', adminOnly, (req, res) => {
  const p = maint.backupPath(req.params.name);
  if (!p) throw new HttpError(404, 'Yedek bulunamadı.');
  A(req, 'backup_download', 'system', null, { name: req.params.name });
  res.download(p);
});
r.post('/restore', adminOnly, express.raw({ type: 'application/octet-stream', limit: '500mb' }), (req, res) => {
  const out = maint.restoreFromBuffer(req.body);
  audit(req.user.id, 'backup_restore', 'system', null, out, req.ip);
  res.json(out);
});

r.get('/api-keys', adminOnly, (req, res) => res.json(all('SELECT id, name, scopes, created_at, revoked_at FROM api_keys ORDER BY id DESC')));
r.post('/api-keys', adminOnly, (req, res) => {
  const scopes = [].concat(req.body?.scopes || ['finance:read']).filter(s => ['finance:read'].includes(s));
  if (!scopes.length) throw new HttpError(400, 'Geçerli kapsam seçin.');
  const key = createApiKey(reqStr(req.body?.name, 'Anahtar adı', 60), scopes);
  A(req, 'api_key_create', 'api_key', null, { name: req.body.name, scopes });
  res.json({ api_key: key, note: 'Bu anahtar yalnızca bir kez gösterilir.' });
});
r.delete('/api-keys/:id', adminOnly, (req, res) => {
  run('UPDATE api_keys SET revoked_at = ? WHERE id = ?', nowIso(), req.params.id);
  A(req, 'api_key_revoke', 'api_key', Number(req.params.id));
  res.json({ ok: true });
});

// Saha kontrol, aktarım, kurumsal kimlik ve sistem uçları
r.use(require('./admin-field'));

module.exports = r;
