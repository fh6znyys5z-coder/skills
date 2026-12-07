'use strict';
// Sunucu API testleri (node:test). Her çalıştırmada geçici bir veritabanı kullanılır.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'pxf-test-'));
process.env.PIXEL_DATA_DIR = dir;
process.env.PIXEL_DB = path.join(dir, 'test.db');
process.env.PIXEL_SIMULATION = 'off';
process.env.TZ = 'Europe/Istanbul';

const db = require('../server/db');
const { seed } = require('../server/seed');
const { createApp } = require('../server/index');
const { _resetLocks } = require('../server/auth');
const { localDate, localMonth, zonedToUtc, addDays } = require('../server/util');
const hr = require('../server/services/hr');
const simulator = require('../server/services/simulator');

let server, BASE, keys;

class Client {
  constructor() { this.cookie = ''; }
  async req(method, url, body, headers = {}) {
    const res = await fetch(BASE + url, {
      method, headers: { ...(body !== undefined ? { 'Content-Type': 'application/json' } : {}), ...(this.cookie ? { Cookie: this.cookie } : {}), ...headers },
      body: body === undefined ? undefined : JSON.stringify(body)
    });
    const sc = res.headers.get('set-cookie');
    if (sc) this.cookie = sc.split(';')[0];
    const ct = res.headers.get('content-type') || '';
    return { status: res.status, headers: res.headers, data: ct.includes('json') ? await res.json() : Buffer.from(await res.arrayBuffer()) };
  }
  get(u, h) { return this.req('GET', u, undefined, h); }
  post(u, b = {}, h) { return this.req('POST', u, b, h); }
  put(u, b = {}) { return this.req('PUT', u, b); }
  async login(no, pw, portal) { const r = await this.post('/api/auth/login', { staff_no: no, password: pw, portal }); assert.equal(r.status, 200, JSON.stringify(r.data)); return r.data.user; }
}
const uid = no => db.get().prepare('SELECT id FROM users WHERE staff_no = ?').get(no).id;
const zoneOf = no => db.get().prepare('SELECT z.* FROM users u JOIN zones z ON z.id = u.zone_id WHERE u.staff_no = ?').get(no);

test.before(async () => {
  db.open();
  keys = seed().keys;
  server = createApp().listen(0);
  await new Promise(r => server.once('listening', r));
  BASE = `http://localhost:${server.address().port}`;
});
test.after(() => { server.close(); db.close(); fs.rmSync(dir, { recursive: true, force: true }); });

test('örnek veri: 6 Walk + 5 Moto personel, 11 araç', () => {
  const c = q => db.get().prepare(q).get().n;
  assert.equal(c("SELECT COUNT(*) n FROM users WHERE role='staff' AND unit_type='walk'"), 6);
  assert.equal(c("SELECT COUNT(*) n FROM users WHERE role='staff' AND unit_type='moto'"), 5);
  assert.equal(c("SELECT COUNT(*) n FROM vehicles WHERE type='walk'"), 6);
  assert.equal(c("SELECT COUNT(*) n FROM vehicles WHERE type='moto'"), 5);
  assert.equal(c("SELECT COUNT(*) n FROM locations WHERE source <> 'simulation'"), 0, 'demo konumlarının hepsi simülasyon etiketli olmalı');
});

test('kimlik doğrulama: hatalı parola, kilitleme, parola özeti', async () => {
  _resetLocks();
  const c = new Client();
  assert.equal((await c.post('/api/auth/login', { staff_no: 'PW003', password: 'yanlis' })).status, 401);
  for (let i = 0; i < 4; i++) await c.post('/api/auth/login', { staff_no: 'PW003', password: 'yanlis' });
  const locked = await c.post('/api/auth/login', { staff_no: 'PW003', password: 'Saha2026!' });
  assert.equal(locked.status, 429, '5 hatalı denemeden sonra hesap kilitlenmeli');
  _resetLocks();
  const row = db.get().prepare("SELECT password_hash FROM users WHERE staff_no='PW003'").get();
  assert.match(row.password_hash, /^scrypt\$/);
  assert.ok(!row.password_hash.includes('Saha2026'));
  const ok = await c.post('/api/auth/login', { staff_no: 'pw003', password: 'Saha2026!' });
  assert.equal(ok.status, 200);
  assert.match(ok.headers.get('set-cookie'), /HttpOnly; SameSite=Strict/);
});

