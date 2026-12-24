'use strict';
// Yönetim API'si — saha kontrol (sefer tarifesi, uyum, ekran kontrolleri, aksaklıklar),
// gerçek veriye geçiş (demo temizliği, Excel'den aktarım), kurumsal kimlik ve sistem bilgisi.
// admin.js içindeki router'a bağlanır; kimlik ve rol kontrolü orada yapılmıştır.
const fs = require('node:fs');
const path = require('node:path');
const express = require('express');
const ExcelJS = require('exceljs');
const db = require('../db');
const field = require('../services/field');
const maint = require('../services/maintenance');
const brand = require('../services/brand');
const { requireRole, hashPassword, validatePasswordStrength, audit } = require('../auth');
const { localDate, addDays, zonedToUtc, nowIso, randomToken, HttpError } = require('../util');

const r = express.Router();
const adminOnly = requireRole('admin');
const A = (req, action, entity, id, detail) => audit(req.user.id, action, entity, id, detail, req.ip);
const one = (sql, ...a) => db.get().prepare(sql).get(...a);
const all = (sql, ...a) => db.get().prepare(sql).all(...a);
const run = (sql, ...a) => db.get().prepare(sql).run(...a);
const isDate = s => /^\d{4}-\d{2}-\d{2}$/.test(s || '');
const isTime = s => /^([01]\d|2[0-3]):[0-5]\d$/.test(s || '');

// ---------- Sefer tarifesi ----------
r.get('/timetable', (req, res) => {
  res.json(all(`SELECT te.*, v.code vehicle_code, v.label vehicle_label, v.type unit_type, r.name route_name, u.name assigned_name
    FROM timetable_entries te JOIN vehicles v ON v.id = te.vehicle_id LEFT JOIN routes r ON r.id = te.route_id LEFT JOIN users u ON u.id = v.assigned_user_id
    ORDER BY te.active DESC, v.code, te.start_time`));
});
r.post('/timetable', (req, res) => {
  const e = field.validateEntry(req.body || {});
  const x = run(`INSERT INTO timetable_entries(vehicle_id, route_id, title, weekdays, start_time, end_time, valid_from, valid_to, corridor_m, note, created_by, created_at)
    VALUES (?,?,?,?,?,?,?,?,?,?,?,?)`, e.vehicle_id, e.route_id, e.title, e.weekdays, e.start_time, e.end_time, e.valid_from, e.valid_to, e.corridor_m, e.note, req.user.id, nowIso());
  A(req, 'timetable_create', 'timetable', Number(x.lastInsertRowid), e);
  res.json({ id: Number(x.lastInsertRowid) });
});
r.put('/timetable/:id', (req, res) => {
  const cur = one('SELECT * FROM timetable_entries WHERE id = ?', req.params.id);
  if (!cur) throw new HttpError(404, 'Sefer bulunamadı.');
  if (req.body && Object.keys(req.body).length === 1 && 'active' in req.body) {
    if (req.body.active) field.validateEntry({ ...cur, weekdays: cur.weekdays }, cur.id);
    run('UPDATE timetable_entries SET active = ? WHERE id = ?', req.body.active ? 1 : 0, cur.id);
    A(req, req.body.active ? 'timetable_activate' : 'timetable_deactivate', 'timetable', cur.id);
    return res.json({ ok: true });
  }
  const e = field.validateEntry({ ...cur, ...req.body }, cur.id);
  run(`UPDATE timetable_entries SET vehicle_id = ?, route_id = ?, title = ?, weekdays = ?, start_time = ?, end_time = ?, valid_from = ?, valid_to = ?, corridor_m = ?, note = ? WHERE id = ?`,
    e.vehicle_id, e.route_id, e.title, e.weekdays, e.start_time, e.end_time, e.valid_from, e.valid_to, e.corridor_m, e.note, cur.id);
  A(req, 'timetable_update', 'timetable', cur.id, e);
  res.json({ ok: true });
});
r.delete('/timetable/:id', (req, res) => {
  const cur = one('SELECT * FROM timetable_entries WHERE id = ?', req.params.id);
  if (!cur) throw new HttpError(404, 'Sefer bulunamadı.');
  run('DELETE FROM timetable_entries WHERE id = ?', cur.id);
  A(req, 'timetable_delete', 'timetable', cur.id, { vehicle_id: cur.vehicle_id, start: cur.start_time, end: cur.end_time });
  res.json({ ok: true });
});

