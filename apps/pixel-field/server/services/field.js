'use strict';
// SAHA KONTROL ALTYAPISI
//  * Sefer tarifesi: ekranın (aracın) hangi gün/saatte hangi güzergâhta olması gerektiği.
//  * Sefer uyumu: plan ile gerçekleşenin karşılaştırılması (mesai, güzergâh, ekran yayını, kesinti).
//  * Ekran kontrol listesi: personelin mesai başında ve belirli aralıklarla doldurduğu kontrol.
//  * Aksaklıklar: yayını veya seferi etkileyen olaylar ve kesinti süreleri.
// Konum ve telemetri verisi kaynağına göre (gps / simulation) ayrı raporlanır; karıştırılmaz.
const db = require('../db');
const { localDate, zonedToUtc, addDays, daysBetween, isoWeekday, pointToPolylineM, nowIso, round2, HttpError } = require('../util');

const CHECK_ITEMS = [
  { key: 'screen_on', label: 'Ekran açılıyor, görüntü var', fault: 'screen', sev: 'high', broadcast: true },
  { key: 'image', label: 'Görüntü net; ölü piksel, şerit veya renk bozulması yok', fault: 'screen', sev: 'medium' },
  { key: 'brightness', label: 'Parlaklık gün ışığında okunacak düzeyde', fault: 'screen', sev: 'medium' },
  { key: 'content', label: 'Doğru içerik / kampanya oynatılıyor', fault: 'player', sev: 'high', broadcast: true },
  { key: 'mount', label: 'Kasa, montaj ve bağlantı elemanları sağlam', fault: 'vehicle', sev: 'high' },
  { key: 'cables', label: 'Kablo ve konnektörler sağlam, gevşeklik yok', fault: 'screen', sev: 'medium' },
  { key: 'battery', label: 'Batarya takılı ve şarjı yeterli', fault: 'battery', sev: 'medium' },
  { key: 'clean', label: 'Ekran yüzeyi temiz', fault: null },
  { key: 'harness', label: 'Taşıma aparatı / kemer sağlam ve rahat', unit: 'walk', fault: 'vehicle', sev: 'medium' },
  { key: 'moto_safety', label: 'Motosiklet: lastik, fren, far ve sinyaller çalışıyor', unit: 'moto', fault: 'vehicle', sev: 'high' }
];
const SEV_RANK = { low: 1, medium: 2, high: 3, critical: 4 };

const INCIDENT_CATS = {
  weather: 'Hava koşulu', authority: 'Zabıta / polis uyarısı', route_blocked: 'Güzergâh kapalı / yol çalışması',
  traffic: 'Yoğun trafik / kalabalık', vehicle: 'Araç / ünite sorunu', screen: 'Ekran sorunu', content: 'İçerik / yayın sorunu',
  power: 'Batarya / enerji bitti', health: 'Sağlık / güvenlik', other: 'Diğer'
};

const COMPLIANCE = {
  ok: 'Uyumlu', partial: 'Kısmi', missed: 'Gerçekleşmedi', excused: 'Aksaklık (mazeretli)',
  no_data: 'Konum verisi yok', upcoming: 'Planlı'
};

function itemsFor(unit) { return CHECK_ITEMS.filter(i => !i.unit || i.unit === unit); }

const all = (sql, ...a) => db.get().prepare(sql).all(...a);
const one = (sql, ...a) => db.get().prepare(sql).get(...a);

// ---------- Sefer tarifesi ----------
function parseDays(w) { return String(w || '').split(',').map(Number).filter(n => n >= 1 && n <= 7); }

function entriesForDate(date, { vehicleId } = {}) {
  const rows = all(`SELECT te.*, v.code vehicle_code, v.label vehicle_label, v.type unit_type, v.assigned_user_id,
      r.name route_name, r.points route_points
    FROM timetable_entries te JOIN vehicles v ON v.id = te.vehicle_id LEFT JOIN routes r ON r.id = te.route_id
    WHERE te.active = 1 AND te.valid_from <= ? AND (te.valid_to IS NULL OR te.valid_to >= ?) ${vehicleId ? 'AND te.vehicle_id = ?' : ''}
    ORDER BY te.start_time, v.code`, ...(vehicleId ? [date, date, vehicleId] : [date, date]));
  const wd = isoWeekday(date);
  return rows.filter(r => parseDays(r.weekdays).includes(wd));
}

