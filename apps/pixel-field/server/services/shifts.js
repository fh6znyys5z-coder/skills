'use strict';
// Mesai, mola ve konum kayıtları.
const db = require('../db');
const { localDate, zonedToUtc, nowIso, inZone, HttpError } = require('../util');

const MAX_OFFLINE_AGE_MS = 72 * 3600 * 1000;

function activeShift(userId) {
  return db.get().prepare('SELECT * FROM shifts WHERE user_id = ? AND end_at IS NULL ORDER BY start_at DESC LIMIT 1').get(userId);
}
function openBreak(shiftId) {
  return db.get().prepare('SELECT * FROM breaks WHERE shift_id = ? AND end_at IS NULL').get(shiftId);
}

// Çevrimdışı oluşturulan kayıtlarda istemci zamanı kabul edilir; ancak gelecekte
// ya da 72 saatten eski olamaz.
function resolveTime(at) {
  if (!at) return { iso: nowIso(), offline: false };
  const t = new Date(at);
  if (isNaN(t)) throw new HttpError(400, 'Geçersiz zaman damgası.');
  const now = Date.now();
  if (t.getTime() > now + 2 * 60 * 1000) throw new HttpError(400, 'Gelecek tarihli kayıt kabul edilmez.');
  if (now - t.getTime() > MAX_OFFLINE_AGE_MS) throw new HttpError(400, '72 saatten eski çevrimdışı kayıt kabul edilmez; yöneticinize başvurun.');
  return { iso: t.toISOString(), offline: now - t.getTime() > 60 * 1000 };
}

function checkSource(source) {
  if (!['gps', 'simulation', 'none'].includes(source)) throw new HttpError(400, 'Geçersiz konum kaynağı.');
  if (source === 'simulation' && db.setting('simulation_enabled') !== '1') {
    throw new HttpError(400, 'Simülasyon modu bu sunucuda kapalı. Gerçek GPS gereklidir.');
  }
}

function zonesFor(user, plan) {
  const d = db.get();
  const zid = (plan && plan.zone_id) || user.zone_id;
  const primary = zid ? d.prepare('SELECT * FROM zones WHERE id = ?').get(zid) : null;
  const all = d.prepare('SELECT * FROM zones WHERE active = 1').all();
  return { primary, all };
}

function startShift(user, { lat, lng, accuracy, source = 'none', at, client_id, note } = {}) {
  checkSource(source);
  return db.tx(d => {
    if (client_id) {
      const dup = d.prepare('SELECT * FROM shifts WHERE client_id = ?').get(client_id);
      if (dup) return dup;
    }
    if (activeShift(user.id)) throw new HttpError(409, 'Zaten aktif bir mesainiz var.', 'shift_active');
    const t = resolveTime(at);
    const day = localDate(t.iso);
    const plan = d.prepare('SELECT * FROM shift_plans WHERE user_id = ? AND date = ?').get(user.id, day);
    let late = 0;
    if (plan) {
      const planned = zonedToUtc(plan.date, plan.start_time);
      const diffMin = Math.floor((new Date(t.iso) - planned) / 60000);
      if (diffMin > db.settingNum('late_tolerance_min')) late = diffMin;
    }
    const hasLoc = lat != null && lng != null && source !== 'none';
    const { primary, all } = zonesFor(user, plan);
    const zone = hasLoc ? (primary && inZone(primary, lat, lng) ? primary : all.find(z => inZone(z, lat, lng))) : null;
    const vehicle = d.prepare('SELECT id FROM vehicles WHERE assigned_user_id = ?').get(user.id);
    const r = d.prepare(`INSERT INTO shifts(client_id, user_id, vehicle_id, start_at, start_lat, start_lng, start_accuracy,
        start_zone_id, start_in_zone, location_source, plan_id, late_minutes, created_offline, note)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)`)
      .run(client_id || null, user.id, vehicle ? vehicle.id : null, t.iso, hasLoc ? lat : null, hasLoc ? lng : null,
        accuracy ?? null, zone ? zone.id : null, hasLoc ? (zone ? 1 : 0) : null, hasLoc ? source : 'none',
        plan ? plan.id : null, late, t.offline ? 1 : 0, note || null);
    const shift = d.prepare('SELECT * FROM shifts WHERE id = ?').get(r.lastInsertRowid);
    if (hasLoc) {
      d.prepare(`INSERT INTO locations(user_id, shift_id, lat, lng, accuracy_m, speed_kmh, recorded_at, source, in_zone)
        VALUES (?,?,?,?,?,?,?,?,?)`).run(user.id, shift.id, lat, lng, accuracy ?? null, 0, t.iso, source, zone ? 1 : 0);
    }
    return shift;
  });
}