// ---------- Saha durumu ve sefer uyumu ----------
r.get('/field/meta', (req, res) => res.json({
  check_items: field.CHECK_ITEMS.map(({ key, label, unit, fault }) => ({ key, label, unit: unit || null, creates_fault: !!fault })),
  incident_categories: field.INCIDENT_CATS, compliance_labels: field.COMPLIANCE,
  corridor_m: db.settingNum('route_corridor_m'), ok_pct: db.settingNum('compliance_ok_pct')
}));
r.get('/field/overview', (req, res) => res.json(field.overview(isDate(req.query.date) ? req.query.date : localDate(new Date()))));
r.get('/field/compliance', (req, res) => {
  const to = isDate(req.query.to) ? req.query.to : localDate(new Date());
  const from = isDate(req.query.from) ? req.query.from : addDays(to, -6);
  const rows = field.compliance(from, to, { vehicleId: req.query.vehicle_id ? Number(req.query.vehicle_id) : undefined });
  res.json({ from, to, rows, summary: field.complianceSummary(rows) });
});
r.get('/field/checks', (req, res) => {
  res.json(field.listChecks({
    from: isDate(req.query.from) ? req.query.from : undefined, to: isDate(req.query.to) ? req.query.to : undefined,
    vehicleId: req.query.vehicle_id ? Number(req.query.vehicle_id) : undefined, failedOnly: req.query.failed === '1'
  }));
});
r.get('/field/incidents', (req, res) => {
  res.json(field.listIncidents({
    status: ['open', 'closed'].includes(req.query.status) ? req.query.status : undefined,
    from: isDate(req.query.from) ? req.query.from : undefined, to: isDate(req.query.to) ? req.query.to : undefined,
    vehicleId: req.query.vehicle_id ? Number(req.query.vehicle_id) : undefined
  }));
});

