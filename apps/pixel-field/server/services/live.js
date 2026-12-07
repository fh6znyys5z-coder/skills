'use strict';
// Canlı saha durumu. KVKK gereği: mesai dışındaki personelin konumu ASLA döndürülmez.
const db = require('../db');
const shifts = require('./shifts');

const STATUS_LABEL = {
  active: 'Aktif', on_task: 'Görevde', on_break: 'Molada', no_signal: 'Çevrim dışı', off_duty: 'Mesai dışı'
};

function liveStaff() {
  const d = db.get();
  const offlineMs = db.settingNum('offline_after_min') * 60000;
  const users = d.prepare("SELECT * FROM users WHERE role = 'staff' AND active = 1 ORDER BY staff_no").all();
  const lastLoc = d.prepare('SELECT lat, lng, speed_kmh, accuracy_m, recorded_at, source, in_zone FROM locations WHERE shift_id = ? ORDER BY recorded_at DESC LIMIT 1');
  const trail = d.prepare('SELECT lat, lng FROM locations WHERE shift_id = ? ORDER BY recorded_at DESC LIMIT 60');
  const taskQ = d.prepare("SELECT id, title FROM tasks WHERE assigned_user_id = ? AND status = 'in_progress' ORDER BY started_at DESC LIMIT 1");
  const vehQ = d.prepare('SELECT id, code, label, type, status FROM vehicles WHERE assigned_user_id = ?');
  const sosQ = d.prepare("SELECT id FROM sos_alerts WHERE user_id = ? AND status <> 'closed'");
  const now = Date.now();
  return users.map(u => {
    const s = shifts.activeShift(u.id);
    const vehicle = vehQ.get(u.id) || null;
    const base = { user_id: u.id, staff_no: u.staff_no, name: u.name, unit_type: u.unit_type, vehicle, sos: !!sosQ.get(u.id) };
    if (!s) return { ...base, status: 'off_duty', status_label: STATUS_LABEL.off_duty, position: null, last_seen_at: null };
    const loc = lastLoc.get(s.id);
    const br = shifts.openBreak(s.id);
    const task = taskQ.get(u.id);
    let status = 'active';
    if (br) status = 'on_break';
    else if (!loc || now - new Date(loc.recorded_at) > offlineMs) status = 'no_signal';
    else if (task) status = 'on_task';
    return {
      ...base, status, status_label: STATUS_LABEL[status], shift_id: s.id, shift_start: s.start_at,
      location_source: s.location_source, task: task || null,
      position: loc ? { lat: loc.lat, lng: loc.lng, speed_kmh: loc.speed_kmh, accuracy_m: loc.accuracy_m, in_zone: !!loc.in_zone, source: loc.source } : null,
      last_seen_at: loc ? loc.recorded_at : null,
      trail: trail.all(s.id).reverse().map(p => [p.lat, p.lng])
    };
  });
}

function deviceStatus() {
  const d = db.get();
  return d.prepare(`SELECT dv.id, dv.code, dv.kind, dv.source, dv.status, dv.last_seen_at, v.code vehicle_code, v.label vehicle_label, v.type vehicle_type,
      (SELECT json_object('battery_pct', battery_pct, 'screen_status', screen_status, 'player_status', player_status, 'campaign', campaign,
        'temperature_c', temperature_c, 'recorded_at', recorded_at)
       FROM device_telemetry t WHERE t.device_id = dv.id ORDER BY recorded_at DESC LIMIT 1) latest
    FROM devices dv LEFT JOIN vehicles v ON v.id = dv.vehicle_id ORDER BY v.code, dv.kind`).all()
    .map(r => ({ ...r, latest: r.latest ? JSON.parse(r.latest) : null }));
}

module.exports = { liveStaff, deviceStatus, STATUS_LABEL };
