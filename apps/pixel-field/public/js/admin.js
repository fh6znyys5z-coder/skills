// YÖNETİCİ PANELİ (masaüstü ve tablet öncelikli)
import {
  api, esc, icon, fmt, badge, srcBadge, LABEL, toast, modal, confirmDialog, formValues, on, navigate,
  toggleTheme, themeIcon, brand, todayLocal, addDays, download
} from './core.js';
import { createMap, zoneLayer, routeLayer, personMarker, STATUS_COLOR } from './map.js';
import { fieldPages } from './admin-field.js';

const NAV = [
  ['Operasyon', [['/yonetim', 'layout-dashboard', 'Genel bakış'], ['/yonetim/harita', 'radar', 'Canlı saha haritası'], ['/yonetim/gorevler', 'list-checks', 'Görev ve güzergâh'], ['/yonetim/vardiya', 'calendar-clock', 'Vardiya planı']]],
  ['Saha kontrol', [['/yonetim/saha', 'clipboard-check', 'Saha durumu', 'incidents'], ['/yonetim/tarife', 'calendar-range', 'Sefer tarifesi'], ['/yonetim/kontrol', 'list-todo', 'Kontrol ve aksaklıklar']]],
  ['Personel', [['/yonetim/personel', 'users', 'Personel'], ['/yonetim/mesai', 'clock', 'Mesai ve devam'], ['/yonetim/performans', 'trending-up', 'Performans'], ['/yonetim/izinler', 'calendar-days', 'İzin onayları', 'leaves'], ['/yonetim/hakedis', 'banknote', 'Maaş ve prim']]],
  ['Saha ekipmanı', [['/yonetim/araclar', 'bike', 'Araç ve cihazlar'], ['/yonetim/ariza', 'wrench', 'Arıza ve bakım', 'faults']]],
  ['İletişim ve rapor', [['/yonetim/iletisim', 'megaphone', 'Duyuru ve mesajlar', 'messages'], ['/yonetim/raporlar', 'file-spreadsheet', 'Raporlar (Excel/PDF)']]],
  ['Sistem', [['/yonetim/denetim', 'scroll-text', 'İşlem geçmişi', null, 'admin'], ['/yonetim/ayarlar', 'settings', 'Ayarlar ve yedekleme']]]
];
const TITLES = Object.fromEntries(NAV.flatMap(g => g[1]).map(x => [x[0], x[2]]));