function localDT(date, time, field_) {
  if (!isDate(date) || !isTime(time)) throw new HttpError(400, `${field_} için tarih ve saat girin.`);
  return zonedToUtc(date, time).toISOString();
}
r.post('/field/incidents', (req, res) => {
  const b = req.body || {};
  if (!field.INCIDENT_CATS[b.category]) throw new HttpError(400, 'Aksaklık türünü seçin.');
  const v = b.vehicle_id ? one('SELECT * FROM vehicles WHERE id = ?', Number(b.vehicle_id)) : null;
  if (b.vehicle_id && !v) throw new HttpError(400, 'Ekran / araç bulunamadı.');
  const desc = String(b.description || '').trim();
  if (!desc) throw new HttpError(400, 'Açıklama zorunludur.');
  const started = localDT(b.start_date, b.start_time, 'Başlangıç');
  let ended = null;
  if (b.end_date || b.end_time) {
    ended = localDT(b.end_date, b.end_time, 'Bitiş');
    if (ended < started) throw new HttpError(400, 'Bitiş başlangıçtan önce olamaz.');
  }
  if (started > new Date(Date.now() + 60000).toISOString()) throw new HttpError(400, 'Gelecek tarihli aksaklık girilemez.');
  const affects = b.affects_broadcast === true || b.affects_broadcast === 'on' || b.affects_broadcast === '1' ? 1 : 0;
  const x = run(`INSERT INTO incidents(user_id, created_by, vehicle_id, category, affects_broadcast, description, started_at, ended_at, status, resolution, closed_by, created_at)
    VALUES (?,?,?,?,?,?,?,?,?,?,?,?)`, v ? v.assigned_user_id : null, req.user.id, v ? v.id : null, b.category, affects, desc.slice(0, 1000), started, ended,
    ended ? 'closed' : 'open', b.resolution ? String(b.resolution).slice(0, 500) : null, ended ? req.user.id : null, nowIso());
  A(req, 'incident_create', 'incident', Number(x.lastInsertRowid), { category: b.category, affects });
  res.json({ id: Number(x.lastInsertRowid) });
});
r.put('/field/incidents/:id', (req, res) => {
  const i = one('SELECT * FROM incidents WHERE id = ?', req.params.id);
  if (!i) throw new HttpError(404, 'Aksaklık bulunamadı.');
  const b = req.body || {};
  const category = b.category && field.INCIDENT_CATS[b.category] ? b.category : i.category;
  const affects = 'affects_broadcast' in b ? (b.affects_broadcast === true || b.affects_broadcast === 'on' || b.affects_broadcast === '1' ? 1 : 0) : i.affects_broadcast;
  let started = i.started_at, ended = i.ended_at, status = i.status;
  if (b.start_date || b.start_time) started = localDT(b.start_date, b.start_time, 'Başlangıç');
  if (b.close) { ended = b.end_date || b.end_time ? localDT(b.end_date, b.end_time, 'Bitiş') : nowIso(); status = 'closed'; }
  else if (b.end_date || b.end_time) { ended = localDT(b.end_date, b.end_time, 'Bitiş'); status = 'closed'; }
  if (b.reopen) { ended = null; status = 'open'; }
  if (ended && ended < started) throw new HttpError(400, 'Bitiş başlangıçtan önce olamaz.');
  run('UPDATE incidents SET category = ?, affects_broadcast = ?, started_at = ?, ended_at = ?, status = ?, resolution = ?, closed_by = ? WHERE id = ?',
    category, affects, started, ended, status, b.resolution !== undefined ? (String(b.resolution || '').slice(0, 500) || null) : i.resolution,
    status === 'closed' ? (i.closed_by || req.user.id) : null, i.id);
  if (status === 'closed' && i.status === 'open' && i.user_id) {
    require('../services/hr').notify(i.user_id, `Aksaklık #${i.id} kapatıldı`, `${field.INCIDENT_CATS[category]} kaydı yönetim tarafından kapatıldı.`, 'info');
  }
  A(req, 'incident_update', 'incident', i.id, { status, category, affects });
  res.json({ ok: true });
});

// ---------- Gerçek veriye geçiş: demo verilerini temizle ----------
r.post('/system/clear-demo', adminOnly, (req, res) => {
  const b = req.body || {};
  const word = String(b.confirm || '').trim().toLocaleUpperCase('tr-TR');
  if (!['SİL', 'SIL'].includes(word)) throw new HttpError(400, 'Onay için kutuya SİL yazın.');
  const pwErr = validatePasswordStrength(b.new_password);
  if (pwErr) throw new HttpError(400, 'Yeni yönetici parolası: ' + pwErr);
  const name = String(b.admin_name || req.user.name).trim().slice(0, 80) || req.user.name;
  const safety = maint.backupNow('pre-clean');
  const me = req.user.id;
  const keepZones = !!(b.keep_zones === true || b.keep_zones === 'on' || b.keep_zones === '1');
  const counts = {};
  db.tx(() => {
    const wipe = ['sync_ops', 'notifications', 'messages', 'sos_alerts', 'announcements', 'payroll_records', 'bonus_adjustments', 'advances',
      'leave_requests', 'maintenance', 'screen_checks', 'incidents', 'faults', 'battery_swaps', 'field_reports', 'tasks', 'timetable_entries',
      'locations', 'breaks', 'shifts', 'shift_plans', 'device_telemetry', 'devices', 'vehicles', 'audit_log', 'api_keys'];
    for (const t of wipe) counts[t] = run(`DELETE FROM ${t}`).changes;
    run('DELETE FROM auth_tokens WHERE user_id <> ?', me);
    counts.users = run('DELETE FROM users WHERE id <> ?', me).changes;
    if (!keepZones) {
      run('UPDATE users SET zone_id = NULL');
      counts.routes = run('DELETE FROM routes').changes;
      counts.zones = run('DELETE FROM zones').changes;
    }
    run('UPDATE users SET is_demo = 0, name = ?, password_hash = ? WHERE id = ?', name, hashPassword(b.new_password), me);
    run("UPDATE settings SET value = '0' WHERE key IN ('simulation_enabled', 'demo_mode')");
  });
  // Demo dosyaları
  const dataDir = path.dirname(db.DB_FILE);
  fs.rmSync(path.join(dataDir, 'uploads'), { recursive: true, force: true });
  fs.rmSync(path.join(dataDir, 'demo-anahtarlar.txt'), { force: true });
  A(req, 'demo_cleared', 'system', null, { counts, keep_zones: keepZones, safety_backup: safety.name });
  res.json({ ok: true, counts, safety_backup: safety.name });
});

