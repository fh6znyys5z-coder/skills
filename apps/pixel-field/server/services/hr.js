'use strict';
// İnsan kaynakları hesapları: devam (geç kalma/devamsızlık), performans, hak ediş/prim.
const db = require('../db');
const { localDate, monthRange, daysBetween, isoWeekKey, pathDistanceM, round2, zonedToUtc, nowIso, addDays } = require('../util');
const shifts = require('./shifts');

function notify(userIds, title, body, kind = 'info') {
  const ins = db.get().prepare('INSERT INTO notifications(user_id, title, body, kind, created_at) VALUES (?,?,?,?,?)');
  const now = nowIso();
  for (const id of [].concat(userIds)) ins.run(id, title, body || null, kind, now);
}
function managers() {
  return db.get().prepare("SELECT id FROM users WHERE role IN ('admin','manager') AND active = 1").all().map(r => r.id);
}

function approvedLeaveOn(userId, date) {
  return db.get().prepare(`SELECT * FROM leave_requests WHERE user_id = ? AND status = 'approved'
    AND start_date <= ? AND end_date >= ?`).get(userId, date, date);
}

// Geç kalma ve devamsızlık: planlı vardiyalar ile gerçekleşen mesailerin karşılaştırması.
function attendance(fromDate, toDate, userId = null) {
  const d = db.get();
  const today = localDate(new Date());
  const tol = db.settingNum('late_tolerance_min');
  const plans = userId
    ? d.prepare('SELECT p.*, u.name, u.staff_no, u.unit_type FROM shift_plans p JOIN users u ON u.id = p.user_id WHERE p.user_id = ? AND p.date BETWEEN ? AND ? ORDER BY p.date').all(userId, fromDate, toDate)
    : d.prepare('SELECT p.*, u.name, u.staff_no, u.unit_type FROM shift_plans p JOIN users u ON u.id = p.user_id WHERE p.date BETWEEN ? AND ? ORDER BY p.date, u.staff_no').all(fromDate, toDate);
  const rows = [];
  for (const p of plans) {
    const plannedStart = zonedToUtc(p.date, p.start_time);
    const dayShifts = shifts.shiftsInRange(p.user_id, p.date, p.date);
    const s = dayShifts[0];
    let status, lateMin = 0;
    if (s) {
      lateMin = s.late_minutes;
      status = lateMin > 0 ? 'late' : 'on_time';
    } else if (approvedLeaveOn(p.user_id, p.date)) {
      status = 'leave';
    } else if (p.date < today || (p.date === today && Date.now() > plannedStart.getTime() + tol * 60000)) {
      status = p.date === today ? 'not_started' : 'absent';
    } else {
      status = 'upcoming';
    }
    rows.push({
      date: p.date, user_id: p.user_id, staff_no: p.staff_no, name: p.name, unit_type: p.unit_type,
      planned: `${p.start_time}–${p.end_time}`, actual_start: s ? s.start_at : null, actual_end: s ? s.end_at : null,
      late_minutes: lateMin, status, gps_verified: s ? (s.location_source === 'gps' && s.start_in_zone === 1) : false,
      location_source: s ? s.location_source : null
    });
  }
  return rows;
}

function distanceForShifts(shiftList) {
  const q = db.get().prepare('SELECT lat, lng, accuracy_m, recorded_at, source FROM locations WHERE shift_id = ? ORDER BY recorded_at');
  let gps = 0, sim = 0;
  for (const s of shiftList) {
    const pts = q.all(s.id);
    gps += pathDistanceM(pts.filter(p => p.source === 'gps'));
    sim += pathDistanceM(pts.filter(p => p.source === 'simulation'));
  }
  return { gps_km: round2(gps / 1000), sim_km: round2(sim / 1000) };
}

function workSummary(userId, fromDate, toDate) {
  const list = shifts.shiftsInRange(userId, fromDate, toDate);
  let ms = 0, breakMs = 0;
  const weekly = {};
  for (const s of list) {
    const br = shifts.breaksOf(s.id);
    const w = shifts.shiftWorkedMs(s, br);
    ms += w;
    for (const b of br) breakMs += Math.max(0, (b.end_at ? new Date(b.end_at) : new Date()) - new Date(b.start_at));
    const wk = isoWeekKey(localDate(s.start_at));
    weekly[wk] = (weekly[wk] || 0) + w;
  }
  const limit = db.settingNum('weekly_hours_limit');
  let overtimeH = 0;
  for (const wk of Object.keys(weekly)) overtimeH += Math.max(0, weekly[wk] / 3600000 - limit);
  return {
    shifts: list, shift_count: list.length,
    worked_hours: round2(ms / 3600000), break_hours: round2(breakMs / 3600000),
    overtime_hours: round2(overtimeH),
    weekly_hours: Object.fromEntries(Object.entries(weekly).map(([k, v]) => [k, round2(v / 3600000)])),
    ...distanceForShifts(list)
  };
}

