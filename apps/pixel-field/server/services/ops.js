'use strict';
// Personel işlemleri. Hem doğrudan API uçları hem de çevrimdışı senkronizasyon
// (/api/sync) aynı fonksiyonları kullanır; böylece kurallar tek yerde durur.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const db = require('../db');
const shifts = require('./shifts');
const hr = require('./hr');
const field = require('./field');
const { nowIso, localDate, HttpError } = require('../util');
const { audit } = require('../auth');

const UPLOAD_DIR = () => path.join(path.dirname(db.DB_FILE), 'uploads');
const MAX_PHOTO_BYTES = 3 * 1024 * 1024;

function savePhoto(dataUrl) {
  if (!dataUrl) return null;
  const m = /^data:image\/(jpeg|png|webp);base64,([A-Za-z0-9+/=]+)$/.exec(dataUrl);
  if (!m) throw new HttpError(400, 'Fotoğraf JPEG/PNG/WebP olmalı.');
  const buf = Buffer.from(m[2], 'base64');
  if (buf.length > MAX_PHOTO_BYTES) throw new HttpError(413, 'Fotoğraf 3 MB sınırını aşıyor.');
  const sig = buf.subarray(0, 4).toString('hex');
  if (!(sig.startsWith('ffd8') || sig === '89504e47' || buf.subarray(8, 12).toString() === 'WEBP')) throw new HttpError(400, 'Geçersiz görüntü dosyası.');
  fs.mkdirSync(UPLOAD_DIR(), { recursive: true });
  const name = `${crypto.randomUUID()}.${m[1] === 'jpeg' ? 'jpg' : m[1]}`;
  fs.writeFileSync(path.join(UPLOAD_DIR(), name), buf);
  return name;
}

function str(v, max, field, required = true) {
  if (v == null || String(v).trim() === '') {
    if (required) throw new HttpError(400, `${field} zorunludur.`);
    return null;
  }
  return String(v).trim().slice(0, max);
}

function myVehicle(userId) {
  return db.get().prepare('SELECT * FROM vehicles WHERE assigned_user_id = ?').get(userId);
}

function ownTask(user, taskId) {
  const t = db.get().prepare('SELECT * FROM tasks WHERE id = ?').get(taskId);
  if (!t || t.assigned_user_id !== user.id) throw new HttpError(404, 'Görev bulunamadı.');
  return t;
}