function slotWindow(date, e) {
  const s = zonedToUtc(date, e.start_time);
  let en = zonedToUtc(date, e.end_time);
  if (en <= s) en = zonedToUtc(addDays(date, 1), e.end_time); // gece yarısını geçen sefer
  return [s, en];
}

function validateEntry(b, existingId = null) {
  const v = one('SELECT * FROM vehicles WHERE id = ?', Number(b.vehicle_id));
  if (!v) throw new HttpError(400, 'Ekran / araç seçin.');
  let route = null;
  if (b.route_id) {
    route = one('SELECT * FROM routes WHERE id = ?', Number(b.route_id));
    if (!route) throw new HttpError(400, 'Güzergâh bulunamadı.');
    if (route.unit_type && route.unit_type !== v.type) throw new HttpError(400, `Bu güzergâh ${route.unit_type === 'moto' ? 'PiXeL Moto' : 'PiXeL Walk'} için tanımlı; seçilen ekranla uyuşmuyor.`);
  }
  const days = [...new Set((Array.isArray(b.weekdays) ? b.weekdays : String(b.weekdays || '').split(',')).map(Number).filter(n => n >= 1 && n <= 7))].sort();
  if (!days.length) throw new HttpError(400, 'En az bir gün seçin.');
  const isTime = s => /^([01]\d|2[0-3]):[0-5]\d$/.test(s || '');
  if (!isTime(b.start_time) || !isTime(b.end_time)) throw new HttpError(400, 'Başlangıç ve bitiş saati SS:DD biçiminde olmalı.');
  if (b.start_time === b.end_time) throw new HttpError(400, 'Başlangıç ve bitiş saati aynı olamaz.');
  const isDate = s => /^\d{4}-\d{2}-\d{2}$/.test(s || '');
  const from = b.valid_from || localDate(new Date());
  if (!isDate(from)) throw new HttpError(400, 'Geçerlilik başlangıcı tarih olmalı.');
  const to = b.valid_to ? String(b.valid_to) : null;
  if (to && (!isDate(to) || to < from)) throw new HttpError(400, 'Geçerlilik bitişi başlangıçtan önce olamaz.');
  const corridor = b.corridor_m === '' || b.corridor_m == null ? null : Number(b.corridor_m);
  if (corridor != null && (isNaN(corridor) || corridor < 20 || corridor > 3000)) throw new HttpError(400, 'Güzergâh toleransı 20–3000 m arasında olmalı.');
  // Aynı ekran için aynı gün çakışan sefer olmasın.
  const toMin = t => { const [h, m] = t.split(':').map(Number); return h * 60 + m; };
  const span = (s, e) => { const a = toMin(s); let z = toMin(e); if (z <= a) z += 1440; return [a, z]; };
  const [a1, z1] = span(b.start_time, b.end_time);
  const others = all('SELECT * FROM timetable_entries WHERE vehicle_id = ? AND active = 1 AND id <> ?', v.id, existingId || 0);
  for (const o of others) {
    const oFrom = o.valid_from, oTo = o.valid_to || '9999-12-31';
    if (oFrom > (to || '9999-12-31') || oTo < from) continue;
    if (!parseDays(o.weekdays).some(d => days.includes(d))) continue;
    const [a2, z2] = span(o.start_time, o.end_time);
    if (a1 < z2 && a2 < z1) throw new HttpError(409, `${v.code} için ${o.start_time}–${o.end_time} saatlerinde çakışan bir sefer var.`);
  }
  return {
    vehicle_id: v.id, route_id: route ? route.id : null, title: b.title ? String(b.title).trim().slice(0, 120) : null,
    weekdays: days.join(','), start_time: b.start_time, end_time: b.end_time, valid_from: from, valid_to: to,
    corridor_m: corridor, note: b.note ? String(b.note).trim().slice(0, 500) : null
  };
}