test('rol tabanlı yetki: personel yönetim API’sine ve yönetim portalına erişemez', async () => {
  const s = new Client(); await s.login('PW002', 'Saha2026!');
  assert.equal((await s.get('/api/admin/users')).status, 403);
  assert.equal((await s.get('/api/admin/payroll')).status, 403);
  assert.equal((await new Client().post('/api/auth/login', { staff_no: 'PW002', password: 'Saha2026!', portal: 'admin' })).status, 403);
  assert.equal((await new Client().get('/api/me/dashboard')).status, 401);
  const m = new Client(); await m.login('YNT001', 'Yonetim2026!', 'admin');
  assert.equal((await m.get('/api/admin/users')).status, 200);
  assert.equal((await m.put('/api/admin/settings', { task_bonus_tl: 1 })).status, 403, 'ayarlar yalnızca admin');
  assert.equal((await m.get('/api/admin/backups')).status, 403);
  assert.equal((await m.post('/api/me/ops/shift_start', { source: 'none' })).status, 403, 'yönetici saha işlemi yapamaz');
});

test('mesai: GPS doğrulaması, bölge kontrolü, mola, konum yalnızca mesai içinde', async () => {
  const s = new Client(); await s.login('PW001', 'Saha2026!');
  // mesai dışında konum reddedilir (KVKK)
  const z = zoneOf('PW001');
  assert.equal((await s.post('/api/me/ops/location', { lat: z.lat, lng: z.lng, source: 'gps' })).status, 409);
  // bölge içinde gerçek GPS ile başlat
  const st = await s.post('/api/me/ops/shift_start', { lat: z.lat + 0.0005, lng: z.lng, accuracy: 8, source: 'gps' });
  assert.equal(st.status, 200, JSON.stringify(st.data));
  assert.equal(st.data.start_in_zone, 1);
  assert.equal(st.data.location_source, 'gps');
  assert.equal((await s.post('/api/me/ops/shift_start', { source: 'none' })).status, 409, 'ikinci aktif mesai olamaz');
  // gerçek GPS mesaisine simülasyon konumu karıştırılamaz
  assert.equal((await s.post('/api/me/ops/location', { lat: z.lat, lng: z.lng, source: 'simulation' })).status, 400);
  assert.equal((await s.post('/api/me/ops/location', { lat: z.lat + 0.001, lng: z.lng, source: 'gps', accuracy: 5 })).status, 200);
  // mola sırasında konum alınmaz
  assert.equal((await s.post('/api/me/ops/break_start')).status, 200);
  const sk = await s.post('/api/me/ops/location', { lat: z.lat, lng: z.lng, source: 'gps' });
  assert.equal(sk.data.skipped, 'break');
  assert.equal((await s.post('/api/me/ops/break_end')).status, 200);
  const d = await s.get('/api/me/dashboard');
  assert.ok(d.data.shift && !d.data.shift.on_break);
  assert.equal((await s.post('/api/me/ops/shift_end', { lat: z.lat, lng: z.lng })).status, 200);
  assert.equal((await s.get('/api/me/dashboard')).data.shift, null);
});

test('mesai: bölge dışı başlangıç işaretlenir ve yöneticiye bildirilir', async () => {
  const s = new Client(); await s.login('PW006', 'Saha2026!');
  const r = await s.post('/api/me/ops/shift_start', { lat: 41.0082, lng: 28.9784, source: 'gps' }); // İstanbul
  assert.equal(r.data.start_in_zone, 0);
  const n = db.get().prepare("SELECT COUNT(*) n FROM notifications WHERE title = 'Bölge dışı mesai başlangıcı'").get().n;
  assert.ok(n >= 1);
  await s.post('/api/me/ops/shift_end');
});

test('canlı harita: mesai dışındaki personelin konumu döndürülmez', async () => {
  const m = new Client(); await m.login('ADM001', 'Admin2026!', 'admin');
  const live = await m.get('/api/admin/live');
  const off = live.data.staff.filter(s => s.status === 'off_duty');
  assert.ok(off.length > 0);
  assert.ok(off.every(s => s.position === null && !s.trail));
  const on = live.data.staff.filter(s => s.status !== 'off_duty');
  assert.ok(on.length >= 1 && on.every(s => ['active', 'on_task', 'on_break', 'no_signal'].includes(s.status)));
});

