'use strict';
// Personel mobil uygulaması API'si. Her uç yalnızca oturumdaki personelin kendi verisini döndürür.
const express = require('express');
const db = require('../db');
const ops = require('../services/ops');
const shifts = require('../services/shifts');
const hr = require('../services/hr');
const field = require('../services/field');
const { requireAuth, requireRole, publicUser, audit } = require('../auth');
const { localDate, localMonth, addDays, monthRange, zonedToUtc, HttpError } = require('../util');

const r = express.Router();
r.use(requireAuth, requireRole('staff'));

const ctx = req => ({ ip: req.ip });

function shiftView(s) {
  if (!s) return null;
  const br = shifts.breaksOf(s.id);
  return { ...s, breaks: br, on_break: br.some(b => !b.end_at), worked_ms: shifts.shiftWorkedMs(s, br) };
}

function taskView(t) {
  const d = db.get();
  const route = t.route_id ? d.prepare('SELECT * FROM routes WHERE id = ?').get(t.route_id) : null;
  return { ...t, route: route ? { id: route.id, name: route.name, points: JSON.parse(route.points) } : null };
}

r.get('/dashboard', (req, res) => {
  const d = db.get();
  const u = req.user;
  const today = localDate(new Date());
  const vehicle = d.prepare('SELECT * FROM vehicles WHERE assigned_user_id = ?').get(u.id) || null;
  const devices = vehicle ? d.prepare(`SELECT dv.id, dv.code, dv.kind, dv.source, dv.status, dv.last_seen_at,
      (SELECT battery_pct FROM device_telemetry t WHERE t.device_id = dv.id ORDER BY recorded_at DESC LIMIT 1) battery_pct
      FROM devices dv WHERE vehicle_id = ?`).all(vehicle.id) : [];
  const zone = u.zone_id ? d.prepare('SELECT * FROM zones WHERE id = ?').get(u.zone_id) : null;
  const plan = d.prepare('SELECT * FROM shift_plans WHERE user_id = ? AND date = ?').get(u.id, today) || null;
  const s = shifts.activeShift(u.id);
  const lastLoc = s ? d.prepare('SELECT speed_kmh, recorded_at, source, in_zone FROM locations WHERE shift_id = ? ORDER BY recorded_at DESC LIMIT 1').get(s.id) : null;
  const tasks = d.prepare(`SELECT * FROM tasks WHERE assigned_user_id = ? AND status IN ('assigned','in_progress')
    AND due_date <= ? ORDER BY (status='in_progress') DESC, (due_date = ?) DESC, due_date DESC, id`).all(u.id, addDays(today, 30), today).map(taskView);
  const ws = hr.workSummary(u.id, monthRange(localMonth(new Date()))[0], today);
  res.json({
    user: publicUser(u), vehicle, devices, zone, plan, today,
    shift: shiftView(s), last_location: lastLoc,
    tasks,
    month: { worked_hours: ws.worked_hours, overtime_hours: ws.overtime_hours, shift_count: ws.shift_count },
    unread: {
      notifications: d.prepare('SELECT COUNT(*) n FROM notifications WHERE user_id = ? AND read_at IS NULL').get(u.id).n,
      messages: d.prepare('SELECT COUNT(*) n FROM messages WHERE staff_id = ? AND read_by_staff = 0').get(u.id).n
    },
    announcements: d.prepare(`SELECT * FROM announcements WHERE audience IN ('all', ?) ORDER BY pinned DESC, created_at DESC LIMIT 3`).all(u.unit_type),
    open_sos: d.prepare("SELECT * FROM sos_alerts WHERE user_id = ? AND status <> 'closed' ORDER BY created_at DESC LIMIT 1").get(u.id) || null,
    timetable: field.myTimetable(vehicle ? vehicle.id : null, today),
    check: field.checkStatus(u, s),
    open_incidents: field.listIncidents({ status: 'open', userId: u.id, limit: 10 }),
    config: {
      moto_motion_lock_kmh: db.settingNum('moto_motion_lock_kmh'),
      simulation_enabled: db.setting('simulation_enabled') === '1',
      location_interval_s: 30,
      check_interval_hours: db.settingNum('check_interval_hours')
    }
  });
});