// ---------- Excel'den personel ve ekran aktarımı ----------
const STAFF_COLS = ['Personel no', 'Ad soyad', 'Birim (Walk/Moto)', 'Telefon', 'İşe giriş (GG.AA.YYYY)', 'Aylık brüt ücret (₺)', 'Bölge adı', 'Geçici parola'];
const VEH_COLS = ['Ekran kodu', 'Tür (Walk/Moto)', 'Ekran adı', 'Atanan personel no', 'Not'];

r.get('/import/template', async (req, res) => {
  const wb = new ExcelJS.Workbook();
  wb.creator = 'PiXeL FIELD';
  const head = (ws, cols, widths) => {
    ws.addRow(cols);
    ws.getRow(1).font = { bold: true, color: { argb: 'FFFFFFFF' } };
    ws.getRow(1).fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: 'FF168BFF' } };
    widths.forEach((w, i) => { ws.getColumn(i + 1).width = w; });
    ws.views = [{ state: 'frozen', ySplit: 1 }];
  };
  head(wb.addWorksheet('Personel'), STAFF_COLS, [14, 26, 18, 18, 22, 20, 26, 18]);
  head(wb.addWorksheet('Ekranlar'), VEH_COLS, [14, 16, 30, 20, 30]);
  const info = wb.addWorksheet('Açıklama');
  info.getColumn(1).width = 110;
  [
    'PiXeL FIELD — toplu aktarım şablonu', '',
    '“Personel” sayfası: her satır bir saha personeli. Personel no, Ad soyad ve Birim zorunludur.',
    '  Birim: Walk (yaya ekran) veya Moto (motosiklet ekranı). Örnek personel no: PW001, PM001.',
    '  Aynı personel no zaten kayıtlıysa bilgileri güncellenir (parolası değişmez, “Geçici parola” doluysa değişir).',
    '  Geçici parola boş bırakılırsa sistem güçlü bir parola üretir ve aktarım sonunda bir kez gösterir.',
    '  Bölge adı, sistemde tanımlı bir bölgeyle birebir aynı yazılmalıdır (boş bırakılabilir).',
    '“Ekranlar” sayfası: her satır bir PiXeL Walk / PiXeL Moto ekranı. Ekran kodu, Tür ve Ekran adı zorunludur.',
    '  Atanan personel no doluysa ekran o personele atanır (bir personelde tek ekran olur).',
    '',
    'Önce “Kontrol et” ile hataları görün; sorun yoksa “Aktar” ile kaydedin. Aktarım öncesi otomatik yedek alınır.'
  ].forEach((t, i) => { const row = info.addRow([t]); if (i === 0) row.font = { bold: true, size: 14 }; });
  res.setHeader('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');
  res.setHeader('Content-Disposition', 'attachment; filename="pixel-field-aktarim-sablonu.xlsx"');
  res.send(Buffer.from(await wb.xlsx.writeBuffer()));
});