// Hak ediş / prim hesabı. Brüt tutarlardır; SGK ve vergi kesintileri bu prototipte
// hesaplanmaz (PiXeL FINANCE entegrasyonuna bırakılmıştır).
function computePayroll(userId, period) {
  const d = db.get();
  const u = d.prepare('SELECT * FROM users WHERE id = ?').get(userId);
  const [from, to] = monthRange(period);
  const ws = workSummary(userId, from, to);
  // Fazla mesai haftalık hesaplanır (İş K. md. 63). Ay sınırını aşan hafta bölünmez;
  // haftanın bittiği (Pazar) aya yazılır: ayın ilk Pazar'ından önceki Pazartesi'den
  // ayın son Pazar'ına kadar olan tam haftalar bu dönemin fazla mesaisidir.
  const dow = ds => new Date(ds + 'T12:00:00Z').getUTCDay();
  let firstSunday = from; while (dow(firstSunday) !== 0) firstSunday = addDays(firstSunday, 1);
  let lastSunday = to; while (dow(lastSunday) !== 0) lastSunday = addDays(lastSunday, -1);
  const otWindow = lastSunday >= firstSunday ? workSummary(userId, addDays(firstSunday, -6), lastSunday) : { overtime_hours: 0, weekly_hours: {} };
  ws.overtime_hours = otWindow.overtime_hours;
  ws.overtime_weeks = otWindow.weekly_hours;
  const att = attendance(from, to, userId);
  const divisor = db.settingNum('monthly_hours_divisor');
  const hourly = u.base_salary / divisor;
  const daily = u.base_salary / 30;
  const otMult = db.settingNum('overtime_multiplier');
  const tasksDone = d.prepare(`SELECT COUNT(*) n FROM tasks WHERE assigned_user_id = ? AND status = 'done'
    AND completed_at BETWEEN ? AND ?`).get(userId, zonedToUtc(from).toISOString(), zonedToUtc(to, '23:59').toISOString()).n;
  const lateCount = att.filter(a => a.status === 'late').length;
  const absentDays = att.filter(a => a.status === 'absent').length;
  const unpaidDays = d.prepare(`SELECT start_date, end_date FROM leave_requests WHERE user_id = ? AND status = 'approved' AND type = 'unpaid'
    AND start_date <= ? AND end_date >= ?`).all(userId, to, from)
    .reduce((n, l) => n + daysBetween(l.start_date < from ? from : l.start_date, l.end_date > to ? to : l.end_date).length, 0);
  const advances = d.prepare('SELECT * FROM advances WHERE user_id = ? AND period = ? ORDER BY created_at').all(userId, period);
  const adjustments = d.prepare('SELECT * FROM bonus_adjustments WHERE user_id = ? AND period = ? ORDER BY created_at').all(userId, period);

  const lines = [];
  const add = (code, label, amount, detail) => lines.push({ code, label, amount: round2(amount), detail });
  add('base', 'Aylık temel ücret', u.base_salary, `${period}`);
  add('overtime', 'Fazla mesai ücreti', ws.overtime_hours * hourly * otMult,
    `${ws.overtime_hours} saat × ${round2(hourly)} TL × ${otMult} (haftalık ${db.settingNum('weekly_hours_limit')} sa üzeri; hafta, bittiği aya yazılır)`);
  add('task_bonus', 'Görev primi', tasksDone * db.settingNum('task_bonus_tl'), `${tasksDone} görev × ${db.settingNum('task_bonus_tl')} TL`);
  const punctual = lateCount === 0 && absentDays === 0 && ws.shift_count > 0;
  add('punctuality', 'Dakiklik primi', punctual ? db.settingNum('punctuality_bonus_tl') : 0,
    punctual ? 'Ay içinde geç kalma/devamsızlık yok' : `${lateCount} geç kalma, ${absentDays} devamsızlık — hak kazanılmadı`);
  if (u.unit_type === 'moto') {
    add('km_bonus', 'Kilometre primi (yalnızca gerçek GPS)', ws.gps_km * db.settingNum('moto_km_bonus_tl'),
      `${ws.gps_km} km gerçek GPS × ${db.settingNum('moto_km_bonus_tl')} TL` + (ws.sim_km ? ` (simülasyon ${ws.sim_km} km — dahil edilmez)` : ''));
  }
  for (const a of adjustments) add('adjustment', a.amount >= 0 ? 'Ek prim' : 'Prim düzeltmesi', a.amount, a.reason);
  if (absentDays) add('absence', 'Devamsızlık kesintisi', -absentDays * daily, `${absentDays} gün × ${round2(daily)} TL`);
  if (unpaidDays) add('unpaid_leave', 'Ücretsiz izin kesintisi', -unpaidDays * daily, `${unpaidDays} gün × ${round2(daily)} TL`);
  for (const a of advances) add('advance', 'Avans mahsubu', -a.amount, a.note || a.created_at.slice(0, 10));

  const gross = round2(lines.filter(l => l.amount > 0).reduce((s, l) => s + l.amount, 0));
  const deductions = round2(-lines.filter(l => l.amount < 0).reduce((s, l) => s + l.amount, 0));
  const approved = d.prepare('SELECT * FROM payroll_records WHERE user_id = ? AND period = ?').get(userId, period);
  return {
    user: { id: u.id, name: u.name, staff_no: u.staff_no, unit_type: u.unit_type },
    period, lines, gross, deductions, net: round2(gross - deductions),
    stats: {
      worked_hours: ws.worked_hours, overtime_hours: ws.overtime_hours, shift_count: ws.shift_count,
      tasks_done: tasksDone, late_count: lateCount, absent_days: absentDays, unpaid_leave_days: unpaidDays,
      gps_km: ws.gps_km, sim_km: ws.sim_km, hourly_rate: round2(hourly)
    },
    approved: approved ? { ...JSON.parse(approved.data), approved_at: approved.approved_at, approved_by: approved.approved_by, status: 'approved' } : null,
    note: 'Brüt hak ediş. SGK/vergi kesintileri dahil değildir.'
  };
}