test('görev atama → personel başlatır → tamamlar → yöneticiye bildirim', async () => {
  const m = new Client(); await m.login('YNT001', 'Yonetim2026!', 'admin');
  const today = localDate(new Date());
  const routes = (await m.get('/api/admin/routes')).data;
  const cr = await m.post('/api/admin/tasks', { title: 'Test turu', period: 'daily', due_date: today, repeat_until: addDays(today, 2), user_ids: [uid('PW004')], route_id: routes[0].id });
  assert.equal(cr.status, 200); assert.equal(cr.data.created, 3, 'günlük tekrar 3 kayıt üretmeli');
  const s = new Client(); await s.login('PW004', 'Saha2026!');
  const tasks = (await s.get('/api/me/tasks?scope=daily')).data;
  const t = tasks.find(x => x.title === 'Test turu' && x.due_date === today);
  assert.ok(t && t.route && t.route.points.length >= 2, 'görev güzergâhıyla gelmeli');
  // PW004 seed'de aktif (simülasyon) mesaide; molayı bitirip görevi başlat
  await s.post('/api/me/ops/break_end');
  assert.equal((await s.post('/api/me/ops/task_start', { task_id: t.id })).status, 200);
  const done = await s.post('/api/me/ops/task_complete', { task_id: t.id, note: 'Tamam' });
  assert.equal(done.data.status, 'done');
  // başka personelin görevi tamamlanamaz
  const o = new Client(); await o.login('PW005', 'Saha2026!');
  assert.equal((await o.post('/api/me/ops/task_complete', { task_id: t.id })).status, 404);
  const n = db.get().prepare("SELECT COUNT(*) n FROM notifications WHERE title = 'Görev tamamlandı'").get().n;
  assert.ok(n >= 1);
});

test('izin talebi → çakışma kontrolü → yönetici onayı → devamsızlık sayılmaz', async () => {
  const s = new Client(); await s.login('PM005', 'Saha2026!');
  const d1 = addDays(localDate(new Date()), 3);
  const r = await s.post('/api/me/ops/leave_request', { type: 'annual', start_date: d1, end_date: addDays(d1, 1), reason: 'Test' });
  assert.equal(r.status, 200); assert.equal(r.data.status, 'pending');
  assert.equal((await s.post('/api/me/ops/leave_request', { type: 'annual', start_date: d1, end_date: d1 })).status, 409, 'çakışan talep reddedilmeli');
  assert.equal((await s.post('/api/me/ops/leave_request', { type: 'annual', start_date: '2020-01-01', end_date: '2020-01-02' })).status, 400, 'geçmiş tarihli yıllık izin reddedilmeli');
  const m = new Client(); await m.login('YNT001', 'Yonetim2026!', 'admin');
  assert.equal((await m.post(`/api/admin/leaves/${r.data.id}/decide`, { decision: 'rejected' })).status, 400, 'ret gerekçesiz olamaz');
  assert.equal((await m.post(`/api/admin/leaves/${r.data.id}/decide`, { decision: 'approved' })).status, 200);
  assert.equal((await s.get('/api/me/leaves')).data.find(l => l.id === r.data.id).status, 'approved');
  assert.ok(hr.approvedLeaveOn(uid('PM005'), d1));
});

test('prim hesaplama: fazla mesai, görev primi, avans, kesinti ve onay kilidi', async () => {
  const u = uid('PW003');
  const period = localMonth(new Date());
  const p = hr.computePayroll(u, period);
  const line = c => p.lines.filter(l => l.code === c).reduce((s, l) => s + l.amount, 0);
  // görev primi = tamamlanan görev × ayar
  assert.equal(line('task_bonus'), p.stats.tasks_done * Number(db.setting('task_bonus_tl')));
  // fazla mesai = saat × (temel/225) × 1.5
  const hourly = 30000 / 225;
  assert.ok(Math.abs(line('overtime') - p.stats.overtime_hours * hourly * 1.5) < 0.05);
  // net = brüt − kesintiler
  assert.ok(Math.abs(p.net - (p.gross - p.deductions)) < 0.01);
  // avans eklenince net tam o kadar düşer
  const m = new Client(); await m.login('YNT001', 'Yonetim2026!', 'admin');
  assert.equal((await m.post('/api/admin/advances', { user_id: u, amount: 1234.5, period })).status, 200);
  const p2 = hr.computePayroll(u, period);
  assert.ok(Math.abs(p.net - 1234.5 - p2.net) < 0.01);
  // onay → kilit
  assert.equal((await m.post('/api/admin/payroll/approve', { period, user_ids: [u] })).data.approved, 1);
  assert.equal((await m.post('/api/admin/advances', { user_id: u, amount: 10, period })).status, 409, 'onaylı döneme avans eklenemez');
  const s = new Client(); await s.login('PW003', 'Saha2026!');
  const mine = (await s.get(`/api/me/payroll?period=${period}`)).data;
  assert.ok(mine.approved && Math.abs(mine.approved.net - p2.net) < 0.01);
  // yönetici yeniden açamaz, admin açabilir
  assert.equal((await m.post('/api/admin/payroll/reopen', { period, user_id: u })).status, 403);
  const a = new Client(); await a.login('ADM001', 'Admin2026!', 'admin');
  assert.equal((await a.post('/api/admin/payroll/reopen', { period, user_id: u })).data.reopened, 1);
});

