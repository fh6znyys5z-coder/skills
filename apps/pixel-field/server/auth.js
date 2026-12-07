'use strict';
// Kimlik doğrulama ve rol tabanlı yetkilendirme.
// - Parolalar scrypt (N=16384, r=8, p=1) + kullanıcıya özel tuz ile saklanır.
// - Oturum belirteci 256 bit rastgele; veritabanında yalnızca SHA-256 özeti tutulur.
// - Belirteç HttpOnly + SameSite=Strict çerezle taşınır (JS erişemez, CSRF'e karşı korumalı).
// - Başarısız girişlerde hesap/IP bazlı geçici kilit uygulanır.
const crypto = require('node:crypto');
const db = require('./db');
const { sha256, randomToken, nowIso, HttpError } = require('./util');

const COOKIE = 'pxf_session';
const SESSION_HOURS = 12;
const MAX_FAILS = 5;
const LOCK_MS = 5 * 60 * 1000;
const fails = new Map(); // key -> { n, until }

function hashPassword(pw) {
  const salt = crypto.randomBytes(16);
  const hash = crypto.scryptSync(pw, salt, 64, { N: 16384, r: 8, p: 1 });
  return `scrypt$${salt.toString('base64')}$${hash.toString('base64')}`;
}

function verifyPassword(pw, stored) {
  const [alg, saltB64, hashB64] = String(stored).split('$');
  if (alg !== 'scrypt') return false;
  const expected = Buffer.from(hashB64, 'base64');
  const actual = crypto.scryptSync(pw, Buffer.from(saltB64, 'base64'), expected.length, { N: 16384, r: 8, p: 1 });
  return crypto.timingSafeEqual(expected, actual);
}

function validatePasswordStrength(pw) {
  if (typeof pw !== 'string' || pw.length < 8) return 'Parola en az 8 karakter olmalı.';
  if (!/[A-Za-zÇĞİÖŞÜçğıöşü]/.test(pw) || !/\d/.test(pw)) return 'Parola harf ve rakam içermeli.';
  return null;
}

function checkLock(key) {
  const f = fails.get(key);
  if (f && f.until && f.until > Date.now()) {
    const min = Math.ceil((f.until - Date.now()) / 60000);
    throw new HttpError(429, `Çok fazla hatalı deneme. ${min} dakika sonra tekrar deneyin.`, 'locked');
  }
}
function registerFail(key) {
  const f = fails.get(key) || { n: 0 };
  f.n += 1;
  if (f.n >= MAX_FAILS) { f.until = Date.now() + LOCK_MS; f.n = 0; }
  fails.set(key, f);
}

function publicUser(u) {
  if (!u) return null;
  return {
    id: u.id, staff_no: u.staff_no, name: u.name, role: u.role, unit_type: u.unit_type,
    phone: u.phone, active: !!u.active, zone_id: u.zone_id, hired_on: u.hired_on,
    kvkk_ack_at: u.kvkk_ack_at, base_salary: u.base_salary, is_demo: !!u.is_demo
  };
}

function login(staffNo, password, { ip, userAgent, portal } = {}) {
  const key = `${String(staffNo).toUpperCase()}|${ip || ''}`;
  checkLock(key);
  const u = db.get().prepare('SELECT * FROM users WHERE staff_no = ? COLLATE NOCASE').get(String(staffNo || '').trim());
  // Kullanıcı yoksa da sabit süreli doğrulama yap (kullanıcı adı tahminini zorlaştırır).
  const ok = u ? verifyPassword(String(password || ''), u.password_hash) : (verifyPassword('x', hashPassword('y')), false);
  if (!ok || !u.active) {
    registerFail(key);
    audit(u ? u.id : null, 'login_failed', 'user', u ? u.id : null, { staffNo }, ip);
    throw new HttpError(401, u && !u.active && ok ? 'Hesap pasif durumda. Yöneticinize başvurun.' : 'Personel numarası veya parola hatalı.', 'bad_credentials');
  }
  if (portal === 'admin' && u.role === 'staff') {
    throw new HttpError(403, 'Bu hesap yönetim paneline erişemez. Personel uygulamasını kullanın.', 'wrong_portal');
  }
  fails.delete(key);
  const token = randomToken();
  const now = new Date();
  const exp = new Date(now.getTime() + SESSION_HOURS * 3600 * 1000);
  db.get().prepare('INSERT INTO auth_tokens(token_hash, user_id, created_at, expires_at, user_agent) VALUES (?,?,?,?,?)')
    .run(sha256(token), u.id, now.toISOString(), exp.toISOString(), (userAgent || '').slice(0, 200));
  audit(u.id, 'login', 'user', u.id, { portal }, ip);
  return { token, user: publicUser(u), expires_at: exp.toISOString() };
}