function cellText(v) {
  if (v == null) return '';
  if (v instanceof Date) return v.toISOString().slice(0, 10);
  if (typeof v === 'object') {
    if (v.text) return String(v.text).trim();
    if (v.richText) return v.richText.map(x => x.text).join('').trim();
    if (v.result != null) return cellText(v.result);
  }
  return String(v).trim();
}
function parseUnit(s) {
  const t = String(s || '').toLocaleLowerCase('tr-TR').replace('pixel', '').trim();
  if (['walk', 'yaya', 'w'].includes(t)) return 'walk';
  if (['moto', 'motosiklet', 'motor', 'm'].includes(t)) return 'moto';
  return null;
}
function parseDateTr(v) {
  if (v instanceof Date) return v.toISOString().slice(0, 10);
  const s = cellText(v);
  if (!s) return null;
  let m = /^(\d{1,2})[./-](\d{1,2})[./-](\d{4})$/.exec(s);
  if (m) return `${m[3]}-${m[2].padStart(2, '0')}-${m[1].padStart(2, '0')}`;
  m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s);
  return m ? s : undefined;
}
function parseMoney(v) {
  if (typeof v === 'number') return v;
  const s = cellText(v).replace(/[₺\s]/g, '');
  if (!s) return null;
  const n = Number(s.includes(',') ? s.replace(/\./g, '').replace(',', '.') : /^\d{1,3}(\.\d{3})+$/.test(s) ? s.replace(/\./g, '') : s);
  return isNaN(n) ? undefined : n;
}

