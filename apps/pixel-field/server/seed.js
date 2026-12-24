'use strict';
// ÖRNEK (DEMO) VERİ ÜRETİCİ
// 6 PiXeL Walk + 5 PiXeL Moto personeli, araçlar, bölgeler, güzergâhlar, son 3 haftanın
// mesai/görev/arıza/izin geçmişi. Tüm konum ve telemetri kayıtları source='simulation'
// olarak işaretlenir; kişiler kurgusaldır, koordinatlar Kayseri için yaklaşık değerlerdir.
process.env.TZ = 'Europe/Istanbul';
const fs = require('node:fs');
const path = require('node:path');
const db = require('./db');
const { hashPassword, createApiKey } = require('./auth');
const { localDate, addDays, zonedToUtc, nowIso, randomToken, sha256, inZone } = require('./util');
const simulator = require('./services/simulator');
const field = require('./services/field');

const DEMO_PASSWORDS = { admin: 'Admin2026!', manager: 'Yonetim2026!', staff: 'Saha2026!' };

const ZONES = [
  { key: 'merkez', name: 'Cumhuriyet Meydanı', lat: 38.7205, lng: 35.4877, radius_m: 700, color: '#168BFF' },
  { key: 'sivas', name: 'Sivas Caddesi', lat: 38.7238, lng: 35.5035, radius_m: 1000, color: '#22C55E' },
  { key: 'kocasinan', name: 'Kocasinan Bulvarı', lat: 38.7330, lng: 35.4795, radius_m: 900, color: '#F59E0B' },
  { key: 'erciyes', name: 'Erciyes Üniversitesi Çevresi', lat: 38.7090, lng: 35.5280, radius_m: 1100, color: '#A855F7' },
  { key: 'talas', name: 'Talas Merkez', lat: 38.6915, lng: 35.5540, radius_m: 1100, color: '#EC4899' },
  { key: 'moto', name: 'Kayseri Merkez — Moto Operasyon Bölgesi', lat: 38.7180, lng: 35.5050, radius_m: 6500, color: '#64748B' }
];

const ROUTES = [
  { key: 'w-merkez', name: 'Meydan Yürüyüş Halkası', zone: 'merkez', unit: 'walk', points: [[38.7215, 35.4850], [38.7222, 35.4880], [38.7210, 35.4905], [38.7195, 35.4890], [38.7198, 35.4860], [38.7215, 35.4850]] },
  { key: 'w-sivas', name: 'Sivas Caddesi Hattı', zone: 'sivas', unit: 'walk', points: [[38.7228, 35.4960], [38.7234, 35.5000], [38.7240, 35.5040], [38.7245, 35.5085], [38.7250, 35.5110]] },
  { key: 'w-kocasinan', name: 'Kocasinan Bulvarı Yürüyüşü', zone: 'kocasinan', unit: 'walk', points: [[38.7300, 35.4760], [38.7330, 35.4790], [38.7355, 35.4812], [38.7342, 35.4840]] },
  { key: 'w-erciyes', name: 'Kampüs Girişi Rotası', zone: 'erciyes', unit: 'walk', points: [[38.7060, 35.5240], [38.7090, 35.5270], [38.7112, 35.5300], [38.7095, 35.5330]] },
  { key: 'w-talas', name: 'Talas Çarşı Rotası', zone: 'talas', unit: 'walk', points: [[38.6898, 35.5500], [38.6915, 35.5540], [38.6932, 35.5578]] },
  { key: 'm-talas', name: 'Merkez – Talas Aksı', zone: 'moto', unit: 'moto', points: [[38.7205, 35.4877], [38.7220, 35.5000], [38.7150, 35.5150], [38.7050, 35.5300], [38.6950, 35.5450], [38.6915, 35.5540]] },
  { key: 'm-kocasinan', name: 'Kocasinan – Meydan Hattı', zone: 'moto', unit: 'moto', points: [[38.7400, 35.4700], [38.7330, 35.4800], [38.7250, 35.4850], [38.7205, 35.4877], [38.7180, 35.4950]] },
  { key: 'm-sivas', name: 'Sivas Caddesi Moto Hattı', zone: 'moto', unit: 'moto', points: [[38.7205, 35.4877], [38.7230, 35.4980], [38.7240, 35.5080], [38.7255, 35.5200]] },
  { key: 'm-melikgazi', name: 'Melikgazi Döngüsü', zone: 'moto', unit: 'moto', points: [[38.7100, 35.4800], [38.7060, 35.4900], [38.7100, 35.5000], [38.7160, 35.4950], [38.7100, 35.4800]] },
  { key: 'm-erciyes', name: 'Erciyes Bulvarı Hattı', zone: 'moto', unit: 'moto', points: [[38.7180, 35.4950], [38.7120, 35.5080], [38.7090, 35.5200], [38.7090, 35.5280]] }
];