function performance(fromDate, toDate, userId = null) {
  const d = db.get();
  const users = userId
    ? d.prepare("SELECT * FROM users WHERE id = ?").all(userId)
    : d.prepare("SELECT * FROM users WHERE role = 'staff' ORDER BY staff_no").all();
  const fromIso = zonedToUtc(fromDate).toISOString(), toIso = zonedToUtc(toDate, '23:59').toISOString();
  return users.map(u => {
    const ws = workSummary(u.id, fromDate, toDate);
    const att = attendance(fromDate, toDate, u.id);
    const planned = att.filter(a => ['on_time', 'late', 'absent'].includes(a.status)).length;
    const late = att.filter(a => a.status === 'late').length;
    const absent = att.filter(a => a.status === 'absent').length;
    const t = d.prepare(`SELECT COUNT(*) total, SUM(status='done') done FROM tasks WHERE assigned_user_id = ?
      AND due_date BETWEEN ? AND ? AND status <> 'cancelled'`).get(u.id, fromDate, toDate);
    const reports = d.prepare('SELECT COUNT(*) n FROM field_reports WHERE user_id = ? AND created_at BETWEEN ? AND ?').get(u.id, fromIso, toIso).n;
    const swaps = d.prepare('SELECT COUNT(*) n FROM battery_swaps WHERE user_id = ? AND created_at BETWEEN ? AND ?').get(u.id, fromIso, toIso).n;
    const faultsN = d.prepare('SELECT COUNT(*) n FROM faults WHERE user_id = ? AND created_at BETWEEN ? AND ?').get(u.id, fromIso, toIso).n;
    const completion = t.total ? (t.done || 0) / t.total : 0;
    const punctuality = planned ? (planned - late - absent) / planned : 0;
    const attendanceRate = planned ? (planned - absent) / planned : 0;
    const score = Math.round((completion * 0.5 + punctuality * 0.3 + attendanceRate * 0.2) * 100);
    return {
      user_id: u.id, staff_no: u.staff_no, name: u.name, unit_type: u.unit_type, active: !!u.active,
      worked_hours: ws.worked_hours, overtime_hours: ws.overtime_hours, shift_count: ws.shift_count,
      planned_shifts: planned, late_count: late, absent_count: absent,
      tasks_total: t.total || 0, tasks_done: t.done || 0, completion_pct: Math.round(completion * 100),
      punctuality_pct: Math.round(punctuality * 100), field_reports: reports, battery_swaps: swaps, faults_reported: faultsN,
      gps_km: ws.gps_km, sim_km: ws.sim_km, score
    };
  });
}

module.exports = { notify, managers, attendance, workSummary, computePayroll, performance, approvedLeaveOn };