function parseCookies(header) {
  const out = {};
  for (const part of String(header || '').split(';')) {
    const i = part.indexOf('=');
    if (i > 0) out[part.slice(0, i).trim()] = decodeURIComponent(part.slice(i + 1).trim());
  }
  return out;
}

function setSessionCookie(res, token, secure) {
  const attrs = [`${COOKIE}=${token}`, 'Path=/', 'HttpOnly', 'SameSite=Strict', `Max-Age=${SESSION_HOURS * 3600}`];
  if (secure) attrs.push('Secure');
  res.setHeader('Set-Cookie', attrs.join('; '));
}
function clearSessionCookie(res) {
  res.setHeader('Set-Cookie', `${COOKIE}=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0`);
}

function userFromRequest(req) {
  const token = parseCookies(req.headers.cookie)[COOKIE];
  if (!token) return null;
  const row = db.get().prepare(`SELECT u.* , t.expires_at FROM auth_tokens t JOIN users u ON u.id = t.user_id
    WHERE t.token_hash = ?`).get(sha256(token));
  if (!row || row.expires_at < nowIso() || !row.active) return null;
  row._token = token;
  return row;
}

function logout(req) {
  const token = parseCookies(req.headers.cookie)[COOKIE];
  if (token) db.get().prepare('DELETE FROM auth_tokens WHERE token_hash = ?').run(sha256(token));
}

// Express ara katmanları
function requireAuth(req, res, next) {
  const u = userFromRequest(req);
  if (!u) return next(new HttpError(401, 'Oturum açmanız gerekiyor.', 'unauthenticated'));
  req.user = u;
  next();
}
function requireRole(...roles) {
  return (req, res, next) => {
    if (!req.user) return next(new HttpError(401, 'Oturum açmanız gerekiyor.', 'unauthenticated'));
    if (!roles.includes(req.user.role)) return next(new HttpError(403, 'Bu işlem için yetkiniz yok.', 'forbidden'));
    next();
  };
}

// API anahtarı (PiXeL FINANCE vb. sunucudan sunucuya entegrasyonlar)
function createApiKey(name, scopes) {
  const key = 'pxf_' + randomToken(24);
  db.get().prepare('INSERT INTO api_keys(name, key_hash, scopes, created_at) VALUES (?,?,?,?)')
    .run(name, sha256(key), scopes.join(','), nowIso());
  return key;
}
function requireApiKey(scope) {
  return (req, res, next) => {
    const key = req.get('X-Api-Key');
    if (!key) return next(new HttpError(401, 'X-Api-Key başlığı gerekli.', 'no_api_key'));
    const row = db.get().prepare('SELECT * FROM api_keys WHERE key_hash = ? AND revoked_at IS NULL').get(sha256(key));
    if (!row || !row.scopes.split(',').includes(scope)) return next(new HttpError(403, 'API anahtarı bu kapsam için yetkili değil.', 'bad_api_key'));
    req.apiKey = row;
    next();
  };
}

function audit(userId, action, entity, entityId, detail, ip) {
  db.get().prepare('INSERT INTO audit_log(user_id, action, entity, entity_id, detail, ip, created_at) VALUES (?,?,?,?,?,?,?)')
    .run(userId ?? null, action, entity ?? null, entityId ?? null, detail ? JSON.stringify(detail) : null, ip ?? null, nowIso());
}

function _resetLocks() { fails.clear(); }

module.exports = {
  hashPassword, verifyPassword, validatePasswordStrength, login, logout, publicUser,
  setSessionCookie, clearSessionCookie, userFromRequest, requireAuth, requireRole,
  createApiKey, requireApiKey, audit, COOKIE, _resetLocks
};