// ---------- Sefer uyumu ----------
function overlapMs(a1, a2, b1, b2) { return Math.max(0, Math.min(a2, b2) - Math.max(a1, b1)); }

function unionMs(intervals) {
  const xs = intervals.filter(([a, b]) => b > a).sort((p, q) => p[0] - q[0]);
  let total = 0, cur = null;
  for (const [a, b] of xs) {
    if (!cur || a > cur[1]) { if (cur) total += cur[1] - cur[0]; cur = [a, b]; } else cur[1] = Math.max(cur[1], b);
  }
  if (cur) total += cur[1] - cur[0];
  return total;
}

function evaluate(e, date, now = new Date()) {
  const [ws, we] = slotWindow(date, e);
  const base = {
    entry_id: e.id, date, vehicle_id: e.vehicle_id, vehicle_code: e.vehicle_code, vehicle_label: e.vehicle_label, unit_type: e.unit_type,
    route_id: e.route_id, route_name: e.route_name, title: e.title, start_time: e.start_time, end_time: e.end_time,
    window_start: ws.toISOString(), window_end: we.toISOString()
  };
  if (now <= ws) return { ...base, status: 'upcoming', live: false };
  const t0 = ws.getTime(), t1 = Math.min(now.getTime(), we.getTime());
  const dur = t1 - t0;
  const live = now < we;
  const s0 = ws.toISOString(), s1 = new Date(t1).toISOString();

  // Bu ekranla yapılan (veya ekranın atandığı personelin araçsız) mesaileri
  let shiftRows = all(`SELECT s.*, u.name user_name, u.staff_no FROM shifts s JOIN users u ON u.id = s.user_id
    WHERE s.vehicle_id = ? AND s.start_at < ? AND (s.end_at IS NULL OR s.end_at > ?)`, e.vehicle_id, s1, s0);
  if (!shiftRows.length && e.assigned_user_id) {
    shiftRows = all(`SELECT s.*, u.name user_name, u.staff_no FROM shifts s JOIN users u ON u.id = s.user_id
      WHERE s.user_id = ? AND s.vehicle_id IS NULL AND s.start_at < ? AND (s.end_at IS NULL OR s.end_at > ?)`, e.assigned_user_id, s1, s0);
  }
  let covered = 0;
  for (const s of shiftRows) {
    const a = new Date(s.start_at).getTime(), b = s.end_at ? new Date(s.end_at).getTime() : now.getTime();
    covered += overlapMs(a, b, t0, t1);
    for (const br of all('SELECT * FROM breaks WHERE shift_id = ?', s.id)) {
      covered -= overlapMs(new Date(br.start_at).getTime(), br.end_at ? new Date(br.end_at).getTime() : now.getTime(), Math.max(a, t0), Math.min(b, t1));
    }
  }
  covered = Math.max(0, covered);

  const ids = shiftRows.map(s => s.id);
  const locs = ids.length ? all(`SELECT lat, lng, recorded_at, source, accuracy_m FROM locations WHERE shift_id IN (${ids.map(() => '?').join(',')})
    AND recorded_at >= ? AND recorded_at <= ? ORDER BY recorded_at`, ...ids, s0, s1) : [];
  const pts = e.route_points ? JSON.parse(e.route_points) : null;
  const corridor = e.corridor_m || db.settingNum('route_corridor_m');
  let onRoute = 0, firstOn = null;
  const usable = locs.filter(l => l.accuracy_m == null || l.accuracy_m <= 100);
  if (pts) for (const l of usable) {
    if (pointToPolylineM(l.lat, l.lng, pts) <= corridor) { onRoute++; if (!firstOn) firstOn = l.recorded_at; }
  }
  const sources = [...new Set(locs.map(l => l.source))];
  const tel = all(`SELECT t.screen_status, t.player_status, t.source FROM device_telemetry t JOIN devices dv ON dv.id = t.device_id
    WHERE dv.vehicle_id = ? AND dv.kind = 'player' AND t.recorded_at >= ? AND t.recorded_at <= ?`, e.vehicle_id, s0, s1);
  const telOn = tel.filter(t => t.screen_status === 'on' && t.player_status !== 'error').length;
  const inc = all(`SELECT * FROM incidents WHERE vehicle_id = ? AND affects_broadcast = 1 AND started_at < ? AND (ended_at IS NULL OR ended_at > ?)`, e.vehicle_id, s1, s0);
  const downtime = unionMs(inc.map(i => [Math.max(t0, new Date(i.started_at).getTime()), Math.min(t1, i.ended_at ? new Date(i.ended_at).getTime() : now.getTime())]));

  const pct = (a, b) => (b > 0 ? round2(a / b * 100) : null);
  const coverage_pct = pct(covered, dur);
  const route_pct = pts && usable.length ? pct(onRoute, usable.length) : null;
  const screen_pct = tel.length ? pct(telOn, tel.length) : null;
  const thr = db.settingNum('compliance_ok_pct');
  let status;
  if (downtime >= dur * 0.5) status = 'excused';
  else if ((coverage_pct || 0) < 10) status = e.assigned_user_id && require('./hr').approvedLeaveOn(e.assigned_user_id, date) ? 'excused' : 'missed';
  else if (!locs.length) status = 'no_data';
  else if (coverage_pct >= 90 && (route_pct == null || route_pct >= thr) && (screen_pct == null || screen_pct >= thr)) status = 'ok';
  else status = 'partial';
  const startRef = firstOn || (shiftRows.length ? shiftRows.map(s => s.start_at).sort()[0] : null);
  return {
    ...base, status, live,
    staff: [...new Set(shiftRows.map(s => `${s.staff_no} · ${s.user_name}`))].join(', ') || null,
    planned_min: Math.round((we - ws) / 60000), elapsed_min: Math.round(dur / 60000),
    covered_min: Math.round(covered / 60000), coverage_pct, route_pct, screen_pct,
    downtime_min: Math.round(downtime / 60000),
    start_delay_min: startRef ? Math.max(0, Math.round((new Date(startRef) - ws) / 60000)) : null,
    pings: locs.length, telemetry_points: tel.length,
    data_source: !sources.length ? 'none' : sources.length > 1 ? 'mixed' : sources[0],
    telemetry_source: tel.length ? [...new Set(tel.map(t => t.source))].join('+') : null,
    incidents: inc.map(i => i.id)
  };
}