const STAFF = [
  { no: 'PW001', name: 'Ahmet Yılmaz', unit: 'walk', zone: 'merkez', route: 'w-merkez', phone: '0500 000 00 01' },
  { no: 'PW002', name: 'Elif Kaya', unit: 'walk', zone: 'merkez', route: 'w-merkez', phone: '0500 000 00 02' },
  { no: 'PW003', name: 'Mehmet Demir', unit: 'walk', zone: 'sivas', route: 'w-sivas', phone: '0500 000 00 03' },
  { no: 'PW004', name: 'Zeynep Çelik', unit: 'walk', zone: 'kocasinan', route: 'w-kocasinan', phone: '0500 000 00 04' },
  { no: 'PW005', name: 'Burak Şahin', unit: 'walk', zone: 'erciyes', route: 'w-erciyes', phone: '0500 000 00 05' },
  { no: 'PW006', name: 'Ayşe Arslan', unit: 'walk', zone: 'talas', route: 'w-talas', phone: '0500 000 00 06' },
  { no: 'PM001', name: 'Emre Koç', unit: 'moto', zone: 'moto', route: 'm-talas', phone: '0500 000 00 11' },
  { no: 'PM002', name: 'Can Öztürk', unit: 'moto', zone: 'moto', route: 'm-kocasinan', phone: '0500 000 00 12' },
  { no: 'PM003', name: 'Murat Aydın', unit: 'moto', zone: 'moto', route: 'm-sivas', phone: '0500 000 00 13' },
  { no: 'PM004', name: 'Selin Yıldız', unit: 'moto', zone: 'moto', route: 'm-melikgazi', phone: '0500 000 00 14' },
  { no: 'PM005', name: 'Hakan Kurt', unit: 'moto', zone: 'moto', route: 'm-erciyes', phone: '0500 000 00 15' }
];

// Demo canlı durumu: bu personeller bugün "sahada" başlatılır. PW001 ve PM005 test için boş bırakılır.
const LIVE_TODAY = ['PW002', 'PW003', 'PW004', 'PW005', 'PM001', 'PM002', 'PM003', 'PM004'];
const ON_BREAK_TODAY = ['PW004'];

const PLAN = { walk: ['09:00', '18:00'], moto: ['10:00', '19:00'] };
const SALARY = { walk: 30000, moto: 34000 }; // örnek değerler — yönetim panelinden değiştirilebilir

// Deterministik rastgele (aynı tohumla aynı demo verisi)
let _s = 20261207;
const rnd = () => ((_s = (_s * 1103515245 + 12345) % 2147483648) / 2147483648);
const pick = a => a[Math.floor(rnd() * a.length)];
const between = (a, b) => a + Math.floor(rnd() * (b - a + 1));

const DAILY_TASKS = {
  walk: ['Öğle yoğunluğu görünürlük turu', 'Akşam trafiği yaya rotası', 'Kampanya görünürlük turu', 'Meydan çevresi bekleme noktası'],
  moto: ['Ana arter reklam turu', 'Akşam saatleri şehir turu', 'Kampanya yayın turu', 'Yoğun kavşak bekleme noktaları']
};

function resetDb() {
  db.close();
  for (const ext of ['', '-wal', '-shm']) fs.rmSync(db.DB_FILE + ext, { force: true });
  db.open();
}

function at(date, time, plusMin = 0) {
  return new Date(zonedToUtc(date, time).getTime() + plusMin * 60000).toISOString();
}

function itemsJson(unit, override = {}) {
  return JSON.stringify(Object.fromEntries(field.itemsFor(unit).map(i => [i.key, override[i.key] || 'ok'])));
}

function insertTrack(d, user, shiftId, startIso, endIso, routePts, breaks = [], detours = []) {
  const ins = d.prepare(`INSERT INTO locations(user_id, shift_id, lat, lng, accuracy_m, speed_kmh, recorded_at, source, in_zone)
    VALUES (?,?,?,?,?,?,?, 'simulation', ?)`);
  const zones = d.prepare('SELECT * FROM zones').all();
  const step = 120000;
  for (let t = new Date(startIso).getTime(); t <= new Date(endIso).getTime(); t += step) {
    if (breaks.some(b => t >= new Date(b[0]).getTime() && t < new Date(b[1]).getTime())) continue;
    const p = simulator.positionAt(routePts, user.unit_type, (t - new Date(startIso).getTime()) / 1000, user.id);
    // Güzergâh dışına sapma (sefer uyumu raporunda "kısmi" görünmesi için örnek)
    if (detours.some(x => t >= new Date(x[0]).getTime() && t < new Date(x[1]).getTime())) { p.lat += 0.0045; p.lng += 0.002; }
    ins.run(user.id, shiftId, p.lat, p.lng, 6 + rnd() * 6, p.speed_kmh, new Date(t).toISOString(), zones.some(z => inZone(z, p.lat, p.lng)) ? 1 : 0);
  }
}