async function parseImport(buf) {
  if (!buf || buf.length < 100 || buf.subarray(0, 2).toString() !== 'PK') throw new HttpError(400, 'Geçerli bir Excel (.xlsx) dosyası seçin.');
  const wb = new ExcelJS.Workbook();
  try { await wb.xlsx.load(buf); } catch { throw new HttpError(400, 'Excel dosyası okunamadı.'); }
  const sheet = name => wb.worksheets.find(w => w.name.toLocaleLowerCase('tr-TR') === name.toLocaleLowerCase('tr-TR'));
  const rowsOf = ws => {
    if (!ws) return [];
    const out = [];
    ws.eachRow({ includeEmpty: false }, (row, n) => {
      if (n === 1) return;
      const vals = row.values.slice(1);
      if (vals.every(v => cellText(v) === '')) return;
      out.push({ n, vals });
    });
    return out;
  };
  const zones = Object.fromEntries(all('SELECT id, name FROM zones').map(z => [z.name.toLocaleLowerCase('tr-TR'), z.id]));
  const seen = new Set();
  const staff = rowsOf(sheet('Personel')).map(({ n, vals }) => {
    const [no, name, unit, phone, hired, salary, zone, pw] = vals;
    const o = { row: n, staff_no: cellText(no).toLocaleUpperCase('tr-TR'), name: cellText(name), unit_type: parseUnit(cellText(unit)),
      phone: cellText(phone) || null, hired_on: parseDateTr(hired), base_salary: parseMoney(salary), zone: cellText(zone) || null, password: cellText(pw) || null };
    const errs = [];
    if (!/^[A-Z0-9-]{2,20}$/.test(o.staff_no)) errs.push('Personel no 2–20 karakter, harf/rakam olmalı');
    if (seen.has(o.staff_no)) errs.push('Dosyada tekrar eden personel no'); seen.add(o.staff_no);
    if (!o.name) errs.push('Ad soyad boş');
    if (!o.unit_type) errs.push('Birim Walk veya Moto olmalı');
    if (o.hired_on === undefined) errs.push('İşe giriş tarihi GG.AA.YYYY olmalı');
    if (o.base_salary === undefined || (o.base_salary != null && o.base_salary < 0)) errs.push('Ücret sayı olmalı');
    o.zone_id = o.zone ? zones[o.zone.toLocaleLowerCase('tr-TR')] : null;
    if (o.zone && !o.zone_id) errs.push(`Bölge bulunamadı: ${o.zone}`);
    if (o.password && validatePasswordStrength(o.password)) errs.push('Geçici parola: ' + validatePasswordStrength(o.password));
    const ex = o.staff_no ? one('SELECT id, role FROM users WHERE staff_no = ? COLLATE NOCASE', o.staff_no) : null;
    if (ex && ex.role !== 'staff') errs.push('Bu numara bir yönetici hesabına ait');
    return { ...o, action: errs.length ? 'error' : ex ? 'update' : 'create', errors: errs };
  });
  const fileStaff = new Map(staff.filter(s => s.action !== 'error').map(s => [s.staff_no, s]));
  const seenV = new Set(), seenAssign = new Set();
  const vehicles = rowsOf(sheet('Ekranlar')).map(({ n, vals }) => {
    const [code, type, label, assigned, note] = vals;
    const o = { row: n, code: cellText(code).toLocaleUpperCase('tr-TR'), type: parseUnit(cellText(type)), label: cellText(label),
      assigned_staff_no: cellText(assigned).toLocaleUpperCase('tr-TR') || null, notes: cellText(note) || null };
    const errs = [];
    if (!/^[A-Z0-9-]{2,30}$/.test(o.code)) errs.push('Ekran kodu 2–30 karakter, harf/rakam/tire');
    if (seenV.has(o.code)) errs.push('Dosyada tekrar eden ekran kodu'); seenV.add(o.code);
    if (!o.type) errs.push('Tür Walk veya Moto olmalı');
    if (!o.label) errs.push('Ekran adı boş');
    if (o.assigned_staff_no) {
      const inFile = fileStaff.get(o.assigned_staff_no);
      const inDb = one("SELECT unit_type FROM users WHERE staff_no = ? COLLATE NOCASE AND role = 'staff'", o.assigned_staff_no);
      const unit = inFile ? inFile.unit_type : inDb ? inDb.unit_type : null;
      if (!inFile && !inDb) errs.push(`Personel bulunamadı: ${o.assigned_staff_no}`);
      else if (unit && o.type && unit !== o.type) errs.push('Ekran türü ile personelin birimi uyuşmuyor');
      if (seenAssign.has(o.assigned_staff_no)) errs.push('Aynı personele birden fazla ekran atanmış'); seenAssign.add(o.assigned_staff_no);
    }
    const ex = o.code ? one('SELECT id FROM vehicles WHERE code = ?', o.code) : null;
    return { ...o, action: errs.length ? 'error' : ex ? 'update' : 'create', errors: errs };
  });
  if (!sheet('Personel') && !sheet('Ekranlar')) throw new HttpError(400, 'Dosyada “Personel” veya “Ekranlar” sayfası bulunamadı. Şablonu kullanın.');
  return { staff, vehicles };
}

