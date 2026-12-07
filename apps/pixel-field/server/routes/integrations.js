'use strict';
// Dış entegrasyonlar.
//  1) /api/ingest/v1/*  — Reklam oynatıcı / batarya / GPS donanımlarından telemetri alımı.
//     Kimlik: cihaza özel X-Device-Key. YALNIZCA source='hardware' cihazlar kabul edilir.
//  2) /api/finance/v1/* — PiXeL FINANCE için salt-okunur API. Kimlik: X-Api-Key (finance:read).
const express = require('express');
const db = require('../db');
const hr = require('../services/hr');
const { requireApiKey, audit } = require('../auth');
const { sha256, nowIso, HttpError } = require('../util');

const ingest = express.Router();

function deviceAuth(req, res, next) {
  const key = req.get('X-Device-Key');
  if (!key) return next(new HttpError(401, 'X-Device-Key gerekli.'));
  const dv = db.get().prepare('SELECT * FROM devices WHERE api_key_hash = ?').get(sha256(key));
  if (!dv) return next(new HttpError(403, 'Cihaz anahtarı geçersiz.'));
  if (dv.source !== 'hardware') return next(new HttpError(403, 'Simülasyon cihazları ingest API kullanamaz.'));
  req.device = dv;
  next();
}

const num = (v, min, max) => (v == null ? null : (Number.isFinite(+v) && +v >= min && +v <= max ? +v : (() => { throw new HttpError(400, 'Sayısal değer aralık dışında.'); })()));

// Gövde: tek ölçüm nesnesi ya da { readings: [...] } (cihaz çevrimdışı kaldıysa toplu gönderim).
ingest.post('/telemetry', deviceAuth, (req, res) => {
  const list = Array.isArray(req.body?.readings) ? req.body.readings.slice(0, 1000) : [req.body || {}];
  const ins = db.get().prepare(`INSERT INTO device_telemetry(device_id, source, recorded_at, battery_pct, voltage, temperature_c, screen_status, player_status, campaign, payload)
    VALUES (?, 'hardware', ?, ?, ?, ?, ?, ?, ?, ?)`);
  let last = null;
  db.tx(() => {
    for (const r of list) {
      const at = r.recorded_at ? new Date(r.recorded_at) : new Date();
      if (isNaN(at) || at.getTime() > Date.now() + 120000) throw new HttpError(400, 'recorded_at geçersiz.');
      const screen = r.screen_status == null ? null : String(r.screen_status).slice(0, 20);
      const player = r.player_status == null ? null : String(r.player_status).slice(0, 20);
      ins.run(req.device.id, at.toISOString(), num(r.battery_pct, 0, 100), num(r.voltage, 0, 1000), num(r.temperature_c, -40, 125),
        screen, player, r.campaign == null ? null : String(r.campaign).slice(0, 120), JSON.stringify(r).slice(0, 4000));
      last = { at: at.toISOString(), player, battery: r.battery_pct };
    }
    const status = last.player === 'error' ? 'error' : (last.player || (last.battery != null && last.battery < 15 ? 'low' : 'ok'));
    db.get().prepare('UPDATE devices SET last_seen_at = ?, status = ? WHERE id = ?').run(nowIso(), status, req.device.id);
  });
  res.json({ accepted: list.length, device: req.device.code });
});

ingest.get('/ping', deviceAuth, (req, res) => res.json({ ok: true, device: req.device.code, server_time: nowIso() }));

const finance = express.Router();
finance.use(requireApiKey('finance:read'));

finance.get('/payroll', (req, res) => {
  const period = req.query.period;
  if (!/^\d{4}-\d{2}$/.test(period || '')) throw new HttpError(400, 'period=YYYY-MM zorunlu.');
  const rows = db.get().prepare(`SELECT p.*, u.staff_no, u.name, u.unit_type FROM payroll_records p JOIN users u ON u.id = p.user_id
    WHERE p.period = ? ORDER BY u.staff_no`).all(period);
  audit(null, 'finance_api_payroll', 'payroll', null, { period, key: req.apiKey.name, count: rows.length }, req.ip);
  res.json({
    period, currency: 'TRY', status: 'approved_only', generated_at: nowIso(),
    note: 'Yalnızca onaylanmış brüt hak edişler döner. Vergi/SGK hesapları PiXeL FINANCE sorumluluğundadır.',
    records: rows.map(r => ({ staff_no: r.staff_no, name: r.name, unit_type: r.unit_type, net_amount: r.net_amount, approved_at: r.approved_at, breakdown: JSON.parse(r.data) }))
  });
});

finance.get('/advances', (req, res) => {
  const period = req.query.period;
  if (!/^\d{4}-\d{2}$/.test(period || '')) throw new HttpError(400, 'period=YYYY-MM zorunlu.');
  res.json(db.get().prepare(`SELECT a.id, a.period, a.amount, a.note, a.created_at, u.staff_no FROM advances a JOIN users u ON u.id = a.user_id WHERE a.period = ?`).all(period));
});

finance.get('/staff', (req, res) => {
  // Veri minimizasyonu: finans için gereken asgari alanlar.
  res.json(db.get().prepare("SELECT staff_no, name, unit_type, active, hired_on FROM users WHERE role = 'staff' ORDER BY staff_no").all());
});

module.exports = { ingest, finance };