function seed({ days = 21 } = {}) {
  const d = db.get();
  const now = new Date();
  const today = localDate(now);
  const out = { keys: {} };

  db.tx(() => {
    const zoneId = {};
    for (const z of ZONES) zoneId[z.key] = Number(d.prepare('INSERT INTO zones(name, lat, lng, radius_m, color) VALUES (?,?,?,?,?)').run(z.name, z.lat, z.lng, z.radius_m, z.color).lastInsertRowid);
    const routeId = {};
    for (const r of ROUTES) routeId[r.key] = Number(d.prepare('INSERT INTO routes(name, zone_id, points, unit_type) VALUES (?,?,?,?)').run(r.name, zoneId[r.zone], JSON.stringify(r.points), r.unit).lastInsertRowid);

    const hashes = { admin: hashPassword(DEMO_PASSWORDS.admin), manager: hashPassword(DEMO_PASSWORDS.manager), staff: hashPassword(DEMO_PASSWORDS.staff) };
    const insUser = d.prepare(`INSERT INTO users(staff_no, name, role, unit_type, phone, password_hash, base_salary, zone_id, hired_on, kvkk_ack_at, is_demo)
      VALUES (?,?,?,?,?,?,?,?,?,?,1)`);
    const adminId = Number(insUser.run('ADM001', 'Sistem Yöneticisi', 'admin', null, null, hashes.admin, 0, null, '2026-01-01', nowIso()).lastInsertRowid);
    const mgrId = Number(insUser.run('YNT001', 'Operasyon Müdürü', 'manager', null, null, hashes.manager, 0, null, '2026-01-01', nowIso()).lastInsertRowid);
    const users = STAFF.map((s, i) => {
      const id = Number(insUser.run(s.no, s.name, 'staff', s.unit, s.phone, hashes.staff, SALARY[s.unit], zoneId[s.zone], '2026-03-01',
        s.no === 'PW001' || s.no === 'PM005' ? null : nowIso()).lastInsertRowid);
      return { ...s, id, unit_type: s.unit, zone_id: zoneId[s.zone], route_id: routeId[s.route], routePts: ROUTES.find(r => r.key === s.route).points, idx: i };
    });

    // Araçlar + simülasyon cihazları
    users.forEach(u => {
      const n = String(u.unit === 'walk' ? u.idx + 1 : u.idx - 5).padStart(2, '0');
      const code = `${u.unit === 'walk' ? 'WALK' : 'MOTO'}-${n}`;
      const label = u.unit === 'walk' ? `PiXeL Walk ${n}` : `PiXeL Moto ${n} (64×64 LED Box)`;
      const vid = Number(d.prepare('INSERT INTO vehicles(code, type, label, assigned_user_id) VALUES (?,?,?,?)').run(code, u.unit, label, u.id).lastInsertRowid);
      u.vehicle_id = vid;
      for (const kind of ['player', 'battery', 'gps']) {
        const dv = Number(d.prepare("INSERT INTO devices(code, kind, vehicle_id, source, status) VALUES (?,?,?, 'simulation', 'unknown')").run(`${code}-${kind.toUpperCase()}`, kind, vid).lastInsertRowid);
        if (kind === 'battery') u.battery_device = dv;
      }
    });
    // Gerçek donanım entegrasyonunu göstermek için atanmamış bir donanım kaydı (veri gelene kadar boş kalır).
    const hwKey = 'pxd_' + randomToken(24);
    d.prepare("INSERT INTO devices(code, kind, vehicle_id, source, api_key_hash) VALUES ('HW-PLAYER-TEST', 'player', NULL, 'hardware', ?)").run(sha256(hwKey));
    out.keys.hardware_device = hwKey;

    // Sefer tarifesi: her ekran Pzt–Cmt iki sefer (örnek saatler; yönetim panelinden değiştirilebilir)
    const SLOTS = { walk: [['09:30', '12:30'], ['14:00', '17:30']], moto: [['10:30', '13:30'], ['15:00', '18:30']] };
    const insTT = d.prepare(`INSERT INTO timetable_entries(vehicle_id, route_id, title, weekdays, start_time, end_time, valid_from, created_by, created_at)
      VALUES (?,?,?,?,?,?,?,?,?)`);
    for (const u of users) {
      SLOTS[u.unit].forEach(([a1, b1], k) => insTT.run(u.vehicle_id, u.route_id, k ? 'Öğleden sonra seferi' : 'Sabah seferi', '1,2,3,4,5,6', a1, b1, addDays(today, -days), adminId, at(addDays(today, -days), '08:00')));
    }

    // Geçmiş + bugün + gelecek 7 gün vardiya planları
    const insPlan = d.prepare('INSERT INTO shift_plans(user_id, date, start_time, end_time, zone_id) VALUES (?,?,?,?,?)');
    const isSunday = ds => new Date(ds + 'T12:00:00Z').getUTCDay() === 0;
    for (let i = -days; i <= 7; i++) {
      const ds = addDays(today, i);
      if (isSunday(ds)) continue;
      for (const u of users) insPlan.run(u.id, ds, PLAN[u.unit][0], PLAN[u.unit][1], u.zone_id);
    }

    // İzinler
    const pw3 = users.find(u => u.no === 'PW003'), pm2 = users.find(u => u.no === 'PM002'), pw6 = users.find(u => u.no === 'PW006'), pm4 = users.find(u => u.no === 'PM004');
    const insLeave = d.prepare(`INSERT INTO leave_requests(user_id, type, start_date, end_date, reason, status, decided_by, decided_at, decision_note, created_at) VALUES (?,?,?,?,?,?,?,?,?,?)`);
    insLeave.run(pw3.id, 'annual', addDays(today, -9), addDays(today, -8), 'Aile ziyareti', 'approved', mgrId, at(addDays(today, -14), '11:00'), null, at(addDays(today, -15), '09:30'));
    insLeave.run(pm4.id, 'excuse', addDays(today, -4), addDays(today, -4), 'Resmî işlem', 'rejected', mgrId, at(addDays(today, -6), '10:00'), 'Kampanya yoğunluğu nedeniyle uygun değil', at(addDays(today, -7), '08:00'));
    insLeave.run(pm2.id, 'annual', addDays(today, 6), addDays(today, 8), 'Yıllık izin', 'pending', null, null, null, at(addDays(today, -1), '17:40'));
    insLeave.run(pw6.id, 'sick', addDays(today, -2), addDays(today, -2), 'Rapor alındı', 'pending', null, null, null, at(addDays(today, -2), '08:10'));

    // Geçmiş mesailer, görevler, rotalar
    const insShift = d.prepare(`INSERT INTO shifts(user_id, vehicle_id, start_at, end_at, start_lat, start_lng, start_accuracy, start_zone_id, start_in_zone, end_in_zone, location_source, plan_id, late_minutes)
      VALUES (?,?,?,?,?,?,?,?,1,1,'simulation',?,?)`);
    const insBreak = d.prepare('INSERT INTO breaks(shift_id, start_at, end_at) VALUES (?,?,?)');
    const insTask = d.prepare(`INSERT INTO tasks(title, description, period, assigned_user_id, vehicle_id, route_id, due_date, status, started_at, completed_at, completion_note, created_by, created_at)
      VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)`);
    const insSwap = d.prepare('INSERT INTO battery_swaps(user_id, vehicle_id, old_level_pct, battery_code, note, created_at) VALUES (?,?,?,?,?,?)');
    const insReport = d.prepare('INSERT INTO field_reports(user_id, task_id, note, lat, lng, created_at) VALUES (?,?,?,?,?,?)');
    const insCheck = d.prepare(`INSERT INTO screen_checks(user_id, vehicle_id, shift_id, kind, items, failed_count, battery_pct, note, created_at) VALUES (?,?,?,?,?,?,?,?,?)`);
    const planQ = d.prepare('SELECT * FROM shift_plans WHERE user_id = ? AND date = ?');
    const leaveQ = d.prepare("SELECT 1 FROM leave_requests WHERE user_id = ? AND status = 'approved' AND start_date <= ? AND end_date >= ?");

    for (let i = -days; i < 0; i++) {
      const ds = addDays(today, i);
      if (isSunday(ds)) continue;
      for (const u of users) {
        const plan = planQ.get(u.id, ds);
        const title = pick(DAILY_TASKS[u.unit]);
        const onLeave = leaveQ.get(u.id, ds, ds);
        const absent = !onLeave && rnd() < 0.03;
        if (onLeave || absent) {
          insTask.run(title, null, 'daily', u.id, u.vehicle_id, u.route_id, ds, absent ? 'assigned' : 'cancelled', null, null, null, mgrId, at(addDays(ds, -1), '17:00'));
          continue;
        }
        const r = rnd();
        const delay = r < 0.12 ? between(14, 42) : between(-8, 7);
        const late = delay > 10 ? delay : 0;
        const startIso = at(ds, plan.start_time, delay);
        const extra = rnd() < 0.2 ? between(30, 120) : between(-5, 15);
        const endIso = at(ds, plan.end_time, extra);
        const p0 = simulator.positionAt(u.routePts, u.unit, 0, u.id);
        const sid = Number(insShift.run(u.id, u.vehicle_id, startIso, endIso, p0.lat, p0.lng, 8, u.zone_id, plan.id, late).lastInsertRowid);
        const bs = at(ds, u.unit === 'walk' ? '12:30' : '13:30', between(-10, 20));
        const be = new Date(new Date(bs).getTime() + between(45, 62) * 60000).toISOString();
        insBreak.run(sid, bs, be);
        const det = rnd() < 0.12 ? (() => { const x = new Date(new Date(startIso).getTime() + between(40, 300) * 60000); return [[x.toISOString(), new Date(x.getTime() + between(45, 80) * 60000).toISOString()]]; })() : [];
        insertTrack(d, u, sid, startIso, endIso, u.routePts, [[bs, be]], det);
        const okItems = itemsJson(u.unit);
        const dirty = rnd() < 0.06;
        insCheck.run(u.id, u.vehicle_id, sid, 'shift_start', dirty ? itemsJson(u.unit, { clean: 'fail' }) : okItems, dirty ? 1 : 0, between(88, 100),
          dirty ? 'Ekran tozluydu, silindi.' : null, new Date(new Date(startIso).getTime() + between(3, 9) * 60000).toISOString());
        if (rnd() < 0.6) insCheck.run(u.id, u.vehicle_id, sid, 'periodic', okItems, 0, between(35, 70), null, new Date(new Date(be).getTime() + between(5, 30) * 60000).toISOString());
        const done = rnd() < 0.93;
        const doneAt = at(ds, plan.end_time, between(-90, -10));
        const tid = Number(insTask.run(title, 'Atanmış güzergâhı takip edin; yoğun noktalarda 5–10 dk bekleyin.', 'daily', u.id, u.vehicle_id, u.route_id, ds,
          done ? 'done' : 'assigned', done ? startIso : null, done ? doneAt : null, done ? 'Rota tamamlandı.' : null, mgrId, at(addDays(ds, -1), '17:00')).lastInsertRowid);
        if (done && rnd() < 0.35) {
          const p = simulator.positionAt(u.routePts, u.unit, 3600, u.id);
          insReport.run(u.id, tid, pick(['Yoğun yaya trafiği, ekran görünürlüğü iyi.', 'Kavşakta 10 dk bekleme yapıldı.', 'Kampanya içeriği sorunsuz oynadı.', 'Hava rüzgârlı, ünite sabit.']), p.lat, p.lng, doneAt);
        }
        const swaps = u.unit === 'walk' ? 2 : 1;
        for (let k = 0; k < swaps; k++) insSwap.run(u.id, u.vehicle_id, between(6, 18), `BT-${u.unit === 'walk' ? 'W' : 'M'}${between(100, 140)}`, null, at(ds, k ? '15:30' : '12:00', between(-20, 20)));
      }
    }
    // Haftalık ve aylık görevler
    const monday = (() => { let x = today; while (new Date(x + 'T12:00:00Z').getUTCDay() !== 1) x = addDays(x, -1); return x; })();
    for (const u of users) {
      insTask.run('Ekran temizliği ve bağlantı kontrolü', 'Ekran yüzeyi, kablo bağlantıları ve montaj vidalarını kontrol edin; fotoğraflı rapor ekleyin.', 'weekly', u.id, u.vehicle_id, null, addDays(monday, 5), 'assigned', null, null, null, mgrId, at(monday, '08:00'));
      insTask.run('Aylık ekipman envanter kontrolü', 'Batarya seri numaraları, şarj cihazı ve yedek parçaları sayın.', 'monthly', u.id, u.vehicle_id, null, `${today.slice(0, 7)}-28`, 'assigned', null, null, null, adminId, at(`${today.slice(0, 7)}-01`, '08:00'));
    }

    // Arızalar
    const m3 = users.find(u => u.no === 'PM003'), w2 = users.find(u => u.no === 'PW002'), m1 = users.find(u => u.no === 'PM001'), w5 = users.find(u => u.no === 'PW005');
    const insFault = d.prepare(`INSERT INTO faults(user_id, vehicle_id, device_id, category, severity, description, status, assigned_to, resolution, created_at, updated_at, resolved_at)
      VALUES (?,?,(SELECT id FROM devices WHERE vehicle_id = ? AND kind = ?),?,?,?,?,?,?,?,?,?)`);
    insFault.run(m3.id, m3.vehicle_id, m3.vehicle_id, 'player', 'screen', 'high', 'LED Box sol alt modülde piksel kaybı, görüntü kesik kesik.', 'open', null, null, at(today, '10:40'), at(today, '10:40'), null);
    insFault.run(w2.id, w2.vehicle_id, w2.vehicle_id, 'battery', 'battery', 'medium', 'Batarya %40 seviyesinde aniden kapanıyor.', 'in_progress', 'Teknik ekip — Usta Ali', null, at(addDays(today, -2), '14:10'), at(addDays(today, -1), '09:00'), null);
    insFault.run(m1.id, m1.vehicle_id, m1.vehicle_id, 'gps', 'gps', 'low', 'GPS sinyali tünel çıkışında geç toparlanıyor.', 'resolved', 'Teknik ekip', 'Anten bağlantısı yenilendi.', at(addDays(today, -6), '16:00'), at(addDays(today, -5), '11:00'), at(addDays(today, -5), '11:00'));
    insFault.run(w5.id, w5.vehicle_id, w5.vehicle_id, 'player', 'player', 'medium', 'Oynatıcı yeniden başlıyor, kampanya döngüsü yarıda kalıyor.', 'resolved', 'Teknik ekip', 'Oynatıcı yazılımı güncellendi.', at(addDays(today, -11), '13:20'), at(addDays(today, -10), '10:00'), at(addDays(today, -10), '10:00'));
    d.prepare("INSERT INTO maintenance(vehicle_id, kind, scheduled_on, note) VALUES (?, 'LED modül değişimi', ?, 'Arıza kaydına bağlı')").run(m3.vehicle_id, addDays(today, 1));
    d.prepare("INSERT INTO maintenance(vehicle_id, kind, scheduled_on, done_on, cost, note) VALUES (?, 'Periyodik bakım', ?, ?, 1250, 'Fren ve zincir kontrolü')").run(m1.vehicle_id, addDays(today, -12), addDays(today, -12));

    // Aksaklıklar (yayın kesintisi olanlar sefer uyumunda "mazeret" olarak hesaba katılır)
    const insInc = d.prepare(`INSERT INTO incidents(user_id, created_by, vehicle_id, category, affects_broadcast, description, started_at, ended_at, status, resolution, closed_by, created_at)
      VALUES (?,?,?,?,?,?,?,?,?,?,?,?)`);
    const w3 = users.find(u => u.no === 'PW003'), m2 = users.find(u => u.no === 'PM002'), m4 = users.find(u => u.no === 'PM004');
    const ago = min => new Date(now.getTime() - min * 60000).toISOString();
    const minIso = (a1, b1) => (a1 < b1 ? a1 : b1);
    insInc.run(w3.id, w3.id, w3.vehicle_id, 'weather', 1, 'Sağanak yağmur; ekran korunmak için saçak altına alındı.', at(addDays(today, -3), '14:20'), at(addDays(today, -3), '15:05'), 'closed', 'Yağmur dinince rotaya dönüldü.', w3.id, at(addDays(today, -3), '14:20'));
    insInc.run(m2.id, m2.id, m2.vehicle_id, 'authority', 0, 'Zabıta durdurdu, reklam izni belgesi soruldu.', at(addDays(today, -5), '11:00'), at(addDays(today, -5), '11:25'), 'closed', 'Belge gösterildi, devam edildi.', m2.id, at(addDays(today, -5), '11:00'));
    insInc.run(w2.id, w2.id, w2.vehicle_id, 'power', 1, 'Batarya beklenenden erken bitti, ekran kapandı.', at(addDays(today, -1), '16:10'), at(addDays(today, -1), '16:45'), 'closed', 'Merkezden yedek batarya alındı.', w2.id, at(addDays(today, -1), '16:10'));
    insInc.run(m3.id, m3.id, m3.vehicle_id, 'screen', 1, 'LED Box sol alt modülde piksel kaybı; görüntü kesik kesik.', minIso(at(today, '10:40'), ago(40)), null, 'open', null, null, minIso(at(today, '10:40'), ago(40)));
    insInc.run(m4.id, m4.id, m4.vehicle_id, 'route_blocked', 0, 'Güzergâhta yol çalışması; paralel sokaktan devam ediliyor.', ago(25), null, 'open', null, null, ago(25));

    // Avans ve ek prim
    const period = today.slice(0, 7);
    d.prepare('INSERT INTO advances(user_id, period, amount, note, created_by, created_at) VALUES (?,?,?,?,?,?)').run(w5.id, period, 2000, 'Ay ortası avans', mgrId, at(addDays(today, -5), '10:00'));
    d.prepare('INSERT INTO advances(user_id, period, amount, note, created_by, created_at) VALUES (?,?,?,?,?,?)').run(m1.id, period, 1500, 'Avans', mgrId, at(addDays(today, -3), '10:00'));
    d.prepare('INSERT INTO bonus_adjustments(user_id, period, amount, reason, created_by, created_at) VALUES (?,?,?,?,?,?)').run(m3.id, period, 750, 'Hafta sonu etkinlik desteği', mgrId, at(addDays(today, -4), '18:00'));

    // Duyurular, mesajlar
    const insAnn = d.prepare('INSERT INTO announcements(title, body, audience, pinned, created_by, created_at) VALUES (?,?,?,?,?,?)');
    insAnn.run('Hoş geldiniz: PiXeL FIELD', 'Mesai, görev, arıza ve izin işlemlerinizi artık bu uygulamadan yapabilirsiniz. Konumunuz yalnızca mesai süresince ve iş amacıyla işlenir.', 'all', 1, adminId, at(addDays(today, -7), '09:00'));
    insAnn.run('Motosiklet güvenliği', 'Sürüş sırasında uygulamayı kullanmayın. Tüm işlemleri güvenli şekilde durduktan sonra yapın; uygulama hareket hâlinde ekranı kilitler.', 'moto', 1, mgrId, at(addDays(today, -6), '09:00'));
    insAnn.run('Batarya şarj istasyonu', 'Yedek bataryalar operasyon merkezinde 08:30’dan itibaren hazırdır.', 'walk', 0, mgrId, at(addDays(today, -2), '08:00'));
    const insMsg = d.prepare('INSERT INTO messages(staff_id, sender_id, body, created_at, read_by_staff, read_by_mgmt) VALUES (?,?,?,?,?,?)');
    insMsg.run(w2.id, w2.id, 'Batarya yine erken bitti, yedek alabilir miyim?', at(addDays(today, -1), '15:02'), 1, 1);
    insMsg.run(w2.id, mgrId, 'Merkezde 2 yedek hazır, 16:00’da uğrayabilirsin.', at(addDays(today, -1), '15:10'), 1, 1);
    insMsg.run(m3.id, m3.id, 'Ekran arızasını bildirdim, bugün rotaya devam edeyim mi?', at(today, '10:45'), 1, 0);
  });

  // Bugünün canlı demo durumu
  ensureDemoDay();
  simulator.tickTelemetry();

  // Demo entegrasyon anahtarları
  out.keys.finance = createApiKey('PiXeL FINANCE (demo)', ['finance:read']);
  const keyFile = path.join(path.dirname(db.DB_FILE), 'demo-anahtarlar.txt');
  fs.writeFileSync(keyFile, [
    'PiXeL FIELD — DEMO anahtarları (yalnızca bir kez üretilir, gizli tutun)',
    `Donanım cihazı HW-PLAYER-TEST  X-Device-Key: ${out.keys.hardware_device}`,
    `PiXeL FINANCE                 X-Api-Key   : ${out.keys.finance}`, ''
  ].join('\n'), { mode: 0o600 });
  out.keyFile = keyFile;
  return out;
}

