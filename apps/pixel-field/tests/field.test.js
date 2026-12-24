'use strict';
// Saha kontrol (sefer tarifesi, ekran kontrolü, aksaklık), gerçek veriye geçiş, Excel aktarımı,
// kurumsal kimlik ve yedek kopyası testleri. Kendi geçici veritabanını kullanır.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'pxf-field-'));
const mirror = path.join(dir, 'icloud-yedek');
process.env.PIXEL_DATA_DIR = dir;
process.env.PIXEL_DB = path.join(dir, 'test.db');
process.env.PIXEL_SIMULATION = 'off';
process.env.PIXEL_BACKUP_COPY_DIR = mirror;
process.env.TZ = 'Europe/Istanbul';

const ExcelJS = require('exceljs');
const db = require('../server/db');
const { seed } = require('../server/seed');
const { createApp } = require('../server/index');
const { _resetLocks } = require('../server/auth');
const { localDate, addDays, zonedToUtc, pointToPolylineM } = require('../server/util');
const field = require('../server/services/field');

let server, BASE;
class Client {
  constructor() { this.cookie = ''; }
  async req(method, url, body, headers = {}) {
    const raw = Buffer.isBuffer(body);
    const res = await fetch(BASE + url, {
      method,
      headers: { ...(body !== undefined ? { 'Content-Type': raw ? 'application/octet-stream' : 'application/json' } : {}), ...(this.cookie ? { Cookie: this.cookie } : {}), ...headers },
      body: body === undefined ? undefined : raw ? body : JSON.stringify(body)
    });
    const sc = res.headers.get('set-cookie');
    if (sc) this.cookie = sc.split(';')[0];
    const ct = res.headers.get('content-type') || '';
    return { status: res.status, headers: res.headers, data: ct.includes('json') ? await res.json() : Buffer.from(await res.arrayBuffer()) };
  }
  get(u) { return this.req('GET', u); }
  post(u, b = {}) { return this.req('POST', u, b); }
  put(u, b = {}) { return this.req('PUT', u, b); }
  del(u) { return this.req('DELETE', u); }
  async login(no, pw, portal) { const r = await this.post('/api/auth/login', { staff_no: no, password: pw, portal }); assert.equal(r.status, 200, JSON.stringify(r.data)); return r.data.user; }
}
const one = (q, ...a) => db.get().prepare(q).get(...a);
const uid = no => one('SELECT id FROM users WHERE staff_no = ?', no).id;
const vehOf = no => one('SELECT v.* FROM vehicles v JOIN users u ON u.id = v.assigned_user_id WHERE u.staff_no = ?', no);
const admin = async () => { const m = new Client(); await m.login('YNT001', 'Yonetim2026!', 'admin'); return m; };
const sysAdmin = async () => { const m = new Client(); await m.login('ADM001', 'Admin2026!', 'admin'); return m; };

test.before(async () => {
  db.open();
  seed();
  server = createApp().listen(0);
  await new Promise(r => server.once('listening', r));
  BASE = `http://localhost:${server.address().port}`;
});
test.after(() => { server.close(); db.close(); fs.rmSync(dir, { recursive: true, force: true }); });

test('geometri: noktanın güzergâha uzaklığı', () => {
  const line = [[38.72, 35.48], [38.72, 35.49]];
  assert.ok(pointToPolylineM(38.72, 35.485, line) < 1);
  const d = pointToPolylineM(38.721, 35.485, line);
  assert.ok(d > 105 && d < 118, `~111 m beklenir, ${d}`);
  assert.ok(Math.abs(pointToPolylineM(38.72, 35.50, line) - 869) < 20, 'uç noktaya uzaklık');
});

test('örnek veri: her ekran için sefer tarifesi, kontroller ve aksaklıklar', () => {
  assert.equal(one('SELECT COUNT(*) n FROM timetable_entries').n, 22);
  assert.ok(one('SELECT COUNT(*) n FROM screen_checks').n > 100);
  assert.ok(one("SELECT COUNT(*) n FROM incidents WHERE status = 'open'").n >= 1);
  const c = field.compliance(addDays(localDate(new Date()), -7), addDays(localDate(new Date()), -1));
  assert.ok(c.length > 50);
  assert.ok(c.every(r => ['ok', 'partial', 'missed', 'excused', 'no_data'].includes(r.status)));
  assert.ok(c.filter(r => r.data_source !== 'none').every(r => r.data_source === 'simulation'), 'demo seferleri simülasyon kaynaklı işaretlenmeli');
});