test('prim: haftalık 45 saat üzeri fazla mesai doğru hesaplanır', () => {
  const d = db.get();
  d.exec("INSERT INTO users(staff_no, name, role, unit_type, password_hash, base_salary) VALUES ('PWT01','Test Kişi','staff','walk','x',22500)");
  const id = uid('PWT01');
  // Geçmiş bir ayın ilk tam haftası: 5 gün × 10 saat = 50 saat → 5 saat fazla mesai
  const period = '2026-06';
  const monday = '2026-06-01'; // Pazartesi; hafta 7 Haziran Pazar biter → Haziran dönemine yazılır
  for (let i = 0; i < 5; i++) {
    const day = addDays(monday, i);
    d.prepare("INSERT INTO shifts(user_id, start_at, end_at, location_source) VALUES (?,?,?, 'none')")
      .run(id, zonedToUtc(day, '08:00').toISOString(), zonedToUtc(day, '18:00').toISOString());
  }
  const p = hr.computePayroll(id, period);
  assert.equal(p.stats.worked_hours, 50);
  assert.equal(p.stats.overtime_hours, 5);
  const ot = p.lines.find(l => l.code === 'overtime').amount;
  assert.equal(ot, 5 * (22500 / 225) * 1.5); // 750 TL
  // Ay sınırını aşan hafta: 29 Haz (Pzt) – 3 Tem (Cum), 5 × 10 sa. Hafta Temmuz'da biter → Temmuz'a yazılır.
  for (let i = 0; i < 5; i++) {
    const day = addDays('2026-06-29', i);
    d.prepare("INSERT INTO shifts(user_id, start_at, end_at, location_source) VALUES (?,?,?, 'none')")
      .run(id, zonedToUtc(day, '08:00').toISOString(), zonedToUtc(day, '18:00').toISOString());
  }
  assert.equal(hr.computePayroll(id, '2026-06').stats.overtime_hours, 5, 'Haziran değişmemeli');
  assert.equal(hr.computePayroll(id, '2026-07').stats.overtime_hours, 5, 'bölünmüş hafta Temmuz’a yazılmalı');
});

test('arıza bildirimi (fotoğraflı) → yönetici çözer → personele bildirim', async () => {
  const s = new Client(); await s.login('PM002', 'Saha2026!');
  const png = 'data:image/png;base64,' + fs.readFileSync(path.join(__dirname, '..', 'public', 'icons', 'icon-192.png')).toString('base64');
  const f = await s.post('/api/me/ops/fault', { category: 'screen', severity: 'high', description: 'Ekran kararıyor', photo: png });
  assert.equal(f.status, 200, JSON.stringify(f.data));
  assert.ok(f.data.photo && f.data.vehicle_id);
  assert.equal((await s.get(`/api/files/${f.data.photo}`)).status, 200);
  const other = new Client(); await other.login('PM003', 'Saha2026!');
  assert.equal((await other.get(`/api/files/${f.data.photo}`)).status, 403, 'başka personel fotoğrafa erişemez');
  assert.equal((await s.post('/api/me/ops/fault', { category: 'screen', severity: 'high', description: 'x', photo: 'data:image/png;base64,AAAA' })).status, 400, 'geçersiz görüntü reddedilmeli');
  const m = new Client(); await m.login('YNT001', 'Yonetim2026!', 'admin');
  assert.equal((await m.put(`/api/admin/faults/${f.data.id}`, { status: 'resolved' })).status, 400, 'çözüm açıklaması zorunlu');
  assert.equal((await m.put(`/api/admin/faults/${f.data.id}`, { status: 'resolved', resolution: 'Kablo değişti', vehicle_to_maintenance: true })).status, 200);
  const n = db.get().prepare('SELECT * FROM notifications WHERE user_id = ? AND title = ?').get(uid('PM002'), `Arıza #${f.data.id} güncellendi`);
  assert.ok(n);
});

