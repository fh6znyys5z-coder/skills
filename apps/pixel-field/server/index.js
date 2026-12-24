'use strict';
process.env.TZ = 'Europe/Istanbul';
const path = require('node:path');
const fs = require('node:fs');
const express = require('express');
const db = require('./db');
const auth = require('./auth');
const ops = require('./services/ops');
const simulator = require('./services/simulator');
const maint = require('./services/maintenance');
const { HttpError } = require('./util');

function createApp() {
  const app = express();
  app.disable('x-powered-by');
  // Barındırma servisinin (Render vb.) ters vekili arkasında: PIXEL_TRUST_PROXY=1 (vekil sayısı)
  const tp = process.env.PIXEL_TRUST_PROXY;
  app.set('trust proxy', tp ? (/^\d+$/.test(tp) ? Number(tp) : tp) : 'loopback');

  app.use((req, res, next) => {
    res.setHeader('X-Content-Type-Options', 'nosniff');
    res.setHeader('X-Frame-Options', 'DENY');
    res.setHeader('Referrer-Policy', 'same-origin');
    res.setHeader('Permissions-Policy', 'geolocation=(self), camera=(self), microphone=()');
    res.setHeader('Content-Security-Policy', [
      "default-src 'self'", "script-src 'self'", "style-src 'self' 'unsafe-inline'",
      "img-src 'self' data: blob: https://*.tile.openstreetmap.org https://*.basemaps.cartocdn.com",
      "connect-src 'self'", "worker-src 'self'", "manifest-src 'self'", "frame-ancestors 'none'", "base-uri 'self'", "form-action 'self'"
    ].join('; '));
    next();
  });

  app.use(express.json({ limit: '8mb' }));

  app.get('/api/health', (req, res) => res.json({ ok: true, app: 'PiXeL FIELD', version: require('../package.json').version, time: new Date().toISOString(), tz: 'Europe/Istanbul' }));
  const brand = require('./services/brand');
  app.get('/api/brand', (req, res) => { res.setHeader('Cache-Control', 'no-cache'); res.json(brand.publicInfo()); });
  app.get('/brand/:name', (req, res) => {
    const f = brand.filePath(req.params.name);
    if (!f) throw new HttpError(404, 'Dosya bulunamadı.');
    // Yüklenen SVG doğrudan açılsa bile komut çalıştıramaz.
    res.setHeader('Content-Security-Policy', "default-src 'none'; style-src 'unsafe-inline'; sandbox");
    res.setHeader('Cache-Control', 'public, max-age=31536000, immutable');
    res.type(f.type).sendFile(f.path);
  });
  app.use('/api/auth', require('./routes/auth'));
  app.use('/api/me', require('./routes/staff'));
  app.use('/api/admin', require('./routes/admin'));
  const integ = require('./routes/integrations');
  app.use('/api/ingest/v1', integ.ingest);
  app.use('/api/finance/v1', integ.finance);

  // Yüklenen fotoğraflar: yalnızca yükleyen personel ve yöneticiler erişebilir.
  app.get('/api/files/:name', auth.requireAuth, (req, res) => {
    const name = req.params.name;
    if (!/^[0-9a-f-]{36}\.(jpg|png|webp)$/.test(name)) throw new HttpError(404, 'Dosya bulunamadı.');
    if (req.user.role === 'staff') {
      const own = db.get().prepare(`SELECT 1 FROM faults WHERE photo = ?1 AND user_id = ?2 UNION SELECT 1 FROM field_reports WHERE photo = ?1 AND user_id = ?2
        UNION SELECT 1 FROM screen_checks WHERE photo = ?1 AND user_id = ?2 UNION SELECT 1 FROM incidents WHERE photo = ?1 AND user_id = ?2`)
        .get(name, req.user.id);
      if (!own) throw new HttpError(403, 'Bu dosyaya erişim yetkiniz yok.');
    }
    const p = path.join(ops.UPLOAD_DIR(), name);
    if (!fs.existsSync(p)) throw new HttpError(404, 'Dosya bulunamadı.');
    res.setHeader('Cache-Control', 'private, max-age=3600');
    res.sendFile(p);
  });

  app.use('/api', (req, res, next) => next(new HttpError(404, 'API ucu bulunamadı.')));

  app.get('/vendor/icons.svg', (req, res) => {
    res.setHeader('Content-Type', 'image/svg+xml');
    res.setHeader('Cache-Control', 'public, max-age=86400');
    res.send(require('./icons').sprite());
  });
  app.use('/vendor/leaflet', express.static(path.dirname(require.resolve('leaflet/dist/leaflet.js')), { maxAge: '7d' }));
  app.use(express.static(path.join(__dirname, '..', 'public'), {
    setHeaders(res, p) {
      if (p.endsWith('sw.js')) res.setHeader('Cache-Control', 'no-cache');
      if (p.endsWith('.webmanifest')) res.setHeader('Content-Type', 'application/manifest+json');
    }
  }));
  // Tek sayfa uygulama: bilinmeyen yollar index.html'e düşer.
  app.get(/^\/(personel|yonetim)(\/.*)?$/, (req, res) => res.sendFile(path.join(__dirname, '..', 'public', 'index.html')));

  // eslint-disable-next-line no-unused-vars
  app.use((err, req, res, next) => {
    let status = err.status || err.statusCode || 500;
    let message = err.message;
    if (err.type === 'entity.too.large') { status = 413; message = 'Gönderilen veri çok büyük.'; }
    if (/UNIQUE constraint/.test(err.message)) { status = 409; message = 'Bu kayıt zaten mevcut.'; }
    if (/source (does not match|is immutable)/.test(err.message)) { status = 400; message = 'Gerçek donanım ve simülasyon verileri karıştırılamaz.'; }
    if (status >= 500) { console.error(err); message = 'Sunucu hatası. Lütfen tekrar deneyin.'; }
    res.status(status).json({ error: message, code: err.code });
  });
  return app;
}

function start(port = Number(process.env.PORT) || 3000) {
  db.open();
  const n = db.get().prepare('SELECT COUNT(*) n FROM users').get().n;
  if (!n) {
    console.log('Veritabanı boş — örnek veriler yükleniyor…');
    require('./seed').seed();
  } else {
    require('./seed').ensureDemoDay();
  }
  if (process.env.PIXEL_SIMULATION === 'off') db.get().prepare("UPDATE settings SET value = '0' WHERE key = 'simulation_enabled'").run();
  simulator.start();
  maint.startScheduler();
  maint.purgeExpired();
  const app = createApp();
  return app.listen(port, () => {
    console.log(`PiXeL FIELD çalışıyor → http://localhost:${port}`);
    console.log(`  Personel uygulaması : http://localhost:${port}/personel`);
    console.log(`  Yönetim paneli      : http://localhost:${port}/yonetim`);
  });
}

if (require.main === module) start();

module.exports = { createApp, start };