test('sefer tarifesi: doğrulama, çakışma, birim uyumu, pasifleştirme', async () => {
  const m = await admin();
  const v = vehOf('PW001');
  const walkRoute = one("SELECT id FROM routes WHERE unit_type = 'walk' LIMIT 1").id;
  const motoRoute = one("SELECT id FROM routes WHERE unit_type = 'moto' LIMIT 1").id;
  const base = { vehicle_id: v.id, route_id: walkRoute, weekdays: [7], start_time: '10:00', end_time: '12:00', valid_from: localDate(new Date()) };
  assert.equal((await m.post('/api/admin/timetable', { ...base, weekdays: [] })).status, 400, 'gün seçilmeli');
  assert.equal((await m.post('/api/admin/timetable', { ...base, start_time: '25:00' })).status, 400, 'saat biçimi');
  assert.equal((await m.post('/api/admin/timetable', { ...base, route_id: motoRoute })).status, 400, 'Walk ekranına Moto güzergâhı atanamaz');
  const ok = await m.post('/api/admin/timetable', base);
  assert.equal(ok.status, 200, JSON.stringify(ok.data));
  const clash = await m.post('/api/admin/timetable', { ...base, start_time: '11:00', end_time: '13:00' });
  assert.equal(clash.status, 409, 'aynı ekranda çakışan sefer');
  assert.equal((await m.put(`/api/admin/timetable/${ok.data.id}`, { active: false })).status, 200);
  assert.equal((await m.post('/api/admin/timetable', { ...base, start_time: '11:00', end_time: '13:00' })).status, 200, 'pasif sefer çakışma sayılmaz');
  const s = new Client(); await s.login('PW002', 'Saha2026!');
  assert.equal((await s.get('/api/admin/timetable')).status, 403, 'personel tarifeyi yönetemez');
});

test('sefer uyumu: mesai, güzergâh sapması ve yayın kesintisi değerlendirmesi', () => {
  const d = db.get();
  const v = vehOf('PM001');
  const u = uid('PM001');
  const route = one('SELECT * FROM routes WHERE id = (SELECT route_id FROM timetable_entries WHERE vehicle_id = ? LIMIT 1)', v.id);
  const pts = JSON.parse(route.points);
  // Pazar günü (tarifede olmayan) üç ayrı test seferi
  let day = addDays(localDate(new Date()), -14);
  while (new Date(day + 'T12:00:00Z').getUTCDay() !== 0) day = addDays(day, 1);
  const tt = d.prepare(`INSERT INTO timetable_entries(vehicle_id, route_id, weekdays, start_time, end_time, valid_from, created_at) VALUES (?,?,?,?,?,?, datetime('now'))`);
  const e1 = Number(tt.run(v.id, route.id, '7', '08:00', '09:00', addDays(day, -1)).lastInsertRowid);
  const e2 = Number(tt.run(v.id, route.id, '7', '10:00', '11:00', addDays(day, -1)).lastInsertRowid);
  const e3 = Number(tt.run(v.id, route.id, '7', '12:00', '13:00', addDays(day, -1)).lastInsertRowid);
  const at = t => zonedToUtc(day, t).toISOString();
  const sh = d.prepare(`INSERT INTO shifts(user_id, vehicle_id, start_at, end_at, location_source) VALUES (?,?,?,?, 'simulation')`);
  const loc = d.prepare(`INSERT INTO locations(user_id, shift_id, lat, lng, accuracy_m, recorded_at, source) VALUES (?,?,?,?,8,?, 'simulation')`);
  // 1) 08:00–09:00 tamamen güzergâhta
  const s1 = Number(sh.run(u, v.id, at('07:55'), at('09:05')).lastInsertRowid);
  for (let i = 0; i < 30; i++) loc.run(u, s1, pts[0][0], pts[0][1], new Date(zonedToUtc(day, '08:00').getTime() + i * 120000).toISOString());
  // 2) 10:00–11:00 hep güzergâhtan ~1 km uzakta
  const s2 = Number(sh.run(u, v.id, at('10:00'), at('11:00')).lastInsertRowid);
  for (let i = 0; i < 30; i++) loc.run(u, s2, pts[0][0] + 0.01, pts[0][1] + 0.01, new Date(zonedToUtc(day, '10:00').getTime() + i * 120000).toISOString());
  // 3) 12:00–13:00 mesai yok ama 40 dk yayın durduran aksaklık var
  d.prepare(`INSERT INTO incidents(user_id, created_by, vehicle_id, category, affects_broadcast, description, started_at, ended_at, status, created_at) VALUES (?,?,?,?,1,'Yağmur',?,?,'closed', datetime('now'))`)
    .run(u, u, v.id, 'weather', at('12:05'), at('12:45'));
  const rows = field.compliance(day, day).filter(r => r.vehicle_id === v.id);
  const by = id => rows.find(r => r.entry_id === id);
  assert.equal(by(e1).status, 'ok', JSON.stringify(by(e1)));
  assert.equal(by(e1).route_pct, 100);
  assert.equal(by(e1).data_source, 'simulation');
  assert.equal(by(e2).status, 'partial', 'mesaide ama güzergâh dışında');
  assert.equal(by(e2).route_pct, 0);
  assert.equal(by(e3).status, 'excused', 'yayın kesintisi süresin yarısını aşınca mazeretli');
  assert.equal(by(e3).downtime_min, 40);
});