test('çevrimdışı senkronizasyon: idempotent, zaman damgası korunur, kalıcı hata raporlanır', async () => {
  const s = new Client(); await s.login('PW005', 'Saha2026!');
  await s.post('/api/me/ops/shift_end'); // seed'deki aktif mesaiyi kapat
  const t0 = new Date(Date.now() - 20 * 60000).toISOString();
  const z = zoneOf('PW005');
  const ops = [
    { op_id: 'op-a1', type: 'shift_start', payload: { at: t0, lat: z.lat, lng: z.lng, source: 'gps' } },
    { op_id: 'op-a2', type: 'battery_swap', payload: { at: new Date(Date.now() - 10 * 60000).toISOString(), old_level_pct: 9, battery_code: 'BT-OFF' } },
    { op_id: 'op-a3', type: 'leave_request', payload: { at: new Date().toISOString(), type: 'annual', start_date: '2020-01-01', end_date: '2020-01-01' } }
  ];
  const r1 = (await s.post('/api/me/sync', { ops })).data.results;
  assert.equal(r1.find(x => x.op_id === 'op-a1').ok, true);
  assert.equal(r1.find(x => x.op_id === 'op-a2').ok, true);
  const bad = r1.find(x => x.op_id === 'op-a3');
  assert.equal(bad.ok, false); assert.equal(bad.permanent, true);
  const r2 = (await s.post('/api/me/sync', { ops: ops.slice(0, 2) })).data.results;
  assert.ok(r2.every(x => x.duplicate), 'aynı işlem ikinci kez uygulanmamalı');
  assert.equal(db.get().prepare("SELECT COUNT(*) n FROM battery_swaps WHERE client_id = 'op-a2'").get().n, 1);
  const sh = db.get().prepare("SELECT * FROM shifts WHERE client_id = 'op-a1'").get();
  assert.equal(sh.start_at, t0, 'çevrimdışı zaman damgası korunmalı');
  assert.equal(sh.created_offline, 1);
  const old = await s.post('/api/me/sync', { ops: [{ op_id: 'op-old', type: 'battery_swap', payload: { at: new Date(Date.now() - 100 * 3600000).toISOString() } }] });
  assert.equal(old.data.results[0].ok, false, '72 saatten eski kayıt reddedilmeli');
  await s.post('/api/me/ops/shift_end');
});