function endShift(user, { lat, lng, at, client_id } = {}) {
  return db.tx(d => {
    const s = activeShift(user.id);
    if (!s) {
      // Çevrimdışı kuyruğundan tekrar gelen bitirme isteği: zaten kapalıysa sessizce dön.
      if (client_id) {
        const last = d.prepare('SELECT * FROM shifts WHERE user_id = ? ORDER BY start_at DESC LIMIT 1').get(user.id);
        if (last && last.end_at) return last;
      }
      throw new HttpError(409, 'Aktif mesai bulunamadı.', 'no_shift');
    }
    const t = resolveTime(at);
    if (t.iso < s.start_at) throw new HttpError(400, 'Bitiş zamanı başlangıçtan önce olamaz.');
    const b = openBreak(s.id);
    if (b) d.prepare('UPDATE breaks SET end_at = ? WHERE id = ?').run(t.iso, b.id);
    let endIn = null;
    if (lat != null && lng != null) {
      const zone = s.start_zone_id ? d.prepare('SELECT * FROM zones WHERE id = ?').get(s.start_zone_id) : null;
      const all = d.prepare('SELECT * FROM zones WHERE active = 1').all();
      endIn = (zone && inZone(zone, lat, lng)) || all.some(z => inZone(z, lat, lng)) ? 1 : 0;
    }
    d.prepare('UPDATE shifts SET end_at = ?, end_lat = ?, end_lng = ?, end_in_zone = ? WHERE id = ?')
      .run(t.iso, lat ?? null, lng ?? null, endIn, s.id);
    // Mesai bitince devam eden görevler "atandı" durumuna döner (konum takibi de durur).
    return d.prepare('SELECT * FROM shifts WHERE id = ?').get(s.id);
  });
}

function startBreak(user, { at } = {}) {
  return db.tx(d => {
    const s = activeShift(user.id);
    if (!s) throw new HttpError(409, 'Mola için önce mesai başlatın.', 'no_shift');
    if (openBreak(s.id)) throw new HttpError(409, 'Zaten moladasınız.', 'on_break');
    const t = resolveTime(at);
    const r = d.prepare('INSERT INTO breaks(shift_id, start_at) VALUES (?,?)').run(s.id, t.iso);
    return d.prepare('SELECT * FROM breaks WHERE id = ?').get(r.lastInsertRowid);
  });
}

function endBreak(user, { at } = {}) {
  return db.tx(d => {
    const s = activeShift(user.id);
    if (!s) throw new HttpError(409, 'Aktif mesai bulunamadı.', 'no_shift');
    const b = openBreak(s.id);
    if (!b) throw new HttpError(409, 'Aktif mola bulunamadı.', 'no_break');
    const t = resolveTime(at);
    d.prepare('UPDATE breaks SET end_at = ? WHERE id = ?').run(t.iso, b.id);
    return d.prepare('SELECT * FROM breaks WHERE id = ?').get(b.id);
  });
}

// Konum yalnızca aktif mesai sırasında kabul edilir (KVKK: amaçla sınırlılık).
// Mola sırasında da konum alınmaz.
function recordLocation(user, { lat, lng, accuracy, speed_kmh, at, source }) {
  const s = activeShift(user.id);
  if (!s) throw new HttpError(409, 'Mesai dışında konum kaydedilmez.', 'no_shift');
  if (openBreak(s.id)) return { skipped: 'break' };
  if (typeof lat !== 'number' || typeof lng !== 'number' || Math.abs(lat) > 90 || Math.abs(lng) > 180) throw new HttpError(400, 'Geçersiz koordinat.');
  checkSource(source);
  if (source === 'none') throw new HttpError(400, 'Konum kaynağı belirtilmeli.');
  if (s.location_source !== 'none' && s.location_source !== source) {
    throw new HttpError(400, 'Konum kaynağı mesainin kaynağıyla aynı olmalı (gerçek GPS ve simülasyon karıştırılamaz).', 'source_mismatch');
  }
  const t = resolveTime(at);
  const zones = db.get().prepare('SELECT * FROM zones WHERE active = 1').all();
  const zin = zones.some(z => inZone(z, lat, lng)) ? 1 : 0;
  if (s.location_source === 'none') db.get().prepare('UPDATE shifts SET location_source = ? WHERE id = ?').run(source, s.id);
  db.get().prepare(`INSERT INTO locations(user_id, shift_id, lat, lng, accuracy_m, speed_kmh, recorded_at, source, in_zone)
    VALUES (?,?,?,?,?,?,?,?,?)`).run(user.id, s.id, lat, lng, accuracy ?? null, speed_kmh ?? null, t.iso, source, zin);
  return { ok: true, in_zone: !!zin };
}

function shiftWorkedMs(shift, breaks, until = new Date()) {
  const end = shift.end_at ? new Date(shift.end_at) : until;
  let ms = end - new Date(shift.start_at);
  for (const b of breaks) {
    const be = b.end_at ? new Date(b.end_at) : until;
    ms -= Math.max(0, be - new Date(b.start_at));
  }
  return Math.max(0, ms);
}

function breaksOf(shiftId) {
  return db.get().prepare('SELECT * FROM breaks WHERE shift_id = ? ORDER BY start_at').all(shiftId);
}

function shiftsInRange(userId, fromDate, toDate) {
  const from = zonedToUtc(fromDate, '00:00').toISOString();
  const to = zonedToUtc(toDate, '23:59').toISOString().replace(':00.000Z', ':59.999Z');
  const sql = userId
    ? 'SELECT * FROM shifts WHERE user_id = ? AND start_at BETWEEN ? AND ? ORDER BY start_at'
    : 'SELECT * FROM shifts WHERE start_at BETWEEN ? AND ? ORDER BY start_at';
  return userId ? db.get().prepare(sql).all(userId, from, to) : db.get().prepare(sql).all(from, to);
}

module.exports = { activeShift, openBreak, startShift, endShift, startBreak, endBreak, recordLocation, shiftWorkedMs, breaksOf, shiftsInRange, resolveTime };