test('ekran kontrolü: sorunlu madde arıza ve yayın kesintisi açar, idempotent', async () => {
  const s = new Client(); await s.login('PW004', 'Saha2026!');
  const meta = await s.get('/api/me/field/meta');
  assert.equal(meta.status, 200);
  assert.ok(meta.data.check_items.some(i => i.key === 'harness'), 'Walk için askı maddesi');
  assert.ok(!meta.data.check_items.some(i => i.key === 'moto_safety'));
  const items = Object.fromEntries(meta.data.check_items.map(i => [i.key, 'ok']));
  // Kontrol için mesai gerekmez ama ekran ataması gerekir
  const good = await s.post('/api/me/ops/screen_check', { items, battery_pct: 92, client_id: 'chk-1' });
  assert.equal(good.status, 200, JSON.stringify(good.data));
  assert.equal(good.data.fault_id, null);
  const again = await s.post('/api/me/ops/screen_check', { items, battery_pct: 92, client_id: 'chk-1' });
  assert.equal(again.data.id, good.data.id, 'aynı client_id ikinci kayıt oluşturmaz');
  assert.equal((await s.post('/api/me/ops/screen_check', { items: { ...items, screen_on: 'fail' } })).status, 400, 'sorunlu maddede not veya fotoğraf zorunlu');
  assert.equal((await s.post('/api/me/ops/screen_check', { items: { screen_on: 'ok' } })).status, 400, 'eksik madde');
  const before = one("SELECT COUNT(*) n FROM incidents WHERE status = 'open'").n;
  const bad = await s.post('/api/me/ops/screen_check', { items: { ...items, screen_on: 'fail', cables: 'fail' }, note: 'Ekran açılmıyor, kablo gevşek' });
  assert.equal(bad.status, 200, JSON.stringify(bad.data));
  assert.ok(bad.data.fault_id, 'arıza kaydı açılmalı');
  const f = one('SELECT * FROM faults WHERE id = ?', bad.data.fault_id);
  assert.equal(f.severity, 'high');
  assert.match(f.description, /Ekran kontrolünde sorun/);
  assert.equal(one("SELECT COUNT(*) n FROM incidents WHERE status = 'open'").n, before + 1, 'yayın kesintisi otomatik başlamalı');
  const inc = one("SELECT * FROM incidents WHERE user_id = ? AND status = 'open' ORDER BY id DESC", uid('PW004'));
  assert.equal(inc.affects_broadcast, 1);
  // Aynı ekran için ikinci sorunlu kontrol yeni kesinti açmaz
  await s.post('/api/me/ops/screen_check', { items: { ...items, screen_on: 'fail' }, note: 'hâlâ kapalı' });
  assert.equal(one("SELECT COUNT(*) n FROM incidents WHERE status = 'open'").n, before + 1);
  const dash = await s.get('/api/me/dashboard');
  assert.equal(dash.data.check.due, false, 'yeni kontrolden sonra beklemede değil');
  assert.ok(dash.data.open_incidents.some(i => i.id === inc.id));
  const m = await admin();
  assert.ok((await m.get('/api/admin/field/checks?failed=1')).data.some(c => c.id === bad.data.id));
  // Personel kendi aksaklığını kapatır
  const close = await s.post('/api/me/ops/incident_close', { incident_id: inc.id, resolution: 'Kablo takıldı' });
  assert.equal(close.status, 200, JSON.stringify(close.data));
  assert.equal(one('SELECT status FROM incidents WHERE id = ?', inc.id).status, 'closed');
});

