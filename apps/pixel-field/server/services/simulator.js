'use strict';
// SİMÜLATÖR — yalnızca demo/test içindir.
// Ayrım kuralları (veritabanı trigger'larıyla da zorlanır):
//  * Yalnızca location_source = 'simulation' olan mesailere konum yazar.
//  * Yalnızca source = 'simulation' olan cihazlara telemetri yazar.
//  * Gerçek GPS/donanım kayıtlarına asla dokunmaz.
// Üretimde PIXEL_SIMULATION=off ile ya da ayarlardan kapatılır.
const db = require('../db');
const { haversineM, nowIso, inZone } = require('../util');

const LOC_INTERVAL_MS = 15000;
const TEL_INTERVAL_MS = 60000;
let timers = [];

function routeFor(user) {
  const d = db.get();
  const veh = d.prepare('SELECT id FROM vehicles WHERE assigned_user_id = ?').get(user.id);
  if (veh) { const pts = require('./field').currentRoutePoints(veh.id); if (pts) return pts; }
  const t = d.prepare(`SELECT route_id FROM tasks WHERE assigned_user_id = ? AND route_id IS NOT NULL
    AND status IN ('in_progress','assigned') ORDER BY (status='in_progress') DESC, due_date LIMIT 1`).get(user.id);
  let r = t ? d.prepare('SELECT * FROM routes WHERE id = ?').get(t.route_id) : null;
  if (!r) r = d.prepare('SELECT * FROM routes WHERE zone_id = ? AND unit_type = ? LIMIT 1').get(user.zone_id, user.unit_type);
  if (!r) r = d.prepare('SELECT * FROM routes WHERE unit_type = ? LIMIT 1').get(user.unit_type);
  return r ? JSON.parse(r.points) : null;
}

// Güzergâh üzerinde ileri-geri hareket. Motosiklet: 2 dk sürüş + 3 dk duraklama (reklam noktası).
// Yaya: 4 dk yürüyüş + 2 dk bekleme.
function positionAt(points, unitType, elapsedSec, seed = 0) {
  const cycle = unitType === 'moto' ? { move: 120, stop: 180, mps: 25 / 3.6 } : { move: 240, stop: 120, mps: 4.2 / 3.6 };
  const t = elapsedSec + seed * 37;
  const period = cycle.move + cycle.stop;
  const inCycle = t % period;
  const moving = inCycle < cycle.move;
  const movingSec = Math.floor(t / period) * cycle.move + Math.min(inCycle, cycle.move);
  const segs = [];
  let L = 0;
  for (let i = 1; i < points.length; i++) {
    const len = haversineM(points[i - 1][0], points[i - 1][1], points[i][0], points[i][1]);
    segs.push({ a: points[i - 1], b: points[i], len, start: L });
    L += len;
  }
  if (!L) return { lat: points[0][0], lng: points[0][1], speed_kmh: 0 };
  let dist = (movingSec * cycle.mps) % (2 * L);
  if (dist > L) dist = 2 * L - dist;
  const seg = segs.find(s => dist <= s.start + s.len) || segs[segs.length - 1];
  const f = seg.len ? (dist - seg.start) / seg.len : 0;
  const jitter = () => (Math.random() - 0.5) * 0.00004;
  return {
    lat: seg.a[0] + (seg.b[0] - seg.a[0]) * f + jitter(),
    lng: seg.a[1] + (seg.b[1] - seg.a[1]) * f + jitter(),
    speed_kmh: moving ? Math.round(cycle.mps * 3.6 * (0.85 + Math.random() * 0.3) * 10) / 10 : 0
  };
}

function tickLocations(at = new Date()) {
  if (db.setting('simulation_enabled') !== '1') return 0;
  const d = db.get();
  const rows = d.prepare(`SELECT s.id shift_id, s.start_at, u.* FROM shifts s JOIN users u ON u.id = s.user_id
    WHERE s.end_at IS NULL AND s.location_source = 'simulation'`).all();
  const zones = d.prepare('SELECT * FROM zones WHERE active = 1').all();
  const onBreak = d.prepare('SELECT 1 FROM breaks WHERE shift_id = ? AND end_at IS NULL');
  const ins = d.prepare(`INSERT INTO locations(user_id, shift_id, lat, lng, accuracy_m, speed_kmh, recorded_at, source, in_zone)
    VALUES (?,?,?,?,?,?,?, 'simulation', ?)`);
  let n = 0;
  for (const r of rows) {
    if (onBreak.get(r.shift_id)) continue;
    const pts = routeFor(r);
    if (!pts) continue;
    const p = positionAt(pts, r.unit_type, Math.max(0, (at - new Date(r.start_at)) / 1000), r.id);
    ins.run(r.id, r.shift_id, p.lat, p.lng, 5 + Math.random() * 8, p.speed_kmh, at.toISOString(), zones.some(z => inZone(z, p.lat, p.lng)) ? 1 : 0);
    n++;
  }
  return n;
}