function compliance(from, to, { vehicleId, now = new Date() } = {}) {
  const days = daysBetween(from, to);
  if (days.length > 62) throw new HttpError(400, 'En fazla 62 günlük aralık seçilebilir.');
  const out = [];
  for (const d of days) for (const e of entriesForDate(d, { vehicleId })) out.push(evaluate(e, d, now));
  return out;
}

function complianceSummary(rows) {
  const done = rows.filter(r => r.status !== 'upcoming');
  const by = done.reduce((m, r) => (m[r.status] = (m[r.status] || 0) + 1, m), {});
  const avg = k => { const xs = done.map(r => r[k]).filter(x => x != null); return xs.length ? round2(xs.reduce((a, b) => a + b, 0) / xs.length) : null; };
  return {
    planned: rows.length, evaluated: done.length, by_status: by,
    ok_pct: done.length ? round2((by.ok || 0) / done.length * 100) : null,
    avg_route_pct: avg('route_pct'), avg_screen_pct: avg('screen_pct'), avg_coverage_pct: avg('coverage_pct'),
    downtime_min: done.reduce((a, r) => a + (r.downtime_min || 0), 0)
  };
}

// ---------- Ekran kontrolleri ----------
function checkStatus(user, shift) {
  if (!shift) return { due: false };
  const last = one('SELECT * FROM screen_checks WHERE user_id = ? AND shift_id = ? ORDER BY created_at DESC LIMIT 1', user.id, shift.id);
  if (!last) return { due: true, reason: 'shift_start', last: null };
  const hours = db.settingNum('check_interval_hours');
  const next = new Date(new Date(last.created_at).getTime() + hours * 3600000);
  return { due: hours > 0 && new Date() >= next, reason: 'periodic', last: { ...last, items: JSON.parse(last.items) }, next_at: next.toISOString() };
}