test('aksaklık: personel bildirir, yönetici bildirim alır, başkası kapatamaz, yönetici düzenler', async () => {
  const s = new Client(); await s.login('PM005', 'Saha2026!');
  assert.equal((await s.post('/api/me/ops/incident_open', { category: 'xxx', description: 'a' })).status, 400);
  assert.equal((await s.post('/api/me/ops/incident_open', { category: 'authority', description: '' })).status, 400, 'açıklama zorunlu');
  const r = await s.post('/api/me/ops/incident_open', { category: 'authority', affects_broadcast: true, minutes_ago: 15, description: 'Zabıta ekranı kapattırdı' });
  assert.equal(r.status, 200, JSON.stringify(r.data));
  const inc = one('SELECT * FROM incidents WHERE id = ?', r.data.id);
  const ago = (Date.now() - new Date(inc.started_at)) / 60000;
  assert.ok(ago > 14 && ago < 17, 'başlangıç geriye alınmalı');
  assert.ok(one("SELECT 1 x FROM notifications WHERE user_id = ? AND body LIKE '%YAYIN DURDU%'", uid('YNT001')), 'yöneticiye bildirim');
  const other = new Client(); await other.login('PM001', 'Saha2026!');
  assert.equal((await other.post('/api/me/ops/incident_close', { incident_id: r.data.id })).status, 404, 'başkasının aksaklığı kapatılamaz');
  const m = await admin();
  const ov = await m.get(`/api/admin/field/overview?date=${localDate(new Date())}`);
  assert.equal(ov.status, 200);
  assert.ok(ov.data.open_incidents.some(i => i.id === r.data.id));
  assert.equal(ov.data.units.length, 11);
  const ed = await m.put(`/api/admin/field/incidents/${r.data.id}`, { affects_broadcast: false, resolution: 'İzin belgesi gösterildi', close: true });
  assert.equal(ed.status, 200, JSON.stringify(ed.data));
  const after = one('SELECT * FROM incidents WHERE id = ?', r.data.id);
  assert.equal(after.status, 'closed'); assert.equal(after.affects_broadcast, 0);
  const created = await m.post('/api/admin/field/incidents', { vehicle_id: vehOf('PW001').id, category: 'power', affects_broadcast: true, description: 'Şebeke kesintisi, şarj yapılamadı', start_date: localDate(new Date()), start_time: '00:10', end_date: localDate(new Date()), end_time: '00:40' });
  assert.equal(created.status, 200, JSON.stringify(created.data));
  assert.equal(one('SELECT status FROM incidents WHERE id = ?', created.data.id).status, 'closed');
  const bad = await m.post('/api/admin/field/incidents', { category: 'power', description: 'x', start_date: localDate(new Date()), start_time: '10:00', end_date: localDate(new Date()), end_time: '09:00' });
  assert.equal(bad.status, 400, 'bitiş başlangıçtan önce olamaz');
});

test('yeni raporlar: sefer uyumu, aksaklık, ekran kontrolü (Excel + PDF)', async () => {
  const m = await admin();
  const t = localDate(new Date());
  for (const k of ['compliance', 'incidents', 'checks']) {
    const x = await m.get(`/api/admin/reports/${k}?from=${addDays(t, -6)}&to=${t}&format=xlsx`);
    assert.equal(x.status, 200, k);
    assert.equal(x.data.subarray(0, 2).toString(), 'PK');
    const p = await m.get(`/api/admin/reports/${k}?from=${addDays(t, -6)}&to=${t}&format=pdf`);
    assert.equal(p.status, 200, k);
    assert.equal(p.data.subarray(0, 4).toString(), '%PDF');
  }
});