r.post('/import', express.raw({ type: 'application/octet-stream', limit: '10mb' }), async (req, res) => {
  const parsed = await parseImport(req.body);
  const errors = [...parsed.staff, ...parsed.vehicles].filter(x => x.action === 'error').length;
  const strip = x => { const { password, ...rest } = x; return { ...rest, has_password: !!password }; };
  if (req.query.dry === '1' || errors) {
    return res.json({ dry: true, errors, staff: parsed.staff.map(strip), vehicles: parsed.vehicles });
  }
  const backup = maint.backupNow('pre-import');
  const passwords = [];
  db.tx(() => {
    for (const s of parsed.staff) {
      const ex = one('SELECT * FROM users WHERE staff_no = ? COLLATE NOCASE', s.staff_no);
      if (ex) {
        run('UPDATE users SET name = ?, unit_type = ?, phone = COALESCE(?, phone), hired_on = COALESCE(?, hired_on), base_salary = COALESCE(?, base_salary), zone_id = COALESCE(?, zone_id), active = 1 WHERE id = ?',
          s.name, s.unit_type, s.phone, s.hired_on, s.base_salary, s.zone_id, ex.id);
        if (s.password) { run('UPDATE users SET password_hash = ? WHERE id = ?', hashPassword(s.password), ex.id); run('DELETE FROM auth_tokens WHERE user_id = ?', ex.id); }
      } else {
        const pw = s.password || ('Px' + randomToken(6) + '7');
        run(`INSERT INTO users(staff_no, name, role, unit_type, phone, password_hash, base_salary, zone_id, hired_on) VALUES (?,?,'staff',?,?,?,?,?,?)`,
          s.staff_no, s.name, s.unit_type, s.phone, hashPassword(pw), s.base_salary || 0, s.zone_id, s.hired_on || localDate(new Date()));
        if (!s.password) passwords.push({ staff_no: s.staff_no, name: s.name, password: pw });
      }
    }
    for (const v of parsed.vehicles) {
      const uid = v.assigned_staff_no ? one('SELECT id FROM users WHERE staff_no = ? COLLATE NOCASE', v.assigned_staff_no).id : null;
      if (uid) run('UPDATE vehicles SET assigned_user_id = NULL WHERE assigned_user_id = ?', uid);
      const ex = one('SELECT id FROM vehicles WHERE code = ?', v.code);
      if (ex) run('UPDATE vehicles SET type = ?, label = ?, assigned_user_id = ?, notes = COALESCE(?, notes) WHERE id = ?', v.type, v.label, uid, v.notes, ex.id);
      else run('INSERT INTO vehicles(code, type, label, assigned_user_id, notes) VALUES (?,?,?,?,?)', v.code, v.type, v.label, uid, v.notes);
    }
  });
  A(req, 'bulk_import', 'system', null, { staff: parsed.staff.length, vehicles: parsed.vehicles.length, backup: backup.name });
  res.json({ dry: false, imported: { staff: parsed.staff.length, vehicles: parsed.vehicles.length }, passwords, backup: backup.name });
});

// ---------- Kurumsal kimlik (logo ve yazı tipi yalnızca yükleneni kullanır) ----------
for (const kind of ['logo', 'font']) {
  r.post(`/brand/${kind}`, adminOnly, express.raw({ type: '*/*', limit: '6mb' }), (req, res) => {
    const out = kind === 'logo' ? brand.saveLogo(req.body) : brand.saveFont(req.body, req.query.name);
    A(req, `brand_${kind}_upload`, 'system', null, out);
    res.json(out);
  });
  r.delete(`/brand/${kind}`, adminOnly, (req, res) => {
    brand.remove(kind);
    A(req, `brand_${kind}_remove`, 'system');
    res.json({ ok: true });
  });
}

// ---------- Sistem bilgisi ----------
r.get('/system/info', (req, res) => {
  const pkg = require('../../package.json');
  const backups = maint.listBackups();
  res.json({
    version: pkg.version, node: process.version, data_dir: path.dirname(db.DB_FILE),
    demo_mode: db.setting('demo_mode') === '1', simulation_enabled: db.setting('simulation_enabled') === '1',
    has_demo_users: !!one('SELECT 1 FROM users WHERE is_demo = 1 LIMIT 1'),
    last_backup: backups[0] || null, backup_copy: maint.copyInfo(),
    counts: {
      staff: one("SELECT COUNT(*) n FROM users WHERE role = 'staff' AND active = 1").n,
      vehicles: one('SELECT COUNT(*) n FROM vehicles').n,
      timetable: one('SELECT COUNT(*) n FROM timetable_entries WHERE active = 1').n
    }
  });
});

module.exports = r;