test('gerçek donanım ve simülasyon verileri ayrı tutulur (DB + API)', async () => {
  const d = db.get();
  const sim = d.prepare("SELECT * FROM devices WHERE source = 'simulation' LIMIT 1").get();
  assert.throws(() => d.prepare("INSERT INTO device_telemetry(device_id, source, recorded_at) VALUES (?, 'hardware', 'x')").run(sim.id), /source does not match/);
  assert.throws(() => d.prepare("UPDATE devices SET source = 'hardware' WHERE id = ?").run(sim.id), /immutable/);
  // donanım ingest API'si
  const hw = await fetch(BASE + '/api/ingest/v1/telemetry', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Device-Key': keys.hardware_device }, body: JSON.stringify({ battery_pct: 77, player_status: 'playing', screen_status: 'on' }) });
  assert.equal(hw.status, 200);
  const row = d.prepare("SELECT t.* FROM device_telemetry t JOIN devices dv ON dv.id = t.device_id WHERE dv.code = 'HW-PLAYER-TEST'").get();
  assert.equal(row.source, 'hardware'); assert.equal(row.battery_pct, 77);
  assert.equal((await fetch(BASE + '/api/ingest/v1/telemetry', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Device-Key': 'yanlis' }, body: '{}' })).status, 403);
  // simülatör yalnızca simülasyon cihazlarına yazar
  d.prepare("UPDATE settings SET value = '1' WHERE key = 'simulation_enabled'").run();
  const before = d.prepare("SELECT COUNT(*) n FROM device_telemetry WHERE source = 'hardware'").get().n;
  simulator.tickTelemetry(new Date()); simulator.tickLocations(new Date());
  assert.equal(d.prepare("SELECT COUNT(*) n FROM device_telemetry WHERE source = 'hardware'").get().n, before);
  assert.equal(d.prepare("SELECT COUNT(*) n FROM locations l JOIN shifts s ON s.id = l.shift_id WHERE l.source = 'simulation' AND s.location_source = 'gps'").get().n, 0);
  // simülasyon kapalıyken istemci simülasyon konumu gönderemez
  d.prepare("UPDATE settings SET value = '0' WHERE key = 'simulation_enabled'").run();
  const s = new Client(); await s.login('PW002', 'Saha2026!');
  await s.post('/api/me/ops/shift_end');
  assert.equal((await s.post('/api/me/ops/shift_start', { lat: 38.72, lng: 35.48, source: 'simulation' })).status, 400);
  d.prepare("UPDATE settings SET value = '1' WHERE key = 'simulation_enabled'").run();
});

test('KVKK: kişisel veri dökümü, saklama süresi temizliği', async () => {
  const s = new Client(); await s.login('PW002', 'Saha2026!');
  const my = await s.get('/api/me/my-data');
  assert.equal(my.status, 200);
  assert.equal(my.data.profile.staff_no, 'PW002');
  assert.ok(!JSON.stringify(my.data).includes('password_hash'));
  const d = db.get();
  const sh = d.prepare('SELECT id FROM shifts LIMIT 1').get();
  d.prepare("INSERT INTO locations(user_id, shift_id, lat, lng, recorded_at, source) VALUES (?, ?, 38.7, 35.4, '2020-01-01T00:00:00Z', 'simulation')").run(uid('PW002'), sh.id);
  const a = new Client(); await a.login('ADM001', 'Admin2026!', 'admin');
  const r = await a.post('/api/admin/retention/purge');
  assert.ok(r.data.locations >= 1);
  assert.equal(d.prepare("SELECT COUNT(*) n FROM locations WHERE recorded_at < '2021-01-01'").get().n, 0);
});

test('raporlar: Excel (.xlsx) ve PDF üretimi, Türkçe karakterler', async () => {
  const a = new Client(); await a.login('ADM001', 'Admin2026!', 'admin');
  for (const type of ['attendance', 'performance', 'payroll', 'faults', 'leaves', 'audit']) {
    const x = await a.get(`/api/admin/reports/${type}?format=xlsx`);
    assert.equal(x.status, 200, type); assert.equal(x.data.subarray(0, 2).toString(), 'PK');
    const p = await a.get(`/api/admin/reports/${type}?format=pdf`);
    assert.equal(p.status, 200, type); assert.equal(p.data.subarray(0, 5).toString(), '%PDF-');
  }
  const j = await a.get('/api/admin/reports/performance');
  assert.ok(j.data.columns.some(c => c.label === 'Çalışma (sa)'));
  const m = new Client(); await m.login('YNT001', 'Yonetim2026!', 'admin');
  assert.equal((await m.get('/api/admin/reports/audit?format=pdf')).status, 403);
});

test('PiXeL FINANCE API: anahtarla yalnızca onaylı hak edişler', async () => {
  const period = localMonth(new Date());
  const r0 = await fetch(`${BASE}/api/finance/v1/payroll?period=${period}`);
  assert.equal(r0.status, 401);
  const r = await fetch(`${BASE}/api/finance/v1/payroll?period=${period}`, { headers: { 'X-Api-Key': keys.finance } });
  assert.equal(r.status, 200);
  const body = await r.json();
  assert.equal(body.currency, 'TRY');
  const approved = db.get().prepare('SELECT COUNT(*) n FROM payroll_records WHERE period = ?').get(period).n;
  assert.equal(body.records.length, approved);
  const st = await (await fetch(`${BASE}/api/finance/v1/staff`, { headers: { 'X-Api-Key': keys.finance } })).json();
  assert.ok(st.length >= 11 && !('phone' in st[0]) && !('base_salary' in st[0]), 'veri minimizasyonu');
});

test('yönetim: personel ekleme, pasifleştirme, araç atama kuralları, denetim kaydı', async () => {
  const a = new Client(); await a.login('ADM001', 'Admin2026!', 'admin');
  const c = await a.post('/api/admin/users', { name: 'Yeni Moto', unit_type: 'moto', base_salary: 34000 });
  assert.equal(c.status, 200); assert.match(c.data.staff_no, /^PM\d{3}$/); assert.ok(c.data.initial_password);
  const v = await a.post('/api/admin/vehicles', { type: 'moto' });
  assert.equal(v.data.code, 'MOTO-06');
  const walk = db.get().prepare("SELECT id FROM vehicles WHERE code = 'WALK-01'").get();
  assert.equal((await a.put(`/api/admin/vehicles/${walk.id}`, { assigned_user_id: c.data.id })).status, 400, 'moto personeline Walk ünitesi atanamaz');
  assert.equal((await a.put(`/api/admin/vehicles/${v.data.id}`, { assigned_user_id: c.data.id })).status, 200);
  const nu = new Client(); await nu.login(c.data.staff_no, c.data.initial_password);
  assert.equal((await a.post(`/api/admin/users/${c.data.id}/status`, { active: false })).status, 200);
  assert.equal((await nu.get('/api/me/dashboard')).status, 401, 'pasif personelin oturumu kapanmalı');
  assert.equal(db.get().prepare('SELECT assigned_user_id FROM vehicles WHERE id = ?').get(v.data.id).assigned_user_id, null);
  const audit = (await a.get('/api/admin/audit?action=user_deactivate')).data;
  assert.ok(audit.length >= 1);
});

test('vardiya planı → geç kalma ve devamsızlık tespiti', async () => {
  const a = new Client(); await a.login('ADM001', 'Admin2026!', 'admin');
  const shiftsSvc = require('../server/services/shifts');
  const id = uid('PWT01'); // test 10'da oluşturulan, geçmiş kaydı olmayan personel
  const yesterday = addDays(localDate(new Date()), -1);
  const before = addDays(yesterday, -1);
  assert.equal((await a.post('/api/admin/shift-plans', { user_ids: [id], dates: [before, yesterday], start_time: '09:00', end_time: '18:00' })).status, 200);
  // dün planlı 09:00, giriş 09:47 (çevrimdışı kayıt, zaman damgasıyla) → 47 dk geç
  const user = db.get().prepare('SELECT * FROM users WHERE id = ?').get(id);
  const sh = shiftsSvc.startShift(user, { source: 'none', at: zonedToUtc(yesterday, '09:47').toISOString() });
  assert.equal(sh.late_minutes, 47);
  shiftsSvc.endShift(user, { at: zonedToUtc(yesterday, '18:00').toISOString() });
  const att = (await a.get(`/api/admin/attendance?from=${before}&to=${yesterday}&user_id=${id}`)).data;
  assert.equal(att.find(x => x.date === yesterday).status, 'late');
  assert.equal(att.find(x => x.date === before).status, 'absent', 'planlı gün, mesai ve izin yok → devamsız');
  // devamsızlık kesintisi bordroya yansır (ayın aynı döneminde ise)
  if (before.slice(0, 7) === localMonth(new Date())) {
    const p = hr.computePayroll(id, localMonth(new Date()));
    assert.ok(p.lines.some(l => l.code === 'absence' && l.amount < 0));
  }
});

test('yedekleme ve geri yükleme', async () => {
  const a = new Client(); await a.login('ADM001', 'Admin2026!', 'admin');
  const b = await a.post('/api/admin/backups');
  assert.equal(b.status, 200);
  const file = await a.get(`/api/admin/backups/${b.data.name}`);
  assert.equal(file.data.subarray(0, 15).toString(), 'SQLite format 3');
  db.get().prepare("UPDATE users SET name = 'Değişti' WHERE staff_no = 'PW001'").run();
  const res = await fetch(BASE + '/api/admin/restore', { method: 'POST', headers: { Cookie: a.cookie, 'Content-Type': 'application/octet-stream' }, body: file.data });
  assert.equal(res.status, 200);
  assert.equal(db.get().prepare("SELECT name FROM users WHERE staff_no = 'PW001'").get().name, 'Ahmet Yılmaz');
  const bad = await fetch(BASE + '/api/admin/restore', { method: 'POST', headers: { Cookie: a.cookie, 'Content-Type': 'application/octet-stream' }, body: Buffer.from('bozuk dosya içerik'.repeat(20)) });
  assert.equal(bad.status, 400);
});

test('Europe/Istanbul zaman yardımcıları', () => {
  assert.equal(zonedToUtc('2026-12-07', '09:00').toISOString(), '2026-12-07T06:00:00.000Z');
  assert.equal(localDate('2026-12-07T22:30:00Z'), '2026-12-08');
});