function validateItems(unit, items) {
  const list = itemsFor(unit);
  const out = {};
  for (const it of list) {
    const v = items ? items[it.key] : null;
    if (!['ok', 'fail', 'na'].includes(v)) throw new HttpError(400, `Kontrol maddesi yanıtlanmadı: ${it.label}`);
    out[it.key] = v;
  }
  const failed = list.filter(it => out[it.key] === 'fail');
  return { items: out, failed };
}

// Başarısız maddelerden tek bir arıza kaydı oluşturmak için kategori ve önem.
function faultFromFailed(failed) {
  const f = failed.filter(x => x.fault);
  if (!f.length) return null;
  const top = [...f].sort((a, b) => SEV_RANK[b.sev] - SEV_RANK[a.sev])[0];
  return { category: top.fault, severity: top.sev, labels: f.map(x => x.label) };
}

// ---------- Aksaklıklar ----------
function incidentDurationMin(i, now = new Date()) {
  return Math.max(0, Math.round(((i.ended_at ? new Date(i.ended_at) : now) - new Date(i.started_at)) / 60000));
}

function listIncidents({ status, from, to, vehicleId, userId, limit = 300 } = {}) {
  const w = [], a = [];
  if (status) { w.push('i.status = ?'); a.push(status); }
  if (from) { w.push('i.started_at >= ?'); a.push(zonedToUtc(from).toISOString()); }
  if (to) { w.push('i.started_at < ?'); a.push(zonedToUtc(addDays(to, 1)).toISOString()); }
  if (vehicleId) { w.push('i.vehicle_id = ?'); a.push(vehicleId); }
  if (userId) { w.push('i.user_id = ?'); a.push(userId); }
  const rows = all(`SELECT i.*, v.code vehicle_code, v.type unit_type, u.name user_name, u.staff_no, c.name created_by_name
    FROM incidents i LEFT JOIN vehicles v ON v.id = i.vehicle_id LEFT JOIN users u ON u.id = i.user_id LEFT JOIN users c ON c.id = i.created_by
    ${w.length ? 'WHERE ' + w.join(' AND ') : ''} ORDER BY (i.status = 'open') DESC, i.started_at DESC LIMIT ?`, ...a, limit);
  const now = new Date();
  return rows.map(i => ({ ...i, duration_min: incidentDurationMin(i, now), category_label: INCIDENT_CATS[i.category] }));
}

function listChecks({ from, to, vehicleId, userId, failedOnly, limit = 300 } = {}) {
  const w = [], a = [];
  if (from) { w.push('c.created_at >= ?'); a.push(zonedToUtc(from).toISOString()); }
  if (to) { w.push('c.created_at < ?'); a.push(zonedToUtc(addDays(to, 1)).toISOString()); }
  if (vehicleId) { w.push('c.vehicle_id = ?'); a.push(vehicleId); }
  if (userId) { w.push('c.user_id = ?'); a.push(userId); }
  if (failedOnly) w.push('c.failed_count > 0');
  return all(`SELECT c.*, v.code vehicle_code, v.type unit_type, u.name user_name, u.staff_no
    FROM screen_checks c LEFT JOIN vehicles v ON v.id = c.vehicle_id JOIN users u ON u.id = c.user_id
    ${w.length ? 'WHERE ' + w.join(' AND ') : ''} ORDER BY c.created_at DESC LIMIT ?`, ...a, limit)
    .map(c => ({ ...c, items: JSON.parse(c.items) }));
}