export function mount(root, user, { logout }) {
  const S = { timers: [], viewTimers: [], maps: [], cache: {} };
  const isAdmin = user.role === 'admin';
  root.innerHTML = `<div class="a-app">
    <aside class="a-side" id="side" aria-label="Yönetim menüsü">
      <a href="/yonetim" data-link style="color:var(--text)">${brand()}</a>
      ${NAV.map(([g, items]) => `<div class="grp">${g}</div>${items.filter(i => i[4] !== 'admin' || isAdmin).map(([h, ic, l, cnt]) => `<a href="${h}" data-link data-nav="${h}">${icon(ic)}<span>${l}</span>${cnt ? `<span class="n hidden" data-cnt="${cnt}"></span>` : ''}</a>`).join('')}`).join('')}
      <span class="grow"></span>
      <div class="card" style="padding:12px;margin-top:16px"><div class="small"><b>${esc(user.name)}</b></div><div class="tiny muted">${LABEL.role[user.role]} · ${esc(user.staff_no)}</div>
        <div class="row mt" style="margin-top:10px"><button class="btn sm" id="theme" aria-label="Tema">${themeIcon()}</button><button class="btn sm grow" id="out">${icon('log-out', 'ic-sm')} Çıkış</button></div></div>
    </aside>
    <div class="a-main">
      <header class="a-top"><button class="btn ghost icon-btn only-mobile" id="menuBtn" aria-label="Menü">${icon('menu')}</button><h1 id="title"></h1><span class="grow"></span>
        <span id="sosTop"></span><span class="tiny muted" id="clock"></span></header>
      <div id="sosBar"></div>
      <main class="a-content" id="view"></main>
    </div></div>`;
  const view = root.querySelector('#view');
  const side = root.querySelector('#side');
  root.querySelector('#theme').onclick = e => { toggleTheme(); e.currentTarget.innerHTML = themeIcon(); };
  root.querySelector('#out').onclick = logout;
  root.querySelector('#menuBtn').onclick = () => side.classList.toggle('open');
  side.addEventListener('click', e => { if (e.target.closest('a')) side.classList.remove('open'); });
  const tick = () => { root.querySelector('#clock').textContent = new Intl.DateTimeFormat('tr-TR', { timeZone: 'Europe/Istanbul', weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }).format(new Date()) + ' · İstanbul'; };
  tick(); S.timers.push(setInterval(tick, 30000));

  // ---------- Global: rozet sayıları ve SOS ----------
  let lastSos = new Set();
  async function poll() {
    try {
      const o = await api.get('/api/admin/overview');
      S.cache.overview = o;
      const set = (k, n) => { const el = side.querySelector(`[data-cnt=${k}]`); if (el) { el.textContent = n; el.classList.toggle('hidden', !n); } };
      set('incidents', o.open_incidents || 0);
      set('leaves', o.pending_leaves); set('faults', o.open_faults); set('messages', o.unread_messages);
      const bar = root.querySelector('#sosBar');
      bar.innerHTML = o.open_sos.length ? `<div style="padding:12px 24px 0">${o.open_sos.map(s => `<div class="sos-banner mb">${icon('siren', 'ic-lg')}<div class="grow"><b>ACİL DURUM — ${esc(s.name)} (${esc(s.staff_no)})</b>
        <div class="small">${fmt.dt(s.created_at)} · ${s.lat ? `${s.lat.toFixed(5)}, ${s.lng.toFixed(5)}` : 'konum yok'} · ${s.status === 'acknowledged' ? 'İlgileniliyor' : 'Yanıt bekliyor'}</div></div>
        ${s.status === 'open' ? `<button class="btn" data-sos="${s.id}" data-act="ack">İlgileniyorum</button>` : ''}<button class="btn" data-sos="${s.id}" data-act="close">Kapat</button>
        <a class="btn" href="/yonetim/harita" data-link>Haritada gör</a></div>`).join('')}</div>` : '';
      const ids = new Set(o.open_sos.map(s => s.id));
      if ([...ids].some(i => !lastSos.has(i))) { toast('🚨 Yeni acil durum çağrısı!', 'err'); try { navigator.vibrate?.(400); } catch { /* yok */ } }
      lastSos = ids;
    } catch { /* oturum veya ağ */ }
  }
  on(root, 'click', '[data-sos]', async (e, b) => {
    try { await api.post(`/api/admin/sos/${b.dataset.sos}/${b.dataset.act}`); toast(b.dataset.act === 'ack' ? 'Personele “ilgileniliyor” bildirimi gönderildi.' : 'Acil durum kaydı kapatıldı.', 'ok'); poll(); } catch (er) { toast(er.message, 'err'); }
  });
  poll(); S.timers.push(setInterval(poll, 10000));

  // ---------- Yardımcılar ----------
  const loading = () => '<div class="loading"><div class="spinner"></div></div>';
  function setView(path, html) {
    S.viewTimers.forEach(clearInterval); S.viewTimers = [];
    S.maps.forEach(m => m.remove()); S.maps = [];
    root.querySelector('#title').textContent = TITLES[path] || 'PiXeL FIELD';
    side.querySelectorAll('[data-nav]').forEach(a => a.classList.toggle('on', a.dataset.nav === path));
    view.innerHTML = html;
  }
  const fail = (el, e) => { el.innerHTML = `<div class="empty">${icon('triangle-alert')} ${esc(e.message)}</div>`; };
  function table(cols, rows, { rowAttr, empty = 'Kayıt bulunamadı.' } = {}) {
    if (!rows.length) return `<div class="card empty">${empty}</div>`;
    return `<div class="table-wrap"><table class="t"><thead><tr>${cols.map(c => `<th class="${c.num ? 'num' : ''}" scope="col">${c.l}</th>`).join('')}</tr></thead>
      <tbody>${rows.map((r, i) => `<tr ${rowAttr ? rowAttr(r, i) : ''}>${cols.map(c => `<td class="${c.num ? 'num' : ''}">${c.f ? c.f(r) : esc(r[c.k] ?? '—')}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  }
  async function users(force) {
    if (!S.cache.users || force) S.cache.users = await api.get('/api/admin/users');
    return S.cache.users;
  }
  const staffOptions = (list, sel) => list.filter(u => u.role === 'staff' && u.active).map(u => `<option value="${u.id}" ${String(sel) === String(u.id) ? 'selected' : ''}>${esc(u.staff_no)} · ${esc(u.name)} (${u.unit_type === 'moto' ? 'Moto' : 'Walk'})</option>`).join('');
  let FP;
  const dateRange = (from, to) => `<label class="row small">Başlangıç <input class="input" type="date" name="from" value="${from}" style="width:auto"></label><label class="row small">Bitiş <input class="input" type="date" name="to" value="${to}" style="width:auto"></label>`;
  FP = fieldPages({ view, setView, S, table, loading, fail, isAdmin, dateRange, user });
  const statusDot = s => `<span class="row small" style="gap:6px"><span class="dot st-${s}"></span>${LABEL.status[s]}</span>`;

  // ---------- Genel bakış ----------
  async function renderOverview() {
    setView('/yonetim', loading());
    let o, live;
    try { [o, live] = await Promise.all([api.get('/api/admin/overview'), api.get('/api/admin/live')]); } catch (e) { return fail(view, e); }
    const c = o.counts;
    const tile = (st, n) => `<div class="card kpi"><span class="l row" style="gap:6px"><span class="dot st-${st}"></span>${LABEL.status[st]}</span><span class="v">${n || 0}</span></div>`;
    view.innerHTML = `
      <div class="grid" style="grid-template-columns:repeat(5,minmax(0,1fr))">${['active', 'on_task', 'on_break', 'no_signal', 'off_duty'].map(s => tile(s, c[s])).join('')}</div>
      <div class="grid g4">
        <div class="card kpi"><span class="l">Bugünkü görevler</span><span class="v">${o.tasks_today.done || 0}<span class="muted" style="font-size:18px"> / ${o.tasks_today.total || 0}</span></span>
          <div class="bar" title="Tamamlanma oranı"><i style="width:${o.tasks_today.total ? (o.tasks_today.done || 0) / o.tasks_today.total * 100 : 0}%"></i></div></div>
        <a class="card kpi" href="/yonetim/mesai" data-link style="color:var(--text)"><span class="l">Bugün geç / başlamadı</span><span class="v">${o.late_today} / ${o.absent_today}</span></a>
        <a class="card kpi" href="/yonetim/ariza" data-link style="color:var(--text)"><span class="l">Açık arıza</span><span class="v" style="color:${o.open_faults ? 'var(--red)' : 'inherit'}">${o.open_faults}</span></a>
        <a class="card kpi" href="/yonetim/izinler" data-link style="color:var(--text)"><span class="l">Bekleyen izin</span><span class="v">${o.pending_leaves}</span></a>
      </div>
      <div class="live-grid">
        <section class="card"><div class="card-title"><h3>Saha özeti</h3><a href="/yonetim/harita" data-link class="small">Canlı haritayı aç ${icon('chevron-right', 'ic-sm')}</a></div><div class="map" id="omap" style="height:380px"></div></section>
        <section class="card"><div class="card-title"><h3>Son arızalar</h3><a href="/yonetim/ariza" data-link class="small">Tümü</a></div>
          <div class="list">${o.recent_faults.map(f => `<div class="item"><div class="grow"><b>#${f.id} ${LABEL.faultCat[f.category]}</b> · <span class="mono small">${esc(f.vehicle_code || '—')}</span><div class="small muted ellipsis">${esc(f.description)}</div><div class="tiny muted">${esc(f.name)} · ${fmt.ago(f.created_at)}</div></div>${badge('faultSt', f.status)}</div>`).join('') || '<div class="empty">Arıza yok.</div>'}</div>
          <div class="row wrap mt"><span class="badge">${o.vehicles.total} araç</span><span class="badge green">${o.vehicles.active || 0} aktif</span><span class="badge amber">${o.vehicles.maintenance || 0} bakımda</span></div>
        </section>
      </div>
      ${live.simulation_enabled ? `<p class="tiny muted">${icon('info', 'ic-sm')} Bu sunucuda <b>simülasyon modu açık</b>. <span class="badge sim">SİMÜLASYON</span> etiketli konum ve telemetri verileri demo amaçlıdır; gerçek donanım verileri <span class="badge hw">GERÇEK</span> etiketiyle ayrı gösterilir ve raporlarda/primlerde ayrı tutulur.</p>` : ''}`;
    const m = createMap(view.querySelector('#omap'), { zoom: 12 });
    if (m) { S.maps.push(m); zoneLayer(live.zones).addTo(m); live.staff.filter(s => s.position).forEach(s => personMarker([s.position.lat, s.position.lng], { status: s.status, unit: s.unit_type, sos: s.sos, label: s.name }).bindTooltip(`${esc(s.name)} · ${s.status_label}`).addTo(m)); }
  }

  // ---------- Canlı harita ----------
  async function renderLive() {
    setView('/yonetim/harita', `<div class="toolbar"><div class="seg" id="fUnit">${[['all', 'Tümü'], ['walk', 'PiXeL Walk'], ['moto', 'PiXeL Moto']].map(([k, l], i) => `<button data-u="${k}" class="${i ? '' : 'on'}">${l}</button>`).join('')}</div>
      <div class="seg" id="fSt">${[['all', 'Tüm durumlar'], ['active', 'Aktif'], ['on_task', 'Görevde'], ['on_break', 'Molada'], ['no_signal', 'Çevrim dışı'], ['off_duty', 'Mesai dışı']].map(([k, l], i) => `<button data-s="${k}" class="${i ? '' : 'on'}">${l}</button>`).join('')}</div>
      <label class="check small"><input type="checkbox" id="trails" checked> İz göster</label><span class="grow"></span><span class="tiny muted" id="upd"></span></div>
      <div class="live-grid"><div class="map tall" id="lmap"></div><section class="card live-list"><div class="list" id="llist"></div></section></div>
      <p class="tiny muted">${icon('shield', 'ic-sm')} KVKK: Konumlar yalnızca aktif mesaideki personel için gösterilir; mesai dışı ve moladaki personelin konumu işlenmez. Görüntüleme işlemleri denetim kaydına yazılır.</p>`);
    const m = createMap(view.querySelector('#lmap'), { zoom: 13 });
    if (!m) return;
    S.maps.push(m);
    const layer = L.layerGroup().addTo(m);
    let zonesDrawn = false, fitted = false, filt = { u: 'all', s: 'all' }, data = null, focusId = null;
    const draw = () => {
      if (!data) return;
      layer.clearLayers();
      const showTrails = view.querySelector('#trails')?.checked;
      const list = data.staff.filter(s => (filt.u === 'all' || s.unit_type === filt.u) && (filt.s === 'all' || s.status === filt.s));
      const bounds = [];
      for (const s of list) {
        if (!s.position) continue;
        const ll = [s.position.lat, s.position.lng];
        bounds.push(ll);
        if (showTrails && s.trail?.length > 1) L.polyline(s.trail, { color: STATUS_COLOR[s.status], weight: 2, opacity: .6 }).addTo(layer);
        personMarker(ll, { status: s.status, unit: s.unit_type, sos: s.sos, label: s.name })
          .bindPopup(`<b>${esc(s.name)}</b> <span class="mono">${esc(s.staff_no)}</span><br>${s.status_label}${s.task ? ` · ${esc(s.task.title)}` : ''}<br>
            ${s.vehicle ? esc(s.vehicle.code) : ''} · ${s.position.speed_kmh != null ? Math.round(s.position.speed_kmh) + ' km/sa' : ''}<br>
            Son bağlantı: ${fmt.ago(s.last_seen_at)} · ${s.position.in_zone ? 'Bölge içinde' : '<b style="color:#EF4444">Bölge dışı</b>'}<br>${srcBadge(s.position.source)}`)
          .on('click', () => { focusId = s.user_id; })
          .addTo(layer);
      }
      if (!fitted && bounds.length) { m.fitBounds(bounds, { padding: [40, 40], maxZoom: 14 }); fitted = true; }
      view.querySelector('#llist').innerHTML = list.map(s => `<div class="item click" data-focus="${s.user_id}" style="${focusId === s.user_id ? 'background:var(--blue-soft)' : ''}">
        <span class="dot st-${s.status}"></span><div class="grow"><div class="row between"><b class="ellipsis">${esc(s.name)}</b>${s.sos ? '<span class="badge red">SOS</span>' : ''}</div>
        <div class="tiny muted">${s.unit_type === 'moto' ? 'Moto' : 'Walk'} · ${esc(s.vehicle?.code || 'araç yok')} · ${s.status_label}</div>
        <div class="tiny muted">${s.position ? `Son bağlantı ${fmt.ago(s.last_seen_at)}${s.position.speed_kmh ? ` · ${Math.round(s.position.speed_kmh)} km/sa` : ''}` : s.status === 'off_duty' ? 'Konum işlenmiyor (mesai dışı)' : 'Konum yok'}</div>
        ${s.task ? `<div class="tiny" style="color:var(--blue)">${icon('clipboard-list', 'ic-sm')} ${esc(s.task.title)}</div>` : ''}</div>
        ${s.position ? srcBadge(s.position.source).replace('SİMÜLASYON', 'SİM') : ''}</div>`).join('') || '<div class="empty">Filtreye uyan personel yok.</div>';
    };
    const load = async () => {
      try {
        data = await api.get('/api/admin/live');
        if (!zonesDrawn) { zoneLayer(data.zones).addTo(m); zonesDrawn = true; }
        draw();
        const u = view.querySelector('#upd'); if (u) u.textContent = 'Güncellendi ' + fmt.time(data.generated_at);
      } catch (e) { toast(e.message, 'err'); }
    };
    on(view, 'click', '[data-u]', (e, b) => { filt.u = b.dataset.u; view.querySelectorAll('[data-u]').forEach(x => x.classList.toggle('on', x === b)); draw(); });
    on(view, 'click', '[data-s]', (e, b) => { filt.s = b.dataset.s; view.querySelectorAll('[data-s]').forEach(x => x.classList.toggle('on', x === b)); draw(); });
    view.querySelector('#trails').onchange = draw;
    on(view, 'click', '[data-focus]', (e, b) => {
      focusId = Number(b.dataset.focus);
      const s = data.staff.find(x => x.user_id === focusId);
      if (s?.position) m.setView([s.position.lat, s.position.lng], 16); else toast(s?.status === 'off_duty' ? 'Personel mesai dışında — konum işlenmez.' : 'Konum verisi yok.', 'warn');
      draw();
    });
    await load();
    S.viewTimers.push(setInterval(load, 5000));
  }

  // ---------- Personel ----------
  async function renderStaff() {
    setView('/yonetim/personel', `<div class="toolbar"><button class="btn primary" id="add">${icon('plus')} Personel ekle</button>
      <div class="seg" id="fl">${[['staff', 'Saha personeli'], ['passive', 'Pasif'], ['mgmt', 'Yönetim']].map(([k, l], i) => `<button data-f="${k}" class="${i ? '' : 'on'}">${l}</button>`).join('')}</div>
      <input class="input" id="q" placeholder="Ara: ad, sicil…" style="max-width:260px" aria-label="Personel ara"></div><div id="tb">${loading()}</div>`);
    let f = 'staff', list, zones;
    const draw = () => {
      const q = view.querySelector('#q').value.toLocaleLowerCase('tr');
      const rows = list.filter(u => (f === 'staff' ? u.role === 'staff' && u.active : f === 'passive' ? !u.active : u.role !== 'staff') && (!q || (u.name + u.staff_no).toLocaleLowerCase('tr').includes(q)));
      view.querySelector('#tb').innerHTML = table([
        { l: 'Sicil', f: u => `<span class="mono">${esc(u.staff_no)}</span>` }, { l: 'Ad soyad', f: u => `<b>${esc(u.name)}</b>` },
        { l: 'Rol / birim', f: u => u.role === 'staff' ? `<span class="badge blue">${LABEL.unit[u.unit_type]}</span>` : `<span class="badge">${LABEL.role[u.role]}</span>` },
        { l: 'Araç', f: u => esc(u.vehicle_code || '—') }, { l: 'Bölge', f: u => esc(u.zone_name || '—') }, { l: 'Telefon', f: u => esc(u.phone || '—') },
        { l: 'Temel ücret', num: true, f: u => u.role === 'staff' ? fmt.money(u.base_salary) : '—' },
        { l: 'Durum', f: u => u.active ? '<span class="badge green">Aktif</span>' : '<span class="badge gray">Pasif</span>' },
        { l: 'Son giriş', f: u => `<span class="small muted">${fmt.ago(u.last_login)}</span>` },
        { l: '', f: u => `<div class="row" style="gap:4px;justify-content:flex-end"><button class="btn sm" data-edit="${u.id}">${icon('pencil', 'ic-sm')} Düzenle</button><button class="btn sm ghost" data-more="${u.id}" aria-label="Diğer işlemler">${icon('ellipsis', 'ic-sm')}</button></div>` }
      ], rows);
    };
    try { [list, zones] = await Promise.all([users(true), api.get('/api/admin/zones')]); draw(); } catch (e) { return fail(view.querySelector('#tb'), e); }
    view.querySelector('#q').oninput = draw;
    on(view, 'click', '[data-f]', (e, b) => { f = b.dataset.f; view.querySelectorAll('[data-f]').forEach(x => x.classList.toggle('on', x === b)); draw(); });
    const form = (u = {}) => `
      <div class="grid g2 stack-sm"><div class="field"><label>Ad soyad</label><input class="input" name="name" value="${esc(u.name || '')}" required></div>
      <div class="field"><label>Telefon</label><input class="input" name="phone" value="${esc(u.phone || '')}" inputmode="tel"></div></div>
      ${u.id ? '' : `<div class="grid g2 stack-sm"><div class="field"><label>Rol</label><select class="input" name="role"><option value="staff">Saha personeli</option>${isAdmin ? '<option value="manager">Yönetici</option><option value="admin">Sistem yöneticisi</option>' : ''}</select></div>
        <div class="field"><label>Personel numarası (boşsa otomatik)</label><input class="input" name="staff_no" placeholder="PW007"></div></div>`}
      ${!u.id || u.role === 'staff' ? `<div class="grid g2 stack-sm"><div class="field"><label>Birim</label><select class="input" name="unit_type"><option value="walk" ${u.unit_type === 'walk' ? 'selected' : ''}>PiXeL Walk (yaya)</option><option value="moto" ${u.unit_type === 'moto' ? 'selected' : ''}>PiXeL Moto (motosiklet)</option></select></div>
        <div class="field"><label>Operasyon bölgesi</label><select class="input" name="zone_id"><option value="">—</option>${zones.map(z => `<option value="${z.id}" ${u.zone_id === z.id ? 'selected' : ''}>${esc(z.name)}</option>`).join('')}</select></div></div>
        <div class="field"><label>Aylık temel ücret (brüt, ₺)</label><input class="input" type="number" min="0" step="100" name="base_salary" value="${u.base_salary ?? ''}"></div>` : ''}
      ${u.id ? '' : '<div class="field"><label>İlk parola (boşsa otomatik üretilir)</label><input class="input" name="password" type="text" autocomplete="off"></div>'}`;
    view.querySelector('#add').onclick = () => modal({
      title: 'Yeni personel', body: form(),
      actions: [{ label: 'Vazgeç' }, {
        label: 'Kaydet', kind: 'primary', async onClick(b) {
          const r = await api.post('/api/admin/users', formValues(b));
          toast(`${r.staff_no} oluşturuldu.`, 'ok');
          if (r.initial_password) modal({ title: 'İlk giriş bilgileri', body: `<p>Personel no: <b class="mono">${esc(r.staff_no)}</b><br>Geçici parola: <b class="mono">${esc(r.initial_password)}</b></p><p class="small muted">Bu parola yalnızca bir kez gösterilir. Personelden ilk girişte değiştirmesini isteyin.</p>`, actions: [{ label: 'Tamam', kind: 'primary' }] });
          list = await users(true); draw();
        }
      }]
    });
    on(view, 'click', '[data-edit]', (e, b) => {
      const u = list.find(x => x.id === Number(b.dataset.edit));
      modal({ title: `Düzenle · ${u.staff_no}`, body: form(u), actions: [{ label: 'Vazgeç' }, { label: 'Kaydet', kind: 'primary', async onClick(bd) { await api.put(`/api/admin/users/${u.id}`, formValues(bd)); toast('Kaydedildi.', 'ok'); list = await users(true); draw(); } }] });
    });
    on(view, 'click', '[data-more]', (e, b) => {
      const u = list.find(x => x.id === Number(b.dataset.more));
      const m = modal({
        title: `${u.name} · ${u.staff_no}`,
        body: `<div class="list">
          ${u.role === 'staff' ? `<a class="item click" href="/yonetim/hakedis?user=${u.id}" data-link>${icon('banknote')}<span class="grow">Hak ediş dökümü</span></a>
          <a class="item click" href="/yonetim/iletisim?staff=${u.id}" data-link>${icon('message-circle')}<span class="grow">Mesaj gönder</span></a>
          <a class="item click" href="/yonetim/mesai?user=${u.id}" data-link>${icon('clock')}<span class="grow">Mesai kayıtları ve GPS geçmişi</span></a>` : ''}
          <button class="item click btn ghost" style="justify-content:flex-start" data-a="pw">${icon('key-round')}<span class="grow" style="text-align:left">Parolayı sıfırla</span></button>
          <button class="item click btn ghost" style="justify-content:flex-start;color:${u.active ? 'var(--red)' : 'var(--green)'}" data-a="st">${icon(u.active ? 'circle-x' : 'circle-check')}<span class="grow" style="text-align:left">${u.active ? 'Pasifleştir' : 'Yeniden aktifleştir'}</span></button></div>`
      });
      on(m.el, 'click', 'a[data-link]', () => m.close());
      on(m.el, 'click', '[data-a]', async (ev, x) => {
        m.close();
        try {
          if (x.dataset.a === 'pw') {
            if (!await confirmDialog('Parola sıfırla', `${esc(u.name)} için geçici parola üretilecek ve açık oturumları kapatılacak.`, 'Sıfırla', 'warn')) return;
            const r = await api.post(`/api/admin/users/${u.id}/reset-password`);
            modal({ title: 'Geçici parola', body: `<p><b class="mono" style="font-size:18px">${esc(r.temporary_password)}</b></p><p class="small muted">Yalnızca bir kez gösterilir.</p>`, actions: [{ label: 'Tamam', kind: 'primary' }] });
          } else {
            if (!await confirmDialog(u.active ? 'Personeli pasifleştir' : 'Aktifleştir', u.active ? `${esc(u.name)} pasifleştirilecek: oturumları kapanır, araç ataması kaldırılır, açık mesaisi kapatılır. Geçmiş kayıtları korunur.` : `${esc(u.name)} yeniden aktifleştirilsin mi?`, u.active ? 'Pasifleştir' : 'Aktifleştir', u.active ? 'danger' : 'primary')) return;
            await api.post(`/api/admin/users/${u.id}/status`, { active: !u.active });
            toast('Durum güncellendi.', 'ok');
          }
          list = await users(true); draw();
        } catch (er) { toast(er.message, 'err'); }
      });
    });
  }

  // ---------- Araç ve cihazlar ----------
  async function renderVehicles() {
    setView('/yonetim/araclar', `<div class="toolbar"><button class="btn primary" id="addV">${icon('plus')} Araç ekle</button>${isAdmin ? `<button class="btn" id="addD">${icon('cpu')} Donanım cihazı kaydet</button>` : ''}</div>
      <section><h3 style="margin:0 0 10px">Araçlar</h3><div id="vt">${loading()}</div></section>
      <section><div class="row between"><h3 style="margin:0 0 10px">Cihaz durumu ve telemetri</h3><span class="tiny muted">Gerçek donanım ve simülasyon verileri ayrı kaynak etiketiyle tutulur.</span></div><div id="dt">${loading()}</div></section>`);
    let vs, ds, us;
    const draw = () => {
      view.querySelector('#vt').innerHTML = table([
        { l: 'Kod', f: v => `<span class="mono">${esc(v.code)}</span>` }, { l: 'Ünite', f: v => `<b>${esc(v.label)}</b>` },
        { l: 'Tür', f: v => `<span class="badge blue">${LABEL.unit[v.type]}</span>` }, { l: 'Atanan personel', f: v => v.user_name ? `${esc(v.user_name)} <span class="mono small muted">${esc(v.staff_no)}</span>` : '<span class="muted">Atanmamış</span>' },
        { l: 'Durum', f: v => badge('vehicle', v.status) }, { l: 'Açık arıza', num: true, f: v => v.open_faults ? `<span class="badge red">${v.open_faults}</span>` : '0' },
        { l: '', f: v => `<button class="btn sm" data-v="${v.id}">${icon('pencil', 'ic-sm')} Ata / düzenle</button>` }
      ], vs);
      view.querySelector('#dt').innerHTML = table([
        { l: 'Cihaz', f: d => `<span class="mono">${esc(d.code)}</span>` }, { l: 'Tür', f: d => ({ player: 'Reklam oynatıcı', battery: 'Batarya', gps: 'GPS' })[d.kind] },
        { l: 'Kaynak', f: d => srcBadge(d.source) }, { l: 'Araç', f: d => esc(d.vehicle_code || '—') },
        { l: 'Batarya', num: true, f: d => d.latest?.battery_pct != null ? `${Math.round(d.latest.battery_pct)}%` : '—' },
        { l: 'Ekran / oynatıcı', f: d => d.kind === 'player' ? (d.latest ? `${esc(d.latest.screen_status || '—')} / ${esc(d.latest.player_status || '—')}` : '—') : '' },
        { l: 'Yayın', f: d => esc(d.latest?.campaign || '') },
        { l: 'Durum', f: d => `<span class="badge ${{ error: 'red', low: 'amber', playing: 'green', ok: 'green', unknown: 'gray' }[d.status] || ''}">${esc({ error: 'Arıza', low: 'Düşük batarya', playing: 'Yayında', ok: 'Normal', idle: 'Beklemede', unknown: 'Veri bekleniyor' }[d.status] || d.status)}</span>` },
        { l: 'Son bağlantı', f: d => `<span class="small">${d.last_seen_at ? fmt.ago(d.last_seen_at) : 'Hiç bağlanmadı'}</span>` }
      ], ds.filter(d => d.kind !== 'gps'));
    };
    try { [vs, ds, us] = await Promise.all([api.get('/api/admin/vehicles'), api.get('/api/admin/devices'), users()]); draw(); } catch (e) { return fail(view, e); }
    S.viewTimers.push(setInterval(async () => { try { ds = await api.get('/api/admin/devices'); draw(); } catch { /* */ } }, 30000));
    on(view, 'click', '[data-v]', (e, b) => {
      const v = vs.find(x => x.id === Number(b.dataset.v));
      modal({
        title: `${v.label} · ${v.code}`,
        body: `<div class="field"><label>Atanan personel (${LABEL.unit[v.type]})</label><select class="input" name="assigned_user_id"><option value="">— Atanmamış —</option>${staffOptions(us.filter(u => u.unit_type === v.type), v.assigned_user_id)}</select></div>
          <div class="field"><label>Durum</label><select class="input" name="status">${Object.entries(LABEL.vehicle).map(([k, l]) => `<option value="${k}" ${v.status === k ? 'selected' : ''}>${l}</option>`).join('')}</select></div>
          <div class="field"><label>Not</label><input class="input" name="notes" value="${esc(v.notes || '')}"></div>
          <p class="tiny muted">Bir personele yalnızca bir araç atanabilir; yeni atamada önceki araç boşa çıkar.</p>`,
        actions: [{ label: 'Vazgeç' }, { label: 'Kaydet', kind: 'primary', async onClick(bd) { await api.put(`/api/admin/vehicles/${v.id}`, formValues(bd)); toast('Araç güncellendi.', 'ok'); vs = await api.get('/api/admin/vehicles'); S.cache.users = null; draw(); } }]
      });
    });
    view.querySelector('#addV').onclick = () => modal({
      title: 'Yeni araç / reklam ünitesi',
      body: `<div class="field"><label>Tür</label><select class="input" name="type"><option value="walk">PiXeL Walk (yürüyen dijital reklam)</option><option value="moto">PiXeL Moto (64×64 cm LED Box)</option></select></div>
        <div class="field"><label>Etiket (boşsa otomatik)</label><input class="input" name="label"></div>
        <div class="field"><label>Cihaz kaynağı</label><select class="input" name="source"><option value="hardware">Gerçek donanım (veri ingest API'sinden gelir)</option><option value="simulation">Simülasyon (demo/test)</option></select></div>
        <p class="tiny muted">Ünite için oynatıcı, batarya ve GPS cihaz kayıtları oluşturulur. Kaynak sonradan değiştirilemez.</p>`,
      actions: [{ label: 'Vazgeç' }, { label: 'Ekle', kind: 'primary', async onClick(bd) { const r = await api.post('/api/admin/vehicles', formValues(bd)); toast(`${r.code} eklendi.`, 'ok'); [vs, ds] = await Promise.all([api.get('/api/admin/vehicles'), api.get('/api/admin/devices')]); draw(); } }]
    });
    view.querySelector('#addD')?.addEventListener('click', () => modal({
      title: 'Donanım cihazı kaydet',
      body: `<div class="field"><label>Cihaz kodu</label><input class="input" name="code" placeholder="MOTO-06-PLAYER"></div>
        <div class="field"><label>Tür</label><select class="input" name="kind"><option value="player">Reklam oynatıcı</option><option value="battery">Batarya</option><option value="gps">GPS</option></select></div>
        <div class="field"><label>Araç</label><select class="input" name="vehicle_id"><option value="">—</option>${vs.map(v => `<option value="${v.id}">${esc(v.code)}</option>`).join('')}</select></div>
        <input type="hidden" name="source" value="hardware">`,
      actions: [{ label: 'Vazgeç' }, {
        label: 'Kaydet', kind: 'primary', async onClick(bd) {
          const r = await api.post('/api/admin/devices', formValues(bd));
          modal({ title: 'Cihaz API anahtarı', body: `<p>Cihaz yazılımında <span class="mono">X-Device-Key</span> başlığı olarak kullanın:</p><p class="mono" style="word-break:break-all;background:var(--bg-2);padding:10px;border-radius:8px">${esc(r.api_key)}</p><p class="small muted">${esc(r.note)}</p>`, actions: [{ label: 'Tamam', kind: 'primary' }] });
          ds = await api.get('/api/admin/devices'); draw();
        }
      }]
    }));
  }

  // ---------- Görevler ve güzergâhlar ----------
  async function renderTasks() {
    const t = todayLocal();
    setView('/yonetim/gorevler', `<div class="toolbar"><button class="btn primary" id="newT">${icon('plus')} Görev ata</button><button class="btn" id="newR">${icon('route')} Güzergâh çiz</button>
      <form class="row wrap" id="flt">${dateRange(addDays(t, -7), addDays(t, 7))}<select class="input" name="status" style="width:auto"><option value="">Tüm durumlar</option>${Object.entries(LABEL.task).map(([k, l]) => `<option value="${k}">${l}</option>`).join('')}</select>
      <select class="input" name="user_id" style="width:auto" id="fu"><option value="">Tüm personel</option></select><button class="btn">${icon('filter', 'ic-sm')} Filtrele</button></form></div><div id="tt">${loading()}</div>`);
    let us, routes, tasks;
    const load = async () => {
      const q = new URLSearchParams(formValues(view.querySelector('#flt'))).toString();
      tasks = await api.get('/api/admin/tasks?' + q);
      view.querySelector('#tt').innerHTML = table([
        { l: 'Tarih', f: x => fmt.date(x.due_date) }, { l: 'Görev', f: x => `<b>${esc(x.title)}</b>${x.description ? `<div class="tiny muted ellipsis" style="max-width:340px">${esc(x.description)}</div>` : ''}` },
        { l: 'Periyot', f: x => LABEL.period[x.period] }, { l: 'Personel', f: x => `${esc(x.user_name)} <span class="mono tiny muted">${esc(x.staff_no)}</span>` },
        { l: 'Güzergâh', f: x => esc(x.route_name || '—') }, { l: 'Durum', f: x => badge('task', x.status) },
        { l: 'Tamamlanma', f: x => x.completed_at ? `<span class="small">${fmt.dt(x.completed_at)}</span>` : '—' },
        { l: '', f: x => ['assigned', 'in_progress'].includes(x.status) ? `<button class="btn sm ghost" data-cancel="${x.id}">İptal</button>` : '' }
      ], tasks);
    };
    try {
      [us, routes] = await Promise.all([users(), api.get('/api/admin/routes')]);
      view.querySelector('#fu').insertAdjacentHTML('beforeend', staffOptions(us));
      await load();
    } catch (e) { return fail(view.querySelector('#tt'), e); }
    view.querySelector('#flt').onsubmit = e => { e.preventDefault(); load().catch(er => toast(er.message, 'err')); };
    on(view, 'click', '[data-cancel]', async (e, b) => {
      if (!await confirmDialog('Görevi iptal et', 'Görev iptal edilecek ve personele bildirim gidecek.', 'İptal et', 'danger')) return;
      try { await api.put(`/api/admin/tasks/${b.dataset.cancel}`, { status: 'cancelled' }); toast('Görev iptal edildi.', 'ok'); load(); } catch (er) { toast(er.message, 'err'); }
    });
    view.querySelector('#newT').onclick = () => modal({
      title: 'Görev ve güzergâh ata', wide: true,
      body: `<div class="grid g2 stack-sm"><div>
          <div class="field"><label>Görev başlığı</label><input class="input" name="title" maxlength="120" placeholder="Öğle yoğunluğu görünürlük turu"></div>
          <div class="field"><label>Açıklama</label><textarea class="input" name="description" maxlength="2000"></textarea></div>
          <div class="grid g2"><div class="field"><label>Periyot</label><select class="input" name="period">${Object.entries(LABEL.period).map(([k, l]) => `<option value="${k}" ${k === 'daily' ? 'selected' : ''}>${l}</option>`).join('')}</select></div>
          <div class="field"><label>Güzergâh</label><select class="input" name="route_id" id="rsel"><option value="">— Yok —</option>${routes.map(r => `<option value="${r.id}">${esc(r.name)}${r.unit_type ? ` (${r.unit_type === 'moto' ? 'Moto' : 'Walk'})` : ''}</option>`).join('')}</select></div></div>
          <div class="grid g2"><div class="field"><label>Tarih</label><input class="input" type="date" name="due_date" value="${t}"></div>
          <div class="field"><label>Tekrar bitişi (isteğe bağlı)</label><input class="input" type="date" name="repeat_until"></div></div>
          <div class="map" id="rprev" style="height:180px"></div>
        </div><div><div class="field"><label>Personel (birden fazla seçilebilir)</label>
          <div class="row" style="gap:6px;margin-bottom:6px"><button type="button" class="btn sm" data-sel="walk">Tüm Walk</button><button type="button" class="btn sm" data-sel="moto">Tüm Moto</button><button type="button" class="btn sm ghost" data-sel="none">Temizle</button></div>
          <div class="card" style="padding:8px;max-height:330px;overflow:auto">${us.filter(u => u.role === 'staff' && u.active).map(u => `<label class="check"><input type="checkbox" name="user_ids" value="${u.id}" data-multi="1" data-unit="${u.unit_type}"> <span class="mono small">${esc(u.staff_no)}</span> ${esc(u.name)}</label>`).join('')}</div></div></div></div>
        <p class="tiny muted">Tekrarlı görevlerde bitiş tarihine kadar her periyot için ayrı görev kaydı oluşur (en fazla 62). Personele bildirim gönderilir.</p>`,
      onOpen(b) {
        on(b, 'click', '[data-sel]', (e, x) => b.querySelectorAll('input[name=user_ids]').forEach(c => { c.checked = x.dataset.sel === 'none' ? false : c.dataset.unit === x.dataset.sel ? true : c.checked; }));
        const m = createMap(b.querySelector('#rprev'), { zoom: 12 });
        let rl = null;
        b.querySelector('#rsel').onchange = e => {
          if (!m) return;
          if (rl) m.removeLayer(rl);
          const r = routes.find(x => x.id === Number(e.target.value));
          if (r) { rl = routeLayer(r.points).addTo(m); m.fitBounds(L.polyline(r.points).getBounds(), { padding: [20, 20] }); }
        };
      },
      actions: [{ label: 'Vazgeç' }, { label: `${icon('send')} Ata`, kind: 'primary', async onClick(b) { const r = await api.post('/api/admin/tasks', formValues(b)); toast(`${r.created} görev oluşturuldu ve personele bildirildi.`, 'ok'); load(); } }]
    });
    view.querySelector('#newR').onclick = async () => {
      const zones = await api.get('/api/admin/zones');
      const pts = [];
      modal({
        title: 'Yeni güzergâh — haritaya tıklayarak noktaları ekleyin', wide: true,
        body: `<div class="grid g2 stack-sm"><div class="field"><label>Güzergâh adı</label><input class="input" name="name"></div>
          <div class="grid g2"><div class="field"><label>Birim</label><select class="input" name="unit_type"><option value="walk">Walk</option><option value="moto">Moto</option></select></div>
          <div class="field"><label>Bölge</label><select class="input" name="zone_id"><option value="">—</option>${zones.map(z => `<option value="${z.id}">${esc(z.name)}</option>`).join('')}</select></div></div></div>
          <div class="map" id="rdraw" style="height:380px;cursor:crosshair"></div><div class="row between mt"><span class="small muted" id="pc">0 nokta</span><button type="button" class="btn sm" id="undo">Son noktayı geri al</button></div>`,
        onOpen(b) {
          const m = createMap(b.querySelector('#rdraw'), { zoom: 13 });
          if (!m) return;
          zoneLayer(zones).addTo(m);
          const line = L.polyline([], { color: '#168BFF', weight: 5 }).addTo(m);
          const upd = () => { line.setLatLngs(pts); b.querySelector('#pc').textContent = `${pts.length} nokta`; };
          m.on('click', e => { pts.push([+e.latlng.lat.toFixed(6), +e.latlng.lng.toFixed(6)]); upd(); });
          b.querySelector('#undo').onclick = () => { pts.pop(); upd(); };
        },
        actions: [{ label: 'Vazgeç' }, { label: 'Kaydet', kind: 'primary', async onClick(b) { await api.post('/api/admin/routes', { ...formValues(b), points: pts }); toast('Güzergâh kaydedildi.', 'ok'); routes = await api.get('/api/admin/routes'); } }]
      });
    };
  }

  // ---------- Vardiya planlama takvimi ----------
  async function renderPlan(start) {
    const t = todayLocal();
    if (!start) { start = t; while (new Date(start + 'T12:00:00Z').getUTCDay() !== 1) start = addDays(start, -1); }
    const days = Array.from({ length: 7 }, (_, i) => addDays(start, i));
    setView('/yonetim/vardiya', `<div class="toolbar"><button class="btn icon-btn" id="prev" aria-label="Önceki hafta">${icon('chevron-left')}</button><b>${fmt.date(days[0])} – ${fmt.date(days[6])}</b><button class="btn icon-btn" id="next" aria-label="Sonraki hafta">${icon('chevron-right')}</button>
      <button class="btn" id="thisW">Bu hafta</button><span class="grow"></span><span class="small muted" id="selc">Hücre seçin (çoklu seçim)</span><button class="btn primary" id="assign" disabled>${icon('calendar-clock')} Seçilenlere vardiya ata</button></div>
      <div id="cal">${loading()}</div><p class="tiny muted">Hücreye tıklayarak seçin; bir satır başlığına tıklayarak o personelin tüm haftasını seçin. Planlı vardiyaya göre geç kalma ve devamsızlık otomatik hesaplanır.</p>`);
    view.querySelector('#prev').onclick = () => renderPlan(addDays(start, -7));
    view.querySelector('#next').onclick = () => renderPlan(addDays(start, 7));
    view.querySelector('#thisW').onclick = () => renderPlan();
    let us, plans, leaves, zones;
    const sel = new Set();
    const draw = () => {
      const staff = us.filter(u => u.role === 'staff' && u.active);
      const pmap = Object.fromEntries(plans.map(p => [`${p.user_id}|${p.date}`, p]));
      const onLeave = (uid, d) => leaves.find(l => l.user_id === uid && l.status === 'approved' && l.start_date <= d && l.end_date >= d);
      view.querySelector('#cal').innerHTML = `<div class="cal"><div class="h">Personel</div>${days.map(d => `<div class="h" style="${d === t ? 'color:var(--blue)' : ''}">${fmt.dayShort(d)}</div>`).join('')}
        ${staff.map(u => `<div class="slot" data-row="${u.id}" title="Tüm haftayı seç"><b>${esc(u.name)}</b><div class="tiny muted">${esc(u.staff_no)} · ${u.unit_type === 'moto' ? 'Moto' : 'Walk'}</div></div>
        ${days.map(d => { const p = pmap[`${u.id}|${d}`]; const lv = onLeave(u.id, d); const k = `${u.id}|${d}`;
          return `<div class="slot ${sel.has(k) ? 'sel' : ''}" data-k="${k}">${lv ? `<span class="pill leave">${LABEL.leave[lv.type]}</span>` : ''}${p ? `<span class="pill">${p.start_time}–${p.end_time}</span><div class="tiny muted ellipsis">${esc(p.zone_name || '')}</div><button class="btn sm ghost" data-del="${p.id}" style="min-height:24px;padding:0 6px" aria-label="Planı sil">${icon('trash-2', 'ic-sm')}</button>` : ''}</div>`; }).join('')}`).join('')}</div>`;
      view.querySelector('#selc').textContent = sel.size ? `${sel.size} hücre seçili` : 'Hücre seçin (çoklu seçim)';
      view.querySelector('#assign').disabled = !sel.size;
    };
    const load = async () => {
      [us, plans, leaves, zones] = await Promise.all([users(), api.get(`/api/admin/shift-plans?from=${days[0]}&to=${days[6]}`), api.get('/api/admin/leaves'), api.get('/api/admin/zones')]);
      draw();
    };
    try { await load(); } catch (e) { return fail(view.querySelector('#cal'), e); }
    on(view, 'click', '[data-del]', async (e, b) => {
      e.stopPropagation();
      try { await api.del(`/api/admin/shift-plans/${b.dataset.del}`); toast('Plan silindi.', 'ok'); await load(); } catch (er) { toast(er.message, 'err'); }
    });
    on(view, 'click', '[data-k]', (e, c) => { const k = c.dataset.k; sel.has(k) ? sel.delete(k) : sel.add(k); draw(); });
    on(view, 'click', '[data-row]', (e, c) => { days.forEach(d => sel.add(`${c.dataset.row}|${d}`)); draw(); });
    view.querySelector('#assign').onclick = () => modal({
      title: `Vardiya ata (${sel.size} hücre)`,
      body: `<div class="grid g2"><div class="field"><label>Başlangıç</label><input class="input" type="time" name="start_time" value="09:00"></div><div class="field"><label>Bitiş</label><input class="input" type="time" name="end_time" value="18:00"></div></div>
        <div class="field"><label>Operasyon bölgesi</label><select class="input" name="zone_id"><option value="">Personelin varsayılan bölgesi</option>${zones.map(z => `<option value="${z.id}">${esc(z.name)}</option>`).join('')}</select></div>
        <div class="field"><label>Not</label><input class="input" name="note"></div>`,
      actions: [{ label: 'Vazgeç' }, {
        label: 'Kaydet', kind: 'primary', async onClick(b) {
          const v = formValues(b);
          const byUser = {};
          for (const k of sel) { const [uid, d] = k.split('|'); (byUser[uid] = byUser[uid] || []).push(d); }
          let n = 0;
          for (const [uid, ds] of Object.entries(byUser)) {
            const u = us.find(x => x.id === Number(uid));
            n += (await api.post('/api/admin/shift-plans', { ...v, user_ids: [Number(uid)], dates: ds, zone_id: v.zone_id || u.zone_id })).saved;
          }
          toast(`${n} vardiya kaydedildi; personele bildirim gönderildi.`, 'ok');
          sel.clear(); await load();
        }
      }]
    });
  }

  // ---------- Mesai ve devam ----------
  async function renderShifts(tab = 'shifts', uid = '') {
    const t = todayLocal();
    setView('/yonetim/mesai', `<div class="toolbar"><div class="seg">${[['shifts', 'Mesai kayıtları'], ['attendance', 'Geç kalma ve devamsızlık']].map(([k, l]) => `<button data-tab="${k}" class="${k === tab ? 'on' : ''}">${l}</button>`).join('')}</div>
      <form class="row wrap" id="flt">${dateRange(addDays(t, tab === 'shifts' ? -3 : -30), t)}<select class="input" name="user_id" id="fu" style="width:auto"><option value="">Tüm personel</option></select><button class="btn">${icon('filter', 'ic-sm')} Uygula</button></form>
      <span class="grow"></span><button class="btn" data-exp="xlsx">${icon('file-spreadsheet', 'ic-sm')} Excel</button><button class="btn" data-exp="pdf">${icon('file-text', 'ic-sm')} PDF</button></div><div id="st">${loading()}</div>`);
    on(view, 'click', '[data-tab]', (e, b) => renderShifts(b.dataset.tab, view.querySelector('#fu').value));
    const us = await users();
    view.querySelector('#fu').insertAdjacentHTML('beforeend', staffOptions(us, uid));
    const load = async () => {
      const q = new URLSearchParams(formValues(view.querySelector('#flt'))).toString();
      const el = view.querySelector('#st');
      try {
        if (tab === 'shifts') {
          const rows = await api.get('/api/admin/shifts?' + q);
          el.innerHTML = table([
            { l: 'Personel', f: s => `<b>${esc(s.user?.name)}</b> <span class="mono tiny muted">${esc(s.user?.staff_no)}</span>` },
            { l: 'Tarih', f: s => fmt.date(s.start_at) }, { l: 'Giriş', f: s => fmt.time(s.start_at) }, { l: 'Çıkış', f: s => s.end_at ? fmt.time(s.end_at) : '<span class="badge green">Devam ediyor</span>' },
            { l: 'Net çalışma', num: true, f: s => fmt.hm(s.worked_ms) }, { l: 'Mola', num: true, f: s => `${s.break_min} dk` },
            { l: 'Gecikme', num: true, f: s => s.late_minutes ? `<span class="badge amber">${s.late_minutes} dk</span>` : '—' },
            { l: 'GPS doğrulama', f: s => `${srcBadge(s.location_source)} ${s.start_in_zone === 1 ? '<span class="badge green">Bölgede</span>' : s.start_in_zone === 0 ? '<span class="badge red">Bölge dışı</span>' : ''}${s.created_offline ? ' <span class="badge amber">Çevrimdışı</span>' : ''}` },
            { l: '', f: s => s.location_source !== 'none' ? `<button class="btn sm" data-track="${s.id}">${icon('history', 'ic-sm')} GPS geçmişi</button>` : '' }
          ], rows);
        } else {
          const rows = await api.get('/api/admin/attendance?' + q);
          const late = rows.filter(r => r.status === 'late').length, abs = rows.filter(r => r.status === 'absent').length;
          el.innerHTML = `<div class="grid g4 mb"><div class="card kpi"><span class="l">Planlı vardiya</span><span class="v">${rows.length}</span></div><div class="card kpi"><span class="l">Geç kalma</span><span class="v">${late}</span></div>
            <div class="card kpi"><span class="l">Devamsızlık</span><span class="v">${abs}</span></div><div class="card kpi"><span class="l">Dakiklik</span><span class="v">${rows.length ? Math.round((rows.length - late - abs) / rows.length * 100) : 0}%</span></div></div>` +
            table([{ l: 'Tarih', f: r => fmt.date(r.date) }, { l: 'Personel', f: r => `<b>${esc(r.name)}</b> <span class="mono tiny muted">${esc(r.staff_no)}</span>` }, { l: 'Plan', k: 'planned' },
              { l: 'Giriş', f: r => r.actual_start ? fmt.time(r.actual_start) : '—' }, { l: 'Gecikme', num: true, f: r => r.late_minutes ? `${r.late_minutes} dk` : '—' }, { l: 'Durum', f: r => badge('att', r.status) },
              { l: 'Konum', f: r => r.location_source ? srcBadge(r.location_source) : '—' }], rows.filter(r => r.status !== 'on_time'), { empty: 'Seçilen aralıkta geç kalma veya devamsızlık yok.' });
        }
      } catch (e) { fail(el, e); }
    };
    view.querySelector('#flt').onsubmit = e => { e.preventDefault(); load(); };
    on(view, 'click', '[data-exp]', (e, b) => {
      const v = formValues(view.querySelector('#flt'));
      download(`/api/admin/reports/attendance?format=${b.dataset.exp}&from=${v.from}&to=${v.to}`, `pixel-field-devam-${v.from}_${v.to}.${b.dataset.exp}`).catch(er => toast(er.message, 'err'));
    });
    on(view, 'click', '[data-track]', async (e, b) => {
      try {
        const r = await api.get(`/api/admin/shifts/${b.dataset.track}/track`);
        modal({
          title: `GPS geçmişi · ${r.shift.name} · ${fmt.date(r.shift.start_at)}`, wide: true,
          body: `<div class="row wrap mb">${srcBadge(r.source)}<span class="badge">${r.points.length} nokta</span><span class="badge blue">${fmt.num(r.distance_km, 2)} km</span><span class="badge">${fmt.time(r.shift.start_at)}–${r.shift.end_at ? fmt.time(r.shift.end_at) : 'devam'}</span></div><div class="map" id="trk" style="height:420px"></div>
            <p class="tiny muted">Bu görüntüleme denetim kaydına yazıldı. Konum kayıtları saklama süresi sonunda otomatik silinir.</p>`,
          onOpen(bd) {
            const m = createMap(bd.querySelector('#trk'));
            if (!m || !r.points.length) return;
            const ll = r.points.map(p => [p.lat, p.lng]);
            routeLayer(ll, r.source === 'simulation' ? '#A855F7' : '#168BFF').addTo(m);
            m.fitBounds(L.polyline(ll).getBounds(), { padding: [30, 30] });
          }
        });
      } catch (er) { toast(er.message, 'err'); }
    });
    load();
  }

  // ---------- Performans ----------
  async function renderPerformance() {
    const t = todayLocal();
    setView('/yonetim/performans', `<div class="toolbar"><form class="row wrap" id="flt">${dateRange(addDays(t, -30), t)}<button class="btn">${icon('filter', 'ic-sm')} Uygula</button></form><span class="grow"></span>
      <button class="btn" data-exp="xlsx">${icon('file-spreadsheet', 'ic-sm')} Excel</button><button class="btn" data-exp="pdf">${icon('file-text', 'ic-sm')} PDF</button></div><div id="pf">${loading()}</div>`);
    const load = async () => {
      const el = view.querySelector('#pf');
      try {
        const { rows } = await api.get('/api/admin/performance?' + new URLSearchParams(formValues(view.querySelector('#flt'))));
        const act = rows.filter(r => r.active);
        const sorted = [...act].sort((a, b) => b.score - a.score);
        const sum = k => act.reduce((s, r) => s + r[k], 0);
        const maxH = Math.max(1, ...act.map(r => r.worked_hours));
        const hbars = (list, key, max, unit, title) => `<section class="card"><h3>${title}</h3>${list.map(r => `<div class="hbar-row" title="${esc(r.name)}: ${fmt.num(r[key])} ${unit}"><span class="ellipsis">${esc(r.name)}</span><div class="bar" style="height:10px"><i style="width:${r[key] / max * 100}%"></i></div><b class="right">${fmt.num(r[key])}${unit === '%' ? '%' : ''}</b></div>`).join('')}</section>`;
        el.innerHTML = `<div class="grid g4">
            <div class="card kpi"><span class="l">Toplam çalışma</span><span class="v">${fmt.num(sum('worked_hours'), 0)} sa</span></div>
            <div class="card kpi"><span class="l">Tamamlanan görev</span><span class="v">${sum('tasks_done')}</span></div>
            <div class="card kpi"><span class="l">Gerçek GPS mesafe</span><span class="v">${fmt.num(sum('gps_km'))} km</span></div>
            <div class="card kpi"><span class="l">Simülasyon mesafe <span class="badge sim">SİM</span></span><span class="v">${fmt.num(sum('sim_km'))} km</span></div></div>
          <div class="grid g2 stack-sm">${hbars(sorted, 'score', 100, '', 'Performans skoru (0–100)')}${hbars([...act].sort((a, b) => b.worked_hours - a.worked_hours), 'worked_hours', maxH, 'sa', 'Toplam çalışma saati')}</div>
          <p class="tiny muted">Skor = görev tamamlama %50 + dakiklik %30 + devam %20. Mesafe yalnızca mesai içi konum kayıtlarından, GPS gürültüsü süzülerek hesaplanır; gerçek ve simülasyon ayrı gösterilir.</p>` +
          table([{ l: 'Personel', f: r => `<b>${esc(r.name)}</b> <span class="mono tiny muted">${esc(r.staff_no)}</span>` }, { l: 'Birim', f: r => LABEL.unit[r.unit_type] },
            { l: 'Çalışma (sa)', num: true, f: r => fmt.num(r.worked_hours) }, { l: 'F. mesai', num: true, f: r => fmt.num(r.overtime_hours) }, { l: 'Görev', num: true, f: r => `${r.tasks_done}/${r.tasks_total}` },
            { l: 'Tamamlama', num: true, f: r => `${r.completion_pct}%` }, { l: 'Geç', num: true, k: 'late_count' }, { l: 'Devamsız', num: true, k: 'absent_count' },
            { l: 'Rapor', num: true, k: 'field_reports' }, { l: 'Batarya', num: true, k: 'battery_swaps' }, { l: 'GPS km', num: true, f: r => fmt.num(r.gps_km) }, { l: 'Sim. km', num: true, f: r => fmt.num(r.sim_km) },
            { l: 'Skor', num: true, f: r => `<b>${r.score}</b>` }], sorted);
      } catch (e) { fail(el, e); }
    };
    view.querySelector('#flt').onsubmit = e => { e.preventDefault(); load(); };
    on(view, 'click', '[data-exp]', (e, b) => { const v = formValues(view.querySelector('#flt')); download(`/api/admin/reports/performance?format=${b.dataset.exp}&from=${v.from}&to=${v.to}`, `pixel-field-performans.${b.dataset.exp}`).catch(er => toast(er.message, 'err')); });
    load();
  }

  // ---------- Hak ediş / prim ----------
  async function renderPayroll(period, focusUser) {
    const months = Array.from({ length: 6 }, (_, i) => { const d = new Date(); d.setUTCDate(15); d.setUTCMonth(d.getUTCMonth() - i); return d.toISOString().slice(0, 7); });
    period = period || months[0];
    setView('/yonetim/hakedis', `<div class="toolbar"><select class="input" id="per" style="width:auto">${months.map(m => `<option value="${m}" ${m === period ? 'selected' : ''}>${fmt.month(m)}</option>`).join('')}</select>
      <button class="btn primary" id="appr">${icon('circle-check')} Dönemi onayla</button><button class="btn" id="adv">${icon('banknote')} Avans ekle</button><button class="btn" id="bon">${icon('plus')} Ek prim / düzeltme</button>
      <span class="grow"></span><button class="btn" data-exp="xlsx">${icon('file-spreadsheet', 'ic-sm')} Excel</button><button class="btn" data-exp="pdf">${icon('file-text', 'ic-sm')} PDF</button></div><div id="pr">${loading()}</div>`);
    view.querySelector('#per').onchange = e => renderPayroll(e.target.value);
    let data;
    const load = async () => {
      const el = view.querySelector('#pr');
      try {
        data = await api.get(`/api/admin/payroll?period=${period}`);
        const s = data.settings;
        const tot = data.rows.reduce((a, r) => a + (r.approved ? r.approved.net : r.net), 0);
        el.innerHTML = `<div class="grid g4"><div class="card kpi"><span class="l">Toplam net hak ediş</span><span class="v money">${fmt.money(tot)}</span></div>
            <div class="card kpi"><span class="l">Onaylı</span><span class="v">${data.rows.filter(r => r.approved).length} / ${data.rows.length}</span></div>
            <div class="card kpi"><span class="l">Görev primi</span><span class="v">${fmt.money(s.task_bonus_tl)}</span><span class="tiny muted">görev başına</span></div>
            <div class="card kpi"><span class="l">Fazla mesai</span><span class="v">×${s.overtime_multiplier}</span><span class="tiny muted">${s.weekly_hours_limit} sa/hafta üzeri</span></div></div>` +
          table([{ l: 'Personel', f: r => `<b>${esc(r.user.name)}</b> <span class="mono tiny muted">${esc(r.user.staff_no)}</span>` }, { l: 'Birim', f: r => LABEL.unit[r.user.unit_type] },
            { l: 'Saat', num: true, f: r => fmt.num(r.stats.worked_hours) }, { l: 'F. mesai', num: true, f: r => `${fmt.num(r.stats.overtime_hours)} sa` }, { l: 'Görev', num: true, f: r => r.stats.tasks_done },
            { l: 'Geç/Devamsız', num: true, f: r => `${r.stats.late_count}/${r.stats.absent_days}` }, { l: 'Brüt', num: true, f: r => fmt.money((r.approved || r).gross) },
            { l: 'Kesinti', num: true, f: r => fmt.money((r.approved || r).deductions) }, { l: 'Net hak ediş', num: true, f: r => `<b>${fmt.money((r.approved || r).net)}</b>` },
            { l: 'Durum', f: r => r.approved ? '<span class="badge green">Onaylı</span>' : '<span class="badge amber">Taslak</span>' }],
            data.rows, { rowAttr: r => `class="click" data-u="${r.user.id}"` }) +
          `<p class="tiny muted">${icon('info', 'ic-sm')} Brüt hak ediş: temel ücret + fazla mesai (İş K. md. 41, haftalık ${s.weekly_hours_limit} saat üzeri ×${s.overtime_multiplier}) + görev, dakiklik ve km primleri − devamsızlık/ücretsiz izin kesintisi − avans. Km primi yalnızca <b>gerçek GPS</b> mesafesinden hesaplanır. SGK/vergi kesintileri PiXeL FINANCE’a bırakılmıştır. Onaylanan dönem kilitlenir.</p>`;
        if (focusUser) { openDetail(Number(focusUser)); focusUser = null; }
      } catch (e) { fail(el, e); }
    };
    const openDetail = async uid => {
      const p = await api.get(`/api/admin/payroll/${uid}?period=${period}`);
      const src = p.approved || p;
      modal({
        title: `${p.user.name} · ${fmt.month(period)}`,
        body: `${p.approved ? `<p><span class="badge green">Onaylı</span> <span class="small muted">${fmt.dt(p.approved.approved_at)}</span></p>` : '<p><span class="badge amber">Taslak — dönem açık</span></p>'}
          ${src.lines.map(l => `<div class="pay-line"><div>${esc(l.label)}<div class="tiny muted">${esc(l.detail || '')}</div></div><div class="money ${l.amount < 0 ? 'neg' : ''}">${fmt.money(l.amount)}</div></div>`).join('')}
          <div class="pay-line"><b>Net hak ediş</b><b class="money">${fmt.money(src.net)}</b></div>`,
        actions: [...(p.approved && isAdmin ? [{ label: 'Dönemi yeniden aç', kind: 'danger', async onClick() { if (!await confirmDialog('Onayı geri al', 'Onaylı kayıt silinip dönem yeniden hesaplanabilir hâle gelir. İşlem denetim kaydına yazılır.', 'Geri al', 'danger')) return false; await api.post('/api/admin/payroll/reopen', { period, user_id: uid }); toast('Dönem yeniden açıldı.', 'ok'); load(); } }] : []),
          ...(!p.approved ? [{ label: 'Yalnızca bunu onayla', kind: 'primary', async onClick() { await api.post('/api/admin/payroll/approve', { period, user_ids: [uid] }); toast('Onaylandı.', 'ok'); load(); } }] : []), { label: 'Kapat' }]
      });
    };
    on(view, 'click', 'tr[data-u]', (e, tr) => openDetail(Number(tr.dataset.u)).catch(er => toast(er.message, 'err')));
    view.querySelector('#appr').onclick = async () => {
      if (!await confirmDialog('Dönemi onayla', `${fmt.month(period)} için çalışma kaydı olan tüm personelin hak edişi onaylanıp kilitlenecek ve personele bildirim gidecek.`, 'Onayla')) return;
      try { const r = await api.post('/api/admin/payroll/approve', { period }); toast(`${r.approved} hak ediş onaylandı.`, 'ok'); load(); } catch (e) { toast(e.message, 'err'); }
    };
    const us = await users();
    const amountForm = (extra) => `<div class="field"><label>Personel</label><select class="input" name="user_id">${staffOptions(us)}</select></div>
      <div class="field"><label>Tutar (₺)${extra ? ' — düzeltme için eksi değer girin' : ''}</label><input class="input" type="number" step="0.01" name="amount"></div>
      <div class="field"><label>${extra ? 'Gerekçe' : 'Not'}</label><input class="input" name="${extra ? 'reason' : 'note'}"></div><input type="hidden" name="period" value="${period}">`;
    view.querySelector('#adv').onclick = () => modal({ title: `Avans kaydı · ${fmt.month(period)}`, body: amountForm(false), actions: [{ label: 'Vazgeç' }, { label: 'Kaydet', kind: 'primary', async onClick(b) { await api.post('/api/admin/advances', formValues(b)); toast('Avans kaydedildi.', 'ok'); load(); } }] });
    view.querySelector('#bon').onclick = () => modal({ title: `Ek prim / düzeltme · ${fmt.month(period)}`, body: amountForm(true), actions: [{ label: 'Vazgeç' }, { label: 'Kaydet', kind: 'primary', async onClick(b) { await api.post('/api/admin/bonus-adjustments', formValues(b)); toast('Kaydedildi.', 'ok'); load(); } }] });
    on(view, 'click', '[data-exp]', (e, b) => download(`/api/admin/reports/payroll?format=${b.dataset.exp}&from=${period}-01&to=${period}-28`, `pixel-field-hakedis-${period}.${b.dataset.exp}`).catch(er => toast(er.message, 'err')));
    load();
  }

  // ---------- Arıza ve bakım ----------
  async function renderFaults() {
    setView('/yonetim/ariza', `<div class="toolbar"><div class="seg">${[['', 'Tümü'], ['open', 'Açık'], ['in_progress', 'İşlemde'], ['resolved', 'Çözüldü']].map(([k, l], i) => `<button data-f="${k}" class="${i ? '' : 'on'}">${l}</button>`).join('')}</div>
      <span class="grow"></span><button class="btn" id="newM">${icon('wrench')} Bakım planla</button></div><div id="ft">${loading()}</div><h3 style="margin:8px 0 0">Bakım kayıtları</h3><div id="mt"></div>`);
    let f = '', list, vs;
    const load = async () => {
      try {
        [list, vs] = await Promise.all([api.get('/api/admin/faults' + (f ? `?status=${f}` : '')), api.get('/api/admin/vehicles')]);
        view.querySelector('#ft').innerHTML = table([{ l: 'No', f: x => `#${x.id}` }, { l: 'Bildirim', f: x => `<span class="small">${fmt.dt(x.created_at)}</span>` },
          { l: 'Araç / cihaz', f: x => `<span class="mono">${esc(x.vehicle_code || '—')}</span><div class="tiny muted">${esc(x.device_code || '')}</div>` },
          { l: 'Tür', f: x => LABEL.faultCat[x.category] }, { l: 'Önem', f: x => badge('sev', x.severity) },
          { l: 'Açıklama', f: x => `<div style="max-width:320px">${esc(x.description)}</div>${x.photo ? `<a class="badge blue" href="/api/files/${esc(x.photo)}" target="_blank" rel="noopener">${icon('camera', 'ic-sm')} Fotoğraf</a>` : ''}` },
          { l: 'Bildiren', f: x => esc(x.user_name) }, { l: 'Sorumlu', f: x => esc(x.assigned_to || '—') }, { l: 'Durum', f: x => badge('faultSt', x.status) },
          { l: '', f: x => `<button class="btn sm" data-fx="${x.id}">Güncelle</button>` }], list, { empty: 'Arıza kaydı yok.' });
        const mt = await api.get('/api/admin/maintenance');
        view.querySelector('#mt').innerHTML = table([{ l: 'Araç', f: m => `<span class="mono">${esc(m.vehicle_code)}</span>` }, { l: 'Bakım', k: 'kind' }, { l: 'Planlanan', f: m => fmt.date(m.scheduled_on) },
          { l: 'Yapıldı', f: m => m.done_on ? fmt.date(m.done_on) : '<span class="badge amber">Bekliyor</span>' }, { l: 'Maliyet', num: true, f: m => m.cost != null ? fmt.money(m.cost) : '—' }, { l: 'Not', k: 'note' },
          { l: '', f: m => m.done_on ? '' : `<button class="btn sm" data-mdone="${m.id}">Tamamlandı</button>` }], mt, { empty: 'Bakım kaydı yok.' });
      } catch (e) { fail(view.querySelector('#ft'), e); }
    };
    on(view, 'click', '[data-f]', (e, b) => { f = b.dataset.f; view.querySelectorAll('[data-f]').forEach(x => x.classList.toggle('on', x === b)); load(); });
    on(view, 'click', '[data-fx]', (e, b) => {
      const x = list.find(y => y.id === Number(b.dataset.fx));
      modal({
        title: `Arıza #${x.id} · ${LABEL.faultCat[x.category]}`,
        body: `<p class="small">${esc(x.description)}</p><div class="field"><label>Durum</label><select class="input" name="status">${Object.entries(LABEL.faultSt).map(([k, l]) => `<option value="${k}" ${x.status === k ? 'selected' : ''}>${l}</option>`).join('')}</select></div>
          <div class="field"><label>Sorumlu / teknik ekip</label><input class="input" name="assigned_to" value="${esc(x.assigned_to || '')}"></div>
          <div class="field"><label>Çözüm açıklaması</label><textarea class="input" name="resolution">${esc(x.resolution || '')}</textarea></div>
          ${x.vehicle_code ? `<label class="check"><input type="checkbox" name="vehicle_to_maintenance"> Aracı (${esc(x.vehicle_code)}) bakıma al</label><label class="check"><input type="checkbox" name="vehicle_back_active"> Çözüldüyse aracı yeniden aktif yap</label>` : ''}`,
        actions: [{ label: 'Vazgeç' }, { label: 'Kaydet', kind: 'primary', async onClick(bd) { await api.put(`/api/admin/faults/${x.id}`, formValues(bd)); toast('Arıza kaydı güncellendi, personel bilgilendirildi.', 'ok'); load(); } }]
      });
    });
    on(view, 'click', '[data-mdone]', async (e, b) => {
      modal({ title: 'Bakımı tamamla', body: `<div class="field"><label>Tarih</label><input class="input" type="date" name="done_on" value="${todayLocal()}"></div><div class="field"><label>Maliyet (₺)</label><input class="input" type="number" name="cost" step="0.01"></div>`,
        actions: [{ label: 'Vazgeç' }, { label: 'Kaydet', kind: 'primary', async onClick(bd) { await api.put(`/api/admin/maintenance/${b.dataset.mdone}`, formValues(bd)); toast('Bakım tamamlandı.', 'ok'); load(); } }] });
    });
    view.querySelector('#newM').onclick = () => modal({
      title: 'Bakım planla',
      body: `<div class="field"><label>Araç</label><select class="input" name="vehicle_id">${(vs || []).map(v => `<option value="${v.id}">${esc(v.code)} · ${esc(v.label)}</option>`).join('')}</select></div>
        <div class="field"><label>Bakım türü</label><input class="input" name="kind" placeholder="Periyodik bakım, LED modül değişimi…"></div>
        <div class="field"><label>Tarih</label><input class="input" type="date" name="scheduled_on" value="${addDays(todayLocal(), 1)}"></div><div class="field"><label>Not</label><input class="input" name="note"></div>`,
      actions: [{ label: 'Vazgeç' }, { label: 'Kaydet', kind: 'primary', async onClick(bd) { await api.post('/api/admin/maintenance', formValues(bd)); toast('Bakım planlandı.', 'ok'); load(); } }]
    });
    load();
  }

  // ---------- İzinler ----------
  async function renderLeaves() {
    setView('/yonetim/izinler', `<div class="toolbar"><div class="seg">${[['pending', 'Onay bekleyen'], ['', 'Tümü']].map(([k, l], i) => `<button data-f="${k}" class="${i ? '' : 'on'}">${l}</button>`).join('')}</div></div><div id="lt">${loading()}</div>`);
    let f = 'pending';
    const load = async () => {
      try {
        const list = await api.get('/api/admin/leaves' + (f ? `?status=${f}` : ''));
        view.querySelector('#lt').innerHTML = table([{ l: 'Personel', f: l => `<b>${esc(l.name)}</b> <span class="mono tiny muted">${esc(l.staff_no)}</span>` }, { l: 'Tür', f: l => LABEL.leave[l.type] },
          { l: 'Tarih', f: l => `${fmt.date(l.start_date)} – ${fmt.date(l.end_date)}` }, { l: 'Gerekçe', f: l => esc(l.reason || '—') }, { l: 'Talep', f: l => `<span class="small">${fmt.dt(l.created_at)}</span>` },
          { l: 'Durum', f: l => `${badge('leaveSt', l.status)}${l.decided_by_name ? `<div class="tiny muted">${esc(l.decided_by_name)}${l.decision_note ? ' · ' + esc(l.decision_note) : ''}</div>` : ''}` },
          { l: '', f: l => l.status === 'pending' ? `<div class="row" style="gap:6px"><button class="btn sm primary" data-ok="${l.id}">${icon('check', 'ic-sm')} Onayla</button><button class="btn sm" data-no="${l.id}">${icon('x', 'ic-sm')} Reddet</button></div>` : '' }],
          list, { empty: f === 'pending' ? 'Onay bekleyen izin talebi yok.' : 'Kayıt yok.' });
      } catch (e) { fail(view.querySelector('#lt'), e); }
    };
    on(view, 'click', '[data-f]', (e, b) => { f = b.dataset.f; view.querySelectorAll('[data-f]').forEach(x => x.classList.toggle('on', x === b)); load(); });
    const decide = (id, decision) => modal({
      title: decision === 'approved' ? 'İzni onayla' : 'İzni reddet',
      body: `<div class="field"><label>${decision === 'approved' ? 'Not (isteğe bağlı)' : 'Ret gerekçesi (zorunlu)'}</label><textarea class="input" name="note"></textarea></div><p class="tiny muted">Personele bildirim gönderilir. Onaylı izin günleri devamsızlık sayılmaz.</p>`,
      actions: [{ label: 'Vazgeç' }, { label: decision === 'approved' ? 'Onayla' : 'Reddet', kind: decision === 'approved' ? 'primary' : 'danger', async onClick(b) { await api.post(`/api/admin/leaves/${id}/decide`, { decision, note: formValues(b).note }); toast('Karar kaydedildi.', 'ok'); load(); poll(); } }]
    });
    on(view, 'click', '[data-ok]', (e, b) => decide(b.dataset.ok, 'approved'));
    on(view, 'click', '[data-no]', (e, b) => decide(b.dataset.no, 'rejected'));
    load();
  }

  // ---------- Duyuru, toplu bildirim, mesajlar ----------
  async function renderComms(staffId) {
    setView('/yonetim/iletisim', `<div class="grid g2 stack-sm">
      <section class="card"><h3>${icon('message-circle', 'ic-sm')} Personel mesajları</h3><div class="grid" style="grid-template-columns:220px 1fr;gap:12px"><div class="list" id="threads" style="max-height:440px;overflow:auto"></div>
        <div class="col"><div class="chat" id="chat" style="min-height:300px;max-height:380px;overflow:auto"><div class="empty">Soldan bir personel seçin.</div></div>
        <form id="mf" class="row hidden"><input class="input grow" name="body" placeholder="Mesaj yazın…" aria-label="Mesaj" autocomplete="off"><button class="btn primary icon-btn" aria-label="Gönder">${icon('send')}</button></form></div></div></section>
      <div class="col">
        <section class="card"><h3>${icon('bell', 'ic-sm')} Toplu bildirim gönder</h3><form id="bf">
          <div class="grid g2"><div class="field"><label>Alıcılar</label><select class="input" name="audience"><option value="all">Tüm aktif personel</option><option value="walk">PiXeL Walk ekibi</option><option value="moto">PiXeL Moto ekibi</option><option value="on_duty">Şu an mesaide olanlar</option></select></div>
          <div class="field"><label>Önem</label><select class="input" name="kind"><option value="info">Bilgi</option><option value="warning">Uyarı</option><option value="danger">Acil</option></select></div></div>
          <div class="field"><label>Başlık</label><input class="input" name="title" maxlength="120"></div><div class="field"><label>Mesaj</label><textarea class="input" name="body" maxlength="1000"></textarea></div>
          <button class="btn primary">${icon('send')} Gönder</button></form></section>
        <section class="card"><div class="card-title"><h3>${icon('megaphone', 'ic-sm')} Şirket duyuruları</h3><button class="btn sm primary" id="newA">${icon('plus', 'ic-sm')} Yeni duyuru</button></div><div class="list" id="al"></div></section>
      </div></div>`);
    let current = staffId ? Number(staffId) : null;
    const loadThreads = async () => {
      const th = await api.get('/api/admin/messages');
      view.querySelector('#threads').innerHTML = th.map(t => `<div class="item click" data-th="${t.staff_id}" style="${current === t.staff_id ? 'background:var(--blue-soft)' : ''};padding:10px 8px"><div class="grow"><div class="row between"><b class="small ellipsis">${esc(t.name)}</b>${t.unread ? `<span class="badge red">${t.unread}</span>` : ''}</div><div class="tiny muted ellipsis">${esc(t.last_body || 'Mesaj yok')}</div></div></div>`).join('');
    };
    const loadChat = async () => {
      if (!current) return;
      const msgs = await api.get(`/api/admin/messages/${current}`);
      const c = view.querySelector('#chat');
      c.innerHTML = msgs.map(m => `<div class="bubble ${m.sender_role === 'staff' ? 'them' : 'me'}">${esc(m.body)}<div class="meta">${esc(m.sender_name)} · ${fmt.dt(m.created_at)}</div></div>`).join('') || '<div class="empty">Henüz mesaj yok.</div>';
      c.scrollTop = c.scrollHeight;
      view.querySelector('#mf').classList.remove('hidden');
    };
    const loadAnn = async () => {
      const a = await api.get('/api/admin/announcements');
      view.querySelector('#al').innerHTML = a.map(x => `<div class="item"><div class="grow"><b>${esc(x.title)}</b> ${x.pinned ? '<span class="badge blue">Sabit</span>' : ''} <span class="badge">${{ all: 'Herkes', walk: 'Walk', moto: 'Moto' }[x.audience]}</span><div class="small muted ellipsis">${esc(x.body)}</div><div class="tiny muted">${esc(x.author || '')} · ${fmt.dt(x.created_at)}</div></div><button class="btn sm ghost" data-delA="${x.id}" aria-label="Sil">${icon('trash-2', 'ic-sm')}</button></div>`).join('') || '<div class="empty">Duyuru yok.</div>';
    };
    try { await Promise.all([loadThreads(), loadAnn()]); await loadChat(); } catch (e) { toast(e.message, 'err'); }
    S.viewTimers.push(setInterval(() => { loadThreads().catch(() => {}); loadChat().catch(() => {}); }, 10000));
    on(view, 'click', '[data-th]', (e, b) => { current = Number(b.dataset.th); loadThreads(); loadChat(); poll(); });
    view.querySelector('#mf').onsubmit = async e => { e.preventDefault(); const body = e.target.body.value.trim(); if (!body) return; try { await api.post(`/api/admin/messages/${current}`, { body }); e.target.reset(); loadChat(); loadThreads(); } catch (er) { toast(er.message, 'err'); } };
    view.querySelector('#bf').onsubmit = async e => { e.preventDefault(); try { const r = await api.post('/api/admin/notifications/broadcast', formValues(e.target)); toast(`${r.sent} personele bildirim gönderildi.`, 'ok'); e.target.reset(); } catch (er) { toast(er.message, 'err'); } };
    on(view, 'click', '[data-delA]', async (e, b) => { if (!await confirmDialog('Duyuruyu sil', 'Duyuru kaldırılsın mı?', 'Sil', 'danger')) return; await api.del(`/api/admin/announcements/${b.dataset.dela}`); loadAnn(); });
    view.querySelector('#newA').onclick = () => modal({
      title: 'Yeni duyuru',
      body: `<div class="field"><label>Başlık</label><input class="input" name="title"></div><div class="field"><label>Metin</label><textarea class="input" name="body" style="min-height:140px"></textarea></div>
        <div class="field"><label>Hedef</label><select class="input" name="audience"><option value="all">Tüm personel</option><option value="walk">PiXeL Walk</option><option value="moto">PiXeL Moto</option></select></div><label class="check"><input type="checkbox" name="pinned"> Üste sabitle</label>`,
      actions: [{ label: 'Vazgeç' }, { label: 'Yayınla', kind: 'primary', async onClick(b) { const r = await api.post('/api/admin/announcements', formValues(b)); toast(`Duyuru yayınlandı, ${r.notified} personele bildirildi.`, 'ok'); loadAnn(); } }]
    });
  }

  // ---------- Raporlar ----------
  function renderReports() {
    const t = todayLocal();
    const types = [['attendance', 'clock', 'Geç kalma ve devamsızlık'], ['performance', 'trending-up', 'Personel performansı, çalışma saati ve mesafe'], ['payroll', 'banknote', 'Hak ediş ve prim (aylık)'],
      ['compliance', 'clipboard-check', 'Sefer tarifesi uyumu'], ['incidents', 'octagon-alert', 'Aksaklık ve yayın kesintisi'], ['checks', 'list-todo', 'Ekran kontrolleri'],
      ['faults', 'wrench', 'Arıza ve bakım'], ['leaves', 'calendar-days', 'İzinler'], ...(isAdmin ? [['audit', 'scroll-text', 'İşlem geçmişi / denetim kayıtları']] : [])];
    setView('/yonetim/raporlar', `<div class="grid g3">${types.map(([k, ic, l]) => `<label class="card choice" style="align-items:flex-start;text-align:left;padding:16px" data-rt><input type="radio" name="rt" value="${k}" class="sr-only" ${k === 'attendance' ? 'checked' : ''}><span style="color:var(--blue)">${icon(ic, 'ic-lg')}</span><span>${l}</span></label>`).join('')}</div>
      <div class="toolbar card"><form class="row wrap" id="rf">${dateRange(addDays(t, -30), t)}</form><span class="grow"></span>
        <button class="btn" data-f="json">${icon('eye', 'ic-sm')} Önizle</button><button class="btn primary" data-f="xlsx">${icon('file-spreadsheet', 'ic-sm')} Excel indir</button><button class="btn primary" data-f="pdf">${icon('file-text', 'ic-sm')} PDF indir</button></div>
      <div id="prev"></div>`);
    const mark = () => view.querySelectorAll('[data-rt]').forEach(c => c.classList.toggle('on', c.querySelector('input').checked));
    mark(); on(view, 'change', '[data-rt] input', mark);
    on(view, 'click', '[data-f]', async (e, b) => {
      const type = view.querySelector('input[name=rt]:checked').value;
      const v = formValues(view.querySelector('#rf'));
      const url = `/api/admin/reports/${type}?format=${b.dataset.f}&from=${v.from}&to=${v.to}`;
      try {
        if (b.dataset.f === 'json') {
          const r = await api.get(url);
          view.querySelector('#prev').innerHTML = `<h3>${esc(r.title)} <span class="small muted">${fmt.date(r.from)} – ${fmt.date(r.to)}</span></h3>` +
            table(r.columns.map(c => ({ l: c.label, num: c.num, f: row => c.money ? fmt.money(row[c.key]) : esc(row[c.key] ?? '—') })), r.rows.slice(0, 300)) +
            `<div class="row wrap mt">${r.summary.map(([k, v2]) => `<span class="badge">${esc(k)}: <b>${esc(v2)}</b></span>`).join('')}</div>`;
        } else { b.disabled = true; await download(url, `pixel-field-${type}-${v.from}_${v.to}.${b.dataset.f}`); toast('Rapor indirildi.', 'ok'); }
      } catch (er) { toast(er.message, 'err'); } finally { b.disabled = false; }
    });
  }

  // ---------- Denetim kayıtları ----------
  async function renderAudit() {
    setView('/yonetim/denetim', `<div class="toolbar"><form class="row" id="af"><input class="input" name="action" placeholder="İşlem filtresi (ör. login, payroll, gps)" style="width:300px"><button class="btn">${icon('search', 'ic-sm')} Ara</button></form></div><div id="at">${loading()}</div>`);
    const load = async () => {
      try {
        const list = await api.get('/api/admin/audit?' + new URLSearchParams(formValues(view.querySelector('#af'))));
        view.querySelector('#at').innerHTML = table([{ l: 'Zaman', f: a => `<span class="small">${fmt.dt(a.created_at)}</span>` }, { l: 'Kullanıcı', f: a => a.name ? `${esc(a.name)} <span class="mono tiny muted">${esc(a.staff_no)}</span>` : '<span class="muted">Sistem / API</span>' },
          { l: 'İşlem', f: a => `<span class="mono small">${esc(a.action)}</span>` }, { l: 'Kayıt', f: a => `${esc(a.entity || '')}${a.entity_id ? ` #${a.entity_id}` : ''}` },
          { l: 'Ayrıntı', f: a => `<span class="mono tiny">${esc((a.detail || '').slice(0, 140))}</span>` }, { l: 'IP', f: a => `<span class="mono tiny">${esc(a.ip || '')}</span>` }], list);
      } catch (e) { fail(view.querySelector('#at'), e); }
    };
    view.querySelector('#af').onsubmit = e => { e.preventDefault(); load(); };
    load();
  }

  // ---------- Ayarlar, yedekleme, entegrasyon ----------
  async function renderSettings() {
    setView('/yonetim/ayarlar', loading());
    let st;
    try { st = await api.get('/api/admin/settings'); } catch (e) { return fail(view, e); }
    const F = [['Devam ve mesai', [['late_tolerance_min', 'Geç kalma toleransı (dk)'], ['weekly_hours_limit', 'Haftalık çalışma sınırı (saat)'], ['overtime_multiplier', 'Fazla mesai çarpanı'], ['monthly_hours_divisor', 'Aylık saat böleni (saatlik ücret)'], ['offline_after_min', 'Çevrim dışı sayılma süresi (dk)']]],
      ['Prim kuralları', [['task_bonus_tl', 'Görev başına prim (₺)'], ['punctuality_bonus_tl', 'Aylık dakiklik primi (₺)'], ['moto_km_bonus_tl', 'Moto km primi (₺/km, yalnız gerçek GPS)']]],
      ['KVKK saklama süreleri (gün)', [['location_retention_days', 'Konum kayıtları'], ['telemetry_retention_days', 'Cihaz telemetrisi'], ['message_retention_days', 'Mesajlar'], ['audit_retention_days', 'Denetim kayıtları']]],
      ['Güvenlik ve saha', [['moto_motion_lock_kmh', 'Motosiklet ekran kilidi hızı (km/sa)']]],
      ['Saha kontrol ve sefer uyumu', [['route_corridor_m', 'Güzergâh toleransı (m)'], ['check_interval_hours', 'Ekran kontrol aralığı (saat)'], ['compliance_ok_pct', '“Uyumlu” sayılma eşiği (%)']]]];
    view.innerHTML = `
      <form class="grid g2 stack-sm" id="sf">${F.map(([g, fs]) => `<section class="card"><h3>${g}</h3>${fs.map(([k, l]) => `<div class="field"><label for="s-${k}">${l}</label><input class="input" id="s-${k}" type="number" step="any" min="0" name="${k}" value="${esc(st[k])}" ${isAdmin ? '' : 'disabled'}></div>`).join('')}</section>`).join('')}
        <section class="card"><h3>Simülasyon</h3><label class="check"><input type="checkbox" name="simulation_enabled" ${st.simulation_enabled === '1' ? 'checked' : ''} ${isAdmin ? '' : 'disabled'}> Simülasyon modu açık (demo konum/telemetri üretimi)</label>
          <p class="tiny muted">Kapatıldığında simülatör durur ve personel uygulaması yalnızca gerçek GPS kabul eder. Simülasyon verileri her zaman <span class="badge sim">SİMÜLASYON</span> etiketiyle ayrı tutulur; gerçek donanım verisiyle karıştırılması veritabanı düzeyinde engellenir.</p></section>
      </form>
      ${isAdmin ? `<div><button class="btn primary" id="save">${icon('check')} Ayarları kaydet</button></div>
      <div id="sx"></div>
      <div class="grid g2 stack-sm">
        <section class="card"><div class="card-title"><h3>${icon('database', 'ic-sm')} Yedekleme ve geri yükleme</h3><button class="btn sm primary" id="bk">Şimdi yedekle</button></div>
          <p class="tiny muted">Otomatik yedek günde bir alınır (son 14 saklanır). Geri yüklemeden önce mevcut veritabanının güvenlik yedeği otomatik alınır.</p>
          <div class="list" id="bl"></div>
          <div class="field mt"><label>Yedekten geri yükle (.db)</label><input class="input" type="file" accept=".db" id="rs"></div></section>
        <section class="card"><h3>${icon('shield', 'ic-sm')} KVKK veri temizliği</h3><p class="small">Saklama süresi dolan konum, telemetri, mesaj ve denetim kayıtları her saat otomatik silinir.</p><button class="btn" id="purge">Şimdi çalıştır</button><div id="pr" class="small mt"></div></section>
        <section class="card"><div class="card-title"><h3>${icon('key-round', 'ic-sm')} PiXeL FINANCE API anahtarları</h3><button class="btn sm primary" id="nk">Yeni anahtar</button></div>
          <div class="list" id="kl"></div>
          <p class="tiny muted">Uç noktalar: <span class="mono">GET /api/finance/v1/payroll?period=YYYY-MM</span>, <span class="mono">/advances</span>, <span class="mono">/staff</span> · Başlık: <span class="mono">X-Api-Key</span> · Yalnızca onaylı hak edişler döner.</p></section>
        <section class="card"><h3>${icon('cpu', 'ic-sm')} Donanım entegrasyon katmanı</h3>
          <p class="small">Reklam oynatıcı, batarya ve GPS cihazları telemetriyi şu uca gönderir:</p>
          <pre class="mono tiny" style="white-space:pre-wrap;background:var(--bg-2);padding:10px;border-radius:10px">POST /api/ingest/v1/telemetry
X-Device-Key: &lt;cihaz anahtarı&gt;
{"battery_pct": 82, "voltage": 51.2,
 "screen_status": "on", "player_status": "playing",
 "campaign": "…", "recorded_at": "2026-12-07T10:00:00Z"}</pre>
          <p class="tiny muted">Yalnızca “gerçek donanım” olarak kayıtlı cihazlar anahtar alabilir. Gerçek donanım bağlantısı henüz yapılmadı — cihaz sağlayıcının protokolü netleşince bu uca bir adaptör yazılacak.</p></section>
      </div>` : '<p class="muted small">Sistem ayarlarını yalnızca sistem yöneticisi değiştirebilir.</p>'}`;
    if (!isAdmin) return;
    FP.settingsExtras(view.querySelector('#sx'));
    view.querySelector('#save').onclick = async () => {
      const v = formValues(view.querySelector('#sf'));
      v.simulation_enabled = v.simulation_enabled ? '1' : '0';
      try { await api.put('/api/admin/settings', v); toast('Ayarlar kaydedildi.', 'ok'); } catch (e) { toast(e.message, 'err'); }
    };
    const loadB = async () => {
      const bl = await api.get('/api/admin/backups');
      view.querySelector('#bl').innerHTML = bl.slice(0, 8).map(b => `<div class="item"><div class="grow mono tiny">${esc(b.name)}<div class="muted">${fmt.dt(b.created_at)} · ${(b.size / 1048576).toFixed(1)} MB</div></div><button class="btn sm" data-dl="${esc(b.name)}">${icon('download', 'ic-sm')}</button></div>`).join('') || '<div class="empty">Henüz yedek yok.</div>';
      const kl = await api.get('/api/admin/api-keys');
      view.querySelector('#kl').innerHTML = kl.map(k => `<div class="item"><div class="grow"><b>${esc(k.name)}</b> <span class="mono tiny">${esc(k.scopes)}</span><div class="tiny muted">${fmt.dt(k.created_at)}${k.revoked_at ? ' · iptal edildi' : ''}</div></div>${k.revoked_at ? '<span class="badge gray">İptal</span>' : `<button class="btn sm ghost" data-rk="${k.id}">İptal et</button>`}</div>`).join('') || '<div class="empty">Anahtar yok.</div>';
    };
    loadB().catch(e => toast(e.message, 'err'));
    view.querySelector('#bk').onclick = async () => { try { const r = await api.post('/api/admin/backups'); toast(`Yedek alındı: ${r.name}`, 'ok'); loadB(); } catch (e) { toast(e.message, 'err'); } };
    on(view, 'click', '[data-dl]', (e, b) => download(`/api/admin/backups/${encodeURIComponent(b.dataset.dl)}`, b.dataset.dl).catch(er => toast(er.message, 'err')));
    view.querySelector('#rs').onchange = async e => {
      const file = e.target.files[0];
      if (!file) return;
      if (!await confirmDialog('Geri yükleme', `<b>${esc(file.name)}</b> yüklenecek ve mevcut veriler bu yedekle değiştirilecek. Öncesinde otomatik güvenlik yedeği alınır.`, 'Geri yükle', 'danger')) { e.target.value = ''; return; }
      try { const r = await api.post('/api/admin/restore', file, { headers: { 'Content-Type': 'application/octet-stream' } }); toast(`Geri yükleme tamamlandı. Güvenlik yedeği: ${r.safety_backup}`, 'ok'); loadB(); }
      catch (er) { toast(er.message, 'err'); } finally { e.target.value = ''; }
    };
    view.querySelector('#purge').onclick = async () => { try { const r = await api.post('/api/admin/retention/purge'); view.querySelector('#pr').textContent = 'Silinen kayıtlar: ' + Object.entries(r).map(([k, v]) => `${k}: ${v}`).join(', '); } catch (e) { toast(e.message, 'err'); } };
    view.querySelector('#nk').onclick = () => modal({ title: 'Yeni API anahtarı', body: '<div class="field"><label>Ad</label><input class="input" name="name" value="PiXeL FINANCE"></div><p class="tiny muted">Kapsam: finance:read (salt okunur)</p>',
      actions: [{ label: 'Vazgeç' }, { label: 'Oluştur', kind: 'primary', async onClick(b) { const r = await api.post('/api/admin/api-keys', { ...formValues(b), scopes: ['finance:read'] }); modal({ title: 'API anahtarı', body: `<p class="mono" style="word-break:break-all;background:var(--bg-2);padding:10px;border-radius:8px">${esc(r.api_key)}</p><p class="small muted">${esc(r.note)}</p>`, actions: [{ label: 'Tamam', kind: 'primary' }] }); loadB(); } }] });
    on(view, 'click', '[data-rk]', async (e, b) => { if (!await confirmDialog('Anahtarı iptal et', 'Bu anahtarı kullanan entegrasyon çalışmayı durdurur.', 'İptal et', 'danger')) return; await api.del(`/api/admin/api-keys/${b.dataset.rk}`); loadB(); });
  }

  function render(path) {
    const p = path.replace(/\/+$/, '') || '/yonetim';
    const q = new URLSearchParams(location.search);
    const routes = {
      '/yonetim': renderOverview, '/yonetim/harita': renderLive, '/yonetim/personel': renderStaff, '/yonetim/araclar': renderVehicles,
      '/yonetim/gorevler': renderTasks, '/yonetim/vardiya': () => renderPlan(), '/yonetim/mesai': () => renderShifts('shifts', q.get('user') || ''),
      '/yonetim/performans': renderPerformance, '/yonetim/hakedis': () => renderPayroll(null, q.get('user')), '/yonetim/ariza': renderFaults,
      '/yonetim/izinler': renderLeaves, '/yonetim/iletisim': () => renderComms(q.get('staff')), '/yonetim/raporlar': renderReports,
      '/yonetim/denetim': isAdmin ? renderAudit : null, '/yonetim/ayarlar': renderSettings,
      '/yonetim/saha': () => FP.renderField(q.get('date') || undefined), '/yonetim/tarife': FP.renderTimetable, '/yonetim/kontrol': () => FP.renderFieldLog(q.get('tab') || 'checks')
    };
    const fn = routes[p];
    if (!fn) return navigate('/yonetim', true);
    Promise.resolve(fn()).catch(e => toast(e.message, 'err'));
  }

  return {
    render,
    unmount() { S.timers.forEach(clearInterval); S.viewTimers.forEach(clearInterval); S.maps.forEach(m => m.remove()); }
  };
}
