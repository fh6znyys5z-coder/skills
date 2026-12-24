'use strict';
// Ortak yardımcılar: Europe/Istanbul zaman hesapları, mesafe, geofence.
// Tüm zaman damgaları UTC ISO-8601 olarak saklanır; yerel tarih/saat hesapları
// her zaman Europe/Istanbul saat dilimine göre yapılır.
const crypto = require('node:crypto');

const TZ = 'Europe/Istanbul';

const dtfParts = new Intl.DateTimeFormat('en-CA', {
  timeZone: TZ, year: 'numeric', month: '2-digit', day: '2-digit',
  hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23'
});

function localParts(d = new Date()) {
  const p = Object.fromEntries(dtfParts.formatToParts(new Date(d)).map(x => [x.type, x.value]));
  return { date: `${p.year}-${p.month}-${p.day}`, time: `${p.hour}:${p.minute}`, year: +p.year, month: +p.month, day: +p.day, hour: +p.hour, minute: +p.minute };
}
const localDate = d => localParts(d).date;
const localMonth = d => localDate(d).slice(0, 7);

// Europe/Istanbul için yerel "YYYY-MM-DD" + "HH:MM" -> UTC Date.
// Sabit ofset varsaymaz: Intl ile ofseti hesaplar (2016'dan beri UTC+3, ama kurala bağlı kalmaz).
function zonedToUtc(date, time = '00:00') {
  const [y, m, d] = date.split('-').map(Number);
  const [hh, mm] = time.split(':').map(Number);
  const guess = Date.UTC(y, m - 1, d, hh, mm);
  const p = localParts(new Date(guess));
  const asLocal = Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute);
  return new Date(guess - (asLocal - guess));
}

function addDays(dateStr, n) {
  const [y, m, d] = dateStr.split('-').map(Number);
  const t = new Date(Date.UTC(y, m - 1, d + n));
  return t.toISOString().slice(0, 10);
}
function daysBetween(a, b) { // dahil
  const out = [];
  for (let d = a; d <= b; d = addDays(d, 1)) out.push(d);
  return out;
}
function monthRange(period) { // 'YYYY-MM' -> [ilk gün, son gün]
  const [y, m] = period.split('-').map(Number);
  const last = new Date(Date.UTC(y, m, 0)).getUTCDate();
  return [`${period}-01`, `${period}-${String(last).padStart(2, '0')}`];
}
function isoWeekKey(dateStr) {
  const [y, m, d] = dateStr.split('-').map(Number);
  const t = new Date(Date.UTC(y, m - 1, d));
  const day = t.getUTCDay() || 7;
  t.setUTCDate(t.getUTCDate() + 4 - day);
  const yearStart = new Date(Date.UTC(t.getUTCFullYear(), 0, 1));
  const wk = Math.ceil(((t - yearStart) / 86400000 + 1) / 7);
  return `${t.getUTCFullYear()}-W${String(wk).padStart(2, '0')}`;
}

function nowIso() { return new Date().toISOString(); }

function haversineM(lat1, lng1, lat2, lng2) {
  const R = 6371000, toRad = x => x * Math.PI / 180;
  const dLat = toRad(lat2 - lat1), dLng = toRad(lng2 - lng1);
  const a = Math.sin(dLat / 2) ** 2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLng / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(a));
}

// GPS gürültüsünü süzerek toplam yol (metre). Doğruluğu kötü (>50 m) ya da
// fiziksel olarak imkânsız (>150 km/sa) sıçramalar hesaba katılmaz.
function pathDistanceM(points) {
  let total = 0, prev = null;
  for (const p of points) {
    if (p.accuracy_m != null && p.accuracy_m > 50) continue;
    if (prev) {
      const dist = haversineM(prev.lat, prev.lng, p.lat, p.lng);
      const dt = (new Date(p.recorded_at) - new Date(prev.recorded_at)) / 1000;
      if (dist >= 3 && (dt <= 0 || dist / dt < 42)) total += dist;
    }
    prev = p;
  }
  return total;
}

function inZone(zone, lat, lng) {
  if (!zone || lat == null || lng == null) return false;
  return haversineM(zone.lat, zone.lng, lat, lng) <= zone.radius_m;
}

// Bir noktanın çoklu çizgiye (güzergâh) en kısa uzaklığı, metre. Şehir ölçeğinde yerel düzlem yaklaşımı.
function pointToPolylineM(lat, lng, points) {
  if (!points || !points.length) return Infinity;
  const R = 6371000, k = Math.cos(lat * Math.PI / 180);
  const xy = (a, b) => [(b - lng) * Math.PI / 180 * R * k, (a - lat) * Math.PI / 180 * R];
  if (points.length === 1) { const [x, y] = xy(points[0][0], points[0][1]); return Math.hypot(x, y); }
  let best = Infinity;
  for (let i = 1; i < points.length; i++) {
    const [x1, y1] = xy(points[i - 1][0], points[i - 1][1]);
    const [x2, y2] = xy(points[i][0], points[i][1]);
    const dx = x2 - x1, dy = y2 - y1, L = dx * dx + dy * dy;
    const t = L ? Math.max(0, Math.min(1, -(x1 * dx + y1 * dy) / L)) : 0;
    best = Math.min(best, Math.hypot(x1 + t * dx, y1 + t * dy));
  }
  return best;
}

// ISO hafta günü (1 = Pazartesi … 7 = Pazar), YYYY-MM-DD için.
function isoWeekday(ds) { const g = new Date(ds + 'T12:00:00Z').getUTCDay(); return g === 0 ? 7 : g; }

function sha256(s) { return crypto.createHash('sha256').update(s).digest('hex'); }
function randomToken(bytes = 32) { return crypto.randomBytes(bytes).toString('base64url'); }

function round2(n) { return Math.round(n * 100) / 100; }

class HttpError extends Error {
  constructor(status, message, code) { super(message); this.status = status; this.code = code; }
}

module.exports = {
  TZ, localParts, localDate, localMonth, zonedToUtc, addDays, daysBetween, monthRange, isoWeekKey,
  nowIso, haversineM, pathDistanceM, inZone, pointToPolylineM, isoWeekday, sha256, randomToken, round2, HttpError
};