const OPS = {
  shift_start(user, p, ctx) {
    const s = shifts.startShift(user, p);
    audit(user.id, 'shift_start', 'shift', s.id, { source: s.location_source, in_zone: s.start_in_zone, late: s.late_minutes, offline: !!s.created_offline }, ctx.ip);
    if (s.late_minutes > 0) hr.notify(hr.managers(), 'Geç mesai başlangıcı', `${user.name} (${user.staff_no}) mesaiye ${s.late_minutes} dk geç başladı.`, 'warning');
    if (s.start_in_zone === 0) hr.notify(hr.managers(), 'Bölge dışı mesai başlangıcı', `${user.name} mesaiyi operasyon bölgesi dışında başlattı.`, 'warning');
    return s;
  },
  shift_end(user, p, ctx) {
    const s = shifts.endShift(user, p);
    db.get().prepare("UPDATE tasks SET status = 'assigned', started_at = NULL WHERE assigned_user_id = ? AND status = 'in_progress'").run(user.id);
    audit(user.id, 'shift_end', 'shift', s.id, null, ctx.ip);
    return s;
  },
  break_start(user, p, ctx) { const b = shifts.startBreak(user, p); audit(user.id, 'break_start', 'break', b.id, null, ctx.ip); return b; },
  break_end(user, p, ctx) { const b = shifts.endBreak(user, p); audit(user.id, 'break_end', 'break', b.id, null, ctx.ip); return b; },
  location(user, p) { return shifts.recordLocation(user, p); },

  task_start(user, p, ctx) {
    const t = ownTask(user, p.task_id);
    if (t.status === 'in_progress') return t;
    if (t.status !== 'assigned') throw new HttpError(409, 'Bu görev başlatılamaz.');
    if (!shifts.activeShift(user.id)) throw new HttpError(409, 'Görevi başlatmak için önce mesai başlatın.', 'no_shift');
    db.get().prepare("UPDATE tasks SET status = 'in_progress', started_at = ? WHERE id = ?").run(p.at || nowIso(), t.id);
    audit(user.id, 'task_start', 'task', t.id, null, ctx.ip);
    return db.get().prepare('SELECT * FROM tasks WHERE id = ?').get(t.id);
  },
  task_complete(user, p, ctx) {
    const t = ownTask(user, p.task_id);
    if (t.status === 'done') return t;
    if (t.status === 'cancelled') throw new HttpError(409, 'İptal edilmiş görev tamamlanamaz.');
    const at = p.at ? shifts.resolveTime(p.at).iso : nowIso();
    db.get().prepare("UPDATE tasks SET status = 'done', completed_at = ?, completion_note = ?, started_at = COALESCE(started_at, ?) WHERE id = ?")
      .run(at, str(p.note, 1000, 'Not', false), at, t.id);
    if (p.photo || p.note) {
      OPS.field_report(user, { task_id: t.id, note: p.note || `Görev tamamlandı: ${t.title}`, photo: p.photo, lat: p.lat, lng: p.lng, at: p.at }, ctx);
    }
    hr.notify(hr.managers(), 'Görev tamamlandı', `${user.name}: “${t.title}” tamamlandı.`, 'success');
    audit(user.id, 'task_complete', 'task', t.id, null, ctx.ip);
    return db.get().prepare('SELECT * FROM tasks WHERE id = ?').get(t.id);
  },
  field_report(user, p, ctx) {
    if (p.client_id) {
      const dup = db.get().prepare('SELECT * FROM field_reports WHERE client_id = ?').get(p.client_id);
      if (dup) return dup;
    }
    if (p.task_id) ownTask(user, p.task_id);
    const photo = savePhoto(p.photo);
    const r = db.get().prepare('INSERT INTO field_reports(client_id, user_id, task_id, note, photo, lat, lng, created_at) VALUES (?,?,?,?,?,?,?,?)')
      .run(p.client_id || null, user.id, p.task_id || null, str(p.note, 2000, 'Rapor notu'), photo, p.lat ?? null, p.lng ?? null, p.at ? shifts.resolveTime(p.at).iso : nowIso());
    audit(user.id, 'field_report', 'field_report', Number(r.lastInsertRowid), { photo: !!photo }, ctx.ip);
    return db.get().prepare('SELECT * FROM field_reports WHERE id = ?').get(r.lastInsertRowid);
  },
  battery_swap(user, p, ctx) {
    if (p.client_id) {
      const dup = db.get().prepare('SELECT * FROM battery_swaps WHERE client_id = ?').get(p.client_id);
      if (dup) return dup;
    }
    const v = p.vehicle_id ? db.get().prepare('SELECT * FROM vehicles WHERE id = ?').get(p.vehicle_id) : myVehicle(user.id);
    if (!v) throw new HttpError(400, 'Size atanmış araç bulunamadı.');
    if (v.assigned_user_id !== user.id) throw new HttpError(403, 'Yalnızca size atanmış aracın bataryasını kaydedebilirsiniz.');
    const lvl = p.old_level_pct == null || p.old_level_pct === '' ? null : Number(p.old_level_pct);
    if (lvl != null && (isNaN(lvl) || lvl < 0 || lvl > 100)) throw new HttpError(400, 'Eski batarya seviyesi 0–100 arası olmalı.');
    const r = db.get().prepare('INSERT INTO battery_swaps(client_id, user_id, vehicle_id, old_level_pct, battery_code, note, created_at) VALUES (?,?,?,?,?,?,?)')
      .run(p.client_id || null, user.id, v.id, lvl, str(p.battery_code, 40, 'Batarya kodu', false), str(p.note, 500, 'Not', false), p.at ? shifts.resolveTime(p.at).iso : nowIso());
    audit(user.id, 'battery_swap', 'battery_swap', Number(r.lastInsertRowid), { vehicle: v.code }, ctx.ip);
    return db.get().prepare('SELECT * FROM battery_swaps WHERE id = ?').get(r.lastInsertRowid);
  },
  fault(user, p, ctx) {
    if (p.client_id) {
      const dup = db.get().prepare('SELECT * FROM faults WHERE client_id = ?').get(p.client_id);
      if (dup) return dup;
    }
    const cats = ['screen', 'player', 'battery', 'vehicle', 'gps', 'other'];
    const sevs = ['low', 'medium', 'high', 'critical'];
    if (!cats.includes(p.category)) throw new HttpError(400, 'Arıza kategorisi seçin.');
    if (!sevs.includes(p.severity)) throw new HttpError(400, 'Önem derecesi seçin.');
    const v = myVehicle(user.id);
    const dev = v ? db.get().prepare("SELECT id FROM devices WHERE vehicle_id = ? AND kind = ?")
      .get(v.id, p.category === 'battery' ? 'battery' : p.category === 'gps' ? 'gps' : 'player') : null;
    const photo = savePhoto(p.photo);
    const at = p.at ? shifts.resolveTime(p.at).iso : nowIso();
    const r = db.get().prepare(`INSERT INTO faults(client_id, user_id, vehicle_id, device_id, category, severity, description, photo, created_at, updated_at)
      VALUES (?,?,?,?,?,?,?,?,?,?)`).run(p.client_id || null, user.id, v ? v.id : null, dev ? dev.id : null, p.category, p.severity,
      str(p.description, 2000, 'Açıklama'), photo, at, at);
    const id = Number(r.lastInsertRowid);
    hr.notify(hr.managers(), `Arıza bildirimi #${id}`, `${user.name} · ${v ? v.code : 'araç yok'} · ${p.description.slice(0, 80)}`, p.severity === 'critical' || p.severity === 'high' ? 'danger' : 'warning');
    audit(user.id, 'fault_report', 'fault', id, { category: p.category, severity: p.severity }, ctx.ip);
    return db.get().prepare('SELECT * FROM faults WHERE id = ?').get(id);
  },
  leave_request(user, p, ctx) {
    if (p.client_id) {
      const dup = db.get().prepare('SELECT * FROM leave_requests WHERE client_id = ?').get(p.client_id);
      if (dup) return dup;
    }
    const types = ['annual', 'sick', 'excuse', 'unpaid'];
    if (!types.includes(p.type)) throw new HttpError(400, 'İzin türü seçin.');
    const re = /^\d{4}-\d{2}-\d{2}$/;
    if (!re.test(p.start_date || '') || !re.test(p.end_date || '')) throw new HttpError(400, 'Başlangıç ve bitiş tarihi zorunludur.');
    if (p.end_date < p.start_date) throw new HttpError(400, 'Bitiş tarihi başlangıçtan önce olamaz.');
    if (p.type !== 'sick' && p.start_date < localDate(new Date())) throw new HttpError(400, 'Geçmiş tarihli izin talebi yalnızca hastalık izni için oluşturulabilir.');
    const overlap = db.get().prepare(`SELECT id FROM leave_requests WHERE user_id = ? AND status IN ('pending','approved')
      AND start_date <= ? AND end_date >= ?`).get(user.id, p.end_date, p.start_date);
    if (overlap) throw new HttpError(409, 'Bu tarihlerle çakışan bir izin talebiniz var.');
    const r = db.get().prepare('INSERT INTO leave_requests(client_id, user_id, type, start_date, end_date, reason, created_at) VALUES (?,?,?,?,?,?,?)')
      .run(p.client_id || null, user.id, p.type, p.start_date, p.end_date, str(p.reason, 500, 'Gerekçe', false), nowIso());
    const id = Number(r.lastInsertRowid);
    hr.notify(hr.managers(), 'Yeni izin talebi', `${user.name}: ${p.start_date} – ${p.end_date}`, 'info');
    audit(user.id, 'leave_request', 'leave', id, { type: p.type }, ctx.ip);
    return db.get().prepare('SELECT * FROM leave_requests WHERE id = ?').get(id);
  },
  leave_cancel(user, p, ctx) {
    const l = db.get().prepare('SELECT * FROM leave_requests WHERE id = ? AND user_id = ?').get(p.leave_id, user.id);
    if (!l) throw new HttpError(404, 'İzin talebi bulunamadı.');
    if (l.status !== 'pending') throw new HttpError(409, 'Yalnızca bekleyen talepler iptal edilebilir.');
    db.get().prepare("UPDATE leave_requests SET status = 'cancelled' WHERE id = ?").run(l.id);
    audit(user.id, 'leave_cancel', 'leave', l.id, null, ctx.ip);
    return { ok: true };
  },
  message(user, p, ctx) {
    if (p.client_id) {
      const dup = db.get().prepare('SELECT * FROM messages WHERE client_id = ?').get(p.client_id);
      if (dup) return dup;
    }
    const r = db.get().prepare('INSERT INTO messages(client_id, staff_id, sender_id, body, created_at, read_by_staff, read_by_mgmt) VALUES (?,?,?,?,?,1,0)')
      .run(p.client_id || null, user.id, user.id, str(p.body, 2000, 'Mesaj'), p.at ? shifts.resolveTime(p.at).iso : nowIso());
    return db.get().prepare('SELECT * FROM messages WHERE id = ?').get(r.lastInsertRowid);
  },
  // Ekran kontrol listesi. Sorunlu maddelerden tek bir arıza kaydı açılır; ekran açılmıyor veya
  // yanlış içerik oynuyorsa yayın kesintisi olarak bir aksaklık da başlatılır.
  screen_check(user, p, ctx) {
    if (p.client_id) {
      const dup = db.get().prepare('SELECT * FROM screen_checks WHERE client_id = ?').get(p.client_id);
      if (dup) return dup;
    }
    const v = myVehicle(user.id);
    if (!v) throw new HttpError(400, 'Size atanmış bir ekran / araç yok. Yöneticinize başvurun.');
    const at = p.at ? shifts.resolveTime(p.at).iso : nowIso();
    const s = shifts.activeShift(user.id);
    const { items, failed } = field.validateItems(user.unit_type, p.items);
    let kind = p.kind;
    if (!['shift_start', 'periodic', 'shift_end'].includes(kind)) {
      kind = s && !db.get().prepare('SELECT 1 FROM screen_checks WHERE shift_id = ?').get(s.id) ? 'shift_start' : 'periodic';
    }
    const bat = p.battery_pct == null || p.battery_pct === '' ? null : Number(p.battery_pct);
    if (bat != null && (isNaN(bat) || bat < 0 || bat > 100)) throw new HttpError(400, 'Batarya seviyesi 0–100 arası olmalı.');
    const note = str(p.note, 1000, 'Not', false);
    if (failed.length && !note && !p.photo) throw new HttpError(400, 'Sorunlu madde var: kısa bir açıklama yazın veya fotoğraf ekleyin.');
    const photo = savePhoto(p.photo);
    return db.tx(() => {
    let faultId = null;
    const f = field.faultFromFailed(failed);
    if (f) {
      const fault = OPS.fault(user, { category: f.category, severity: f.severity, description: `Ekran kontrolünde sorun: ${f.labels.join('; ')}.${note ? ' ' + note : ''}`, at }, ctx);
      faultId = fault.id;
      if (photo) db.get().prepare('UPDATE faults SET photo = ? WHERE id = ?').run(photo, faultId);
    }
    const r = db.get().prepare(`INSERT INTO screen_checks(client_id, user_id, vehicle_id, shift_id, kind, items, failed_count, battery_pct, note, photo, lat, lng, fault_id, created_at)
      VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)`).run(p.client_id || null, user.id, v.id, s ? s.id : null, kind, JSON.stringify(items), failed.length,
      bat, note, photo, p.lat ?? null, p.lng ?? null, faultId, at);
    const id = Number(r.lastInsertRowid);
    const broadcastFail = failed.filter(x => x.broadcast);
    if (broadcastFail.length) {
      const open = db.get().prepare("SELECT 1 FROM incidents WHERE vehicle_id = ? AND status = 'open' AND category IN ('screen','content')").get(v.id);
      if (!open) {
        OPS.incident_open(user, {
          category: broadcastFail[0].key === 'content' ? 'content' : 'screen', affects_broadcast: true,
          description: `Ekran kontrolü #${id}: ${broadcastFail.map(x => x.label).join('; ')}`, at, lat: p.lat, lng: p.lng
        }, ctx);
      }
    }
    audit(user.id, 'screen_check', 'screen_check', id, { failed: failed.length, kind }, ctx.ip);
    return { ...db.get().prepare('SELECT * FROM screen_checks WHERE id = ?').get(id), fault_id: faultId };
    });
  },
  incident_open(user, p, ctx) {
    if (p.client_id) {
      const dup = db.get().prepare('SELECT * FROM incidents WHERE client_id = ?').get(p.client_id);
      if (dup) return dup;
    }
    if (!field.INCIDENT_CATS[p.category]) throw new HttpError(400, 'Aksaklık türünü seçin.');
    const v = myVehicle(user.id);
    let start = p.at ? new Date(shifts.resolveTime(p.at).iso) : new Date();
    const ago = Number(p.minutes_ago || 0);
    if (isNaN(ago) || ago < 0 || ago > 480) throw new HttpError(400, 'Başlangıç en fazla 8 saat önce olabilir.');
    start = new Date(start.getTime() - ago * 60000);
    const affects = p.affects_broadcast === true || p.affects_broadcast === 1 || p.affects_broadcast === '1' || p.affects_broadcast === 'on' ? 1 : 0;
    const photo = savePhoto(p.photo);
    const r = db.get().prepare(`INSERT INTO incidents(client_id, user_id, created_by, vehicle_id, category, affects_broadcast, description, photo, lat, lng, started_at, created_at)
      VALUES (?,?,?,?,?,?,?,?,?,?,?,?)`).run(p.client_id || null, user.id, user.id, v ? v.id : null, p.category, affects,
      str(p.description, 1000, 'Açıklama'), photo, p.lat ?? null, p.lng ?? null, start.toISOString(), nowIso());
    const id = Number(r.lastInsertRowid);
    hr.notify(hr.managers(), `Aksaklık #${id}: ${field.INCIDENT_CATS[p.category]}`, `${user.name} · ${v ? v.code : 'araç yok'}${affects ? ' · YAYIN DURDU' : ''} · ${String(p.description).slice(0, 80)}`, affects ? 'danger' : 'warning');
    audit(user.id, 'incident_open', 'incident', id, { category: p.category, affects }, ctx.ip);
    return db.get().prepare('SELECT * FROM incidents WHERE id = ?').get(id);
  },
  incident_close(user, p, ctx) {
    const i = db.get().prepare('SELECT * FROM incidents WHERE id = ? AND user_id = ?').get(p.incident_id, user.id);
    if (!i) throw new HttpError(404, 'Aksaklık kaydı bulunamadı.');
    if (i.status === 'closed') return i;
    const at = p.at ? shifts.resolveTime(p.at).iso : nowIso();
    if (at < i.started_at) throw new HttpError(400, 'Bitiş zamanı başlangıçtan önce olamaz.');
    db.get().prepare("UPDATE incidents SET status = 'closed', ended_at = ?, resolution = ?, closed_by = ? WHERE id = ?").run(at, str(p.resolution, 500, 'Not', false), user.id, i.id);
    hr.notify(hr.managers(), `Aksaklık #${i.id} giderildi`, `${user.name}: ${field.INCIDENT_CATS[i.category]} · ${field.incidentDurationMin({ ...i, ended_at: at })} dk`, 'success');
    audit(user.id, 'incident_close', 'incident', i.id, null, ctx.ip);
    return db.get().prepare('SELECT * FROM incidents WHERE id = ?').get(i.id);
  },
  sos(user, p, ctx) {
    if (p.client_id) {
      const dup = db.get().prepare('SELECT * FROM sos_alerts WHERE client_id = ?').get(p.client_id);
      if (dup) return dup;
    }
    const r = db.get().prepare('INSERT INTO sos_alerts(client_id, user_id, lat, lng, note, created_at) VALUES (?,?,?,?,?,?)')
      .run(p.client_id || null, user.id, p.lat ?? null, p.lng ?? null, str(p.note, 300, 'Not', false), p.at ? shifts.resolveTime(p.at).iso : nowIso());
    const id = Number(r.lastInsertRowid);
    hr.notify(hr.managers(), '🚨 ACİL DURUM', `${user.name} (${user.staff_no}) yardım çağrısı gönderdi.`, 'danger');
    audit(user.id, 'sos', 'sos', id, { lat: p.lat, lng: p.lng }, ctx.ip);
    return db.get().prepare('SELECT * FROM sos_alerts WHERE id = ?').get(id);
  }
};

