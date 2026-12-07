'use strict';
const express = require('express');
const db = require('../db');
const auth = require('../auth');
const { HttpError } = require('../util');

const r = express.Router();

r.post('/login', (req, res) => {
  const { staff_no, password, portal } = req.body || {};
  if (!staff_no || !password) throw new HttpError(400, 'Personel numarası ve parola zorunludur.');
  const out = auth.login(staff_no, password, { ip: req.ip, userAgent: req.get('user-agent'), portal });
  auth.setSessionCookie(res, out.token, req.secure);
  res.json({ user: out.user, expires_at: out.expires_at });
});

r.post('/logout', (req, res) => {
  const u = auth.userFromRequest(req);
  auth.logout(req);
  if (u) auth.audit(u.id, 'logout', 'user', u.id, null, req.ip);
  auth.clearSessionCookie(res);
  res.json({ ok: true });
});

r.get('/me', auth.requireAuth, (req, res) => res.json({ user: auth.publicUser(req.user) }));

r.post('/change-password', auth.requireAuth, (req, res) => {
  const { current, next } = req.body || {};
  if (!auth.verifyPassword(String(current || ''), req.user.password_hash)) throw new HttpError(400, 'Mevcut parola hatalı.');
  const weak = auth.validatePasswordStrength(next);
  if (weak) throw new HttpError(400, weak);
  db.get().prepare('UPDATE users SET password_hash = ? WHERE id = ?').run(auth.hashPassword(next), req.user.id);
  db.get().prepare('DELETE FROM auth_tokens WHERE user_id = ? AND token_hash <> ?').run(req.user.id, require('../util').sha256(req.user._token));
  auth.audit(req.user.id, 'password_change', 'user', req.user.id, null, req.ip);
  res.json({ ok: true });
});

module.exports = r;