test('kurumsal kimlik: logo yalnızca yüklenince kullanılır, zararlı SVG reddedilir', async () => {
  const m = await sysAdmin();
  assert.deepEqual((await new Client().get('/api/brand')).data, { logo_url: null, font_url: null, font_family: null });
  const evil = Buffer.from('<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>');
  assert.equal((await m.post('/api/admin/brand/logo', evil)).status, 400);
  const evil2 = Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" onload="alert(1)"><rect/></svg>');
  assert.equal((await m.post('/api/admin/brand/logo', evil2)).status, 400);
  assert.equal((await m.post('/api/admin/brand/logo', Buffer.from('merhaba dünya'))).status, 400, 'tanınmayan dosya');
  const png = fs.readFileSync(path.join(__dirname, '..', 'public', 'icons', 'icon-192.png'));
  const up = await m.post('/api/admin/brand/logo', png);
  assert.equal(up.status, 200, JSON.stringify(up.data));
  const info = (await new Client().get('/api/brand')).data;
  assert.ok(info.logo_url);
  const file = await new Client().get(info.logo_url);
  assert.equal(file.status, 200);
  assert.match(file.headers.get('content-security-policy') || '', /sandbox/);
  assert.equal((await new Client().get('/brand/../../test.db')).status, 404);
  const s = new Client(); await s.login('PW002', 'Saha2026!');
  assert.equal((await s.post('/api/admin/brand/logo', png)).status, 403);
  assert.equal((await (await admin()).post('/api/admin/brand/logo', png)).status, 403, 'operasyon müdürü kimliği değiştiremez');
  assert.equal((await m.del('/api/admin/brand/logo')).status, 200);
  assert.equal((await new Client().get('/api/brand')).data.logo_url, null);
});

test('yedek kopyası (iCloud klasörü) ve günlük yedek telafisi', async () => {
  const maint = require('../server/services/maintenance');
  const b = maint.backupNow('manual');
  assert.ok(fs.existsSync(path.join(mirror, b.name)), 'yedek, kopya klasörüne de yazılmalı');
  assert.equal(maint.copyInfo().dir, mirror);
  assert.ok(maint.copyInfo().last_copy_at);
  assert.ok(maint.backupIfDue(), 'otomatik yedek yoksa hemen alınır (Mac kapalı kaldıysa telafi)');
  assert.equal(maint.backupIfDue(), null, 'yakın zamanda otomatik yedek varsa yeni yedek alınmaz');
});

test('Excel aktarımı: şablon, kontrol (hatalar), kayıt ve tek seferlik parolalar', async () => {
  const m = await admin();
  const tpl = await m.get('/api/admin/import/template');
  assert.equal(tpl.status, 200);
  const wb = new ExcelJS.Workbook();
  await wb.xlsx.load(tpl.data);
  assert.ok(wb.getWorksheet('Personel') && wb.getWorksheet('Ekranlar'));
  const make = async (staff, screens) => {
    const w = new ExcelJS.Workbook();
    const p = w.addWorksheet('Personel'); p.addRow(['Personel no', 'Ad soyad', 'Birim', 'Telefon', 'İşe giriş', 'Ücret', 'Bölge', 'Parola']); staff.forEach(r => p.addRow(r));
    const e = w.addWorksheet('Ekranlar'); e.addRow(['Ekran kodu', 'Tür', 'Ad', 'Personel no', 'Not']); screens.forEach(r => e.addRow(r));
    return Buffer.from(await w.xlsx.writeBuffer());
  };
  const bad = await make([['PX01', '', 'Uçak', '', '31.02.2026', 'abc']], [['MOTO-X', 'Moto', 'Box', 'PX01']]);
  const chk = await m.post('/api/admin/import?dry=1', bad);
  assert.equal(chk.status, 200);
  assert.ok(chk.data.errors >= 2);
  const before = one("SELECT COUNT(*) n FROM users").n;
  const commitBad = await m.post('/api/admin/import', bad);
  assert.equal(commitBad.data.dry, true, 'hata varken kayıt yapılmaz');
  assert.equal(one("SELECT COUNT(*) n FROM users").n, before);
  const good = await make([
    ['PW101', 'Ayşe Örnek', 'Walk', '0532 000 00 00', '01.12.2026', '28.500,00', '', ''],
    ['PM101', 'Mehmet Örnek', 'Moto', '', new Date(Date.UTC(2026, 10, 15)), 32000, '', 'GuclU2026x']
  ], [['WALK-101', 'Walk', 'Sırt ekranı', 'PW101', ''], ['MOTO-101', 'moto', 'LED Box 64×64', 'PM101', 'Yeni']]);
  const dry = await m.post('/api/admin/import?dry=1', good);
  assert.equal(dry.data.errors, 0, JSON.stringify(dry.data));
  assert.ok(!JSON.stringify(dry.data).includes('GuclU2026x'), 'kontrol sonucu parolayı göstermez');
  const done = await m.post('/api/admin/import', good);
  assert.equal(done.status, 200, JSON.stringify(done.data));
  assert.equal(done.data.passwords.length, 1, 'yalnızca parolası verilmeyen kişi için üretilir');
  const u = one("SELECT * FROM users WHERE staff_no = 'PW101'");
  assert.equal(u.base_salary, 28500); assert.equal(u.hired_on, '2026-12-01'); assert.equal(u.unit_type, 'walk');
  assert.equal(one("SELECT hired_on FROM users WHERE staff_no = 'PM101'").hired_on, '2026-11-15');
  assert.equal(vehOf('PM101').code, 'MOTO-101');
  _resetLocks();
  const s = new Client(); await s.login('PW101', done.data.passwords[0].password);
  const s2 = new Client(); await s2.login('PM101', 'GuclU2026x');
  assert.equal((await m.post('/api/admin/import', await make([], [['MOTO-102', 'Moto', 'Box', 'PW101']]))).data.errors, 1, 'Walk personeline Moto ekranı atanamaz');
});