function run(type, user, payload = {}, ctx = {}) {
  const fn = OPS[type];
  if (!fn) throw new HttpError(400, `Bilinmeyen işlem: ${type}`);
  if (user.role !== 'staff') throw new HttpError(403, 'Saha işlemleri yalnızca personel hesaplarıyla yapılır.');
  return fn(user, payload, ctx);
}

// Çevrimdışı kuyruk senkronizasyonu: her işlemin benzersiz op_id'si vardır;
// aynı işlem ikinci kez gelirse yeniden uygulanmaz, ilk sonucu döner.
function sync(user, ops, ctx) {
  const results = [];
  const sorted = [...ops].sort((a, b) => String(a.payload?.at || '').localeCompare(String(b.payload?.at || '')));
  for (const op of sorted) {
    if (!op || typeof op.op_id !== 'string' || op.op_id.length > 80) { results.push({ op_id: op?.op_id, ok: false, error: 'Geçersiz işlem' }); continue; }
    const done = db.get().prepare('SELECT * FROM sync_ops WHERE op_id = ? AND user_id = ?').get(op.op_id, user.id);
    if (done) { results.push({ op_id: op.op_id, ok: true, duplicate: true, result: JSON.parse(done.result || 'null') }); continue; }
    try {
      const payload = { ...(op.payload || {}), client_id: op.op_id };
      const res = run(op.type, user, payload, { ...ctx, offline: true });
      const slim = res && typeof res === 'object' ? { id: res.id ?? null } : null;
      db.get().prepare('INSERT INTO sync_ops(op_id, user_id, type, result, processed_at) VALUES (?,?,?,?,?)').run(op.op_id, user.id, op.type, JSON.stringify(slim), nowIso());
      results.push({ op_id: op.op_id, ok: true, result: slim });
    } catch (e) {
      // 4xx hatalar kalıcıdır (istemci kuyruktan çıkarır ve kullanıcıya gösterir).
      results.push({ op_id: op.op_id, ok: false, status: e.status || 500, error: e.message, permanent: (e.status || 500) < 500 });
    }
  }
  if (ops.length) audit(user.id, 'offline_sync', 'sync', null, { count: ops.length, failed: results.filter(r => !r.ok).length }, ctx.ip);
  return results;
}

module.exports = { run, sync, savePhoto, UPLOAD_DIR, OPS };
