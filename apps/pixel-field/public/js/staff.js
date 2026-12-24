// PERSONEL MOBİL UYGULAMASI (mobil öncelikli)
import {
  api, esc, icon, fmt, badge, srcBadge, LABEL, toast, modal, confirmDialog, formValues, on, navigate,
  toggleTheme, themeIcon, brand, compressImage, getPosition, todayLocal, addDays, ApiError, download
} from './core.js';
import { createMap, zoneLayer, routeLayer, meMarker } from './map.js';

export function mount(root, user, { logout }) {
  const S = {
    user, dash: loadCache(), queue: 0, online: navigator.onLine, timers: [], watchId: null, lastSent: 0,
    lastSentPos: null, speed: 0, lockShown: false, view: null, map: null, viewTimers: []
  };

  root.innerHTML = `<div class="m-app">
    <div id="netbar"></div>
    <header class="m-top">
      <a href="/personel" data-link style="color:var(--text)">${brand()}</a>
      <span class="grow"></span>
      <button class="btn ghost icon-btn" id="theme" aria-label="Temayı değiştir">${themeIcon()}</button>
      <a class="btn ghost icon-btn" href="/personel/mesajlar" data-link aria-label="Mesajlar" style="position:relative">${icon('message-circle')}<span class="top-count hidden" id="cMsg"></span></a>
      <a class="btn ghost icon-btn" href="/personel/bildirimler" data-link aria-label="Bildirimler" style="position:relative">${icon('bell')}<span class="top-count hidden" id="cNot"></span></a>
    </header>
    <main class="m-main" id="view"></main>
    <nav class="m-nav" aria-label="Ana menü">
      <button data-go="/personel">${icon('house')}<span>Ana Sayfa</span></button>
      <button data-go="/personel/gorevler">${icon('list-checks')}<span>Görevler</span></button>
      <button class="plus" id="plus" aria-label="Yeni kayıt"><span class="bg">${icon('plus')}</span><span style="margin-top:30px">Kayıt</span></button>
      <button data-go="/personel/hakedis">${icon('wallet')}<span>Hak Ediş</span></button>
      <button data-go="/personel/menu">${icon('menu')}<span>Menü</span></button>
    </nav>
    <button class="sos-fab" id="sos" aria-label="Acil durum yardım çağrısı">${icon('siren')}</button>
  </div>`;
  const view = root.querySelector('#view');
  root.querySelector('#theme').onclick = e => { toggleTheme(); e.currentTarget.innerHTML = themeIcon(); S.map?.invalidateSize(); };
  on(root, 'click', '[data-go]', (e, b) => navigate(b.dataset.go));
  root.querySelector('#plus').onclick = () => actionSheet();
  root.querySelector('#sos').onclick = () => sos();

  // ---------- Bağlantı ve çevrimdışı kuyruk ----------
  function cacheKey() { return `pxf-dash-${user.id}`; }
  function loadCache() { try { return JSON.parse(localStorage.getItem(`pxf-dash-${user.id}`)); } catch { return null; } }
  function saveCache() { try { localStorage.setItem(cacheKey(), JSON.stringify(S.dash)); } catch { /* kota */ } }

  async function refreshQueue() {
    try { S.queue = await window.PXQueue.count(user.id); } catch { S.queue = 0; }
    renderNetbar();
  }
  function renderNetbar() {
    const nb = root.querySelector('#netbar');
    if (!S.online) nb.innerHTML = `<div class="netbar">${icon('wifi-off', 'ic-sm')} Çevrimdışısınız. Kayıtlar cihazda saklanıyor${S.queue ? ` (${S.queue} bekleyen işlem)` : ''}; bağlantı gelince otomatik gönderilecek.</div>`;
    else if (S.queue) nb.innerHTML = `<div class="netbar sync">${icon('refresh-cw', 'ic-sm')} ${S.queue} işlem senkronize ediliyor… <button class="btn sm ghost" id="syncNow">Şimdi gönder</button></div>`;
    else nb.innerHTML = '';
    nb.querySelector('#syncNow')?.addEventListener('click', () => flush(true));
  }
  let flushing = false;
  async function flush(manual = false) {
    if (flushing || !navigator.onLine) return;
    flushing = true;
    try {
      const r = await window.PXQueue.flush(user.id);
      if (r.sent) toast(`${r.sent} çevrimdışı kayıt sunucuya gönderildi.`, 'ok');
      r.failed.filter(f => f.permanent).forEach(f => toast(`Gönderilemeyen kayıt (${f.op?.type}): ${f.error}`, 'err'));
      if (r.sent) await loadDash();
    } catch (e) { if (manual) toast('Senkronizasyon başarısız, tekrar denenecek.', 'warn'); }
    finally { flushing = false; refreshQueue(); }
  }
  const onOnline = () => { S.online = true; renderNetbar(); flush(); };
  const onOffline = () => { S.online = false; renderNetbar(); };
  window.addEventListener('online', onOnline);
  window.addEventListener('offline', onOffline);
  const onSwMsg = e => { if (e.data?.type === 'synced') { refreshQueue(); loadDash(); } };
  navigator.serviceWorker?.addEventListener('message', onSwMsg);

  // İşlem gönderimi: çevrimiçiyse doğrudan, değilse (veya ağ hatasında) kuyruğa.
  async function op(type, payload = {}, { offlineOk = true } = {}) {
    const at = new Date().toISOString();
    if (navigator.onLine) {
      try { return { ok: true, data: await api.post(`/api/me/ops/${type}`, payload) }; }
      catch (e) { if (!(e instanceof ApiError && e.status === 0)) throw e; }
    }
    if (!offlineOk) throw new Error('Bu işlem için internet bağlantısı gerekli.');
    await window.PXQueue.add(type, { ...payload, at }, user.id);
    try { const reg = await navigator.serviceWorker?.ready; await reg?.sync?.register('pxf-sync'); } catch { /* Background Sync desteklenmiyor: kuyruk 'online' olayıyla gönderilir */ }
    await refreshQueue();
    applyOptimistic(type, at, payload);
    return { ok: true, queued: true };
  }
  function applyOptimistic(type, at, payload = {}) {
    if (!S.dash) return;
    if (type === 'shift_start') S.dash.shift = { id: 'pending', start_at: at, breaks: [], on_break: false, location_source: 'none', pending: true };
    if (type === 'shift_end') S.dash.shift = null;
    if (type === 'break_start' && S.dash.shift) { S.dash.shift.breaks.push({ start_at: at, end_at: null }); S.dash.shift.on_break = true; }
    if (type === 'break_end' && S.dash.shift) { const b = S.dash.shift.breaks.find(x => !x.end_at); if (b) b.end_at = at; S.dash.shift.on_break = false; }
    if (type === 'screen_check' && S.dash.check) S.dash.check = { ...S.dash.check, due: false, pending: true };
    if (type === 'incident_open') S.dash.open_incidents = [...(S.dash.open_incidents || []), { id: null, pending: true, category: payload.category, affects_broadcast: payload.affects_broadcast ? 1 : 0, started_at: at }];
    if (type === 'incident_close') S.dash.open_incidents = (S.dash.open_incidents || []).filter(i => i.id !== payload.incident_id);
    saveCache();
  }

  async function loadDash() {
    try {
      S.dash = await api.get('/api/me/dashboard');
      saveCache();
    } catch (e) {
      if (!S.dash) throw e;
    }
    updateCounts();
    syncTracking();
    checkDriveLock();
    return S.dash;
  }
  function updateCounts() {
    const u = S.dash?.unread || {};
    const set = (id, n) => { const el = root.querySelector(id); el.textContent = n; el.classList.toggle('hidden', !n); };
    set('#cMsg', u.messages || 0); set('#cNot', u.notifications || 0);
  }

  // ---------- Konum takibi (yalnızca aktif mesai, molada değil) ----------
  function syncTracking() {
    const s = S.dash?.shift;
    const shouldTrack = s && !s.on_break && s.location_source !== 'simulation' && s.id !== 'pending';
    if (shouldTrack && S.watchId == null && navigator.geolocation) {
      S.watchId = navigator.geolocation.watchPosition(onPos, () => { /* izin yoksa sessiz */ }, { enableHighAccuracy: true, maximumAge: 10000, timeout: 30000 });
    } else if (!shouldTrack && S.watchId != null) {
      navigator.geolocation.clearWatch(S.watchId); S.watchId = null;
    }
  }
  async function onPos(p) {
    S.speed = p.coords.speed != null ? p.coords.speed * 3.6 : S.speed;
    checkDriveLock();
    const now = Date.now();
    const interval = (S.dash?.config?.location_interval_s || 30) * 1000;
    if (now - S.lastSent < interval) return;
    S.lastSent = now;
    try {
      await op('location', { lat: p.coords.latitude, lng: p.coords.longitude, accuracy: p.coords.accuracy, speed_kmh: p.coords.speed != null ? p.coords.speed * 3.6 : null, source: 'gps' });
    } catch (e) { if (e.code === 'no_shift') loadDash(); }
  }

  // Motosiklet hareket kilidi: hız eşiğin üzerindeyken manuel etkileşim engellenir (SOS hariç).
  function checkDriveLock() {
    const d = S.dash;
    if (!d || user.unit_type !== 'moto' || !d.shift || d.shift.on_break) return showLock(false);
    const sp = d.shift.location_source === 'simulation' ? (d.last_location?.speed_kmh || 0) : S.speed;
    showLock(sp > (d.config?.moto_motion_lock_kmh || 8), sp);
  }
  function showLock(show, sp = 0) {
    let el = document.getElementById('drivelock');
    if (!show) { el?.remove(); return; }
    if (!el) {
      el = document.createElement('div');
      el.id = 'drivelock'; el.className = 'drive-lock'; el.setAttribute('role', 'alertdialog'); el.setAttribute('aria-label', 'Sürüş modu');
      document.body.appendChild(el);
    }
    el.innerHTML = `${icon('bike', 'ic-lg')}<div class="speed">${Math.round(sp)} <span style="font-size:22px">km/sa</span></div>
      <h2 style="margin:0">Sürüş modu</h2>
      <p style="max-width:340px;color:#bbb;margin:0">Güvenliğiniz için uygulama hareket hâlindeyken kilitlidir. Güvenli bir yerde durduğunuzda ekran otomatik açılır.</p>
      <button class="btn danger lg" id="lockSos">${icon('siren')} ACİL DURUM</button>
      <p class="tiny" style="color:#777">Araç durduğunda kilit otomatik kalkar. Acil durum butonu her zaman kullanılabilir.</p>`;
    el.querySelector('#lockSos').onclick = () => sos();
  }

  // ---------- Ortak eylemler ----------
  async function sos() {
    const ok = await confirmDialog('Acil durum yardım çağrısı', 'Yöneticilere konumunuzla birlikte <b>acil yardım</b> bildirimi gönderilecek. Hayati tehlike varsa ayrıca <b>112</b>’yi arayın.', 'Yardım çağır', 'danger');
    if (!ok) return;
    let pos = {};
    try { pos = await getPosition(6000); } catch { /* konumsuz gönder */ }
    try {
      const r = await op('sos', { lat: pos.lat, lng: pos.lng });
      toast(r.queued ? 'Çevrimdışı: çağrı kuyruğa alındı. Mümkünse 112 / yöneticinizi telefonla arayın.' : 'Yardım çağrınız iletildi. Güvenli bir yerde bekleyin.', r.queued ? 'warn' : 'ok');
      loadDash().then(() => S.view === 'home' && renderHome());
    } catch (e) { toast(e.message, 'err'); }
  }

  function actionSheet() {
    const s = S.dash?.shift;
    const m = modal({
      title: 'Yeni kayıt',
      body: `<div class="choice-grid">
        <button class="choice" data-a="report">${icon('camera', 'ic-lg')}Saha raporu</button>
        <button class="choice" data-a="battery">${icon('battery-charging', 'ic-lg')}Batarya değişimi</button>
        <button class="choice" data-a="check">${icon('clipboard-check', 'ic-lg')}Ekran kontrolü</button>
        <button class="choice" data-a="incident">${icon('octagon-alert', 'ic-lg')}Aksaklık bildir</button>
        <button class="choice" data-a="fault">${icon('triangle-alert', 'ic-lg')}Arıza bildir</button>
        <button class="choice" data-a="leave">${icon('calendar-days', 'ic-lg')}İzin talebi</button>
        ${s ? `<button class="choice" data-a="break">${icon('coffee', 'ic-lg')}${s.on_break ? 'Molayı bitir' : 'Mola başlat'}</button>` : ''}
        <button class="choice" data-a="msg">${icon('message-circle', 'ic-lg')}Yöneticiye yaz</button>
      </div>`
    });
    on(m.el, 'click', '[data-a]', (e, b) => {
      m.close();
      ({ report: () => reportForm(), battery: () => batteryForm(), fault: () => faultForm(), leave: () => leaveForm(), check: () => checkForm(), incident: () => incidentForm(),
        break: () => toggleBreak(), msg: () => navigate('/personel/mesajlar') })[b.dataset.a]();
    });
  }

  function photoField() {
    return `<div class="field"><label>Fotoğraf (isteğe bağlı)</label>
      <input class="input" type="file" accept="image/*" capture="environment" data-photo>
      <img class="photo-prev hidden" alt="Fotoğraf önizleme" data-prev></div>`;
  }
  function bindPhoto(body) {
    const inp = body.querySelector('[data-photo]');
    inp.onchange = async () => {
      try {
        body._photo = await compressImage(inp.files[0]);
        const p = body.querySelector('[data-prev]'); p.src = body._photo; p.classList.remove('hidden');
      } catch (e) { toast(e.message, 'err'); inp.value = ''; }
    };
  }
  async function quickPos() { try { return await getPosition(5000); } catch { return {}; } }

  function reportForm(taskId = null) {
    const tasks = (S.dash?.tasks || []).filter(t => t.status !== 'done');
    modal({
      title: 'Fotoğraflı saha raporu',
      body: `<div class="field"><label>İlgili görev</label><select class="input" name="task_id"><option value="">— Görevden bağımsız —</option>
        ${tasks.map(t => `<option value="${t.id}" ${t.id === taskId ? 'selected' : ''}>${esc(t.title)} · ${fmt.date(t.due_date)}</option>`).join('')}</select></div>
        <div class="field"><label>Rapor</label><textarea class="input" name="note" required maxlength="2000" placeholder="Gözlem, yoğunluk, ekran görünürlüğü…"></textarea></div>
        ${photoField()}`,
      onOpen: bindPhoto,
      actions: [{ label: 'Vazgeç' }, {
        label: `${icon('send')} Gönder`, kind: 'primary', async onClick(body) {
          const v = formValues(body);
          if (!v.note.trim()) throw new Error('Rapor metni zorunludur.');
          const pos = await quickPos();
          const r = await op('field_report', { task_id: v.task_id ? Number(v.task_id) : null, note: v.note, photo: body._photo || null, lat: pos.lat, lng: pos.lng });
          toast(r.queued ? 'Rapor cihazda saklandı, bağlantı gelince gönderilecek.' : 'Saha raporu gönderildi.', r.queued ? 'warn' : 'ok');
        }
      }]
    });
  }

  function batteryForm() {
    const v = S.dash?.vehicle;
    if (!v) return toast('Size atanmış bir araç yok. Yöneticinize başvurun.', 'warn');
    const bat = S.dash.devices?.find(d => d.kind === 'battery');
    modal({
      title: 'Batarya değişim kaydı',
      body: `<p class="muted small" style="margin-top:0">${esc(v.label)} · <span class="mono">${esc(v.code)}</span></p>
        <div class="field"><label>Çıkarılan bataryanın seviyesi (%)</label><input class="input" type="number" inputmode="numeric" min="0" max="100" name="old_level_pct" value="${bat?.battery_pct != null ? Math.round(bat.battery_pct) : ''}"></div>
        <div class="field"><label>Takılan batarya kodu</label><input class="input" name="battery_code" maxlength="40" placeholder="BT-W123"></div>
        <div class="field"><label>Not</label><input class="input" name="note" maxlength="500"></div>`,
      actions: [{ label: 'Vazgeç' }, {
        label: `${icon('check')} Kaydet`, kind: 'primary', async onClick(body) {
          const f = formValues(body);
          const r = await op('battery_swap', { old_level_pct: f.old_level_pct === '' ? null : Number(f.old_level_pct), battery_code: f.battery_code, note: f.note });
          toast(r.queued ? 'Batarya kaydı çevrimdışı saklandı.' : 'Batarya değişimi kaydedildi.', r.queued ? 'warn' : 'ok');
          loadDash().then(() => S.view === 'home' && renderHome());
        }
      }]
    });
  }

  function faultForm() {
    const cats = [['screen', 'monitor', 'Ekran'], ['player', 'cpu', 'Oynatıcı'], ['battery', 'battery-low', 'Batarya'], ['vehicle', user.unit_type === 'moto' ? 'bike' : 'footprints', 'Araç/Ünite'], ['gps', 'navigation', 'GPS'], ['other', 'ellipsis', 'Diğer']];
    const sevs = [['low', 'Düşük'], ['medium', 'Orta'], ['high', 'Yüksek'], ['critical', 'Kritik']];
    modal({
      title: 'Ekran / cihaz arıza bildirimi',
      body: `<p class="muted small" style="margin-top:0">${S.dash?.vehicle ? `${esc(S.dash.vehicle.label)} · <span class="mono">${esc(S.dash.vehicle.code)}</span>` : 'Atanmış araç yok'}</p>
        <div class="field"><label>Arıza türü</label><div class="choice-grid">${cats.map(([k, ic, l]) => `<label class="choice" data-cat><input type="radio" name="category" value="${k}" class="sr-only">${icon(ic, 'ic-lg')}${l}</label>`).join('')}</div></div>
        <div class="field"><label>Önem derecesi</label><div class="seg" role="radiogroup">${sevs.map(([k, l]) => `<label><input type="radio" name="severity" value="${k}" class="sr-only"><button type="button" data-sev="${k}">${l}</button></label>`).join('')}</div></div>
        <div class="field"><label>Açıklama</label><textarea class="input" name="description" maxlength="2000" placeholder="Ne oldu? Ne zamandır devam ediyor?"></textarea></div>
        ${photoField()}`,
      onOpen(body) {
        bindPhoto(body);
        on(body, 'change', '[data-cat] input', () => body.querySelectorAll('[data-cat]').forEach(c => c.classList.toggle('on', c.querySelector('input').checked)));
        on(body, 'click', '[data-sev]', (e, b) => {
          body.querySelector(`input[name=severity][value=${b.dataset.sev}]`).checked = true;
          body.querySelectorAll('[data-sev]').forEach(x => x.classList.toggle('on', x === b));
        });
      },
      actions: [{ label: 'Vazgeç' }, {
        label: `${icon('send')} Bildir`, kind: 'primary', async onClick(body) {
          const f = formValues(body);
          if (!f.category) throw new Error('Arıza türünü seçin.');
          if (!f.severity) throw new Error('Önem derecesini seçin.');
          if (!f.description.trim()) throw new Error('Açıklama yazın.');
          const r = await op('fault', { ...f, photo: body._photo || null });
          toast(r.queued ? 'Arıza bildirimi çevrimdışı saklandı.' : `Arıza bildirimi #${r.data.id} oluşturuldu. Yönetim bilgilendirildi.`, r.queued ? 'warn' : 'ok');
        }
      }]
    });
  }

  // ---------- Saha kontrol: ekran kontrol listesi ve aksaklık ----------
  async function fieldMeta() {
    if (S.meta) return S.meta;
    const key = `pxf-meta-${user.id}`;
    try { S.meta = await api.get('/api/me/field/meta'); localStorage.setItem(key, JSON.stringify(S.meta)); }
    catch (e) { S.meta = JSON.parse(localStorage.getItem(key) || 'null'); if (!S.meta) throw e; }
    return S.meta;
  }

  async function checkForm() {
    const v = S.dash?.vehicle;
    if (!v) return toast('Size atanmış bir ekran yok. Yöneticinize başvurun.', 'warn');
    let meta;
    try { meta = await fieldMeta(); } catch (e) { return toast(e.message, 'err'); }
    const bat = S.dash.devices?.find(d => d.kind === 'battery');
    const due = S.dash.check;
    modal({
      title: 'Ekran kontrol listesi',
      body: `<p class="muted small" style="margin-top:0">${esc(v.label)} · <span class="mono">${esc(v.code)}</span>${due?.reason === 'shift_start' ? ' · <b>mesai başı kontrolü</b>' : ''}</p>
        <div class="row between mb"><span class="small">Her maddeyi işaretleyin.</span><button type="button" class="btn sm" data-allok>${icon('check', 'ic-sm')} Tümü tamam</button></div>
        <div class="chk">${meta.check_items.map(it => `<div class="chk-row" data-k="${it.key}"><span class="small">${esc(it.label)}</span>
          <div class="seg" role="radiogroup" aria-label="${esc(it.label)}"><button type="button" data-v="ok">Tamam</button><button type="button" data-v="fail">Sorun</button><button type="button" data-v="na" title="Uygulanamaz">Yok</button></div></div>`).join('')}</div>
        <div class="field mt"><label>Batarya seviyesi (%)</label><input class="input" type="number" inputmode="numeric" min="0" max="100" name="battery_pct" value="${bat?.battery_pct != null ? Math.round(bat.battery_pct) : ''}"></div>
        <div class="field"><label>Not <span class="muted tiny">(sorun varsa zorunlu, ya da fotoğraf ekleyin)</span></label><textarea class="input" name="note" maxlength="1000" placeholder="Ne gördünüz?"></textarea></div>
        ${photoField()}
        <p class="tiny muted">“Sorun” işaretlenen maddeler için yönetime otomatik arıza kaydı açılır. Ekran açılmıyor ya da içerik yanlışsa yayın kesintisi (aksaklık) da başlatılır.</p>`,
      onOpen(body) {
        bindPhoto(body);
        body._items = {};
        const set = (row, val) => { body._items[row.dataset.k] = val; row.classList.toggle('bad', val === 'fail'); row.querySelectorAll('[data-v]').forEach(b => { b.classList.toggle('on', b.dataset.v === val); b.setAttribute('aria-pressed', b.dataset.v === val); }); };
        on(body, 'click', '.chk-row [data-v]', (e, b) => set(b.closest('.chk-row'), b.dataset.v));
        body.querySelector('[data-allok]').onclick = () => body.querySelectorAll('.chk-row').forEach(r => { if (!body._items[r.dataset.k] || body._items[r.dataset.k] === 'na') set(r, 'ok'); });
      },
      actions: [{ label: 'Vazgeç' }, {
        label: `${icon('send')} Kaydet`, kind: 'primary', async onClick(body) {
          const missing = meta.check_items.filter(it => !body._items[it.key]);
          if (missing.length) throw new Error(`Yanıtlanmayan madde: ${missing[0].label}`);
          const f = formValues(body);
          const failed = meta.check_items.filter(it => body._items[it.key] === 'fail');
          if (failed.length && !f.note.trim() && !body._photo) throw new Error('Sorunlu madde var: kısa bir açıklama yazın veya fotoğraf ekleyin.');
          const pos = await quickPos();
          const r = await op('screen_check', { items: body._items, battery_pct: f.battery_pct === '' ? null : Number(f.battery_pct), note: f.note, photo: body._photo || null, lat: pos.lat, lng: pos.lng });
          toast(r.queued ? 'Kontrol cihazda saklandı, bağlantı gelince gönderilecek.' : failed.length ? `Kontrol kaydedildi. ${r.data.fault_id ? `Arıza #${r.data.fault_id} açıldı, ` : ''}yönetim bilgilendirildi.` : 'Ekran kontrolü kaydedildi. Her şey yolunda.', r.queued ? 'warn' : failed.length ? 'warn' : 'ok');
          loadDash().then(() => S.view === 'home' && renderHome()).catch(() => S.view === 'home' && renderHome());
        }
      }]
    });
  }

  async function incidentForm() {
    let meta;
    try { meta = await fieldMeta(); } catch (e) { return toast(e.message, 'err'); }
    const ics = { weather: 'cloud-rain', authority: 'shield-alert', route_blocked: 'construction', traffic: 'traffic-cone', vehicle: user.unit_type === 'moto' ? 'bike' : 'footprints', screen: 'monitor', content: 'circle-x', power: 'battery-low', health: 'heart-pulse', other: 'ellipsis' };
    modal({
      title: 'Aksaklık bildir',
      body: `<p class="muted small" style="margin-top:0">Seferi veya yayını etkileyen her durumu bildirin. Sorun geçince “Giderildi” ile kapatırsınız; süre otomatik hesaplanır.</p>
        <div class="field"><label>Ne oldu?</label><div class="choice-grid">${Object.entries(meta.incident_categories).map(([k, l]) => `<label class="choice" data-cat><input type="radio" name="category" value="${k}" class="sr-only">${icon(ics[k] || 'circle-alert', 'ic-lg')}${esc(l)}</label>`).join('')}</div></div>
        <div class="field"><label>Ekran yayını durdu mu?</label><div class="seg" role="radiogroup"><label><input type="radio" name="affects" value="1" class="sr-only"><button type="button" data-aff="1">Evet, yayın durdu</button></label><label><input type="radio" name="affects" value="0" class="sr-only"><button type="button" data-aff="0">Hayır, yayın sürüyor</button></label></div></div>
        <div class="field"><label>Ne zaman başladı?</label><select class="input" name="minutes_ago"><option value="0">Şimdi</option><option value="5">5 dk önce</option><option value="15">15 dk önce</option><option value="30">30 dk önce</option><option value="60">1 saat önce</option><option value="120">2 saat önce</option></select></div>
        <div class="field"><label>Açıklama</label><textarea class="input" name="description" maxlength="1000" placeholder="Kısaca yazın: nerede, ne oldu?"></textarea></div>
        ${photoField()}`,
      onOpen(body) {
        bindPhoto(body);
        on(body, 'change', '[data-cat] input', () => body.querySelectorAll('[data-cat]').forEach(c => c.classList.toggle('on', c.querySelector('input').checked)));
        on(body, 'click', '[data-aff]', (e, b) => { body.querySelector(`input[name=affects][value="${b.dataset.aff}"]`).checked = true; body.querySelectorAll('[data-aff]').forEach(x => x.classList.toggle('on', x === b)); });
      },
      actions: [{ label: 'Vazgeç' }, {
        label: `${icon('send')} Bildir`, kind: 'primary', async onClick(body) {
          const f = formValues(body);
          if (!f.category) throw new Error('Aksaklık türünü seçin.');
          if (f.affects == null) throw new Error('Yayının durup durmadığını seçin.');
          if (!f.description.trim()) throw new Error('Kısa bir açıklama yazın.');
          const pos = await quickPos();
          const r = await op('incident_open', { category: f.category, affects_broadcast: f.affects === '1', minutes_ago: Number(f.minutes_ago), description: f.description, photo: body._photo || null, lat: pos.lat, lng: pos.lng });
          toast(r.queued ? 'Aksaklık cihazda saklandı, bağlantı gelince gönderilecek.' : `Aksaklık #${r.data.id} bildirildi. Yönetim bilgilendirildi.`, 'warn');
          loadDash().then(() => S.view === 'home' && renderHome()).catch(() => S.view === 'home' && renderHome());
        }
      }]
    });
  }

  function closeIncident(id) {
    const i = (S.dash?.open_incidents || []).find(x => x.id === id);
    if (!i) return;
    modal({
      title: 'Aksaklık giderildi',
      body: `<p class="small" style="margin-top:0"><b>${esc(LABEL.incCat[i.category] || i.category)}</b> · ${fmt.ago(i.started_at)} başladı</p>
        <div class="field"><label>Nasıl çözüldü? (isteğe bağlı)</label><input class="input" name="resolution" maxlength="500" placeholder="Örn. yağmur dindi, rotaya dönüldü"></div>`,
      actions: [{ label: 'Vazgeç' }, {
        label: `${icon('check')} Giderildi`, kind: 'primary', async onClick(body) {
          const r = await op('incident_close', { incident_id: id, ...formValues(body) });
          toast(r.queued ? 'Kapatma cihazda saklandı.' : 'Aksaklık kapatıldı. Süre kaydedildi.', r.queued ? 'warn' : 'ok');
          loadDash().then(() => S.view === 'home' && renderHome()).catch(() => S.view === 'home' && renderHome());
        }
      }]
    });
  }

  function leaveForm() {
    const t = todayLocal();
    modal({
      title: 'İzin talebi',
      body: `<div class="field"><label>İzin türü</label><select class="input" name="type">${Object.entries(LABEL.leave).map(([k, l]) => `<option value="${k}">${l}</option>`).join('')}</select></div>
        <div class="grid g2"><div class="field"><label>Başlangıç</label><input class="input" type="date" name="start_date" value="${addDays(t, 1)}"></div>
        <div class="field"><label>Bitiş</label><input class="input" type="date" name="end_date" value="${addDays(t, 1)}"></div></div>
        <div class="field"><label>Gerekçe</label><textarea class="input" name="reason" maxlength="500"></textarea></div>
        <p class="tiny muted">Geçmiş tarihli talep yalnızca hastalık izni için açılabilir. Talebiniz yöneticinizin onayına gönderilir.</p>`,
      actions: [{ label: 'Vazgeç' }, {
        label: `${icon('send')} Talep oluştur`, kind: 'primary', async onClick(body) {
          const r = await op('leave_request', formValues(body));
          toast(r.queued ? 'İzin talebi çevrimdışı saklandı.' : 'İzin talebiniz yöneticinize iletildi.', r.queued ? 'warn' : 'ok');
          if (S.view === 'leaves') renderLeaves();
        }
      }]
    });
  }

  async function toggleBreak() {
    const s = S.dash?.shift;
    if (!s) return toast('Önce mesai başlatın.', 'warn');
    try {
      const r = await op(s.on_break ? 'break_end' : 'break_start');
      toast(s.on_break ? 'Mola bitti, iyi çalışmalar.' : 'Mola başladı. Mola süresince konum alınmaz.', r.queued ? 'warn' : 'ok');
      if (!r.queued) await loadDash();
      if (S.view === 'home') renderHome();
    } catch (e) { toast(e.message, 'err'); }
  }

  async function startShift() {
    const d = S.dash;
    const simOk = d?.config?.simulation_enabled;
    const m = modal({
      title: 'Mesaiyi başlat',
      body: `${d?.plan ? `<p style="margin-top:0">Planlı vardiya: <b>${d.plan.start_time}–${d.plan.end_time}</b>${d.zone ? ` · ${esc(d.zone.name)}` : ''}</p>` : '<p class="muted" style="margin-top:0">Bugün için planlı vardiyanız görünmüyor.</p>'}
        <div class="field"><label>Konum doğrulaması</label>
          <label class="check"><input type="radio" name="src" value="gps" checked> Cihaz GPS’i (önerilen)</label>
          ${simOk ? `<label class="check"><input type="radio" name="src" value="simulation"> Simülasyon konumu <span class="badge sim">DEMO</span></label>` : ''}
        </div>
        <div id="gpsInfo" class="small muted">Mesai başlangıcında konumunuz operasyon bölgesiyle karşılaştırılır. Konum yalnızca mesai süresince alınır.</div>`,
      actions: [{ label: 'Vazgeç' }, {
        label: `${icon('play')} Başlat`, kind: 'primary', async onClick(body) {
          const src = formValues(body).src;
          let payload = { source: 'none' };
          const info = body.querySelector('#gpsInfo');
          if (src === 'gps') {
            info.innerHTML = '<span class="row"><span class="spinner"></span> Konum alınıyor…</span>';
            try {
              const p = await getPosition(12000);
              payload = { lat: p.lat, lng: p.lng, accuracy: p.accuracy, source: 'gps' };
            } catch (e) {
              const goOn = await confirmDialog('Konum alınamadı', `${esc(e.message)} Konumsuz başlatırsanız bölge doğrulaması yapılmaz ve kayıt yöneticinize “konumsuz” olarak görünür.`, 'Konumsuz başlat', 'warn');
              if (!goOn) { info.textContent = 'İptal edildi.'; return false; }
            }
          } else {
            const z = d?.zone || { lat: 38.7205, lng: 35.4877 };
            payload = { lat: z.lat + (Math.random() - .5) * 0.002, lng: z.lng + (Math.random() - .5) * 0.002, accuracy: 10, source: 'simulation' };
          }
          const r = await op('shift_start', payload);
          if (r.queued) toast('Çevrimdışı: mesai başlangıcı cihazda kaydedildi (zaman damgası korunur).', 'warn');
          else {
            const s = r.data;
            toast(s.start_in_zone === 0 ? 'Mesai başladı — DİKKAT: operasyon bölgesi dışındasınız, yöneticiniz bilgilendirildi.' : s.late_minutes ? `Mesai başladı (${s.late_minutes} dk gecikme kaydedildi).` : 'Mesai başladı. İyi çalışmalar!', s.start_in_zone === 0 || s.late_minutes ? 'warn' : 'ok');
            await loadDash();
          }
          renderHome();
        }
      }]
    });
    return m;
  }

  async function endShift() {
    const ok = await confirmDialog('Mesaiyi bitir', 'Mesainiz sonlandırılacak ve konum takibi duracak. Devam eden görevler “atandı” durumuna döner.', 'Mesaiyi bitir', 'danger');
    if (!ok) return;
    const pos = S.dash?.shift?.location_source === 'gps' ? await quickPos() : {};
    try {
      const r = await op('shift_end', { lat: pos.lat, lng: pos.lng });
      toast(r.queued ? 'Mesai bitişi çevrimdışı kaydedildi.' : 'Mesai sona erdi. Teşekkürler!', r.queued ? 'warn' : 'ok');
      if (!r.queued) await loadDash();
      syncTracking(); checkDriveLock(); renderHome();
    } catch (e) { toast(e.message, 'err'); }
  }

  // ---------- Görünümler ----------
  function setView(name, html) {
    S.view = name;
    S.viewTimers.forEach(clearInterval); S.viewTimers = [];
    if (S.map) { S.map.remove(); S.map = null; }
    view.innerHTML = html;
    root.querySelectorAll('.m-nav [data-go]').forEach(b => b.classList.toggle('on', b.dataset.go === location.pathname || (b.dataset.go !== '/personel' && location.pathname.startsWith(b.dataset.go))));
    window.scrollTo(0, 0);
  }
  const loading = () => '<div class="loading"><div class="spinner"></div></div>';
  const header = (title, back = null) => `<div class="row">${back ? `<a class="btn ghost icon-btn" href="${back}" data-link aria-label="Geri">${icon('chevron-left')}</a>` : ''}<h1 style="margin:0;font-size:22px">${title}</h1></div>`;

  function workedMs(s) {
    if (!s) return 0;
    const now = Date.now();
    let ms = now - new Date(s.start_at);
    for (const b of s.breaks || []) ms -= (b.end_at ? new Date(b.end_at) : now) - new Date(b.start_at);
    return Math.max(0, ms);
  }

  function renderHome() {
    const d = S.dash;
    if (!d) { setView('home', loading()); return; }
    const s = d.shift;
    const openBreak = s?.breaks?.find(b => !b.end_at);
    const bat = d.devices?.find(x => x.kind === 'battery');
    const player = d.devices?.find(x => x.kind === 'player');
    const greet = (() => { const h = +new Intl.DateTimeFormat('tr-TR', { timeZone: 'Europe/Istanbul', hour: 'numeric', hourCycle: 'h23' }).format(new Date()); return h < 12 ? 'Günaydın' : h < 18 ? 'İyi günler' : 'İyi akşamlar'; })();
    setView('home', `
      <div><div class="muted small">${fmt.dateLong(d.today)}</div><h1 style="margin:2px 0 0;font-size:24px">${greet}, ${esc(user.name.split(' ')[0])}</h1>
        <div class="row small muted mt" style="margin-top:6px"><span class="badge blue">${LABEL.unit[user.unit_type]}</span><span class="mono">${esc(user.staff_no)}</span></div></div>
      ${d.open_sos ? `<div class="sos-banner">${icon('siren')} <div class="grow"><b>Acil durum çağrınız ${d.open_sos.status === 'acknowledged' ? 'yönetim tarafından alındı' : 'iletildi'}.</b><div class="small">${fmt.dt(d.open_sos.created_at)}</div></div></div>` : ''}
      <section class="card shift-card ${s ? 'glow' : ''}" aria-label="Mesai durumu">
        ${!s ? `
          <div class="row between"><b>Mesai başlamadı</b>${d.plan ? `<span class="badge">${d.plan.start_time}–${d.plan.end_time}</span>` : '<span class="badge gray">Plan yok</span>'}</div>
          <p class="muted small">${d.zone ? `${icon('map-pin', 'ic-sm')} ${esc(d.zone.name)}` : ''}</p>
          <button class="btn primary lg block" id="startShift">${icon('play')} Mesaiyi Başlat</button>
          <p class="tiny muted" style="margin-bottom:0">GPS doğrulamalı kayıt · Konum yalnızca mesai süresince alınır.</p>`
        : `
          <div class="row between"><span class="row small"><span class="dot ${openBreak ? 'st-on_break' : 'st-active'}"></span><b>${openBreak ? 'Moladasınız' : 'Mesai devam ediyor'}</b></span>
            <span class="row">${s.pending ? '<span class="badge amber">Senkron bekliyor</span>' : srcBadge(s.location_source)}</span></div>
          <div class="timer mt" id="timer" aria-live="off">${fmt.dur(workedMs(s))}</div>
          <div class="small muted">Başlangıç ${fmt.time(s.start_at)} · net çalışma${openBreak ? ` · mola <span id="btimer">${fmt.dur(Date.now() - new Date(openBreak.start_at))}</span>` : ''}</div>
          <div class="row wrap small" style="margin:10px 0 14px">
            ${s.start_in_zone === 1 ? `<span class="badge green">${icon('check', 'ic-sm')} Bölge doğrulandı</span>` : s.start_in_zone === 0 ? `<span class="badge red">${icon('triangle-alert', 'ic-sm')} Bölge dışı başlangıç</span>` : ''}
            ${s.late_minutes ? `<span class="badge amber">${s.late_minutes} dk gecikme</span>` : ''}
            ${s.created_offline ? '<span class="badge amber">Çevrimdışı oluşturuldu</span>' : ''}
          </div>
          <div class="grid g2">
            <button class="btn ${openBreak ? 'warn' : ''} lg" id="break">${icon('coffee')} ${openBreak ? 'Molayı bitir' : 'Mola'}</button>
            <button class="btn danger lg" id="endShift">${icon('circle-stop')} Bitir</button>
          </div>`}
      </section>

      ${(d.open_incidents || []).map(i => `<div class="inc-banner">${icon('octagon-alert', 'ic-lg')}<div class="grow"><b>Aksaklık devam ediyor: ${esc(LABEL.incCat[i.category] || i.category)}</b>
        <div class="small muted">${fmt.ago(i.started_at)} başladı${i.affects_broadcast ? ' · yayın durdu' : ''}</div></div>
        ${i.id ? `<button class="btn sm primary" data-closeinc="${i.id}">Giderildi</button>` : '<span class="badge amber">Senkron bekliyor</span>'}</div>`).join('')}
      ${s && d.check?.due ? `<section class="card due-card"><div class="row"><span style="color:var(--blue)">${icon('clipboard-check', 'ic-lg')}</span><div class="grow"><b>Ekran kontrolü bekliyor</b>
        <div class="small muted">${d.check.reason === 'shift_start' ? 'Sahaya çıkmadan önce ekranın kontrol listesini doldurun.' : `Son kontrol ${fmt.ago(d.check.last?.created_at)} yapıldı.`}</div></div></div>
        <button class="btn primary block mt" id="qCheck2">${icon('clipboard-check')} Kontrol listesini aç</button></section>` : ''}
      ${(d.timetable || []).length ? `<section class="card"><div class="card-title"><h3>Bugünkü sefer tarifem</h3><a href="/personel/harita" data-link class="small">Haritada</a></div>
        ${d.timetable.map(t => `<div class="slot ${t.state}"><span class="tm">${t.start_time}–${t.end_time}</span><div class="grow"><b class="small">${esc(t.route_name || 'Güzergâh tanımsız')}</b>${t.title ? `<div class="tiny muted">${esc(t.title)}</div>` : ''}</div>
          ${t.state === 'now' ? '<span class="badge blue">Şimdi</span>' : t.state === 'past' ? '<span class="badge gray">Bitti</span>' : '<span class="badge">Sırada</span>'}</div>`).join('')}</section>` : ''}

      <section class="card">
        <div class="card-title"><h3>Bugünkü görevler</h3><a href="/personel/gorevler" data-link class="small">Tümü</a></div>
        <div class="list">${d.tasks.filter(t => t.due_date <= d.today).slice(0, 4).map(taskItem).join('') || '<div class="empty">Bugün için açık görev yok.</div>'}</div>
      </section>

      <section class="card">
        <div class="card-title"><h3>${d.vehicle ? esc(d.vehicle.label) : 'Araç ataması yok'}</h3>${bat ? srcBadge(bat.source) : ''}</div>
        ${d.vehicle ? `<div class="grid g2">
          <div class="kpi"><span class="l">Batarya</span><span class="v">${bat?.battery_pct != null ? Math.round(bat.battery_pct) + '%' : '—'}</span>
            <div class="bar"><i style="width:${bat?.battery_pct || 0}%;background:${(bat?.battery_pct ?? 100) < 20 ? 'var(--red)' : 'var(--blue)'}"></i></div></div>
          <div class="kpi"><span class="l">Oynatıcı</span><span class="v" style="font-size:20px">${{ playing: 'Yayında', idle: 'Beklemede', error: 'Arıza', unknown: 'Veri yok' }[player?.status] || '—'}</span>
            <span class="tiny muted">Son veri: ${fmt.ago(player?.last_seen_at)}</span></div>
        </div>
        <div class="grid g2 mt"><button class="btn" id="qCheck">${icon('clipboard-check')} Ekran kontrolü</button><button class="btn" id="qInc">${icon('octagon-alert')} Aksaklık bildir</button>
          <button class="btn" id="qBat">${icon('battery-charging')} Batarya değişimi</button><button class="btn" id="qFault">${icon('triangle-alert')} Arıza bildir</button></div>` : '<p class="muted small">Yöneticiniz araç atadığında burada görünecek.</p>'}
      </section>

      <section class="grid g3" style="grid-template-columns:repeat(3,1fr)">
        <div class="card kpi"><span class="l">Bu ay</span><span class="v">${fmt.num(d.month.worked_hours)}</span><span class="tiny muted">saat</span></div>
        <div class="card kpi"><span class="l">F. mesai</span><span class="v">${fmt.num(d.month.overtime_hours)}</span><span class="tiny muted">saat</span></div>
        <div class="card kpi"><span class="l">Mesai</span><span class="v">${d.month.shift_count}</span><span class="tiny muted">gün</span></div>
      </section>

      ${d.announcements.length ? `<section class="card"><div class="card-title"><h3>Duyurular</h3><a href="/personel/duyurular" data-link class="small">Tümü</a></div>
        <div class="list">${d.announcements.slice(0, 2).map(a => `<div class="item"><span class="ico" style="color:var(--blue)">${icon('megaphone')}</span><div class="grow"><b>${esc(a.title)}</b><div class="small muted ellipsis">${esc(a.body)}</div></div></div>`).join('')}</div></section>` : ''}
      ${user.unit_type === 'moto' ? `<p class="tiny muted center">${icon('shield', 'ic-sm')} Sürüş sırasında uygulama kilitlenir. Tüm işlemleri güvenli şekilde durduktan sonra yapın.</p>` : ''}
    `);
    view.querySelector('#startShift')?.addEventListener('click', startShift);
    view.querySelector('#endShift')?.addEventListener('click', endShift);
    view.querySelector('#break')?.addEventListener('click', toggleBreak);
    view.querySelector('#qBat')?.addEventListener('click', batteryForm);
    view.querySelector('#qFault')?.addEventListener('click', faultForm);
    view.querySelector('#qCheck')?.addEventListener('click', checkForm);
    view.querySelector('#qCheck2')?.addEventListener('click', checkForm);
    view.querySelector('#qInc')?.addEventListener('click', incidentForm);
    view.querySelectorAll('[data-closeinc]').forEach(b => b.addEventListener('click', () => closeIncident(Number(b.dataset.closeinc))));
    if (s) S.viewTimers.push(setInterval(() => {
      const t = view.querySelector('#timer'); if (t) t.textContent = fmt.dur(workedMs(S.dash.shift));
      const bt = view.querySelector('#btimer'); const ob = S.dash.shift?.breaks?.find(b => !b.end_at);
      if (bt && ob) bt.textContent = fmt.dur(Date.now() - new Date(ob.start_at));
    }, 1000));
  }

  function taskItem(t) {
    return `<a class="item click task-card" href="/personel/gorev/${t.id}" data-link style="color:var(--text)">
      <span class="ico">${icon(t.route ? 'route' : 'clipboard-list')}</span>
      <div class="grow"><b>${esc(t.title)}</b><div class="small muted">${LABEL.period[t.period]} · ${fmt.date(t.due_date)}${t.route ? ` · ${esc(t.route.name)}` : ''}</div></div>
      ${t.status === 'assigned' && t.due_date < (S.dash?.today || todayLocal()) ? '<span class="badge red">Gecikmiş</span>' : badge('task', t.status)}</a>`;
  }

  async function renderTasks(scope = 'daily') {
    setView('tasks', `${header('Görevler')}
      <div class="seg" role="tablist">${[['daily', 'Günlük'], ['weekly', 'Haftalık'], ['monthly', 'Aylık'], ['history', 'Geçmiş']].map(([k, l]) => `<button data-scope="${k}" class="${k === scope ? 'on' : ''}" role="tab" aria-selected="${k === scope}">${l}</button>`).join('')}</div>
      <section class="card"><div class="list" id="tl">${loading()}</div></section>`);
    on(view, 'click', '[data-scope]', (e, b) => renderTasks(b.dataset.scope));
    try {
      const list = await api.get(`/api/me/tasks?scope=${scope}`);
      view.querySelector('#tl').innerHTML = list.map(taskItem).join('') || '<div class="empty">Bu kategoride görev yok.</div>';
    } catch (e) { view.querySelector('#tl').innerHTML = `<div class="empty">${esc(e.message)}</div>`; }
  }

  async function renderTask(id) {
    setView('task', loading());
    let t;
    try { t = (await api.get('/api/me/tasks?scope=all')).concat(await api.get('/api/me/tasks?scope=history')).find(x => x.id === id); }
    catch (e) { view.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return; }
    if (!t) { view.innerHTML = `${header('Görev', '/personel/gorevler')}<div class="empty">Görev bulunamadı.</div>`; return; }
    setView('task', `${header('Görev detayı', '/personel/gorevler')}
      <section class="card"><div class="row between"><h2 style="margin:0;font-size:18px">${esc(t.title)}</h2>${badge('task', t.status)}</div>
        <p class="muted small">${LABEL.period[t.period]} · Son tarih ${fmt.date(t.due_date)}</p>
        ${t.description ? `<p>${esc(t.description)}</p>` : ''}
        ${t.completed_at ? `<p class="small">${icon('circle-check', 'ic-sm')} ${fmt.dt(t.completed_at)} tamamlandı${t.completion_note ? ` · ${esc(t.completion_note)}` : ''}</p>` : ''}
      </section>
      ${t.route ? `<section class="card"><div class="card-title"><h3>${icon('route', 'ic-sm')} ${esc(t.route.name)}</h3><span class="badge">${t.route.points.length} nokta</span></div><div class="map" id="tmap"></div>
        <p class="tiny muted" style="margin-bottom:0">Yeşil: başlangıç · Kırmızı: bitiş. Mavi nokta: konumunuz (yalnızca mesai sırasında).</p></section>` : ''}
      <div class="grid g2">
        ${t.status === 'assigned' ? `<button class="btn primary lg" id="tStart">${icon('play')} Görevi başlat</button>` : ''}
        ${['assigned', 'in_progress'].includes(t.status) ? `<button class="btn ${t.status === 'in_progress' ? 'primary' : ''} lg" id="tDone">${icon('circle-check')} Tamamlandı</button>` : ''}
        <button class="btn lg" id="tReport">${icon('camera')} Saha raporu</button>
      </div>`);
    if (t.route) {
      S.map = createMap(view.querySelector('#tmap'));
      if (S.map) {
        const zone = S.dash?.zone;
        if (zone) zoneLayer([zone]).addTo(S.map);
        const rl = routeLayer(t.route.points).addTo(S.map);
        S.map.fitBounds(L.polyline(t.route.points).getBounds(), { padding: [30, 30] });
        if (S.dash?.shift && S.dash.shift.location_source === 'gps') getPosition(8000).then(p => { if (S.map) meMarker([p.lat, p.lng]).addTo(S.map); }).catch(() => {});
        void rl;
      }
    }
    view.querySelector('#tStart')?.addEventListener('click', async () => {
      try { const r = await op('task_start', { task_id: t.id }); toast(r.queued ? 'Çevrimdışı kaydedildi.' : 'Görev başladı.', r.queued ? 'warn' : 'ok'); loadDash(); renderTask(id); }
      catch (e) { toast(e.message, 'err'); }
    });
    view.querySelector('#tDone')?.addEventListener('click', () => modal({
      title: 'Görev tamamlandı bildirimi',
      body: `<p class="muted small" style="margin-top:0">${esc(t.title)}</p><div class="field"><label>Not (isteğe bağlı)</label><textarea class="input" name="note" maxlength="1000"></textarea></div>${photoField()}`,
      onOpen: bindPhoto,
      actions: [{ label: 'Vazgeç' }, {
        label: `${icon('check')} Tamamlandı`, kind: 'primary', async onClick(body) {
          const pos = await quickPos();
          const r = await op('task_complete', { task_id: t.id, note: formValues(body).note, photo: body._photo || null, lat: pos.lat, lng: pos.lng });
          toast(r.queued ? 'Tamamlama bildirimi çevrimdışı saklandı.' : 'Görev tamamlandı, yöneticiniz bilgilendirildi.', r.queued ? 'warn' : 'ok');
          await loadDash(); renderTask(id);
        }
      }]
    }));
    view.querySelector('#tReport').onclick = () => reportForm(t.id);
  }

  async function renderPayroll(period) {
    const months = Array.from({ length: 6 }, (_, i) => { const d = new Date(); d.setUTCDate(15); d.setUTCMonth(d.getUTCMonth() - i); return d.toISOString().slice(0, 7); });
    period = period || months[0];
    setView('payroll', `${header('Maaş, prim ve hak ediş')}
      <select class="input" id="per" aria-label="Dönem">${months.map(m => `<option value="${m}" ${m === period ? 'selected' : ''}>${fmt.month(m)}</option>`).join('')}</select>
      <div id="pay">${loading()}</div>`);
    view.querySelector('#per').onchange = e => renderPayroll(e.target.value);
    try {
      const p = await api.get(`/api/me/payroll?period=${period}`);
      const src = p.approved || p;
      view.querySelector('#pay').innerHTML = `
        <section class="card glow"><div class="row between"><span class="kpi"><span class="l">${p.approved ? 'Onaylı net hak ediş' : 'Tahmini net hak ediş'}</span><span class="v money">${fmt.money(src.net)}</span></span>
          ${p.approved ? `<span class="badge green">${icon('check', 'ic-sm')} Onaylandı</span>` : '<span class="badge amber">Dönem açık</span>'}</div>
          <p class="tiny muted" style="margin-bottom:0">${esc(p.note)}${p.approved ? ` Onay: ${fmt.dt(p.approved.approved_at)}` : ' Tutar dönem boyunca güncellenir.'}</p></section>
        <section class="card"><h3>Döküm</h3>${src.lines.map(l => `<div class="pay-line"><div><div>${esc(l.label)}</div><div class="tiny muted">${esc(l.detail || '')}</div></div><div class="money ${l.amount < 0 ? 'neg' : ''}">${fmt.money(l.amount)}</div></div>`).join('')}
          <div class="pay-line"><b>Brüt toplam</b><b class="money">${fmt.money(src.gross)}</b></div>
          <div class="pay-line"><b>Kesintiler</b><b class="money neg">-${fmt.money(src.deductions)}</b></div></section>
        <section class="grid g2">
          <div class="card kpi"><span class="l">Çalışma</span><span class="v">${fmt.num(p.stats.worked_hours)} sa</span></div>
          <div class="card kpi"><span class="l">Fazla mesai</span><span class="v">${fmt.num(p.stats.overtime_hours)} sa</span></div>
          <div class="card kpi"><span class="l">Tamamlanan görev</span><span class="v">${p.stats.tasks_done}</span></div>
          <div class="card kpi"><span class="l">Geç / devamsız</span><span class="v">${p.stats.late_count} / ${p.stats.absent_days}</span></div>
        </section>
        <section class="card"><h3>Avanslar</h3><div class="list">${p.advances.map(a => `<div class="item"><div class="grow">${fmt.month(a.period)}<div class="tiny muted">${esc(a.note || '')} · ${fmt.date(a.created_at)}</div></div><b class="money">${fmt.money(a.amount)}</b></div>`).join('') || '<div class="empty">Avans kaydı yok.</div>'}</div>
          <p class="tiny muted">Avans talebi için yöneticinize mesaj gönderebilirsiniz.</p></section>
        ${p.history.length ? `<section class="card"><h3>Onaylı dönemler</h3><div class="list">${p.history.map(h => `<div class="item click" data-per="${h.period}"><div class="grow">${fmt.month(h.period)}</div><b class="money">${fmt.money(h.net_amount)}</b>${icon('chevron-right', 'ic-sm')}</div>`).join('')}</div></section>` : ''}`;
      on(view, 'click', '[data-per]', (e, b) => renderPayroll(b.dataset.per));
    } catch (e) { view.querySelector('#pay').innerHTML = `<div class="empty">${esc(e.message)}</div>`; }
  }

  async function renderLeaves() {
    setView('leaves', `${header('İzinlerim', '/personel/menu')}<button class="btn primary block" id="newLeave">${icon('plus')} Yeni izin talebi</button><section class="card"><div class="list" id="ll">${loading()}</div></section>`);
    view.querySelector('#newLeave').onclick = leaveForm;
    try {
      const list = await api.get('/api/me/leaves');
      view.querySelector('#ll').innerHTML = list.map(l => `<div class="item"><div class="grow"><b>${LABEL.leave[l.type]}</b>
        <div class="small muted">${fmt.date(l.start_date)} – ${fmt.date(l.end_date)}${l.reason ? ` · ${esc(l.reason)}` : ''}</div>
        ${l.decision_note ? `<div class="small">Yönetici notu: ${esc(l.decision_note)}</div>` : ''}</div>
        <div class="col" style="align-items:flex-end">${badge('leaveSt', l.status)}${l.status === 'pending' ? `<button class="btn sm ghost" data-cancel="${l.id}">İptal et</button>` : ''}</div></div>`).join('') || '<div class="empty">İzin talebiniz yok.</div>';
      on(view, 'click', '[data-cancel]', async (e, b) => {
        if (!await confirmDialog('Talebi iptal et', 'Bu izin talebi iptal edilsin mi?', 'İptal et', 'danger')) return;
        try { await op('leave_cancel', { leave_id: Number(b.dataset.cancel) }, { offlineOk: false }); toast('Talep iptal edildi.', 'ok'); renderLeaves(); } catch (er) { toast(er.message, 'err'); }
      });
    } catch (e) { view.querySelector('#ll').innerHTML = `<div class="empty">${esc(e.message)}</div>`; }
  }

  async function renderAnnouncements() {
    setView('ann', `${header('Şirket duyuruları', '/personel/menu')}<div id="al">${loading()}</div>`);
    try {
      const list = await api.get('/api/me/announcements');
      view.querySelector('#al').innerHTML = list.map(a => `<article class="card"><div class="row between"><h3 style="margin:0">${esc(a.title)}</h3>${a.pinned ? '<span class="badge blue">Sabit</span>' : ''}</div>
        <p style="white-space:pre-line">${esc(a.body)}</p><div class="tiny muted">${esc(a.author || 'Yönetim')} · ${fmt.dt(a.created_at)}</div></article>`).join('') || '<div class="empty">Duyuru yok.</div>';
    } catch (e) { view.querySelector('#al').innerHTML = `<div class="empty">${esc(e.message)}</div>`; }
  }

  async function renderMessages() {
    setView('msg', `${header('Yöneticiyle mesajlaşma')}
      <section class="card"><div class="chat" id="chat">${loading()}</div></section>
      <form id="mf" class="row" style="position:sticky;bottom:calc(84px + var(--safe-b))"><input class="input grow" name="body" maxlength="2000" placeholder="Mesajınızı yazın…" aria-label="Mesaj" autocomplete="off"><button class="btn primary icon-btn" aria-label="Gönder">${icon('send')}</button></form>`);
    const load = async () => {
      try {
        const list = await api.get('/api/me/messages');
        const chat = view.querySelector('#chat');
        if (!chat) return;
        chat.innerHTML = list.map(m => `<div class="bubble ${m.sender_id === user.id ? 'me' : 'them'}">${esc(m.body)}<div class="meta">${m.sender_id === user.id ? 'Siz' : esc(m.sender_name)} · ${fmt.dt(m.created_at)}</div></div>`).join('') || '<div class="empty">Henüz mesaj yok. Yönetime buradan yazabilirsiniz.</div>';
        if (S.dash) { S.dash.unread.messages = 0; updateCounts(); }
      } catch { /* çevrimdışı */ }
    };
    await load();
    S.viewTimers.push(setInterval(load, 10000));
    view.querySelector('#mf').onsubmit = async e => {
      e.preventDefault();
      const body = e.target.body.value.trim();
      if (!body) return;
      try { const r = await op('message', { body }); e.target.reset(); if (r.queued) toast('Mesaj çevrimdışı saklandı.', 'warn'); load(); } catch (er) { toast(er.message, 'err'); }
    };
  }

  async function renderNotifications() {
    setView('not', `${header('Bildirimler')}<section class="card"><div class="list" id="nl">${loading()}</div></section>`);
    try {
      const list = await api.get('/api/me/notifications');
      const ic = { info: 'info', warning: 'triangle-alert', danger: 'siren', success: 'circle-check' };
      const col = { info: 'var(--blue)', warning: 'var(--amber)', danger: 'var(--red)', success: 'var(--green)' };
      view.querySelector('#nl').innerHTML = list.map(n => `<div class="item"><span style="color:${col[n.kind]}">${icon(ic[n.kind] || 'bell')}</span><div class="grow"><b>${esc(n.title)}</b>${n.read_at ? '' : ' <span class="badge blue">Yeni</span>'}<div class="small muted">${esc(n.body || '')}</div><div class="tiny muted">${fmt.ago(n.created_at)}</div></div></div>`).join('') || '<div class="empty">Bildirim yok.</div>';
      await api.post('/api/me/notifications/read');
      if (S.dash) { S.dash.unread.notifications = 0; updateCounts(); }
    } catch (e) { view.querySelector('#nl').innerHTML = `<div class="empty">${esc(e.message)}</div>`; }
  }

  async function renderShifts() {
    setView('shifts', `${header('Mesai kayıtlarım', '/personel/menu')}<div id="sh">${loading()}</div>`);
    try {
      const r = await api.get('/api/me/shifts');
      view.querySelector('#sh').innerHTML = `
        <section class="grid g3" style="grid-template-columns:repeat(3,1fr)">
          <div class="card kpi"><span class="l">30 gün</span><span class="v">${fmt.num(r.summary.worked_hours)}</span><span class="tiny muted">saat</span></div>
          <div class="card kpi"><span class="l">Mola</span><span class="v">${fmt.num(r.summary.break_hours)}</span><span class="tiny muted">saat</span></div>
          <div class="card kpi"><span class="l">F. mesai</span><span class="v">${fmt.num(r.summary.overtime_hours)}</span><span class="tiny muted">saat</span></div></section>
        ${r.upcoming_plans.length ? `<section class="card"><h3>Vardiya planım</h3><div class="list">${r.upcoming_plans.map(p => `<div class="item"><div class="grow">${fmt.dayShort(p.date)}</div><b>${p.start_time}–${p.end_time}</b></div>`).join('')}</div></section>` : ''}
        <section class="card"><h3>Geçmiş</h3><div class="list">${r.shifts.map(s => `<div class="item"><div class="grow"><b>${fmt.date(s.start_at)}</b> <span class="small muted">${fmt.time(s.start_at)}–${s.end_at ? fmt.time(s.end_at) : 'devam'}</span>
          <div class="row wrap tiny" style="margin-top:4px">${srcBadge(s.location_source)}${s.late_minutes ? `<span class="badge amber">${s.late_minutes} dk geç</span>` : ''}${s.start_in_zone === 0 ? '<span class="badge red">Bölge dışı</span>' : ''}${s.breaks.length ? `<span class="badge">${s.breaks.length} mola</span>` : ''}</div></div>
          <b>${fmt.hm(s.worked_ms)}</b></div>`).join('') || '<div class="empty">Kayıt yok.</div>'}</div></section>`;
    } catch (e) { view.querySelector('#sh').innerHTML = `<div class="empty">${esc(e.message)}</div>`; }
  }

  async function renderRecords() {
    setView('rec', `${header('Kayıtlarım', '/personel/menu')}<div id="rc">${loading()}</div>`);
    try {
      const r = await api.get('/api/me/records');
      const ph = p => p ? `<a href="/api/files/${esc(p)}" target="_blank" rel="noopener" class="badge blue">${icon('camera', 'ic-sm')} Fotoğraf</a>` : '';
      view.querySelector('#rc').innerHTML = `
        <section class="card"><h3>Arıza bildirimlerim</h3><div class="list">${r.faults.map(f => `<div class="item"><div class="grow"><b>#${f.id} ${LABEL.faultCat[f.category]}</b> ${badge('sev', f.severity)}<div class="small muted">${esc(f.description)}</div>
          <div class="tiny muted">${fmt.dt(f.created_at)} · ${esc(f.vehicle_code || '')}${f.resolution ? ` · Çözüm: ${esc(f.resolution)}` : ''}</div></div><div class="col" style="align-items:flex-end">${badge('faultSt', f.status)}${ph(f.photo)}</div></div>`).join('') || '<div class="empty">Kayıt yok.</div>'}</div></section>
        <section class="card"><h3>Ekran kontrollerim</h3><div class="list">${(r.screen_checks || []).slice(0, 15).map(c => `<div class="item"><div class="grow"><b>${fmt.dt(c.created_at)}</b> ${badge('checkKind', c.kind)}<div class="tiny muted">${esc(c.vehicle_code || '')}${c.battery_pct != null ? ` · batarya %${Math.round(c.battery_pct)}` : ''}${c.note ? ` · ${esc(c.note)}` : ''}</div></div>
          ${c.failed_count ? `<span class="badge red">${c.failed_count} sorun</span>` : '<span class="badge green">Tamam</span>'}</div>`).join('') || '<div class="empty">Kayıt yok.</div>'}</div></section>
        <section class="card"><h3>Aksaklıklarım</h3><div class="list">${(r.incidents || []).slice(0, 15).map(i => `<div class="item"><div class="grow"><b>#${i.id} ${esc(LABEL.incCat[i.category] || i.category)}</b>${i.affects_broadcast ? ' <span class="badge red">Yayın durdu</span>' : ''}<div class="small muted">${esc(i.description)}</div>
          <div class="tiny muted">${fmt.dt(i.started_at)} · ${i.duration_min} dk${i.resolution ? ` · ${esc(i.resolution)}` : ''}</div></div>${badge('incSt', i.status)}</div>`).join('') || '<div class="empty">Kayıt yok.</div>'}</div></section>
        <section class="card"><h3>Batarya değişimleri</h3><div class="list">${r.battery_swaps.slice(0, 15).map(b => `<div class="item"><div class="grow">${fmt.dt(b.created_at)}<div class="tiny muted">${esc(b.vehicle_code)} · ${esc(b.battery_code || '—')}</div></div><span class="badge">${b.old_level_pct != null ? Math.round(b.old_level_pct) + '%' : '—'}</span></div>`).join('') || '<div class="empty">Kayıt yok.</div>'}</div></section>
        <section class="card"><h3>Saha raporları</h3><div class="list">${r.field_reports.slice(0, 15).map(x => `<div class="item"><div class="grow">${esc(x.note)}<div class="tiny muted">${fmt.dt(x.created_at)}${x.task_title ? ` · ${esc(x.task_title)}` : ''}</div></div>${ph(x.photo)}</div>`).join('') || '<div class="empty">Kayıt yok.</div>'}</div></section>`;
    } catch (e) { view.querySelector('#rc').innerHTML = `<div class="empty">${esc(e.message)}</div>`; }
  }

  async function renderMap() {
    setView('map', `${header('Güzergâhım')}<div class="map tall" id="bigmap"></div><p class="tiny muted">Konumunuz yalnızca mesai sırasında ve bu ekranda size gösterilir.</p>`);
    S.map = createMap(view.querySelector('#bigmap'), { zoom: 14 });
    if (!S.map) return;
    const d = S.dash || await loadDash();
    if (d.zone) { zoneLayer([d.zone]).addTo(S.map); S.map.setView([d.zone.lat, d.zone.lng], 14); }
    const tt = (d.timetable || []).filter(x => x.route);
    const slot = tt.find(x => x.state === 'now') || tt.find(x => x.state === 'upcoming') || tt[tt.length - 1];
    const t = d.tasks.find(x => x.route && x.status === 'in_progress') || d.tasks.find(x => x.route);
    const pts = slot ? slot.route : t ? t.route.points : null;
    if (pts) { routeLayer(pts).addTo(S.map); S.map.fitBounds(L.polyline(pts).getBounds(), { padding: [30, 30] }); }
    if (slot) view.querySelector('#bigmap').insertAdjacentHTML('afterend', `<p class="small"><b>${esc(slot.route_name)}</b> · ${slot.start_time}–${slot.end_time} ${slot.state === 'now' ? '<span class="badge blue">Şimdi</span>' : ''}</p>`);
    if (d.shift?.location_source === 'gps') getPosition(8000).then(p => { if (S.map) meMarker([p.lat, p.lng]).addTo(S.map); }).catch(() => {});
  }

  function renderMenu() {
    const d = S.dash;
    setView('menu', `
      <section class="card"><div class="row"><div class="ico" style="width:52px;height:52px;border-radius:16px;background:var(--blue-soft);color:var(--blue);display:grid;place-items:center">${icon('user', 'ic-lg')}</div>
        <div class="grow"><b style="font-size:17px">${esc(user.name)}</b><div class="small muted">Personel no: <span class="mono">${esc(user.staff_no)}</span> · ${LABEL.unit[user.unit_type]}</div>
        <div class="small muted">${d?.vehicle ? esc(d.vehicle.label) : 'Araç yok'}${d?.zone ? ` · ${esc(d.zone.name)}` : ''}</div></div></div></section>
      <section class="card"><div class="list">
        ${[['/personel/harita', 'map', 'Güzergâhım'], ['/personel/mesai', 'clock', 'Mesai kayıtlarım ve vardiya planı'], ['/personel/izin', 'calendar-days', 'İzinlerim'], ['/personel/kayitlar', 'clipboard-list', 'Kontrol, aksaklık, arıza ve rapor kayıtlarım'],
          ['/personel/duyurular', 'megaphone', 'Şirket duyuruları'], ['/personel/mesajlar', 'message-circle', 'Yöneticiyle mesajlaşma']].map(([h, ic, l]) => `<a class="item click" href="${h}" data-link style="color:var(--text)">${icon(ic)}<span class="grow">${l}</span>${icon('chevron-right', 'ic-sm')}</a>`).join('')}
      </div></section>
      <section class="card"><div class="list">
        <button class="item click btn ghost" style="justify-content:flex-start;border-radius:0" id="mTheme">${themeIcon()}<span class="grow" style="text-align:left">Karanlık / aydınlık tema</span></button>
        <button class="item click btn ghost" style="justify-content:flex-start;border-radius:0" id="mPw">${icon('key-round')}<span class="grow" style="text-align:left">Parola değiştir</span></button>
        <button class="item click btn ghost" style="justify-content:flex-start;border-radius:0" id="mKvkk">${icon('shield')}<span class="grow" style="text-align:left">KVKK aydınlatma metni</span></button>
        <button class="item click btn ghost" style="justify-content:flex-start;border-radius:0" id="mData">${icon('download')}<span class="grow" style="text-align:left">Verilerimi indir (KVKK md. 11)</span></button>
        <button class="item click btn ghost" style="justify-content:flex-start;border-radius:0" id="mSync">${icon('refresh-cw')}<span class="grow" style="text-align:left">Çevrimdışı kuyruk: ${S.queue} işlem</span></button>
      </div></section>
      <button class="btn block lg" id="mOut">${icon('log-out')} Çıkış yap</button>
      <p class="tiny muted center">PiXeL FIELD · Görünürlük Gelecektir.</p>`);
    view.querySelector('#mTheme').onclick = () => { toggleTheme(); root.querySelector('#theme').innerHTML = themeIcon(); renderMenu(); };
    view.querySelector('#mPw').onclick = changePassword;
    view.querySelector('#mKvkk').onclick = () => kvkkModal(false);
    view.querySelector('#mData').onclick = () => download('/api/me/my-data', `pixel-field-verilerim-${user.staff_no}.json`).catch(e => toast(e.message, 'err'));
    view.querySelector('#mSync').onclick = () => flush(true);
    view.querySelector('#mOut').onclick = async () => {
      if (S.queue && !await confirmDialog('Gönderilmemiş kayıtlar var', `${S.queue} işlem henüz sunucuya gönderilmedi. Çıkış yaparsanız bu cihazda kalır ve tekrar giriş yaptığınızda gönderilir.`, 'Yine de çık', 'danger')) return;
      logout();
    };
  }

  function changePassword() {
    modal({
      title: 'Parola değiştir',
      body: `<div class="field"><label>Mevcut parola</label><input class="input" type="password" name="current" autocomplete="current-password"></div>
        <div class="field"><label>Yeni parola</label><input class="input" type="password" name="next" autocomplete="new-password"></div>
        <p class="tiny muted">En az 8 karakter; harf ve rakam içermeli. Diğer cihazlardaki oturumlar kapatılır.</p>`,
      actions: [{ label: 'Vazgeç' }, { label: 'Kaydet', kind: 'primary', async onClick(b) { await api.post('/api/auth/change-password', formValues(b)); toast('Parolanız değiştirildi.', 'ok'); } }]
    });
  }

  function kvkkModal(required) {
    const m = modal({
      title: 'Kişisel verilerin işlenmesi — aydınlatma',
      body: `<div class="small" style="line-height:1.6">
        <p><b>Veri sorumlusu:</b> PiXeL Digital Display Network.</p>
        <p><b>İşlenen veriler:</b> ad-soyad, personel no, telefon; mesai başlangıç/bitiş ve mola saatleri; <b>yalnızca aktif mesai süresince</b> konum (GPS) bilgisi; görev, saha raporu, fotoğraf, arıza ve batarya kayıtları; izin, avans ve hak ediş bilgileri.</p>
        <p><b>Amaç ve hukuki sebep:</b> iş sözleşmesinin ifası (KVKK 5/2-c), hukuki yükümlülük (5/2-ç), çalışan ve saha güvenliği ile operasyonun yürütülmesi için meşru menfaat (5/2-f).</p>
        <p><b>Sınırlar:</b> Mesai dışında ve molada konum alınmaz. Yöneticiler mesai dışındaki personelin konumunu göremez. Konum kayıtları saklama süresi sonunda (varsayılan <b>90 gün</b>), mesajlar 365 gün sonra otomatik silinir.</p>
        <p><b>Haklarınız (KVKK md. 11):</b> verilerinize erişim, düzeltme, silme ve itiraz. “Verilerimi indir” ile kayıtlarınızı alabilir, talepleriniz için yöneticinize başvurabilirsiniz.</p></div>`,
      actions: required ? [{ label: `${icon('check')} Okudum, anladım`, kind: 'primary', async onClick() { await api.post('/api/me/kvkk-ack'); user.kvkk_ack_at = new Date().toISOString(); } }] : [{ label: 'Kapat' }]
    });
    if (required) m.el.querySelector('[data-x]').remove();
    return m;
  }

  // ---------- Yönlendirme ----------
  async function render(path) {
    const p = path.replace(/\/+$/, '') || '/personel';
    const m = p.match(/^\/personel\/gorev\/(\d+)$/);
    if (p === '/personel') { if (!S.dash) setView('home', loading()); else renderHome(); loadDash().then(() => S.view === 'home' && renderHome()).catch(e => toast(e.message, 'err')); }
    else if (p === '/personel/gorevler') renderTasks();
    else if (m) renderTask(Number(m[1]));
    else if (p === '/personel/hakedis') renderPayroll();
    else if (p === '/personel/izin') renderLeaves();
    else if (p === '/personel/duyurular') renderAnnouncements();
    else if (p === '/personel/mesajlar') renderMessages();
    else if (p === '/personel/bildirimler') renderNotifications();
    else if (p === '/personel/mesai') renderShifts();
    else if (p === '/personel/kayitlar') renderRecords();
    else if (p === '/personel/harita') renderMap();
    else if (p === '/personel/menu') renderMenu();
    else navigate('/personel', true);
  }

  // Periyodik yenileme: gösterge, kilit ve sayaçlar
  S.timers.push(setInterval(() => { if (navigator.onLine) loadDash().then(() => { if (S.view === 'home' && !document.querySelector('.overlay')) renderHome(); }).catch(() => {}); }, 20000));
  S.timers.push(setInterval(() => flush(), 30000));
  refreshQueue().then(() => flush());
  if (!user.kvkk_ack_at) setTimeout(() => kvkkModal(true), 300);

  return {
    render,
    unmount() {
      S.timers.forEach(clearInterval); S.viewTimers.forEach(clearInterval);
      if (S.watchId != null) navigator.geolocation.clearWatch(S.watchId);
      document.getElementById('drivelock')?.remove();
      window.removeEventListener('online', onOnline); window.removeEventListener('offline', onOffline);
      navigator.serviceWorker?.removeEventListener('message', onSwMsg);
      if (S.map) S.map.remove();
      localStorage.removeItem(cacheKey());
    }
  };
}
