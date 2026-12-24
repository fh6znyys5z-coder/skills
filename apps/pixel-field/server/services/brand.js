'use strict';
// Kurumsal kimlik: yönetici tarafından yüklenen logo ve yazı tipi. Hiçbir logo/font varsayılmaz;
// yüklenmemişse uygulama yazılı "PiXeL FIELD" işaretini ve sistem yazı tipini kullanır.
const fs = require('node:fs');
const path = require('node:path');
const db = require('../db');
const { HttpError } = require('../util');

const dir = () => path.join(path.dirname(db.DB_FILE), 'brand');
const metaFile = () => path.join(dir(), 'brand.json');

function meta() {
  try { return JSON.parse(fs.readFileSync(metaFile(), 'utf8')); } catch { return {}; }
}
function writeMeta(m) {
  fs.mkdirSync(dir(), { recursive: true });
  fs.writeFileSync(metaFile(), JSON.stringify(m, null, 2));
}

function sniffImage(buf) {
  if (buf.subarray(0, 4).toString('hex') === '89504e47') return 'png';
  if (buf.subarray(0, 3).toString('hex') === 'ffd8ff') return 'jpg';
  if (buf.subarray(0, 4).toString() === 'RIFF' && buf.subarray(8, 12).toString() === 'WEBP') return 'webp';
  const head = buf.subarray(0, 2048).toString('utf8').replace(/^\uFEFF/, '').trimStart();
  if (/^(<\?xml[^>]*>\s*)?(<!--[\s\S]*?-->\s*)*(<!DOCTYPE[^>]*>\s*)?<svg[\s>]/i.test(head)) return 'svg';
  return null;
}

function saveLogo(buf) {
  if (!Buffer.isBuffer(buf) || buf.length < 20) throw new HttpError(400, 'Logo dosyası seçin (SVG, PNG, JPG veya WebP).');
  if (buf.length > 2 * 1024 * 1024) throw new HttpError(413, 'Logo en fazla 2 MB olabilir.');
  const ext = sniffImage(buf);
  if (!ext) throw new HttpError(400, 'Logo SVG, PNG, JPG veya WebP olmalı.');
  if (ext === 'svg') {
    const t = buf.toString('utf8');
    if (/<script|<foreignObject|\son\w+\s*=|javascript:|<iframe|<embed|<object/i.test(t)) throw new HttpError(400, 'SVG dosyası komut (script) içeriyor; güvenlik nedeniyle kabul edilmez. Tasarım programından “düz SVG” olarak dışa aktarın.');
  }
  const m = meta();
  if (m.logo) fs.rmSync(path.join(dir(), m.logo), { force: true });
  fs.mkdirSync(dir(), { recursive: true });
  const name = `logo-${Date.now()}.${ext}`;
  fs.writeFileSync(path.join(dir(), name), buf);
  writeMeta({ ...m, logo: name });
  return { logo: name };
}

function sniffFont(buf) {
  const h = buf.subarray(0, 4);
  if (h.toString() === 'wOF2') return 'woff2';
  if (h.toString() === 'wOFF') return 'woff';
  if (h.toString('hex') === '00010000' || h.toString() === 'true') return 'ttf';
  if (h.toString() === 'OTTO') return 'otf';
  return null;
}

function saveFont(buf, name) {
  if (!Buffer.isBuffer(buf) || buf.length < 100) throw new HttpError(400, 'Yazı tipi dosyası seçin (WOFF2, WOFF, TTF veya OTF).');
  if (buf.length > 6 * 1024 * 1024) throw new HttpError(413, 'Yazı tipi en fazla 6 MB olabilir.');
  const ext = sniffFont(buf);
  if (!ext) throw new HttpError(400, 'Yazı tipi WOFF2, WOFF, TTF veya OTF olmalı.');
  const family = String(name || '').replace(/[^\p{L}\p{N} _-]/gu, '').trim().slice(0, 60) || 'PiXeL Kurumsal';
  const m = meta();
  if (m.font) fs.rmSync(path.join(dir(), m.font), { force: true });
  fs.mkdirSync(dir(), { recursive: true });
  const file = `font-${Date.now()}.${ext}`;
  fs.writeFileSync(path.join(dir(), file), buf);
  writeMeta({ ...m, font: file, font_family: family });
  return { font: file, font_family: family };
}

function remove(kind) {
  const m = meta();
  if (m[kind]) fs.rmSync(path.join(dir(), m[kind]), { force: true });
  delete m[kind];
  if (kind === 'font') delete m.font_family;
  writeMeta(m);
}

function publicInfo() {
  const m = meta();
  const ok = f => f && fs.existsSync(path.join(dir(), f));
  return {
    logo_url: ok(m.logo) ? `/brand/${m.logo}` : null,
    font_url: ok(m.font) ? `/brand/${m.font}` : null,
    font_family: ok(m.font) ? m.font_family : null
  };
}

const TYPES = { png: 'image/png', jpg: 'image/jpeg', webp: 'image/webp', svg: 'image/svg+xml', woff2: 'font/woff2', woff: 'font/woff', ttf: 'font/ttf', otf: 'font/otf' };
function filePath(name) {
  if (!/^(logo|font)-\d+\.(png|jpg|webp|svg|woff2|woff|ttf|otf)$/.test(name || '')) return null;
  const p = path.join(dir(), name);
  return fs.existsSync(p) ? { path: p, type: TYPES[name.split('.').pop()] } : null;
}

module.exports = { saveLogo, saveFont, remove, publicInfo, filePath };