test('gerçek veriye geçiş: demo verileri temizlenir, yönetici kalır, yedek alınır', async () => {
  _resetLocks();
  const m = await sysAdmin();
  const s = new Client(); await s.login('PW002', 'Saha2026!');
  assert.equal((await s.post('/api/admin/system/clear-demo', { confirm: 'SİL' })).status, 403);
  assert.equal((await (await admin()).post('/api/admin/system/clear-demo', { confirm: 'SİL', new_password: 'YeniParola2027' })).status, 403, 'yalnızca sistem yöneticisi');
  assert.equal((await m.post('/api/admin/system/clear-demo', { confirm: 'hayır', new_password: 'YeniParola2027' })).status, 400, 'onay yazısı zorunlu');
  assert.equal((await m.post('/api/admin/system/clear-demo', { confirm: 'SİL', new_password: '123' })).status, 400, 'güçlü parola zorunlu');
  const r = await m.post('/api/admin/system/clear-demo', { confirm: 'SİL', new_password: 'YeniParola2027', admin_name: 'Kurucu', keep_zones: true });
  assert.equal(r.status, 200, JSON.stringify(r.data));
  assert.ok(fs.existsSync(path.join(dir, 'backups', r.data.safety_backup)));
  const c = t => one(`SELECT COUNT(*) n FROM ${t}`).n;
  assert.equal(c('users'), 1);
  for (const t of ['shifts', 'locations', 'vehicles', 'faults', 'incidents', 'screen_checks', 'timetable_entries', 'tasks', 'messages', 'payroll_records']) assert.equal(c(t), 0, t);
  assert.equal(c('audit_log'), 1, 'yalnızca temizleme işleminin kendi denetim kaydı kalır');
  assert.ok(c('zones') > 0, 'bölgeler korunmalı');
  const a = one('SELECT * FROM users');
  assert.equal(a.is_demo, 0); assert.equal(a.name, 'Kurucu');
  assert.equal(one("SELECT value FROM settings WHERE key = 'simulation_enabled'").value, '0');
  assert.equal(one("SELECT value FROM settings WHERE key = 'demo_mode'").value, '0');
  assert.equal((await s.get('/api/me/dashboard')).status, 401, 'silinen personelin oturumu biter');
  _resetLocks();
  assert.equal((await new Client().post('/api/auth/login', { staff_no: 'ADM001', password: 'Admin2026!', portal: 'admin' })).status, 401, 'demo parolası artık geçersiz');
  assert.equal((await new Client().post('/api/auth/login', { staff_no: 'YNT001', password: 'Yonetim2026!', portal: 'admin' })).status, 401, 'diğer demo yöneticisi silindi');
  const m2 = new Client(); await m2.login('ADM001', 'YeniParola2027', 'admin');
  const info = await m2.get('/api/admin/system/info');
  assert.equal(info.data.has_demo_users, false);
  assert.equal((await m2.get(`/api/admin/field/overview?date=${localDate(new Date())}`)).data.units.length, 0);
});