const CAMPAIGNS = ['Örnek Kampanya A', 'Örnek Kampanya B', 'Örnek Kampanya C'];

function tickTelemetry(at = new Date()) {
  if (db.setting('simulation_enabled') !== '1') return 0;
  const d = db.get();
  const devs = d.prepare(`SELECT dv.*, v.type vtype, v.assigned_user_id uid, v.id vid FROM devices dv
    JOIN vehicles v ON v.id = dv.vehicle_id WHERE dv.source = 'simulation' AND dv.kind IN ('battery','player')`).all();
  const lastQ = d.prepare('SELECT * FROM device_telemetry WHERE device_id = ? ORDER BY recorded_at DESC LIMIT 1');
  const activeQ = d.prepare('SELECT 1 FROM shifts WHERE user_id = ? AND end_at IS NULL');
  const swapQ = d.prepare('SELECT created_at FROM battery_swaps WHERE vehicle_id = ? ORDER BY created_at DESC LIMIT 1');
  const faultQ = d.prepare("SELECT category FROM faults WHERE vehicle_id = ? AND status <> 'resolved' AND category IN ('screen','player')");
  const ins = d.prepare(`INSERT INTO device_telemetry(device_id, source, recorded_at, battery_pct, voltage, temperature_c, screen_status, player_status, campaign)
    VALUES (?, 'simulation', ?, ?, ?, ?, ?, ?, ?)`);
  const upd = d.prepare('UPDATE devices SET last_seen_at = ?, status = ? WHERE id = ?');
  let n = 0;
  for (const dv of devs) {
    const last = lastQ.get(dv.id);
    const active = dv.uid && activeQ.get(dv.uid);
    if (!active && last && at - new Date(last.recorded_at) < 10 * 60000) continue; // boşta seyrek gönderim
    const batDev = dv.kind === 'battery' ? dv : d.prepare("SELECT * FROM devices WHERE vehicle_id = ? AND kind = 'battery'").get(dv.vid);
    const batLast = batDev ? lastQ.get(batDev.id) : null;
    let bat = batLast ? batLast.battery_pct : 100;
    const swap = swapQ.get(dv.vid);
    if (swap && (!batLast || swap.created_at > batLast.recorded_at)) bat = 100;
    if (dv.kind === 'battery' && active && batLast) {
      const h = (at - new Date(batLast.recorded_at)) / 3600000;
      bat = Math.max(4, bat - h * (dv.vtype === 'moto' ? 9 : 13));
    }
    const faults = faultQ.all(dv.vid).map(f => f.category);
    const screen = faults.includes('screen') ? 'error' : (active && bat > 8 ? 'on' : 'off');
    const player = faults.includes('player') ? 'error' : (active && bat > 8 ? 'playing' : 'idle');
    const camp = player === 'playing' ? CAMPAIGNS[Math.floor(at.getTime() / 900000) % CAMPAIGNS.length] : null;
    ins.run(dv.id, at.toISOString(), Math.round(bat * 10) / 10, Math.round((44 + bat / 100 * 10) * 10) / 10,
      Math.round((24 + Math.random() * 8) * 10) / 10, dv.kind === 'player' ? screen : null, dv.kind === 'player' ? player : null, dv.kind === 'player' ? camp : null);
    const status = dv.kind === 'player' ? (player === 'error' ? 'error' : player) : (bat < 15 ? 'low' : 'ok');
    upd.run(at.toISOString(), status, dv.id);
    n++;
  }
  return n;
}

function start() {
  stop();
  if (process.env.PIXEL_SIMULATION === 'off') return;
  tickLocations(); tickTelemetry();
  timers.push(setInterval(() => { try { tickLocations(); } catch (e) { console.error('[sim]', e.message); } }, LOC_INTERVAL_MS));
  timers.push(setInterval(() => { try { tickTelemetry(); } catch (e) { console.error('[sim]', e.message); } }, TEL_INTERVAL_MS));
  for (const t of timers) t.unref?.();
}
function stop() { for (const t of timers) clearInterval(t); timers = []; }

module.exports = { start, stop, tickLocations, tickTelemetry, positionAt, routeFor, CAMPAIGNS, nowIso };