r.get('/field/meta', (req, res) => {
  res.json({ check_items: field.itemsFor(req.user.unit_type).map(({ key, label, fault }) => ({ key, label, creates_fault: !!fault })), incident_categories: field.INCIDENT_CATS });
});

r.post('/ops/:type', (req, res) => {
  res.json(ops.run(req.params.type, req.user, req.body || {}, ctx(req)));
});

r.post('/sync', (req, res) => {
  const list = Array.isArray(req.body?.ops) ? req.body.ops.slice(0, 500) : [];
  res.json({ results: ops.sync(req.user, list, ctx(req)) });
});

r.get('/tasks', (req, res) => {
  const scope = req.query.scope || 'all';
  const today = localDate(new Date());
  const d = db.get();
  let rows;
  if (scope === 'history') {
    rows = d.prepare("SELECT * FROM tasks WHERE assigned_user_id = ? AND status IN ('done','cancelled') ORDER BY COALESCE(completed_at, due_date) DESC LIMIT 100").all(req.user.id);
  } else {
    const periods = { daily: ['daily', 'once'], weekly: ['weekly'], monthly: ['monthly'] }[scope] || ['daily', 'weekly', 'monthly', 'once'];
    rows = d.prepare(`SELECT * FROM tasks WHERE assigned_user_id = ? AND status IN ('assigned','in_progress')
      AND period IN (${periods.map(() => '?').join(',')}) AND due_date <= ? ORDER BY due_date, id`).all(req.user.id, ...periods, addDays(today, 31));
  }
  res.json(rows.map(taskView));
});

r.get('/shifts', (req, res) => {
  const to = req.query.to || localDate(new Date());
  const from = req.query.from || addDays(to, -30);
  const list = shifts.shiftsInRange(req.user.id, from, to).reverse().map(shiftView);
  const plans = db.get().prepare('SELECT * FROM shift_plans WHERE user_id = ? AND date BETWEEN ? AND ? ORDER BY date').all(req.user.id, localDate(new Date()), addDays(localDate(new Date()), 14));
  const { shifts: _omit, ...summary } = hr.workSummary(req.user.id, from, to);
  res.json({ shifts: list, upcoming_plans: plans, summary });
});

r.get('/payroll', (req, res) => {
  const period = /^\d{4}-\d{2}$/.test(req.query.period || '') ? req.query.period : localMonth(new Date());
  const p = hr.computePayroll(req.user.id, period);
  const advances = db.get().prepare('SELECT * FROM advances WHERE user_id = ? ORDER BY created_at DESC LIMIT 24').all(req.user.id);
  const history = db.get().prepare('SELECT period, net_amount, approved_at FROM payroll_records WHERE user_id = ? ORDER BY period DESC LIMIT 12').all(req.user.id);
  // Personel, onaylanmış dönem için onaylı dökümü görür; açık dönem için anlık tahmini.
  res.json({ ...p, advances, history });
});

r.get('/leaves', (req, res) => {
  res.json(db.get().prepare('SELECT * FROM leave_requests WHERE user_id = ? ORDER BY created_at DESC').all(req.user.id));
});

r.get('/announcements', (req, res) => {
  res.json(db.get().prepare(`SELECT a.*, u.name author FROM announcements a LEFT JOIN users u ON u.id = a.created_by
    WHERE audience IN ('all', ?) ORDER BY pinned DESC, created_at DESC LIMIT 50`).all(req.user.unit_type));
});