// Sunucu her açıldığında çağrılır: demo verisi "bugün" için canlı kalır.
// - Dünden kalmış simülasyon mesailerini plan bitişinde kapatır,
// - Bugün için görev yoksa oluşturur,
// - LIVE_TODAY personeli için simülasyon mesaisi başlatır.
function ensureDemoDay() {
  const d = db.get();
  if (!d.prepare('SELECT 1 FROM users WHERE is_demo = 1 LIMIT 1').get()) return;
  const now = new Date();
  const today = localDate(now);
  const stale = d.prepare(`SELECT s.*, p.date pdate, p.end_time FROM shifts s LEFT JOIN shift_plans p ON p.id = s.plan_id
    WHERE s.end_at IS NULL AND s.location_source = 'simulation'`).all();
  for (const s of stale) {
    if (localDate(s.start_at) === today) continue;
    const end = s.pdate ? at(s.pdate, s.end_time) : new Date(new Date(s.start_at).getTime() + 9 * 3600000).toISOString();
    d.prepare('UPDATE breaks SET end_at = ? WHERE shift_id = ? AND end_at IS NULL').run(end, s.id);
    d.prepare('UPDATE shifts SET end_at = ? WHERE id = ?').run(end, s.id);
  }
  const users = d.prepare("SELECT * FROM users WHERE role = 'staff' AND is_demo = 1 AND active = 1").all();
  const mgr = d.prepare("SELECT id FROM users WHERE role = 'manager' LIMIT 1").get();
  const isSunday = new Date(today + 'T12:00:00Z').getUTCDay() === 0;
  for (const u of users) {
    const plan = d.prepare('SELECT * FROM shift_plans WHERE user_id = ? AND date = ?').get(u.id, today);
    if (!plan && !isSunday) d.prepare('INSERT INTO shift_plans(user_id, date, start_time, end_time, zone_id) VALUES (?,?,?,?,?)').run(u.id, today, PLAN[u.unit_type][0], PLAN[u.unit_type][1], u.zone_id);
    const hasTask = d.prepare("SELECT 1 FROM tasks WHERE assigned_user_id = ? AND due_date = ? AND period = 'daily'").get(u.id, today);
    const route = d.prepare('SELECT id FROM routes WHERE zone_id = ? AND unit_type = ? LIMIT 1').get(u.zone_id, u.unit_type);
    const veh = d.prepare('SELECT id FROM vehicles WHERE assigned_user_id = ?').get(u.id);
    if (!hasTask) {
      const t = DAILY_TASKS[u.unit_type];
      d.prepare(`INSERT INTO tasks(title, description, period, assigned_user_id, vehicle_id, route_id, due_date, created_by, created_at) VALUES (?,?,?,?,?,?,?,?,?)`)
        .run(t[(u.id + new Date().getDate()) % t.length], 'Atanmış güzergâhı takip edin; yoğun noktalarda 5–10 dk bekleyin.', 'daily', u.id, veh ? veh.id : null, route ? route.id : null, today, mgr ? mgr.id : null, nowIso());
    }
    if (!LIVE_TODAY.includes(u.staff_no)) continue;
    const todayPlan = d.prepare('SELECT * FROM shift_plans WHERE user_id = ? AND date = ?').get(u.id, today);
    const hadShift = d.prepare('SELECT 1 FROM shifts WHERE user_id = ? AND start_at >= ?').get(u.id, zonedToUtc(today).toISOString());
    if (hadShift) continue;
    // Plan saatinden önceyse ya da plan bittiyse son 2 saatlik canlı mesai başlatılır.
    let start = todayPlan ? new Date(at(today, todayPlan.start_time, u.staff_no === 'PM002' ? 18 : -3)) : new Date(now.getTime() - 2 * 3600000);
    if (start > now || (todayPlan && now > new Date(at(today, todayPlan.end_time)))) start = new Date(now.getTime() - 2 * 3600000);
    const late = todayPlan ? Math.max(0, Math.floor((start - zonedToUtc(today, todayPlan.start_time)) / 60000)) : 0;
    const pts = (veh && field.currentRoutePoints(veh.id)) || JSON.parse(d.prepare('SELECT points FROM routes WHERE id = ?').get(route.id).points);
    const p0 = simulator.positionAt(pts, u.unit_type, 0, u.id);
    const sid = Number(d.prepare(`INSERT INTO shifts(user_id, vehicle_id, start_at, start_lat, start_lng, start_accuracy, start_zone_id, start_in_zone, location_source, plan_id, late_minutes)
      VALUES (?,?,?,?,?,8,?,1,'simulation',?,?)`).run(u.id, veh ? veh.id : null, start.toISOString(), p0.lat, p0.lng, u.zone_id, todayPlan ? todayPlan.id : null, late > db.settingNum('late_tolerance_min') ? late : 0).lastInsertRowid);
    const ins = d.prepare(`INSERT INTO locations(user_id, shift_id, lat, lng, accuracy_m, speed_kmh, recorded_at, source, in_zone) VALUES (?,?,?,?,?,?,?, 'simulation', 1)`);
    for (let t = start.getTime(); t <= now.getTime(); t += 120000) {
      const p = simulator.positionAt(pts, u.unit_type, (t - start.getTime()) / 1000, u.id);
      ins.run(u.id, sid, p.lat, p.lng, 8, p.speed_kmh, new Date(t).toISOString());
    }
    d.prepare(`INSERT INTO screen_checks(user_id, vehicle_id, shift_id, kind, items, failed_count, battery_pct, created_at) VALUES (?,?,?,'shift_start',?,0,?,?)`)
      .run(u.id, veh ? veh.id : null, sid, itemsJson(u.unit_type), 95, new Date(start.getTime() + 4 * 60000).toISOString());
    if (u.staff_no !== 'PW005' && now - start > 4.5 * 3600000) {
      d.prepare(`INSERT INTO screen_checks(user_id, vehicle_id, shift_id, kind, items, failed_count, battery_pct, created_at) VALUES (?,?,?,'periodic',?,0,?,?)`)
        .run(u.id, veh ? veh.id : null, sid, itemsJson(u.unit_type), 58, new Date(now.getTime() - 50 * 60000).toISOString());
    }
    if (ON_BREAK_TODAY.includes(u.staff_no)) d.prepare('INSERT INTO breaks(shift_id, start_at) VALUES (?,?)').run(sid, new Date(now.getTime() - 12 * 60000).toISOString());
    else if (['PW002', 'PM001', 'PM003'].includes(u.staff_no)) {
      d.prepare("UPDATE tasks SET status = 'in_progress', started_at = ? WHERE assigned_user_id = ? AND due_date = ? AND period = 'daily' AND status = 'assigned'").run(start.toISOString(), u.id, today);
    }
  }
}

if (require.main === module) {
  if (process.argv.includes('--reset')) resetDb(); else db.open();
  if (db.get().prepare('SELECT COUNT(*) n FROM users').get().n) {
    console.log('Veritabanında zaten veri var. Sıfırlamak için: npm run seed');
    process.exit(0);
  }
  const t0 = Date.now();
  const out = seed();
  const c = q => db.get().prepare(q).get().n;
  console.log(`Örnek veriler yüklendi (${Date.now() - t0} ms):`);
  console.log(`  Personel: ${c("SELECT COUNT(*) n FROM users WHERE role='staff'")}  Araç: ${c('SELECT COUNT(*) n FROM vehicles')}  Mesai: ${c('SELECT COUNT(*) n FROM shifts')}  Konum noktası: ${c('SELECT COUNT(*) n FROM locations')}  Görev: ${c('SELECT COUNT(*) n FROM tasks')}`);
  console.log(`  Demo anahtarları: ${out.keyFile}`);
  db.close();
}

module.exports = { seed, ensureDemoDay, resetDb, DEMO_PASSWORDS, STAFF };