// ---------- Saha durumu panosu ----------
function overview(date = localDate(new Date())) {
  const now = new Date();
  const slots = compliance(date, date, { now });
  const vehicles = all(`SELECT v.*, u.name user_name, u.staff_no FROM vehicles v LEFT JOIN users u ON u.id = v.assigned_user_id WHERE v.status <> 'passive' ORDER BY v.code`);
  const today = localDate(now);
  const units = vehicles.map(v => {
    const shift = v.assigned_user_id ? one('SELECT * FROM shifts WHERE user_id = ? AND end_at IS NULL ORDER BY start_at DESC LIMIT 1', v.assigned_user_id) : null;
    const last = one('SELECT created_at, failed_count, kind FROM screen_checks WHERE vehicle_id = ? ORDER BY created_at DESC LIMIT 1', v.id);
    const cs = shift ? checkStatus({ id: v.assigned_user_id }, shift) : { due: false };
    const mySlots = slots.filter(s => s.vehicle_id === v.id);
    const current = date === today ? mySlots.find(s => s.live) || null : null;
    const next = date === today ? mySlots.find(s => s.status === 'upcoming') || null : null;
    return {
      id: v.id, code: v.code, label: v.label, type: v.type, status: v.status, user_name: v.user_name, staff_no: v.staff_no,
      on_shift: !!shift, check_due: cs.due, check_reason: cs.reason || null, last_check: last || null,
      open_faults: one("SELECT COUNT(*) n FROM faults WHERE vehicle_id = ? AND status <> 'resolved'", v.id).n,
      open_incidents: one("SELECT COUNT(*) n FROM incidents WHERE vehicle_id = ? AND status = 'open'", v.id).n,
      slots_today: mySlots.length, current_slot: current, next_slot: next
    };
  });
  const dayStart = zonedToUtc(date).toISOString(), dayEnd = zonedToUtc(addDays(date, 1)).toISOString();
  return {
    date, slots, summary: complianceSummary(slots), units,
    open_incidents: listIncidents({ status: 'open' }),
    incidents_today: one('SELECT COUNT(*) n FROM incidents WHERE started_at >= ? AND started_at < ?', dayStart, dayEnd).n,
    checks_today: one('SELECT COUNT(*) n, SUM(failed_count > 0) failed FROM screen_checks WHERE created_at >= ? AND created_at < ?', dayStart, dayEnd),
    checks_due: units.filter(u => u.check_due).length
  };
}

// Personel uygulaması: bugünkü sefer tarifem
function myTimetable(vehicleId, date = localDate(new Date())) {
  if (!vehicleId) return [];
  const now = new Date();
  return entriesForDate(date, { vehicleId }).map(e => {
    const [ws, we] = slotWindow(date, e);
    return {
      id: e.id, title: e.title, start_time: e.start_time, end_time: e.end_time, route_id: e.route_id, route_name: e.route_name,
      route: e.route_points ? JSON.parse(e.route_points) : null,
      state: now < ws ? 'upcoming' : now < we ? 'now' : 'past'
    };
  });
}

// Simülatör ve personel haritası için: şu an (ya da sıradaki) seferin güzergâhı
function currentRoutePoints(vehicleId, now = new Date()) {
  const date = localDate(now);
  const list = entriesForDate(date, { vehicleId }).filter(e => e.route_points);
  if (!list.length) return null;
  const withWin = list.map(e => ({ e, w: slotWindow(date, e) }));
  const pick = withWin.find(x => now >= x.w[0] && now < x.w[1]) || withWin.find(x => now < x.w[0]) || withWin[withWin.length - 1];
  return JSON.parse(pick.e.route_points);
}

module.exports = {
  CHECK_ITEMS, INCIDENT_CATS, COMPLIANCE, itemsFor, entriesForDate, slotWindow, validateEntry, evaluate, compliance, complianceSummary,
  checkStatus, validateItems, faultFromFailed, incidentDurationMin, listIncidents, listChecks, overview, myTimetable, currentRoutePoints, nowIso
};