r.get('/notifications', (req, res) => {
  res.json(db.get().prepare('SELECT * FROM notifications WHERE user_id = ? ORDER BY created_at DESC LIMIT 100').all(req.user.id));
});
r.post('/notifications/read', (req, res) => {
  db.get().prepare("UPDATE notifications SET read_at = strftime('%Y-%m-%dT%H:%M:%fZ','now') WHERE user_id = ? AND read_at IS NULL").run(req.user.id);
  res.json({ ok: true });
});

r.get('/messages', (req, res) => {
  const d = db.get();
  d.prepare('UPDATE messages SET read_by_staff = 1 WHERE staff_id = ? AND read_by_staff = 0').run(req.user.id);
  res.json(d.prepare(`SELECT m.*, u.name sender_name, u.role sender_role FROM messages m JOIN users u ON u.id = m.sender_id
    WHERE m.staff_id = ? ORDER BY m.created_at DESC LIMIT 200`).all(req.user.id).reverse());
});

r.get('/records', (req, res) => {
  const d = db.get();
  const id = req.user.id;
  res.json({
    faults: d.prepare('SELECT f.*, v.code vehicle_code FROM faults f LEFT JOIN vehicles v ON v.id = f.vehicle_id WHERE user_id = ? ORDER BY created_at DESC LIMIT 50').all(id),
    battery_swaps: d.prepare('SELECT b.*, v.code vehicle_code FROM battery_swaps b JOIN vehicles v ON v.id = b.vehicle_id WHERE user_id = ? ORDER BY created_at DESC LIMIT 50').all(id),
    field_reports: d.prepare('SELECT r.*, t.title task_title FROM field_reports r LEFT JOIN tasks t ON t.id = r.task_id WHERE user_id = ? ORDER BY created_at DESC LIMIT 50').all(id),
    screen_checks: field.listChecks({ userId: id, limit: 30 }),
    incidents: field.listIncidents({ userId: id, limit: 30 })
  });
});

// KVKK md. 11: ilgili kişinin kendi verisine erişim hakkı.
r.get('/my-data', (req, res) => {
  const d = db.get();
  const id = req.user.id;
  const since = new Date(Date.now() - db.settingNum('location_retention_days') * 86400000).toISOString();
  audit(id, 'kvkk_data_export', 'user', id, null, req.ip);
  res.setHeader('Content-Disposition', `attachment; filename="pixel-field-verilerim-${req.user.staff_no}.json"`);
  res.json({
    generated_at: new Date().toISOString(),
    aciklama: 'PiXeL FIELD tarafından hakkınızda işlenen kişisel verilerin dökümüdür (KVKK md. 11).',
    profile: publicUser(req.user),
    shifts: d.prepare('SELECT * FROM shifts WHERE user_id = ? ORDER BY start_at').all(id),
    location_points: d.prepare('SELECT lat, lng, recorded_at, source FROM locations WHERE user_id = ? AND recorded_at >= ? ORDER BY recorded_at').all(id, since),
    tasks: d.prepare('SELECT * FROM tasks WHERE assigned_user_id = ?').all(id),
    leave_requests: d.prepare('SELECT * FROM leave_requests WHERE user_id = ?').all(id),
    advances: d.prepare('SELECT * FROM advances WHERE user_id = ?').all(id),
    messages: d.prepare('SELECT body, created_at, sender_id FROM messages WHERE staff_id = ?').all(id),
    screen_checks: d.prepare('SELECT * FROM screen_checks WHERE user_id = ?').all(id),
    incidents: d.prepare('SELECT * FROM incidents WHERE user_id = ?').all(id),
    retention: {
      location_days: db.settingNum('location_retention_days'), message_days: db.settingNum('message_retention_days')
    }
  });
});

r.post('/kvkk-ack', (req, res) => {
  db.get().prepare("UPDATE users SET kvkk_ack_at = strftime('%Y-%m-%dT%H:%M:%fZ','now') WHERE id = ?").run(req.user.id);
  audit(req.user.id, 'kvkk_ack', 'user', req.user.id, null, req.ip);
  res.json({ ok: true });
});

module.exports = r;
