/* PiXeL FINANCE arayüzü – bağımlılıksız tek sayfa uygulama.
   Tüm finansal hesaplar sunucuda Decimal ile yapılır; bu dosya yalnızca gösterir ve
   (görüntüleme amaçlı) TL→USD çevirisi yapar. */
'use strict';

const S = { meta: null, user: null, opts: {}, cur: 'TRY' };
const $ = (sel, el = document) => el.querySelector(sel);
const $$ = (sel, el = document) => [...el.querySelectorAll(sel)];
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const num = (v) => (v === null || v === undefined || v === '' ? null : Number(v));
const fmtN = (v, d = 2) => (num(v) === null || isNaN(num(v)) ? '–' : num(v).toLocaleString('tr-TR', { minimumFractionDigits: d, maximumFractionDigits: d }));
const rate = () => Number(S.meta?.settings?.usd_try || 1);
/* Raporlama tutarları TL'dir; seçili görüntüleme para birimine çevrilir. */
const M = (v, d = 2) => {
  if (num(v) === null) return '–';
  const usd = S.cur === 'USD';
  const x = usd ? num(v) / rate() : num(v);
  return `<span class="num${x < 0 ? ' neg' : ''}">${fmtN(x, d)} ${usd ? '$' : '₺'}</span>`;
};
const Mraw = (v, cur) => (num(v) === null ? '–' : `${fmtN(v)} ${cur === 'USD' ? '$' : '₺'}`);
const P = (v, d = 1) => (num(v) === null ? '–' : `${num(v) < 0 ? '−' : ''}%${fmtN(Math.abs(num(v)), d)}`);
const D = (s) => (s ? s.slice(0, 10).split('-').reverse().join('.') : '–');
const today = () => S.meta?.today || new Date().toISOString().slice(0, 10);
const thisMonth = () => today().slice(0, 7);
const can = (roles) => S.user && (S.user.role === 'admin' || roles.includes(S.user.role));
const canFin = () => can(['finans']);

async function api(method, url, body) {
  const opt = { method, headers: { 'X-PiXeL': '1' }, credentials: 'same-origin' };
  if (body !== undefined) { opt.headers['Content-Type'] = 'application/json'; opt.body = JSON.stringify(body); }
  const r = await fetch(url, opt);
  if (r.status === 401 && !url.includes('/auth/')) { renderLogin(); throw new Error('Oturum gerekli'); }
  const ct = r.headers.get('content-type') || '';
  const data = ct.includes('json') ? await r.json() : await r.text();
  if (!r.ok) {
    let msg = data?.detail ?? data;
    if (Array.isArray(msg)) msg = msg.map((x) => x.msg).join(', ');
    throw new Error(typeof msg === 'string' ? msg : 'İşlem başarısız');
  }
  return data;
}
const GET = (u) => api('GET', u);
const POST = (u, b = {}) => api('POST', u, b);
const PUT = (u, b) => api('PUT', u, b);
const DEL = (u) => api('DELETE', u);

function toast(msg, err = false) {
  const t = document.createElement('div');
  t.className = 'toast' + (err ? ' err' : '');
  t.textContent = msg;
  document.body.appendChild(t);
  setTimeout(() => t.remove(), err ? 6000 : 3000);
}
const guard = (fn) => async (...a) => { try { await fn(...a); } catch (e) { toast(e.message, true); } };

function modal(title, html, { wide = false } = {}) {
  const bg = document.createElement('div');
  bg.className = 'modal-bg';
  bg.innerHTML = `<div class="modal" style="${wide ? 'width:min(1100px,100%)' : ''}"><h3>${esc(title)}</h3><div class="mb">${html}</div></div>`;
  bg.addEventListener('mousedown', (e) => { if (e.target === bg) bg.remove(); });
  document.body.appendChild(bg);
  return { el: $('.mb', bg), close: () => bg.remove(), root: bg };
}
function confirmBox(text) {
  return new Promise((res) => {
    const m = modal('Onay', `<p>${esc(text)}</p><div class="actions"><button class="btn" data-a="n">Vazgeç</button><button class="btn primary" data-a="y">Onayla</button></div>`);
    $('[data-a=n]', m.el).onclick = () => { m.close(); res(false); };
    $('[data-a=y]', m.el).onclick = () => { m.close(); res(true); };
  });
}
function alerts(list) {
  const icon = { critical: '⛔', serious: '⚠', warning: '⚠', info: 'ℹ' };
  return (list || []).map((w) => `<div class="alert ${w.level}"><span class="ic">${icon[w.level] || '•'}</span><span>${esc(w.text)}</span></div>`).join('');
}

/* ------------------------------------------------------------------ Giriş */
function renderLogin(msg = '') {
  document.getElementById('root').innerHTML = `
  <div class="login"><form class="box" id="lf">
    <div class="brand"><img src="/static/brand/pixel-logo.svg" alt="PiXeL" width="168" height="43"><span class="net">DIGITAL DISPLAY NETWORK</span><span class="prod">FINANCE</span></div>
    <div class="tagline" style="margin:-6px 0 18px">Görünürlük Gelecektir.</div>
    <label class="f">Kullanıcı adı<input name="u" autocomplete="username" required></label>
    <label class="f mt">Şifre<input name="p" type="password" autocomplete="current-password" required></label>
    <div class="neg small mt">${esc(msg)}</div>
    <button class="btn primary mt" style="width:100%">Giriş yap</button>
    <div class="disclaimer">PiXeL FINANCE bir yönetim, planlama ve kârlılık analiz aracıdır. Resmi muhasebe kaydı, e-fatura/e-defter
    veya vergi beyanı sisteminin yerine geçmez.</div></form></div>`;
  $('#lf').onsubmit = async (e) => {
    e.preventDefault();
    try {
      await POST('/api/auth/login', { username: e.target.u.value, password: e.target.p.value });
      boot();
    } catch (err) { renderLogin(err.message); }
  };
}
function renderChangePassword(forced) {
  const m = modal(forced ? 'Geçici şifrenizi değiştirin' : 'Şifre değiştir', `
    <form class="form" id="pf"><label class="f full">Mevcut şifre<input type="password" name="c" required></label>
    <label class="f full">Yeni şifre (en az 10 karakter, büyük/küçük harf ve rakam)<input type="password" name="n" required></label>
    <div class="actions full"><button class="btn primary">Kaydet</button></div></form>`);
  $('#pf', m.el).onsubmit = guard(async (e) => {
    e.preventDefault();
    await POST('/api/auth/change-password', { current: e.target.c.value, new: e.target.n.value });
    m.close(); toast('Şifre güncellendi'); boot();
  });
}

/* ------------------------------------------------------------------ Kabuk */
const NAV = [
  ['FİNANS', [['panel', 'Finans kontrol merkezi'], ['gelir-tablosu', 'Gelir tablosu'], ['hareketler', 'Kasa ve banka'], ['alacaklar', 'Alacaklar ve tahsilat'], ['borclar', 'Borçlar ve ödemeler'], ['takvim', 'Ödeme takvimi ve nakit'], ['butce', 'Bütçe / gerçekleşen']]],
  ['OPERASYON', [['yatirim', 'Yatırım ve envanter'], ['personel', 'Personel giderleri'], ['fiyatlandirma', 'Fiyatlandırma motoru'], ['simulasyon', 'Simülasyon merkezi']]],
  ['TİCARİ', [['musteriler', 'Müşteriler'], ['teklifler', 'Teklifler'], ['katalog', 'Ürün ve hizmet kataloğu'], ['kampanyalar', 'Reklam kampanyaları']]],
  ['SİSTEM', [['ayarlar', 'Ayarlar ve yönetim']]],
];
const TITLES = Object.fromEntries(NAV.flatMap(([, items]) => items));

function shell() {
  const s = S.meta.settings;
  document.getElementById('root').innerHTML = `
  <div class="app">
    <aside class="side" id="side">
      <div class="brand"><img src="/static/brand/pixel-logo.svg" alt="PiXeL" width="116" height="30"><span class="net">DIGITAL DISPLAY NETWORK</span><span class="prod">FINANCE</span></div>
      <nav class="nav">${NAV.map(([sec, items]) => `<div class="sec">${sec}</div>` + items.map(([k, t]) => `<a href="#/${k}" data-k="${k}">${t}</a>`).join('')).join('')}</nav>
      <div class="disclaimer">Yönetim ve planlama aracıdır; resmi muhasebe ve vergi beyanı sisteminin yerine geçmez.<br>v${esc(S.meta.version)}</div>
    </aside>
    <div class="main">
      <header class="top">
        <button class="burger" id="burger" aria-label="Menü">☰</button>
        <h1 id="ttl"></h1>
        <label class="inline small muted hide-sm" title="Örnek veriler raporlara dahil edilsin mi?">
          <input type="checkbox" id="smp" ${s.include_sample === '1' ? 'checked' : ''} ${canFin() ? '' : 'disabled'}> Örnek veriler</label>
        <div class="seg" id="curseg"><button data-c="TRY">₺ TL</button><button data-c="USD">$ USD</button></div>
        <button class="btn sm hide-sm" id="fxb" title="${esc(fxInfo())}">1 USD = ${fmtN(s.usd_try, 4)} ₺</button>
        <button class="btn sm" id="me">${esc(S.user.username)}<span class="hide-sm"> · ${esc(S.meta.roles[S.user.role])}</span></button>
      </header>
      <main class="content" id="page"></main>
    </div>
  </div>`;
  $('#burger').onclick = () => $('#side').classList.toggle('open');
  $$('#curseg button').forEach((b) => {
    b.classList.toggle('on', b.dataset.c === S.cur);
    b.onclick = guard(async () => { S.cur = b.dataset.c; localStorage.setItem('pxcur', S.cur); shellSync(); route(); });
  });
  $('#fxb').onclick = guard(async () => {
    if (!canFin()) return toast(fxInfo());
    $('#fxb').disabled = true;
    try { S.meta.settings = await POST('/api/fx/update'); toast(`Kur güncellendi: 1 USD = ${fmtN(S.meta.settings.usd_try, 4)} ₺ (${fxInfo()})`); }
    finally { shell(); route(); }
  });
  if (!S.meta.sample_count) $('#smp').closest('label').classList.add('hidden');
  $('#smp').onchange = guard(async (e) => {
    S.meta.settings = await PUT('/api/settings', { include_sample: e.target.checked ? '1' : '0' });
    toast(e.target.checked ? 'Örnek veriler raporlara dahil' : 'Yalnızca gerçek kayıtlar gösteriliyor'); route();
  });
  $('#me').onclick = () => {
    const m = modal('Hesap', `<div class="kv"><div>Kullanıcı</div><div>${esc(S.user.username)}</div><div>Rol</div><div>${esc(S.meta.roles[S.user.role])}</div></div>
      <div class="actions"><button class="btn" id="cp">Şifre değiştir</button><button class="btn danger" id="lo">Çıkış yap</button></div>`);
    $('#cp', m.el).onclick = () => { m.close(); renderChangePassword(false); };
    $('#lo', m.el).onclick = guard(async () => { await POST('/api/auth/logout'); m.close(); renderLogin(); });
  };
}
function fxInfo() {
  const s = S.meta.settings;
  const d = s.usd_try_date ? s.usd_try_date.split('-').reverse().join('.') : '';
  return `Kaynak: ${s.usd_try_source || '–'}${d ? ' · ' + d : ''}`;
}
function shellSync() { $$('#curseg button').forEach((b) => b.classList.toggle('on', b.dataset.c === S.cur)); }

async function boot() {
  try {
    S.user = await GET('/api/auth/me');
  } catch { return renderLogin(); }
  if (S.user.must_change) { document.getElementById('root').innerHTML = '<div class="login"></div>'; return renderChangePassword(true); }
  S.meta = await GET('/api/meta');
  S.cur = localStorage.getItem('pxcur') || S.meta.settings.display_currency || 'TRY';
  S.opts = {};
  shell();
  route();
}
window.addEventListener('hashchange', () => { $$('.modal-bg').forEach((m) => m.remove()); route(); });
document.addEventListener('keydown', (e) => { if (e.key === 'Escape') { const all = $$('.modal-bg'); all[all.length - 1]?.remove(); } });

async function route() {
  if (!S.meta || !$('#page')) return;
  const key = (location.hash.replace('#/', '').split('?')[0]) || 'panel';
  const page = PAGES[key] ? key : 'panel';
  $('#ttl').textContent = TITLES[page];
  $$('.nav a').forEach((a) => a.classList.toggle('active', a.dataset.k === page));
  $('#side').classList.remove('open');
  const el = $('#page');
  el.innerHTML = '<div class="muted">Yükleniyor…</div>';
  try { await PAGES[page](el); } catch (e) { el.innerHTML = `<div class="alert critical">${esc(e.message)}</div>`; }
}

/* ------------------------------------------------------------------ Genel CRUD bileşeni */
async function options(table) {
  if (!S.opts[table]) S.opts[table] = await GET(`/api/options/${table}`);
  return S.opts[table];
}
function cell(f, row) {
  const v = row[f.name];
  if (v === null || v === undefined || v === '') return '<span class="muted">–</span>';
  switch (f.type) {
    case 'money': return `<span class="num">${fmtN(v)}${row.currency ? (row.currency === 'USD' ? ' $' : ' ₺') : ''}</span>`;
    case 'dec': return `<span class="num">${fmtN(v, Number(v) % 1 ? 2 : 0)}</span>`;
    case 'int': return `<span class="num">${esc(v)}</span>`;
    case 'ref': return esc(row._labels?.[f.name] ?? `#${v}`);
    case 'enum': return esc(f.options[v] ?? v);
    case 'bool': return v ? '✓' : '–';
    case 'date': return D(v);
    default: return esc(v);
  }
}

async function crud(el, entity, cfg = {}) {
  const ent = S.meta.entities[entity];
  const writable = can(ent.write);
  const qs = new URLSearchParams(cfg.filters || {}).toString();
  const rows = await GET(`/api/e/${entity}${qs ? '?' + qs : ''}`);
  const cols = (cfg.columns ? cfg.columns.map((n) => ent.fields.find((f) => f.name === n)) : ent.fields.filter((f) => f.list && f.type !== 'json'));
  el.innerHTML = `
    <div class="row" style="margin-bottom:12px">
      <input class="grow" placeholder="Ara…" data-r="q" style="max-width:320px">
      <span class="muted small">${rows.length} kayıt</span><span class="grow"></span>
      ${cfg.toolbar || ''}
      ${writable && !cfg.noCreate ? `<button class="btn primary" data-r="new">+ Yeni</button>` : ''}
    </div>
    <div class="tablewrap"><table><thead><tr>${cols.map((f) => `<th>${esc(f.label)}</th>`).join('')}${cfg.actions ? '<th></th>' : ''}</tr></thead>
    <tbody>${rows.map((r, i) => `<tr class="click" data-i="${i}">${cols.map((f, ci) => `<td>${cell(f, r)}${ci === 0 && r.is_sample ? ' <span class="pill sample">ÖRNEK</span>' : ''}</td>`).join('')}
      ${cfg.actions ? `<td><div class="inline">${cfg.actions(r)}</div></td>` : ''}</tr>`).join('') || `<tr><td colspan="${cols.length + 1}" class="muted">Kayıt yok</td></tr>`}</tbody></table></div>`;
  $('[data-r=q]', el).oninput = (e) => {
    const q = e.target.value.toLocaleLowerCase('tr');
    $$('tbody tr', el).forEach((tr) => { tr.style.display = tr.textContent.toLocaleLowerCase('tr').includes(q) ? '' : 'none'; });
  };
  const reload = () => crud(el, entity, cfg);
  if ($('[data-r=new]', el)) $('[data-r=new]', el).onclick = () => openForm(entity, null, { defaults: cfg.defaults, onSaved: () => { reload(); cfg.onChange?.(); }, preview: cfg.preview });
  $$('tbody tr.click', el).forEach((tr) => tr.addEventListener('click', (e) => {
    if (e.target.closest('button,a')) return;
    const r = rows[tr.dataset.i];
    if (r) openForm(entity, r, { onSaved: () => { reload(); cfg.onChange?.(); }, readonly: !writable, preview: cfg.preview });
  }));
  if (cfg.bind) cfg.bind(el, rows, reload);
  return rows;
}

/* Bağlı kayıt seçimi: liste boşsa ne yapılacağını söyler; yetki varsa formdan çıkmadan yeni kayıt açtırır. */
function refField(name, ref, opts, value = '', required = false) {
  const rent = S.meta.entities[ref];
  const add = rent && can(rent.write) ? `<button type="button" class="btn sm" data-addref="${ref}" data-field="${name}" title="Yeni ${esc(rent.label)} ekle">+ Yeni</button>` : '';
  const hint = !opts.length && required ? `<span class="small warn-text" data-hint="${name}">Zorunlu ve liste henüz boş${add ? ': yandaki “+ Yeni” ile buradan ekleyin' : `: önce ${esc(rent ? rent.label : ref)} ekleyin`}.</span>` : '';
  return `<span class="refrow"><select name="${name}"${required ? ' required' : ''}><option value="">–</option>${opts.map((o) => `<option value="${o.id}"${String(value) === String(o.id) ? ' selected' : ''}>${esc(o.label)}</option>`).join('')}</select>${add}</span>${hint}`;
}
function bindAddRef(root) {
  $$('[data-addref]', root).forEach((b) => { b.onclick = () => {
    const ref = b.dataset.addref;
    openForm(ref, null, { onSaved: async (saved) => {
      delete S.opts[ref];
      const opts = await options(ref);
      $$(`select[name="${b.dataset.field}"]`, root).forEach((sel) => {
        sel.innerHTML = `<option value="">–</option>` + opts.map((o) => `<option value="${o.id}">${esc(o.label)}</option>`).join('');
        if (saved?.id) sel.value = String(saved.id);
        sel.dispatchEvent(new Event('input', { bubbles: true }));
      });
      $(`[data-hint="${b.dataset.field}"]`, root)?.remove();
    } });
  }; });
}

async function formFields(ent, row, defaults = {}) {
  const parts = [];
  for (const f of ent.fields) {
    if (f.computed || f.type === 'json') continue;
    let v = row ? row[f.name] : (defaults[f.name] ?? f.default);
    if (v === null || v === undefined) v = '';
    if (!row && v === '' && f.required && f.type === 'date') v = today();  // yeni kayıtta tarih varsayılanı: bugün
    if (!row && v === '' && f.required && f.type === 'month') v = thisMonth();
    const req = f.required ? ' required' : '';
    const lab = `${esc(f.label)}${f.required ? ' *' : ''}`;
    let input;
    if (f.type === 'enum') input = `<select name="${f.name}"${req}>${f.required ? '' : '<option value="">–</option>'}${Object.entries(f.options).map(([k, l]) => `<option value="${esc(k)}"${String(v) === k ? ' selected' : ''}>${esc(l)}</option>`).join('')}</select>`;
    else if (f.type === 'ref') input = refField(f.name, f.ref, await options(f.ref), v, f.required); else if (f.type === 'bool') { parts.push(`<label class="f check"><input type="checkbox" name="${f.name}"${Number(v) ? ' checked' : ''}> ${lab}</label>`); continue; }
    else if (f.type === 'text') input = `<textarea name="${f.name}" rows="3"${req}>${esc(v)}</textarea>`;
    else {
      const t = { date: 'date', month: 'month', int: 'number', money: 'number', dec: 'number' }[f.type] || 'text';
      const step = f.type === 'money' ? ' step="0.01"' : f.type === 'dec' ? ' step="any"' : '';
      input = `<input type="${t}" name="${f.name}" value="${esc(v)}"${step}${req}${t === 'number' ? ' inputmode="decimal"' : ''}>`;
    }
    parts.push(`<label class="f${f.type === 'text' ? ' full' : ''}">${lab}${input}</label>`);
  }
  return parts.join('');
}
function readForm(form, ent) {
  const out = {};
  for (const f of ent.fields) {
    if (f.computed || f.type === 'json') continue;
    const inp = form.elements[f.name];
    if (!inp) continue;
    out[f.name] = f.type === 'bool' ? (inp.checked ? 1 : 0) : inp.value;
  }
  return out;
}

async function openForm(entity, row, { defaults = {}, onSaved, readonly = false, preview } = {}) {
  const ent = S.meta.entities[entity];
  const m = modal(`${ent.label} · ${row ? 'Düzenle' : 'Yeni kayıt'}`, `
    <form class="form" id="ef">${await formFields(ent, row, defaults)}
      ${row?.is_sample ? '<div class="full"><span class="pill sample">ÖRNEK VERİ</span> <span class="small muted">Bu kayıt örnek veridir; gerçek muhasebe kaydı değildir.</span></div>' : ''}
      <div class="full" id="pv"></div>
      <div class="actions full">
        ${row && !readonly ? '<button type="button" class="btn danger" id="del">Sil</button>' : ''}
        ${row ? '<button type="button" class="btn" id="hist">İşlem geçmişi</button>' : ''}
        <span class="grow"></span><button type="button" class="btn" id="cn">Kapat</button>
        ${readonly ? '' : '<button class="btn primary">Kaydet</button>'}
      </div></form>`, { wide: ent.fields.length > 12 });
  const form = $('#ef', m.el);
  if (readonly) { $$('input,select,textarea', form).forEach((i) => { i.disabled = true; }); $$('[data-addref]', form).forEach((b) => b.remove()); }
  else bindAddRef(form);
  $('#cn', m.el).onclick = m.close;
  if (preview) {
    const run = async () => { try { $('#pv', m.el).innerHTML = await preview(readForm(form, ent)); } catch (e) { $('#pv', m.el).innerHTML = `<div class="alert warning">${esc(e.message)}</div>`; } };
    let t; form.addEventListener('input', () => { clearTimeout(t); t = setTimeout(run, 300); });
    run();
  }
  form.onsubmit = guard(async (e) => {
    e.preventDefault();
    const data = readForm(form, ent);
    const saved = row ? await PUT(`/api/e/${entity}/${row.id}`, data) : await POST(`/api/e/${entity}`, data);
    S.opts = {};
    m.close(); toast('Kaydedildi'); onSaved?.(saved);
  });
  if ($('#del', m.el)) $('#del', m.el).onclick = guard(async () => {
    if (!(await confirmBox('Bu kaydı silmek istediğinize emin misiniz? İşlem geçmişine kaydedilir.'))) return;
    await DEL(`/api/e/${entity}/${row.id}`); S.opts = {}; m.close(); toast('Silindi'); onSaved?.();
  });
  if ($('#hist', m.el)) $('#hist', m.el).onclick = guard(async () => {
    const h = await GET(`/api/audit?entity=${entity}&entity_id=${row.id}`);
    modal('İşlem geçmişi', auditTable(h), { wide: true });
  });
}

function auditTable(rows) {
  const lbl = { create: 'Oluşturma', update: 'Güncelleme', delete: 'Silme', payment: 'Tahsilat/Ödeme', payment_delete: 'Ödeme silme', login: 'Giriş', login_failed: 'Hatalı giriş', settings: 'Ayar', backup: 'Yedek', restore: 'Geri yükleme' };
  const diff = (r) => {
    try {
      const b = JSON.parse(r.before_json || 'null') || {}; const a = JSON.parse(r.after_json || 'null') || {};
      const keys = [...new Set([...Object.keys(a), ...Object.keys(b)])].filter((k) => !['updated_at', 'created_at'].includes(k) && JSON.stringify(a[k]) !== JSON.stringify(b[k]));
      return keys.slice(0, 8).map((k) => `<b>${esc(k)}</b>: ${esc(b[k] ?? '–')} → ${esc(a[k] ?? '–')}`).join('<br>');
    } catch { return ''; }
  };
  return `<div class="tablewrap"><table><thead><tr><th>Zaman</th><th>Kullanıcı</th><th>İşlem</th><th>Kayıt</th><th>Değişiklik</th></tr></thead><tbody>
    ${rows.map((r) => `<tr><td>${esc(r.ts.replace('T', ' ').slice(0, 19))}</td><td>${esc(r.actor)}</td><td>${esc(lbl[r.action] || r.action)}</td><td>${esc(r.entity || '')} ${r.entity_id ? '#' + r.entity_id : ''}</td><td class="wrap small">${diff(r)}</td></tr>`).join('') || '<tr><td colspan="5" class="muted">Kayıt yok</td></tr>'}
  </tbody></table></div>`;
}

function tabs(el, defs, initial) {
  el.innerHTML = `<div class="tabs">${defs.map(([k, t]) => `<button data-t="${k}">${t}</button>`).join('')}</div><div id="tabc"></div>`;
  const show = guard(async (k) => {
    $$('.tabs button', el).forEach((b) => b.classList.toggle('on', b.dataset.t === k));
    const c = $('#tabc', el); c.innerHTML = '<div class="muted">Yükleniyor…</div>';
    await defs.find((d) => d[0] === k)[2](c);
  });
  $$('.tabs button', el).forEach((b) => { b.onclick = () => show(b.dataset.t); });
  show(initial || defs[0][0]);
}

/* ------------------------------------------------------------------ Grafikler (SVG) */
function barChart(series, keys, labels, colors, fmtTip) {
  const W = 760, H = 240, pl = 64, pb = 26, pt = 10;
  const max = Math.max(1, ...series.flatMap((s) => keys.map((k) => Math.abs(num(s[k]) || 0))));
  const step = niceStep(max / 4);
  const top = Math.ceil(max / step) * step;
  const bw = (W - pl) / series.length;
  const inner = Math.min(22, (bw - 10) / keys.length);
  const y = (v) => pt + (H - pt - pb) * (1 - v / top);
  let g = '';
  for (let v = 0; v <= top + 1e-9; v += step) g += `<line class="grid-line" x1="${pl}" x2="${W}" y1="${y(v)}" y2="${y(v)}"/><text class="axis" x="${pl - 8}" y="${y(v) + 4}" text-anchor="end">${compact(v)}</text>`;
  let bars = '';
  series.forEach((s, i) => {
    const x0 = pl + i * bw + (bw - inner * keys.length - 2 * (keys.length - 1)) / 2;
    keys.forEach((k, j) => {
      const v = Math.max(0, num(s[k]) || 0);
      const h = Math.max(0, y(0) - y(v));
      const x = x0 + j * (inner + 2);
      bars += `<path d="${roundTop(x, y(0) - h, inner, h)}" fill="${colors[j]}"/>`;
    });
    bars += `<rect x="${pl + i * bw}" y="${pt}" width="${bw}" height="${H - pt - pb}" fill="transparent" data-i="${i}"/>`;
    bars += `<text class="axis" x="${pl + i * bw + bw / 2}" y="${H - 8}" text-anchor="middle">${esc(s.label)}</text>`;
  });
  const id = 'c' + Math.random().toString(36).slice(2);
  setTimeout(() => {
    const root = document.getElementById(id); if (!root) return;
    const tip = $('.tip', root);
    $$('rect[data-i]', root).forEach((r) => {
      r.addEventListener('mousemove', (e) => {
        const s = series[r.dataset.i];
        tip.innerHTML = fmtTip(s); tip.classList.remove('hidden');
        const b = root.getBoundingClientRect();
        tip.style.left = Math.min(e.clientX - b.left + 12, b.width - 200) + 'px'; tip.style.top = (e.clientY - b.top - 10) + 'px';
      });
      r.addEventListener('mouseleave', () => tip.classList.add('hidden'));
    });
  });
  return `<div class="legend">${labels.map((l, i) => `<span><i style="background:${colors[i]}"></i>${esc(l)}</span>`).join('')}</div>
    <div class="chart" id="${id}"><svg viewBox="0 0 ${W} ${H}" role="img">${g}${bars}</svg><div class="tip hidden"></div></div>`;
}
function lineChart(points, key, fmtTip) {
  const W = 760, H = 220, pl = 64, pb = 26, pt = 10;
  const vals = points.map((p) => num(p[key]) || 0);
  let min = Math.min(0, ...vals), max = Math.max(1, ...vals);
  const step = niceStep((max - min) / 4);
  min = Math.floor(min / step) * step; max = Math.ceil(max / step) * step;
  const x = (i) => pl + (W - pl - 10) * (points.length === 1 ? 0.5 : i / (points.length - 1));
  const y = (v) => pt + (H - pt - pb) * (1 - (v - min) / (max - min || 1));
  let g = '';
  for (let v = min; v <= max + 1e-9; v += step) g += `<line class="grid-line" x1="${pl}" x2="${W}" y1="${y(v)}" y2="${y(v)}" ${v === 0 ? 'style="stroke:#3A3F4A"' : ''}/><text class="axis" x="${pl - 8}" y="${y(v) + 4}" text-anchor="end">${compact(v)}</text>`;
  const d = vals.map((v, i) => `${i ? 'L' : 'M'}${x(i)},${y(v)}`).join(' ');
  const id = 'l' + Math.random().toString(36).slice(2);
  const labels = points.map((p, i) => (i % Math.ceil(points.length / 7) === 0 ? `<text class="axis" x="${x(i)}" y="${H - 8}" text-anchor="middle">${esc(p.label)}</text>` : '')).join('');
  setTimeout(() => {
    const root = document.getElementById(id); if (!root) return;
    const svg = $('svg', root), tip = $('.tip', root), dot = $('.dot', root), cross = $('.cross', root);
    svg.addEventListener('mousemove', (e) => {
      const b = svg.getBoundingClientRect();
      const px = (e.clientX - b.left) * (W / b.width);
      const i = Math.max(0, Math.min(points.length - 1, Math.round((px - pl) / ((W - pl - 10) / Math.max(1, points.length - 1)))));
      dot.setAttribute('cx', x(i)); dot.setAttribute('cy', y(vals[i])); dot.style.display = '';
      cross.setAttribute('x1', x(i)); cross.setAttribute('x2', x(i)); cross.style.display = '';
      tip.innerHTML = fmtTip(points[i]); tip.classList.remove('hidden');
      tip.style.left = Math.min(e.clientX - b.left + 12, b.width - 210) + 'px'; tip.style.top = '6px';
    });
    svg.addEventListener('mouseleave', () => { tip.classList.add('hidden'); dot.style.display = 'none'; cross.style.display = 'none'; });
  });
  return `<div class="chart" id="${id}"><svg viewBox="0 0 ${W} ${H}" role="img">${g}<line class="cross" y1="${pt}" y2="${H - pb}" stroke="#4A505C" style="display:none"/>
    <path d="${d}" fill="none" stroke="var(--series-1)" stroke-width="2"/>${labels}
    <circle class="dot" r="5" fill="var(--series-1)" stroke="var(--surface)" stroke-width="2" style="display:none"/></svg><div class="tip hidden"></div></div>`;
}
function roundTop(x, y, w, h) {
  const r = Math.min(4, w / 2, h);
  return `M${x},${y + h} L${x},${y + r} Q${x},${y} ${x + r},${y} L${x + w - r},${y} Q${x + w},${y} ${x + w},${y + r} L${x + w},${y + h} Z`;
}
function niceStep(raw) {
  if (raw <= 0) return 1;
  const p = Math.pow(10, Math.floor(Math.log10(raw)));
  const n = raw / p;
  return (n <= 1 ? 1 : n <= 2 ? 2 : n <= 5 ? 5 : 10) * p;
}
function compact(v) {
  const x = S.cur === 'USD' ? v / rate() : v;
  const a = Math.abs(x);
  return a >= 1e6 ? fmtN(x / 1e6, 1) + 'M' : a >= 1e3 ? fmtN(x / 1e3, 0) + 'B' : fmtN(x, 0);
}
function meter(pctVal) {
  const p = Math.max(0, Math.min(100, num(pctVal) || 0));
  return `<div class="bar-track"><div class="bar-fill" style="width:${p}%"></div></div>`;
}
const tableHTML = (head, rows) => `<div class="tablewrap"><table><thead><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr></thead><tbody>${rows.join('') || `<tr><td colspan="${head.length}" class="muted">Kayıt yok</td></tr>`}</tbody></table></div>`;

/* ------------------------------------------------------------------ Sayfalar */
const PAGES = {};
const PERIOD_TR = { gunluk: 'Günlük gelir', haftalik: 'Haftalık gelir', aylik: 'Aylık gelir', yillik: 'Yıllık gelir' };

function plStatement(p) {
  const line = (l, v, cls = '') => `<div class="pl-line ${cls}"><span>${l}</span>${M(v)}</div>`;
  return line('Gelir (KDV hariç)', p.revenue, 'total') + line('− Doğrudan hizmet maliyetleri', p.direct_costs, 'sub') +
    line(`Brüt kâr <span class="muted small">${P(p.gross_margin_pct)}</span>`, p.gross_profit, 'total') +
    line('− Faaliyet giderleri', p.operating_expenses, 'sub') + line('− Amortisman', p.depreciation, 'sub') +
    line(`Faaliyet kârı (FVÖK) <span class="muted small">${P(p.operating_margin_pct)}</span>`, p.operating_profit, 'total') +
    line('− Finansman giderleri', p.finance_costs, 'sub') + line('Vergi öncesi kâr', p.profit_before_tax, 'total') +
    line(`− Vergi${p.tax_estimated ? ' (tahmini)' : ''}`, p.tax, 'sub') +
    line(`Net kâr <span class="muted small">${P(p.net_margin_pct)}</span>`, p.net_profit, 'total');
}

PAGES.panel = async (el) => {
  const anchor = new URLSearchParams(location.hash.split('?')[1] || '').get('t') || today();
  const d = await GET(`/api/dashboard?anchor=${anchor}`);
  const b = d.balances, mp = d.month_pnl;
  el.innerHTML = `
  <div class="row" style="margin-bottom:16px"><label class="inline small muted">Referans tarih <input type="date" id="anc" value="${anchor}"></label>
    ${d.sample_included && S.meta.sample_count ? '<span class="pill sample">Örnek veriler dahil</span>' : '<span class="pill good">Yalnızca gerçek kayıtlar</span>'}
    <span class="grow"></span><a class="btn sm" href="/api/export.xlsx" download>Excel'e aktar</a></div>
  <div class="grid g4">${Object.entries(d.periods).map(([k, v], i) => `<div class="card kpi ${i === 2 ? 'accent' : ''}"><div class="l">${PERIOD_TR[k]}</div><div class="v">${M(v.revenue, 0)}</div>
    <div class="l">Net kâr ${M(v.net_profit, 0)} · ${D(v.start)}${v.start !== v.end ? '–' + D(v.end) : ''}</div></div>`).join('')}</div>
  <div class="grid g4 mt">
    <div class="card kpi"><div class="l">Kasa</div><div class="v">${M(b.kasa_try, 0)}</div><div class="l">Toplam nakit ${M(b.total_try, 0)}</div></div>
    <div class="card kpi"><div class="l">Banka</div><div class="v">${M(b.banka_try, 0)}</div><div class="l">${b.rows.length} hesap</div></div>
    <div class="card kpi"><div class="l">Bekleyen tahsilat (alacak)</div><div class="v">${M(d.receivables.total_try, 0)}</div><div class="l">Vadesi geçmiş ${M(d.receivables.overdue_try, 0)}</div></div>
    <div class="card kpi"><div class="l">Borçlar</div><div class="v">${M(d.payables.total_try, 0)}</div><div class="l">Vadesi geçmiş ${M(d.payables.overdue_try, 0)}</div></div>
  </div>
  <div class="grid g2 mt">
    <div class="card"><h2>Bu ayın gelir tablosu <span class="sp"></span><a class="small" href="#/gelir-tablosu">Ayrıntı →</a></h2>${plStatement(mp)}
      <div class="kv mt small"><div>Sabit giderler</div><div class="num">${M(mp.fixed_costs)}</div><div>Değişken giderler</div><div class="num">${M(mp.variable_costs)}</div></div></div>
    <div class="card"><h2>Gelir ve gider – son 12 ay</h2>${barChart(d.series.map((s) => ({ ...s, label: s.month.slice(5) + '/' + s.month.slice(2, 4) })), ['revenue', 'expenses'], ['Gelir', 'Gider (amortisman dahil)'], ['var(--series-1)', 'var(--series-2)'],
      (s) => `<b>${s.month}</b><br>Gelir ${M(s.revenue, 0)}<br>Gider ${M(s.expenses, 0)}<br>Net ${M(s.net_profit, 0)}`)}
      <details><summary>Tablo görünümü</summary>${tableHTML(['Ay', 'Gelir', 'Gider', 'Net'], d.series.map((s) => `<tr><td>${s.month}</td><td>${M(s.revenue)}</td><td>${M(s.expenses)}</td><td>${M(s.net_profit)}</td></tr>`))}</details></div>
  </div>
  <div class="grid g2 mt">
    <div class="card"><h2>Tahmini nakit akışı – 13 hafta <span class="sp"></span><a class="small" href="#/takvim">Ayrıntı →</a></h2>
      ${lineChart(d.forecast.weeks.map((w) => ({ ...w, label: D(w.week_start).slice(0, 5) })), 'balance', (w) => `<b>${D(w.week_start)} haftası</b><br>Giriş ${M(w.inflow, 0)}<br>Çıkış ${M(w.outflow, 0)}<br>Bakiye ${M(w.balance, 0)}`)}
      <div class="small muted mt">En düşük bakiye: ${d.forecast.lowest ? M(d.forecast.lowest.balance, 0) + ' (' + D(d.forecast.lowest.week_start) + ')' : '–'}</div></div>
    <div class="card"><h2>Ödeme takvimi – 30 gün</h2>${tableHTML(['Tarih', 'Kalem', 'Tutar'], d.upcoming.map((e) => `<tr><td>${D(e.date)} ${e.overdue ? '<span class="pill bad">Gecikmiş</span>' : ''}</td><td class="wrap">${esc(e.title)}</td><td class="num ${e.direction === 'giris' ? 'pos' : ''}">${e.direction === 'giris' ? '+' : '−'}${M(e.amount, 0)}</td></tr>`))}</div>
  </div>
  <div class="grid g2 mt">
    <div class="card"><h2>Bütçe / gerçekleşen – ${thisMonth()} <span class="sp"></span><a class="small" href="#/butce">Ayrıntı →</a></h2>${budgetTable(d.budget)}</div>
    <div class="card"><h2>Reklam kapasitesi – bu ay <span class="sp"></span><span class="pill blue">${P(d.capacity.occupancy_pct)} dolu</span></h2>
      ${d.capacity.rows.map((r) => `<div class="row small" style="margin:6px 0"><span style="width:60px">${esc(r.code)}</span><div class="grow">${meter(r.occupancy_pct)}</div><span class="num" style="width:56px">${P(r.occupancy_pct)}</span></div>`).join('') || '<div class="muted">Ünite yok</div>'}
      <div class="small muted mt">${esc(d.capacity.note)}</div></div>
  </div>
  <div class="card mt"><h2>Alacak yaşlandırma</h2><div class="grid g4">${Object.entries({ vadesi_gelmemis: 'Vadesi gelmemiş', '0_30': '0–30 gün', '31_60': '31–60 gün', '61_90': '61–90 gün', '90_ustu': '90+ gün' }).map(([k, l]) => `<div><div class="muted small">${l}</div><div class="num" style="text-align:left;font-size:18px">${M(d.receivables.aging[k], 0)}</div></div>`).join('')}</div></div>`;
  $('#anc').onchange = (e) => { location.hash = `#/panel?t=${e.target.value}`; };
};

function budgetTable(rows) {
  return tableHTML(['Kategori', 'Bütçe', 'Gerçekleşen', 'Fark', ''], rows.map((r) => `<tr><td>${esc(r.category)}</td><td>${M(r.budget, 0)}</td><td>${M(r.actual, 0)}</td>
    <td class="num">${M(r.diff, 0)} <span class="muted small">${P(r.diff_pct)}</span></td><td>${r.favorable ? '<span class="pill good">✓ Olumlu</span>' : '<span class="pill bad">✕ Olumsuz</span>'}</td></tr>`));
}

PAGES['gelir-tablosu'] = async (el) => {
  const qs = new URLSearchParams(location.hash.split('?')[1] || '');
  const t = today();
  const start = qs.get('s') || t.slice(0, 8) + '01';
  const end = qs.get('e') || t;
  const p = await GET(`/api/pnl?start=${start}&end=${end}`);
  const kinds = S.meta.category_kinds;
  const y = t.slice(0, 4), lm = new Date(t.slice(0, 7) + '-01T00:00:00'); lm.setMonth(lm.getMonth() - 1);
  const lmS = `${lm.getFullYear()}-${String(lm.getMonth() + 1).padStart(2, '0')}-01`;
  const lmE = new Date(lm.getFullYear(), lm.getMonth() + 1, 0);
  const lmEs = `${lmE.getFullYear()}-${String(lmE.getMonth() + 1).padStart(2, '0')}-${String(lmE.getDate()).padStart(2, '0')}`;
  el.innerHTML = `
  <div class="row" style="margin-bottom:16px"><input type="date" id="s" value="${start}" style="width:auto"><input type="date" id="e" value="${end}" style="width:auto">
    <button class="btn sm" data-q="${t.slice(0, 8)}01|${t}">Bu ay</button><button class="btn sm" data-q="${lmS}|${lmEs}">Geçen ay</button>
    <button class="btn sm" data-q="${y}-01-01|${y}-12-31">Bu yıl</button><span class="grow"></span>
    <a class="btn sm" href="/api/export.xlsx?start=${start}&end=${end}" download>Excel'e aktar</a></div>
  <div class="grid g2"><div class="card"><h2>Gelir tablosu · ${D(start)} – ${D(end)}</h2>${plStatement(p)}
    <div class="alert info mt small">Gelir, fatura tarihine (KDV hariç); giderler hareket/belge tarihine göre; personel maliyeti bordro tahakkukuyla,
    amortisman yatırım kalemlerinden hesaplanır. Tahsilat, borç ödemesi, yatırım ve sermaye hareketleri gelir tablosuna girmez.</div></div>
  <div class="card"><h2>Sabit / değişken ayrımı</h2><div class="kv"><div>Sabit giderler (amortisman ve bordro dahil)</div><div class="num">${M(p.fixed_costs)}</div>
    <div>Değişken giderler</div><div class="num">${M(p.variable_costs)}</div><div>Saha personeli (tahakkuk)</div><div class="num">${M(p.payroll_direct)}</div>
    <div>Ofis personeli (tahakkuk)</div><div class="num">${M(p.payroll_office)}</div></div>
    <h2 class="mt">Kategori kırılımı</h2>${tableHTML(['Kategori', 'Sınıf', 'Davranış', 'Tutar'], p.lines.map((l) => `<tr><td>${esc(l.name)}</td><td class="small">${esc(kinds[l.kind] || l.kind)}</td><td>${l.behavior === 'degisken' ? 'Değişken' : 'Sabit'}</td><td>${M(l.amount)}</td></tr>`))}</div></div>`;
  const go = (s, e) => { location.hash = `#/gelir-tablosu?s=${s}&e=${e}`; };
  $('#s').onchange = $('#e').onchange = () => go($('#s').value, $('#e').value);
  $$('[data-q]', el).forEach((b) => { b.onclick = () => go(...b.dataset.q.split('|')); });
};

PAGES.hareketler = async (el) => tabs(el, [
  ['tx', 'Hareketler', (c) => crud(c, 'transactions', { defaults: { date: today(), direction: 'cikis', kdv_rate: S.meta.settings.default_kdv } })],
  ['acc', 'Hesaplar ve bakiyeler', async (c) => {
    const b = await GET('/api/balances');
    c.innerHTML = `<div class="grid g3">${b.rows.map((r) => `<div class="card kpi"><div class="l">${esc(r.name)} · ${r.kind}</div><div class="v">${Mraw(r.balance, r.currency)}</div>${r.currency === 'USD' ? `<div class="l">≈ ${M(r.balance_try, 0)}</div>` : ''}</div>`).join('')}</div>
      <div class="card mt"><h2>Toplam nakit: ${M(b.total_try)}</h2><div id="accc"></div></div>`;
    await crud($('#accc', c), 'accounts', { defaults: { opening_date: today() }, onChange: () => route() });
  }],
  ['rec', 'Düzenli ödemeler', (c) => crud(c, 'recurring')],
]);

PAGES.alacaklar = async (el) => tabs(el, [
  ['open', 'Açık alacaklar', async (c) => {
    const r = await GET('/api/receivables');
    c.innerHTML = `<div class="grid g4"><div class="card kpi accent"><div class="l">Toplam alacak</div><div class="v">${M(r.total_try, 0)}</div></div>
      <div class="card kpi"><div class="l">Vadesi geçmiş</div><div class="v">${M(r.overdue_try, 0)}</div></div>
      <div class="card kpi"><div class="l">Açık fatura</div><div class="v">${r.rows.length}</div></div>
      <div class="card kpi"><div class="l">90+ gün</div><div class="v">${M(r.aging['90_ustu'], 0)}</div></div></div>
      ${canFin() ? '<div class="row mt"><span class="grow small muted">Alacak, müşteriye kesilen fatura olarak girilir; tahsilatlar faturanın “Tahsilat / detay” düğmesinden işlenir.</span><button class="btn primary" id="newinv">+ Yeni fatura / alacak</button></div>' : ''}
      <div class="mt">${tableHTML(['Fatura', 'Müşteri', 'Tarih', 'Sonraki vade', 'Brüt', 'Tahsil', 'Kalan', 'Durum', ''], r.rows.map((i) => `<tr>
        <td>${esc(i.number)} ${i.is_sample ? '<span class="pill sample">ÖRNEK</span>' : ''}</td><td>${esc(i.customer)}</td><td>${D(i.date)}</td><td>${D(i.next_due)}</td>
        <td>${Mraw(i.gross, i.currency)}</td><td>${Mraw(i.paid, i.currency)}</td><td><b>${Mraw(i.remaining, i.currency)}</b></td>
        <td>${num(i.overdue) > 0 ? '<span class="pill bad">Gecikmiş</span>' : i.status === 'kismi' ? '<span class="pill warn">Kısmi</span>' : '<span class="pill">Açık</span>'}</td>
        <td><button class="btn sm" data-inv="${i.id}">Tahsilat / detay</button></td></tr>`))}</div>`;
    $$('[data-inv]', c).forEach((b) => { b.onclick = () => invoiceDetail(b.dataset.inv, () => route()); });
    if ($('#newinv', c)) $('#newinv', c).onclick = () => openForm('invoices', null, {
      defaults: { date: today(), due_date: today(), kdv_rate: S.meta.settings.default_kdv, installments: 1 }, onSaved: () => route() });
  }],
  ['all', 'Tüm faturalar', (c) => crud(c, 'invoices', {
    defaults: { date: today(), due_date: today(), kdv_rate: S.meta.settings.default_kdv, installments: 1 },
    actions: (r) => `<button class="btn sm" data-inv="${r.id}">Detay</button>`,
    bind: (c2) => $$('[data-inv]', c2).forEach((b) => { b.onclick = () => invoiceDetail(b.dataset.inv, () => route()); }),
  })],
]);

async function invoiceDetail(id, onChange) {
  const i = await GET(`/api/invoices/${id}`);
  const accs = await options('accounts');
  const m = modal(`Fatura ${i.number} · ${i.customer}`, `
    <div class="grid g3"><div class="card kpi"><div class="l">KDV hariç</div><div class="v">${Mraw(i.net_amount, i.currency)}</div><div class="l">KDV %${fmtN(i.kdv_rate, 0)}: ${Mraw(i.kdv, i.currency)}</div></div>
      <div class="card kpi"><div class="l">KDV dahil</div><div class="v">${Mraw(i.gross, i.currency)}</div><div class="l">Tahsil edilen ${Mraw(i.paid, i.currency)}</div></div>
      <div class="card kpi accent"><div class="l">Kalan</div><div class="v">${Mraw(i.remaining, i.currency)}</div><div class="l">Vadesi geçmiş ${Mraw(i.overdue, i.currency)}</div></div></div>
    <h4>Vade planı</h4>${tableHTML(['#', 'Vade', 'Tutar', 'Kalan'], i.installment_plan.map((p) => `<tr><td>${p.seq}</td><td>${D(p.due_date)}</td><td>${Mraw(p.amount, i.currency)}</td><td>${Mraw(p.remaining, i.currency)}</td></tr>`))}
    <h4>Tahsilatlar</h4>${tableHTML(['Tarih', 'Tür', 'Tutar', ''], i.payments.map((p) => `<tr><td>${D(p.date)}</td><td>${{ kapora: 'Kapora', kismi: 'Kısmi', tam: 'Tam' }[p.kind]}</td><td>${Mraw(p.amount, i.currency)}</td><td>${canFin() ? `<button class="btn sm danger" data-dp="${p.id}">Sil</button>` : ''}</td></tr>`))}
    ${canFin() && num(i.remaining) > 0 ? `<h4>Tahsilat ekle</h4><form class="form cols3" id="payf">
      <label class="f">Tür<select name="kind"><option value="kapora">Kapora</option><option value="kismi" selected>Kısmi tahsilat</option><option value="tam">Kalanın tamamı</option></select></label>
      <label class="f">Tutar (${i.currency})<input name="amount" type="number" step="0.01" value="${i.remaining}"></label>
      <label class="f">Tarih<input name="date" type="date" value="${today()}"></label>
      <label class="f full">Tahsilatın girdiği kasa / banka hesabı *${refField('account_id', 'accounts', accs, accs[0]?.id, true)}</label>
      <div class="actions full"><button class="btn primary">Tahsilatı kaydet</button></div></form>` : ''}`, { wide: true });
  const f = $('#payf', m.el);
  if (f) bindAddRef(f);
  if (f) f.onsubmit = guard(async (e) => {
    e.preventDefault();
    await POST(`/api/invoices/${id}/payments`, { kind: f.kind.value, amount: f.amount.value, date: f.date.value, account_id: f.account_id.value });
    m.close(); toast('Tahsilat kaydedildi; kasa/banka hareketi oluşturuldu'); onChange?.();
  });
  $$('[data-dp]', m.el).forEach((b) => { b.onclick = guard(async () => { if (!(await confirmBox('Tahsilat ve bağlı banka hareketi silinsin mi?'))) return; await DEL(`/api/invoice-payments/${b.dataset.dp}`); m.close(); onChange?.(); }); });
}

PAGES.borclar = async (el) => {
  const r = await GET('/api/payables-report');
  el.innerHTML = `<div class="grid g3"><div class="card kpi accent"><div class="l">Toplam açık borç</div><div class="v">${M(r.total_try, 0)}</div></div>
    <div class="card kpi"><div class="l">Vadesi geçmiş</div><div class="v">${M(r.overdue_try, 0)}</div></div><div class="card kpi"><div class="l">Açık kalem</div><div class="v">${r.rows.length}</div></div></div>
    ${canFin() ? '<div class="row mt"><span class="grow small muted">Tedarikçi faturası, kira, kredi taksidi gibi ödenecek her kalemi borç olarak girin; ödemeleri “Öde” düğmesiyle işleyin.</span><button class="btn primary" id="newpay">+ Yeni borç</button></div>' : ''}
    <div class="mt">${tableHTML(['Tedarikçi', 'Açıklama', 'Vade', 'Brüt', 'Ödenen', 'Kalan', 'Durum', ''], r.rows.map((p) => `<tr><td>${esc(p.supplier)} ${p.is_sample ? '<span class="pill sample">ÖRNEK</span>' : ''}</td><td>${esc(p.description)}</td><td>${D(p.due_date)}</td>
      <td>${Mraw(p.gross, p.currency)}</td><td>${Mraw(p.paid, p.currency)}</td><td><b>${Mraw(p.remaining, p.currency)}</b></td><td>${p.overdue ? '<span class="pill bad">Gecikmiş</span>' : '<span class="pill">Açık</span>'}</td>
      <td>${canFin() ? `<button class="btn sm primary" data-pay="${p.id}" data-rem="${p.remaining}" data-cur="${p.currency}">Öde</button>` : ''}</td></tr>`))}</div>
    <div class="card mt"><h2>Tüm borç kayıtları</h2><div id="pl"></div></div>`;
  $$('[data-pay]', el).forEach((b) => { b.onclick = guard(async () => {
    const accs = await options('accounts');
    const m = modal('Borç ödemesi', `<form class="form" id="pf"><label class="f">Tutar (${b.dataset.cur})<input name="amount" type="number" step="0.01" value="${b.dataset.rem}"></label>
      <label class="f">Tarih<input name="date" type="date" value="${today()}"></label><label class="f full">Ödemenin çıktığı kasa / banka hesabı *${refField('account_id', 'accounts', accs, accs[0]?.id, true)}</label>
      <div class="actions full"><button class="btn primary">Ödemeyi kaydet</button></div></form>`);
    bindAddRef($('#pf', m.el));
    $('#pf', m.el).onsubmit = guard(async (e) => { e.preventDefault(); const f = e.target;
      await POST(`/api/payables/${b.dataset.pay}/payments`, { amount: f.amount.value, date: f.date.value, account_id: f.account_id.value }); m.close(); toast('Ödeme kaydedildi'); route(); });
  }); });
  if ($('#newpay', el)) $('#newpay', el).onclick = () => openForm('payables', null, {
    defaults: { date: today(), due_date: today(), kdv_rate: S.meta.settings.default_kdv }, onSaved: () => route() });
  await crud($('#pl', el), 'payables', { defaults: { date: today(), due_date: today(), kdv_rate: S.meta.settings.default_kdv }, onChange: () => route() });
};

PAGES.takvim = async (el) => {
  const [ev, fc] = await Promise.all([GET('/api/calendar?days=90'), GET('/api/forecast?weeks=13')]);
  const tl = { tahsilat: 'Tahsilat', borc: 'Borç', duzenli: 'Düzenli ödeme', bordro: 'Bordro' };
  el.innerHTML = `<div class="grid g2"><div class="card"><h2>Tahmini nakit akışı – 13 hafta</h2><div class="kv small"><div>Başlangıç nakit</div><div class="num">${M(fc.start_cash)}</div></div>
      ${lineChart(fc.weeks.map((w) => ({ ...w, label: D(w.week_start).slice(0, 5) })), 'balance', (w) => `<b>${D(w.week_start)}</b><br>Giriş ${M(w.inflow, 0)}<br>Çıkış ${M(w.outflow, 0)}<br>Bakiye ${M(w.balance, 0)}`)}
      ${tableHTML(['Hafta', 'Giriş', 'Çıkış', 'Bakiye'], fc.weeks.map((w) => `<tr><td>${D(w.week_start)}</td><td>${M(w.inflow)}</td><td>${M(w.outflow)}</td><td>${M(w.balance)}</td></tr>`))}
      <div class="small muted mt">${esc(fc.note)}</div></div>
    <div class="card"><h2>Ödeme takvimi – 90 gün</h2>${tableHTML(['Tarih', 'Tür', 'Kalem', 'Tutar'], ev.map((e) => `<tr><td>${D(e.date)} ${e.overdue ? '<span class="pill bad">Gecikmiş</span>' : ''}</td><td>${tl[e.type]}</td><td class="wrap">${esc(e.title)}</td><td class="num ${e.direction === 'giris' ? 'pos' : ''}">${e.direction === 'giris' ? '+' : '−'}${M(e.amount)}</td></tr>`))}</div></div>`;
};

PAGES.butce = async (el) => {
  const period = new URLSearchParams(location.hash.split('?')[1] || '').get('p') || thisMonth();
  const b = await GET(`/api/budget?period=${period}`);
  const rev = b.rows.filter((r) => r.kind === 'gelir'), exp = b.rows.filter((r) => r.kind !== 'gelir');
  const sum = (a, k) => a.reduce((s, r) => s + Number(r[k]), 0);
  el.innerHTML = `<div class="row" style="margin-bottom:16px"><label class="inline small muted">Dönem <input type="month" id="per" value="${period}"></label></div>
    <div class="grid g3"><div class="card kpi"><div class="l">Gelir bütçesi / gerçekleşen</div><div class="v">${M(sum(rev, 'actual'), 0)}</div><div class="l">Bütçe ${M(sum(rev, 'budget'), 0)}</div></div>
      <div class="card kpi"><div class="l">Gider bütçesi / gerçekleşen</div><div class="v">${M(sum(exp, 'actual'), 0)}</div><div class="l">Bütçe ${M(sum(exp, 'budget'), 0)}</div></div>
      <div class="card kpi accent"><div class="l">Dönem net kârı</div><div class="v">${M(b.pnl.net_profit, 0)}</div><div class="l">Gelir ${M(b.pnl.revenue, 0)}</div></div></div>
    <div class="card mt"><h2>Bütçe – gerçekleşen karşılaştırması</h2>${budgetTable(b.rows)}
    <div class="small muted mt">Gelir kalemlerinde gerçekleşen ≥ bütçe, gider kalemlerinde gerçekleşen ≤ bütçe olumludur.</div></div>
    <div class="card mt"><h2>Bütçe kalemleri – ${period}</h2><div id="bl"></div></div>`;
  $('#per').onchange = (e) => { location.hash = `#/butce?p=${e.target.value}`; };
  await crud($('#bl', el), 'budgets', { filters: { period }, defaults: { period }, onChange: () => route() });
};

PAGES.yatirim = async (el) => {
  const r = await GET('/api/investment');
  const cats = { motosiklet: 'Motosiklet', led: 'LED ekran', batarya: 'Batarya', baglanti: 'Bağlantı ekipmanı', montaj: 'Montaj', kurulus: 'Kuruluş', yazilim: 'Yazılım', yenileme: 'Yenileme', diger: 'Diğer' };
  el.innerHTML = `<div class="grid g4">
    <div class="card kpi accent"><div class="l">Toplam yatırım (envanter)</div><div class="v">${M(r.total_capex, 0)}</div><div class="l">Net defter değeri ${M(r.total_net_book_value, 0)}</div></div>
    <div class="card kpi"><div class="l">Birikmiş amortisman</div><div class="v">${M(r.total_accumulated_depreciation, 0)}</div><div class="l">Doğrusal, ay başı kuralı</div></div>
    <div class="card kpi"><div class="l">Geri dönüş süresi (gerçekleşen)</div><div class="v">${r.trailing.payback_months ? fmtN(r.trailing.payback_months, 1) + ' ay' : 'Geri dönmüyor'}</div><div class="l">Son 3 ay ort. nakit akışı ${M(r.trailing.avg_monthly_cash_flow, 0)}</div></div>
    <div class="card kpi"><div class="l">Yıllık ROI (gerçekleşen)</div><div class="v">${P(r.trailing.roi_annual_pct)}</div><div class="l">Başabaş aylık ciro ${M(r.trailing.breakeven_monthly_revenue, 0)}</div></div></div>
  <div class="grid g2 mt"><div class="card"><h2>Planlanan (baz senaryo)</h2><div class="kv">
    <div>Planlanan toplam yatırım</div><div class="num">${M(r.plan.investment_total)}</div><div>Geri dönüş süresi</div><div class="num">${r.plan.payback_months ? fmtN(r.plan.payback_months, 1) + ' ay' : 'Geri dönmüyor'}</div>
    <div>Yıllık ROI</div><div class="num">${P(r.plan.roi_annual_pct)}</div><div>Başabaş aylık ciro</div><div class="num">${M(r.plan.breakeven_revenue)}</div>
    <div>Başabaş doluluk</div><div class="num">${P(r.plan.breakeven_occupancy_pct)}</div><div>Ünite TCO – Walk (ömür boyu)</div><div class="num">${M(r.plan.tco_walk_unit)}</div>
    <div>Ünite TCO – Moto (ömür boyu)</div><div class="num">${M(r.plan.tco_moto_unit)}</div><div>Aylık amortisman</div><div class="num">${M(r.plan.depreciation)}</div></div>
    <div class="small muted mt">Plan değerleri Simülasyon merkezindeki “fiyatlandırma maliyet tabanı” senaryosundan gelir.</div></div>
  <div class="card"><h2>Yatırım kırılımı</h2>${tableHTML(['Kalem', 'Tutar'], Object.entries(r.by_category).map(([k, v]) => `<tr><td>${cats[k] || k}</td><td>${M(v)}</td></tr>`))}</div></div>
  <div class="card mt"><h2>Ünite bazında sahip olma maliyeti ve kârlılık</h2>${tableHTML(['Ünite', 'Yatırım', 'Birikmiş amort.', 'Defter değeri', 'İşletme gid.', 'Personel', 'Gelir', 'Kâr', 'ROI', 'TCO (bugüne)', 'TCO (plan)', 'Geri dönüş'],
    r.rows.map((u) => `<tr><td>${esc(u.code)} <span class="muted small">${u.type === 'walk' ? 'Walk' : 'Moto'}</span></td><td>${M(u.capex, 0)}</td><td>${M(u.accumulated_depreciation, 0)}</td><td>${M(u.net_book_value, 0)}</td>
      <td>${M(u.operating_costs, 0)}</td><td>${M(u.staff_costs, 0)}</td><td>${M(u.revenue, 0)}</td><td>${M(u.profit, 0)}</td><td class="num">${P(u.roi_pct)}</td><td>${M(u.tco_to_date, 0)}</td><td>${M(u.planned_tco, 0)}</td>
      <td class="num">${u.payback_months ? fmtN(u.payback_months, 1) + ' ay' : '–'}</td></tr>`))}
    <div class="small muted mt">Genel kuruluş kalemleri aktif ünitelere eşit dağıtılır. Gelir, rezervasyon ağırlığına göre ünitelere paylaştırılır.</div></div>
  <div class="card mt" id="inv-tabs"></div>`;
  tabs($('#inv-tabs', el), [
    ['assets', 'Yatırım kalemleri', (c) => crud(c, 'assets', { defaults: { purchase_date: today(), life_months: 36 }, onChange: () => route() })],
    ['units', 'Reklam üniteleri', (c) => crud(c, 'units', { defaults: { loop_seconds: 120, start_date: today() }, onChange: () => route() })],
    ['maint', 'Bakım / yenileme giderleri', async (c) => {
      c.innerHTML = '<div class="alert info small">Bakım ve onarım giderleri, ünite seçilerek “Kasa ve banka” hareketi ya da borç kaydı olarak girilir; burada ünite bağlantılı gider hareketleri listelenir. Büyük yenilemeler “Yenileme” kategorisinde yatırım kalemi olarak amortismana tabi tutulur.</div><div id="mt"></div>';
      const cat = (await options('categories')).find((x) => x.label === 'Bakım-onarım');
      await crud($('#mt', c), 'transactions', { filters: cat ? { category_id: cat.id } : {}, defaults: { date: today(), direction: 'cikis', category_id: cat?.id, kdv_rate: 20 } });
    }],
    ['branches', 'Şehir / şube / bayilik', (c) => crud(c, 'branches')],
  ]);
};

PAGES.personel = async (el) => tabs(el, [
  ['payroll', 'Bordro maliyeti', async (c) => {
    const per = c.dataset.p || thisMonth();
    const p = await GET(`/api/payroll?period=${per}`);
    const t = p.totals;
    c.innerHTML = `<div class="row" style="margin-bottom:12px"><label class="inline small muted">Dönem <input type="month" id="pp" value="${per}"></label></div>
      <div class="grid g4"><div class="card kpi accent"><div class="l">Toplam işveren maliyeti</div><div class="v">${M(t.total_cost, 0)}</div></div>
        <div class="card kpi"><div class="l">Brüt ücret + mesai + prim</div><div class="v">${M(t.gross, 0)}</div></div>
        <div class="card kpi"><div class="l">İşveren SGK</div><div class="v">${M(t.sgk_employer, 0)}</div></div>
        <div class="card kpi"><div class="l">Yemek / ulaşım / yan haklar</div><div class="v">${M(t.benefits, 0)}</div></div></div>
      <div class="mt">${tableHTML(['Personel', 'Model', 'Kaynak', 'Saat', 'F. mesai', 'Temel ücret', 'Mesai', 'Prim', 'SGK işv.', 'Yan haklar', 'Toplam maliyet', 'Avans', 'Ödenen maaş'],
        p.rows.map((r) => `<tr><td>${esc(r.full_name)}</td><td>${r.wage_model === 'saatlik' ? 'Saatlik' : 'Aylık'}</td><td class="small">${r.source}</td><td class="num">${fmtN(r.hours, 1)}</td><td class="num">${fmtN(r.overtime_hours, 1)}</td>
          <td>${M(r.base_wage)}</td><td>${M(r.overtime)}</td><td>${M(r.bonus)}</td><td>${M(r.sgk_employer)}</td><td>${M(r.benefits)}</td><td><b>${M(r.total_cost)}</b></td><td>${M(r.advance)}</td><td>${M(r.salary_paid)}</td></tr>`))}</div>
      <div class="small muted mt">Hesap: temel ücret (aylık maaş veya saatlik ücret × saat) + fazla mesai (saatlik eşdeğer × çarpan) + prim; SGK işveren payı bu toplam üzerinden; yan haklar = (yemek + ulaşım) × çalışılan gün + diğer. Gelir vergisi, damga vergisi ve net maaş hesaplanmaz; resmi bordro yerine geçmez.</div>`;
    $('#pp', c).onchange = (e) => { c.dataset.p = e.target.value; $('.tabs button.on').click(); };
  }],
  ['emps', 'Personel kartları', (c) => crud(c, 'employees', { defaults: { start_date: today(), sgk_rate: '22.75' } })],
  ['items', 'Prim / avans / maaş', (c) => crud(c, 'payroll_items', { defaults: { period: thisMonth(), date: today() } })],
  ['logs', 'Çalışma kayıtları', (c) => crud(c, 'work_logs', { defaults: { date: today(), hours: 8 } })],
  ['profit', 'Personel kârlılığı', async (c) => {
    const p = await GET(`/api/employee-profit?period=${thisMonth()}`);
    c.innerHTML = `${tableHTML(['Personel', 'Sınıf', 'Atanan gelir', 'Maliyet', 'Katkı', 'Marj'], p.rows.map((r) => `<tr><td>${esc(r.full_name)}</td><td>${r.cost_class === 'direkt' ? 'Saha' : 'Ofis'}</td><td>${M(r.revenue)}</td><td>${M(r.cost)}</td><td>${M(r.profit)}</td><td class="num">${P(r.margin_pct)}</td></tr>`))}<div class="small muted mt">${esc(p.note)} Dönem: ${thisMonth()}</div>`;
  }],
  ['field', 'PiXeL FIELD API', async (c) => {
    c.innerHTML = `<div class="card"><h2>PiXeL FIELD entegrasyon katmanı</h2>
      <p>PiXeL FIELD, doğrulanmış çalışma kayıtlarını aşağıdaki uç noktaya gönderir. Kayıtlar <code>external_id</code> ile idempotent işlenir (aynı kayıt tekrar gelirse güncellenir). Yalnızca <code>verified: true</code> kayıtlar kabul edilir.</p>
      <pre style="white-space:pre-wrap;background:#000;border:1px solid var(--line);border-radius:10px;padding:12px;font-size:12px">POST /api/v1/field/work-logs
X-API-Key: pxf_…
Content-Type: application/json

{"records": [{"external_id": "FIELD-2026-000123", "employee_code": "P-W01", "unit_code": "W01",
  "date": "2026-12-01", "hours": 8, "overtime_hours": 1, "verified": true, "note": "Rota A"}]}

GET /api/v1/field/health · GET /api/v1/field/employees · GET /api/v1/field/units</pre>
      <p class="small muted">API anahtarları <a href="#/ayarlar">Ayarlar → API anahtarları</a> bölümünden yönetici tarafından oluşturulur. Ayrıntılı şema: <a href="/docs" target="_blank">/docs</a> (OpenAPI).</p></div>`;
  }],
]);

/* ---- Fiyatlandırma */
function quoteCard(q) {
  return `${alerts(q.warnings)}<div class="grid g3 mt">
    <div class="card kpi"><div class="l">Liste fiyatı</div><div class="v">${M(q.list_price)}</div><div class="l">İndirim ${P(q.effective_discount_pct, 2)} = ${M(q.discount)}</div></div>
    <div class="card kpi accent"><div class="l">Net satış (KDV hariç)</div><div class="v">${M(q.net_price)}</div><div class="l">KDV dahil ${M(q.kdv.gross)}</div></div>
    <div class="card kpi"><div class="l">Kâr / marj</div><div class="v">${M(q.profit)}</div><div class="l">Marj ${P(q.margin_pct)}</div></div></div>
    <div class="kv mt"><div>Yayın saati (ünite başı)</div><div class="num">${fmtN(q.airtime_hours_per_unit, 2)} sa (günlük ${fmtN(q.daily_hours, 1)} sa)</div>
    <div>Saatte tekrar · döngüdeki slot</div><div class="num">${fmtN(q.plays_per_hour, 1)} · ${q.slots_per_loop}</div>
    <div>Toplam gösterim</div><div class="num">${fmtN(q.total_plays, 0)}</div>
    <div>Birim yayın maliyeti / fiyatı</div><div class="num">${M(q.cost_per_play, 4)} / ${M(q.price_per_play, 4)}</div>
    <div>Doğrudan pay maliyeti (tam doluluk)</div><div class="num">${M(q.allocated_cost)}</div>
    <div>Tam maliyet (hedef doluluk %${fmtN(q.context.target_occupancy_pct, 0)})</div><div class="num">${M(q.full_cost)}</div>
    <div>Satış komisyonu</div><div class="num">${M(q.commission)}</div>
    <div class="strong">Minimum satış fiyatı (hedef marj %${fmtN(q.context.target_margin_pct, 0)})</div><div class="num strong">${M(q.min_price)}</div>
    <div>Verilebilecek azami indirim</div><div class="num">${P(q.max_discount_pct, 2)}</div>
    ${q.discounts.map((d) => `<div>${esc(d.label)}</div><div class="num">%${fmtN(d.pct, 2)}</div>`).join('')}</div>
    <div class="small muted mt">Maliyet tabanı: “${esc(q.context.base_scenario)}” senaryosu · ünite-saat maliyeti Walk ${M(q.context.unit_hour_cost.walk)} / Moto ${M(q.context.unit_hour_cost.moto)}</div>`;
}

PAGES.fiyatlandirma = async (el) => tabs(el, [
  ['calc', 'Fiyat hesaplayıcı', async (c) => {
    const [regions, bands, pkgs, custs] = await Promise.all([options('regions'), options('time_bands'), options('packages'), options('customers')]);
    const sel = (n, list, empty = 'Standart') => `<select name="${n}"><option value="">${empty}</option>${list.map((o) => `<option value="${o.id}">${esc(o.label)}</option>`).join('')}</select>`;
    c.innerHTML = `<div class="grid g2"><div class="card"><h2>Teklif parametreleri</h2><form class="form" id="qf">
      <label class="f">Ağ<select name="unit_type"><option value="walk">PiXeL Walk</option><option value="moto">PiXeL Moto</option></select></label>
      <label class="f">Spot süresi<select name="spot_seconds">${['5', '10', '15', '20', '30'].map((s) => `<option${s === '10' ? ' selected' : ''}>${s}</option>`).join('')}</select></label>
      <label class="f">Dönem<select name="period"><option value="dakika">Dakika</option><option value="saat">Saat</option><option value="gun" selected>Gün</option><option value="hafta">Hafta</option><option value="ay">Ay</option></select></label>
      <label class="f">Dönem adedi<input name="quantity" type="number" step="any" value="1"></label>
      <label class="f">Ünite sayısı<input name="units_count" type="number" value="1" min="1"></label>
      <label class="f">Bölge${sel('region_id', regions)}</label>
      <label class="f">Zaman dilimi${sel('band_id', bands, 'Tüm gün')}</label>
      <label class="f">Paket${sel('package_id', pkgs, '–')}</label>
      <label class="f">Müşteri (özel indirim)${sel('customer_id', custs, '–')}</label>
      <label class="f">Teklif indirimi %<input name="discount_pct" type="number" step="any" value="0"></label></form>
      <div class="small muted mt">Paket seçildiğinde paket indirimi uygulanır; ağ/spot/dönem alanlarını paketle uyumlu girin.</div></div>
      <div class="card"><h2>Sonuç</h2><div id="qr"></div></div></div>`;
    const f = $('#qf', c);
    const run = guard(async () => { $('#qr', c).innerHTML = quoteCard(await POST('/api/pricing/quote', Object.fromEntries(new FormData(f)))); });
    f.addEventListener('input', run); f.addEventListener('change', run); run();
  }],
  ['tariff', 'Tarife tablosu', async (c) => {
    const draw = async (ut) => {
      const t = await GET(`/api/pricing/tariff?unit_type=${ut}`);
      c.innerHTML = `<div class="row" style="margin-bottom:12px"><div class="seg" id="ut"><button data-u="walk" class="${ut === 'walk' ? 'on' : ''}">PiXeL Walk</button><button data-u="moto" class="${ut === 'moto' ? 'on' : ''}">PiXeL Moto</button></div>
        <span class="small muted">1 ünite · 1 dönem · indirimsiz liste fiyatı (altında: minimum satış fiyatı)</span></div>
        ${tableHTML(['Dönem', '5 sn', '10 sn', '15 sn', '20 sn', '30 sn'], t.rows.map((r) => `<tr><td>${{ dakika: 'Dakika', saat: 'Saat', gun: 'Gün', hafta: 'Hafta', ay: 'Ay' }[r.period]}</td>${['5', '10', '15', '20', '30'].map((s) => `<td>${M(r.cells[s].list_price)}<br><span class="small muted">min ${M(r.cells[s].min_price)}</span></td>`).join('')}</tr>`))}`;
      $$('#ut button', c).forEach((b) => { b.onclick = () => draw(b.dataset.u); });
    };
    await draw('walk');
  }],
  ['settings', 'Tarife ayarları', async (c) => settingsForm(c, [
    ['base_price_walk_10s_hour', 'Walk baz fiyat (10 sn, 1 saat, 1 ünite, TL)'], ['base_price_moto_10s_hour', 'Moto baz fiyat (10 sn, 1 saat, 1 ünite, TL)'],
    ['duration_multipliers', 'Spot süresi çarpanları (JSON: {"5":"0.6",…})'], ['period_factors', 'Dönem çarpanları (JSON: {"dakika":"1.25",…})'],
    ['hours_per_day', 'Günlük yayın saati'], ['weekly_days', 'Haftalık yayın günü'], ['monthly_days', 'Aylık yayın günü'],
    ['target_margin_pct', 'Hedef kâr marjı %'], ['target_occupancy_pct', 'Hedef doluluk % (maliyet paylaşımı)'], ['sales_commission_pct', 'Satış komisyonu %'],
  ], 'Tarife ayarları değiştiğinde yeni teklifler bu değerlerle hesaplanır; kayıtlı kampanyalar düzenlendiğinde yeniden fiyatlanır.')],
  ['packages', 'Bronz / Silver / Gold / Platinum', (c) => crud(c, 'packages', {
    actions: (r) => `<button class="btn sm" data-pq="${r.id}">Fiyatla</button>`,
    bind: (c2, rows) => $$('[data-pq]', c2).forEach((b) => { b.onclick = guard(async () => {
      const p = rows.find((x) => String(x.id) === b.dataset.pq);
      const q = await POST('/api/pricing/quote', { ...p, package_id: p.id, region_id: null, discount_pct: 0 });
      modal(`${p.name} paketi`, quoteCard(q), { wide: true });
    }); }),
  })],
  ['regions', 'Bölgeler', (c) => crud(c, 'regions')],
  ['bands', 'Zaman dilimleri / yoğun saat', (c) => crud(c, 'time_bands')],
  ['capacity', 'Kapasite ve doluluk', async (c) => {
    const s = c.dataset.s || today().slice(0, 8) + '01', e = c.dataset.e || today();
    const r = await GET(`/api/capacity?start=${s}&end=${e}`);
    c.innerHTML = `<div class="row" style="margin-bottom:12px"><input type="date" id="cs" value="${s}" style="width:auto"><input type="date" id="ce" value="${e}" style="width:auto">
      <span class="pill blue">Toplam doluluk ${P(r.occupancy_pct)}</span></div>
      ${tableHTML(['Ünite', 'Tür', 'Kapasite (sn·saat)', 'Satılmış', 'Boş', 'Doluluk', ''], r.rows.map((u) => `<tr><td>${esc(u.code)}</td><td>${u.type === 'walk' ? 'Walk' : 'Moto'}</td><td class="num">${fmtN(u.capacity, 0)}</td><td class="num">${fmtN(u.sold, 0)}</td><td class="num">${fmtN(u.empty, 0)}</td><td class="num">${P(u.occupancy_pct)}</td><td style="width:160px">${meter(u.occupancy_pct)}</td></tr>`))}
      <div class="small muted mt">${esc(r.note)} Teklif aşamasındaki rezervasyonlar da kapasite ayırır; iptal edilenler hariçtir. Çifte rezervasyon ve döngü süresini aşan rezervasyonlar sistem tarafından reddedilir.</div>`;
    $('#cs', c).onchange = $('#ce', c).onchange = () => { c.dataset.s = $('#cs', c).value; c.dataset.e = $('#ce', c).value; $('.tabs button.on').click(); };
  }],
]);

async function settingsForm(c, keys, note) {
  const s = S.meta.settings;
  c.innerHTML = `<div class="card"><form class="form" id="sf">${keys.map(([k, l]) => `<label class="f${s[k] && s[k].startsWith('{') ? ' full' : ''}">${esc(l)}<input name="${k}" value="${esc(s[k])}" ${canFin() ? '' : 'disabled'}></label>`).join('')}
    ${canFin() ? '<div class="actions full"><button class="btn primary">Kaydet</button></div>' : ''}</form>${note ? `<div class="small muted mt">${esc(note)}</div>` : ''}</div>`;
  $('#sf', c).onsubmit = guard(async (e) => {
    e.preventDefault();
    S.meta.settings = await PUT('/api/settings', Object.fromEntries(new FormData(e.target)));
    toast('Ayarlar kaydedildi');
  });
}

function fxCard(c) {
  const s = S.meta.settings;
  c.insertAdjacentHTML('beforeend', `<div class="card mt"><h2>USD / TRY kuru</h2>
    <div class="kv"><div>Güncel kur</div><div class="strong num">1 USD = ${fmtN(s.usd_try, 4)} ₺</div><div>Kaynak</div><div>${esc(fxInfo().replace('Kaynak: ', ''))}</div></div>
    ${canFin() ? `<div class="row mt"><label class="f check"><input type="checkbox" id="fxauto"${s.usd_auto_update === '1' ? ' checked' : ''}> Her gün TCMB'den otomatik güncelle</label><span class="grow"></span>
      <button class="btn primary" id="fxnow">TCMB'den şimdi güncelle</button></div>` : ''}
    <div class="small muted mt">TCMB gösterge kurlarından ABD Doları döviz satış kuru alınır (tcmb.gov.tr/kurlar). İnternet yoksa son kur korunur; kuru yukarıdan elle de girebilirsiniz.</div></div>`);
  if ($('#fxnow', c)) $('#fxnow', c).onclick = guard(async () => {
    S.meta.settings = await POST('/api/fx/update'); toast(`Kur güncellendi: 1 USD = ${fmtN(S.meta.settings.usd_try, 4)} ₺`); shell(); route();
  });
  if ($('#fxauto', c)) $('#fxauto', c).onchange = guard(async (e) => {
    S.meta.settings = await PUT('/api/settings', { usd_auto_update: e.target.checked ? '1' : '0' });
    toast(e.target.checked ? 'Kur her gün otomatik güncellenecek' : 'Otomatik kur güncellemesi kapatıldı');
  });
}

/* ---- Simülasyon */
PAGES.simulasyon = async (el) => {
  const scenarios = await GET('/api/e/scenarios');
  const sim = S.meta.sim;
  let current = scenarios.find((s) => s.is_base) || scenarios[0];
  let params = current ? JSON.parse(current.params) : { ...sim.defaults };
  el.innerHTML = `<div class="tabs"><button data-t="edit" class="on">Senaryo düzenleyici</button><button data-t="cmp">Senaryo karşılaştırma</button><button data-t="three">İyimser / gerçekçi / kötümser</button></div><div id="sc"></div>`;
  const sc = $('#sc', el);
  const setTab = (t) => { $$('.tabs button', el).forEach((b) => b.classList.toggle('on', b.dataset.t === t)); ({ edit, cmp, three })[t](); };
  $$('.tabs button', el).forEach((b) => { b.onclick = guard(() => setTab(b.dataset.t)); });

  async function edit() {
    sc.innerHTML = `<div class="row" style="margin-bottom:12px"><select id="scs" style="width:auto">${scenarios.map((s) => `<option value="${s.id}"${current && s.id === current.id ? ' selected' : ''}>${esc(s.name)}${s.is_base ? ' (maliyet tabanı)' : ''}</option>`).join('')}</select>
      ${canFin() ? `<button class="btn" id="sv">Kaydet</button><button class="btn" id="sn">Yeni senaryo olarak kaydet</button><button class="btn" id="sb">Maliyet tabanı yap</button>${current ? '<button class="btn danger" id="sd">Sil</button>' : ''}` : ''}
      <button class="btn" id="rs">Varsayılanlara dön</button></div>
      <div class="grid" style="grid-template-columns:minmax(0,1fr) minmax(0,1.3fr)"><div id="si"></div><div id="so"></div></div>`;
    $('#si', sc).innerHTML = sim.groups.map(([g, keys]) => `<div class="sim-group"><h4>${esc(g)}</h4><div class="form">${keys.map((k) => `<label class="f">${esc(sim.labels[k])}<input type="number" step="any" name="${k}" value="${esc(params[k] ?? sim.defaults[k])}" inputmode="decimal"></label>`).join('')}</div></div>`).join('');
    const run = guard(async () => {
      $$('#si input', sc).forEach((i) => { params[i.name] = i.value; });
      $('#so', sc).innerHTML = simResult(await POST('/api/simulate', { params }));
    });
    let t; $('#si', sc).addEventListener('input', () => { clearTimeout(t); t = setTimeout(run, 250); });
    run();
    $('#scs', sc).onchange = (e) => { current = scenarios.find((s) => String(s.id) === e.target.value); params = JSON.parse(current.params); edit(); };
    $('#rs', sc).onclick = () => { params = { ...sim.defaults }; edit(); };
    if ($('#sv', sc)) {
      $('#sv', sc).onclick = guard(async () => { if (!current) return; const r = await PUT(`/api/e/scenarios/${current.id}`, { params }); Object.assign(current, r); toast('Senaryo kaydedildi'); });
      $('#sn', sc).onclick = guard(async () => {
        const name = prompt('Senaryo adı'); if (!name) return;
        const r = await POST('/api/e/scenarios', { name, kind: 'ozel', params }); scenarios.push(r); current = r; toast('Yeni senaryo oluşturuldu'); edit();
      });
      $('#sb', sc).onclick = guard(async () => { if (!current) return; await PUT(`/api/e/scenarios/${current.id}`, { params, is_base: 1 }); scenarios.forEach((s) => { s.is_base = s.id === current.id ? 1 : 0; }); toast('Fiyatlandırma maliyet tabanı güncellendi'); edit(); });
      if ($('#sd', sc)) $('#sd', sc).onclick = guard(async () => { if (!(await confirmBox('Senaryo silinsin mi?'))) return; await DEL(`/api/e/scenarios/${current.id}`); route(); });
    }
  }
  async function cmp() {
    const opt = (sel) => scenarios.map((s) => `<option value="${s.id}"${s.id === sel ? ' selected' : ''}>${esc(s.name)}</option>`).join('');
    const a0 = (scenarios.find((s) => s.is_base) || scenarios[0])?.id, b0 = (scenarios.find((s) => s.kind === 'yatirim') || scenarios[1] || scenarios[0])?.id;
    sc.innerHTML = `<div class="row" style="margin-bottom:12px">Mevcut <select id="ca" style="width:auto">${opt(a0)}</select> ↔ Yeni <select id="cb" style="width:auto">${opt(b0)}</select></div><div id="cr"></div>`;
    const lbl = { revenue: 'Aylık ciro', total_costs: 'Toplam maliyet', gross_profit: 'Brüt kâr', operating_profit: 'Faaliyet kârı', net_profit: 'Net kâr', net_margin_pct: 'Net kâr marjı %', breakeven_occupancy_pct: 'Başabaş doluluk %', investment_total: 'Toplam yatırım', payback_months: 'Geri dönüş (ay)', roi_annual_pct: 'Yıllık ROI %' };
    const run = guard(async () => {
      const A = scenarios.find((s) => String(s.id) === $('#ca', sc).value), B = scenarios.find((s) => String(s.id) === $('#cb', sc).value);
      const r = await POST('/api/simulate/compare', { a: JSON.parse(A.params), b: JSON.parse(B.params) });
      const isPct = (k) => k.endsWith('_pct') || k === 'payback_months';
      $('#cr', sc).innerHTML = tableHTML(['Gösterge', esc(A.name), esc(B.name), 'Fark'], r.rows.map((x) => `<tr><td>${lbl[x.key]}</td>${[x.a, x.b, x.diff].map((v) => `<td class="num">${isPct(x.key) ? (v === null ? 'Geri dönmüyor / –' : fmtN(v, 1)) : M(v, 0)}</td>`).join('')}</tr>`)) +
        `<div class="grid g2 mt"><div class="card"><h2>${esc(A.name)}</h2>${plStatement(r.a)}</div><div class="card"><h2>${esc(B.name)}</h2>${plStatement(r.b)}</div></div>`;
    });
    $('#ca', sc).onchange = $('#cb', sc).onchange = run; run();
  }
  async function three() {
    sc.innerHTML = '<div class="muted">Hesaplanıyor…</div>';
    const kinds = [['iyimser', 'İyimser'], ['gercekci', 'Gerçekçi'], ['kotumser', 'Kötümser']];
    const res = [];
    for (const [k] of kinds) { const p = await POST('/api/simulate/derive', { params, kind: k }); res.push({ p, r: await POST('/api/simulate', { params: p }) }); }
    const keys = [['walk_occupancy_pct', 'Walk doluluk %', 'p'], ['moto_occupancy_pct', 'Moto doluluk %', 'p'], ['revenue', 'Aylık ciro'], ['total_costs', 'Toplam maliyet'], ['operating_profit', 'Faaliyet kârı'], ['net_profit', 'Net kâr'], ['net_margin_pct', 'Net marj %', 'n'], ['breakeven_occupancy_pct', 'Başabaş doluluk %', 'n'], ['payback_months', 'Geri dönüş (ay)', 'n'], ['roi_annual_pct', 'Yıllık ROI %', 'n']];
    sc.innerHTML = `<div class="alert info small">Seçili senaryodan türetilir: İyimser = doluluk ×1,30, fiyat ×1,10, operasyon giderleri ×0,95; Kötümser = doluluk ×0,60, fiyat ×0,90, giderler ×1,10.</div>
      ${tableHTML(['Gösterge', ...kinds.map((k) => k[1])], keys.map(([k, l, t]) => `<tr><td>${l}</td>${res.map((x) => `<td class="num">${t === 'p' ? fmtN(x.p[k], 1) : t === 'n' ? (x.r[k] === null ? '–' : fmtN(x.r[k], 1)) : M(x.r[k], 0)}</td>`).join('')}</tr>`))}
      ${canFin() ? '<div class="row mt"><button class="btn primary" id="sv3">Üç senaryoyu kaydet</button></div>' : ''}`;
    if ($('#sv3', sc)) $('#sv3', sc).onclick = guard(async () => {
      const stamp = new Date().toLocaleString('tr-TR');
      for (let i = 0; i < 3; i++) { const r = await POST('/api/e/scenarios', { name: `${kinds[i][1]} (${stamp})`, kind: kinds[i][0], params: res[i].p }); scenarios.push(r); }
      toast('Senaryolar kaydedildi');
    });
  }
  setTab('edit');
};

function simResult(r) {
  const cb = Object.entries(r.cost_breakdown);
  const maxC = Math.max(1, ...cb.map(([, v]) => Number(v)));
  return `<div class="grid g2">
    <div class="card kpi accent"><div class="l">Aylık ciro</div><div class="v">${M(r.revenue, 0)}</div><div class="l">Walk ${M(r.revenue_walk, 0)} · Moto ${M(r.revenue_moto, 0)}</div></div>
    <div class="card kpi"><div class="l">Net kâr tahmini</div><div class="v">${M(r.net_profit, 0)}</div><div class="l">Net marj ${P(r.net_margin_pct)}</div></div>
    <div class="card kpi"><div class="l">Başabaş</div><div class="v">${M(r.breakeven_revenue, 0)}</div><div class="l">Gereken doluluk ${P(r.breakeven_occupancy_pct)}</div></div>
    <div class="card kpi"><div class="l">Geri dönüş · ROI</div><div class="v">${r.payback_months ? fmtN(r.payback_months, 1) + ' ay' : 'Geri dönmüyor'}</div><div class="l">Yıllık ROI ${P(r.roi_annual_pct)} · Yatırım ${M(r.investment_total, 0)}</div></div></div>
  <div class="card mt"><h2>Aylık gelir tablosu</h2>${plStatement(r)}</div>
  <div class="card mt"><h2>Maliyet kırılımı – toplam ${M(r.total_costs, 0)}</h2>${cb.map(([k, v]) => `<div class="row small" style="margin:6px 0"><span style="width:150px">${esc(k)}</span><div class="grow"><div class="bar-track"><div class="bar-fill" style="width:${(Number(v) / maxC) * 100}%"></div></div></div><span style="width:110px" class="num">${M(v, 0)}</span></div>`).join('')}</div>
  <div class="card mt"><h2>Birim ekonomisi</h2><div class="kv">
    <div>Ünite aylık maliyeti – Walk / Moto</div><div class="num">${M(r.unit_monthly_cost_walk, 0)} / ${M(r.unit_monthly_cost_moto, 0)}</div>
    <div>Ünite-saat maliyeti – Walk / Moto</div><div class="num">${M(r.unit_hour_cost_walk)} / ${M(r.unit_hour_cost_moto)}</div>
    <div>Ünite TCO (ömür boyu) – Walk / Moto</div><div class="num">${M(r.tco_walk_unit, 0)} / ${M(r.tco_moto_unit, 0)}</div>
    <div>Tam doluluk cirosu</div><div class="num">${M(r.full_capacity_revenue, 0)}</div>
    <div>Personel başı ciro / faaliyet kârı</div><div class="num">${M(r.revenue_per_staff, 0)} / ${M(r.profit_per_staff, 0)}</div>
    <div>Aylık nakit akışı (net kâr + amortisman)</div><div class="num">${M(r.monthly_cash_flow, 0)}</div>
    <div>Kredi taksiti</div><div class="num">${M(r.loan_installment, 0)}</div></div></div>`;
}

/* ---- Müşteriler ve kampanyalar */
PAGES.musteriler = async (el) => tabs(el, [
  ['list', 'Müşteri kartları', (c) => crud(c, 'customers', { defaults: { payment_terms_days: 30 } })],
  ['profit', 'Müşteri kârlılığı', async (c) => {
    const rows = await GET('/api/customer-profit');
    c.innerHTML = tableHTML(['Müşteri', 'Kampanya', 'Net satış', 'Maliyet (komisyon dahil)', 'Kâr', 'Marj', 'Faturalanan', 'Tahsil edilen', 'Açık bakiye'], rows.map((r) => `<tr><td>${esc(r.name)}</td><td class="num">${r.confirmed_campaigns}/${r.campaigns}</td><td>${M(r.sales)}</td><td>${M(r.cost)}</td><td>${M(r.profit)}</td><td class="num">${P(r.margin_pct)}</td><td>${M(r.invoiced)}</td><td>${M(r.collected)}</td><td>${M(r.outstanding)}</td></tr>`)) +
      '<div class="small muted mt">Satış ve maliyet onaylanmış/yayında/tamamlanmış kampanyalardan; faturalanan ve tahsilat fatura kayıtlarından gelir.</div>';
  }],
]);

PAGES.kampanyalar = async (el) => {
  el.innerHTML = '<div id="cl"></div>';
  await crud($('#cl', el), 'campaigns', {
    defaults: { start_date: today(), end_date: today(), status: 'teklif', units_count: 1, quantity: 1 },
    columns: ['customer_id', 'name', 'status', 'unit_type', 'spot_seconds', 'period', 'start_date', 'end_date', 'net_price', 'profit'],
    preview: async (data) => quoteCard(await POST('/api/pricing/quote', data)),
    actions: (r) => `<a class="btn sm" href="/api/campaigns/${r.id}/quote.pdf" download>PDF teklif</a><button class="btn sm" data-bk="${r.id}">Rezervasyon</button>${canFin() ? `<button class="btn sm" data-iv="${r.id}">Fatura</button>` : ''}`,
    bind: (c, rows) => {
      $$('[data-bk]', c).forEach((b) => { b.onclick = () => bookings(rows.find((x) => String(x.id) === b.dataset.bk)); });
      $$('[data-iv]', c).forEach((b) => { b.onclick = () => {
        const r = rows.find((x) => String(x.id) === b.dataset.iv);
        openForm('invoices', null, { defaults: { customer_id: r.customer_id, campaign_id: r.id, date: today(), due_date: today(), net_amount: r.net_price, kdv_rate: S.meta.settings.default_kdv, installments: 1, number: `PX-${today().slice(0, 4)}-${String(r.id).padStart(4, '0')}` }, onSaved: () => toast('Fatura oluşturuldu') });
      }; });
    },
  });
};

async function bookings(camp) {
  const m = modal(`Rezervasyonlar · ${camp.name}`, '<div id="bk"></div>', { wide: true });
  const units = (await options('units')).filter((u) => u.type === camp.unit_type);
  const draw = guard(async () => {
    const rows = await GET(`/api/e/bookings?campaign_id=${camp.id}`);
    $('#bk', m.el).innerHTML = `<div class="small muted">Ağ: ${camp.unit_type === 'walk' ? 'PiXeL Walk' : 'PiXeL Moto'} · Spot ${camp.spot_seconds} sn · ${D(camp.start_date)}–${D(camp.end_date)}</div>
      ${tableHTML(['Ünite', 'Tarih', 'Saat', 'Spot', ''], rows.map((b) => `<tr><td>${esc(b._labels?.unit_id)}</td><td>${D(b.start_date)}–${D(b.end_date)}</td><td>${b.start_hour}:00–${b.end_hour}:00</td><td>${b.spot_seconds} sn</td><td>${can(['finans', 'satis']) ? `<button class="btn sm danger" data-x="${b.id}">Sil</button>` : ''}</td></tr>`))}
      ${can(['finans', 'satis']) ? `<h4>Rezervasyon ekle</h4><form class="form cols3" id="bf">
        <label class="f">Ünite<select name="unit_id">${units.map((u) => `<option value="${u.id}">${esc(u.label)}</option>`).join('')}</select></label>
        <label class="f">Başlangıç<input type="date" name="start_date" value="${camp.start_date}"></label><label class="f">Bitiş<input type="date" name="end_date" value="${camp.end_date}"></label>
        <label class="f">Başlangıç saati<input type="number" name="start_hour" value="10" min="0" max="23"></label><label class="f">Bitiş saati<input type="number" name="end_hour" value="18" min="1" max="24"></label>
        <label class="f">Spot (sn)<input type="number" name="spot_seconds" value="${camp.spot_seconds}"></label>
        <div class="full" id="bc"></div>
        <div class="actions full"><button type="button" class="btn" id="chk">Kapasiteyi kontrol et</button><button class="btn primary">Rezerve et</button></div></form>` : ''}`;
    const f = $('#bf', m.el);
    if (f) {
      const data = () => ({ ...Object.fromEntries(new FormData(f)), campaign_id: camp.id });
      $('#chk', m.el).onclick = async () => {
        try { const r = await POST('/api/pricing/check-booking', data()); $('#bc', m.el).innerHTML = `<div class="alert info">✓ Uygun: en yoğun anda ${r.peak_load} sn / döngü ${r.loop_seconds} sn</div>`; }
        catch (e) { $('#bc', m.el).innerHTML = `<div class="alert critical">⛔ ${esc(e.message)}</div>`; }
      };
      f.onsubmit = async (e) => {
        e.preventDefault();
        try { await POST('/api/e/bookings', data()); toast('Rezervasyon eklendi'); draw(); }
        catch (err) { $('#bc', m.el).innerHTML = `<div class="alert critical">⛔ ${esc(err.message)}</div>`; }
      };
    }
    $$('[data-x]', m.el).forEach((b) => { b.onclick = guard(async () => { await DEL(`/api/e/bookings/${b.dataset.x}`); draw(); }); });
  });
  draw();
}

/* ---- Ürün ve hizmet kataloğu (LED satış, kiralama, ajans) */
const fieldOpts = (entity, name) => S.meta.entities[entity].fields.find((x) => x.name === name).options;
async function catalogItems() { return GET('/api/e/catalog_items'); }

PAGES.katalog = async (el) => tabs(el, [
  ['liste', 'Fiyat listesi', async (c) => {
    const items = await catalogItems();
    const secs = fieldOpts('catalog_items', 'section'), units = fieldOpts('catalog_items', 'unit');
    const rate = num(S.meta.settings.usd_try);
    const groups = Object.entries(secs).map(([k, label]) => [label, items.filter((i) => i.section === k)]).filter(([, l]) => l.length);
    c.innerHTML = `<div class="row" style="margin-bottom:12px"><span class="grow small muted">Fiyatlar KDV hariçtir. USD fiyatların TL karşılığı güncel kurla (1 USD = ${fmtN(rate, 4)} ₺) gösterilir.
      Kaynak: PiXeL X 2026 satış fiyat listesi, LED kiralama kataloğu ve ajans hizmetleri belgeleri. Fiyatı değiştirmek için “Katalog kayıtları” sekmesini kullanın.</span>
      ${can(S.meta.entities.quotes.write) ? '<button class="btn primary" id="nq">+ Yeni teklif</button>' : ''}</div>
      ${groups.map(([label, list]) => `<div class="card mt"><h2>${esc(label)}</h2>${tableHTML(['Ürün / hizmet', 'Ölçü / kapsam', 'Birim', 'Fiyat', 'TL karşılığı', ''],
        list.map((i) => `<tr${i.active ? '' : ' class="muted"'}><td><b>${esc(i.name)}</b>${i.active ? '' : ' <span class="pill">satışta değil</span>'}</td><td class="wrap">${esc(i.spec || '')}</td><td>${esc(units[i.unit] || i.unit)}</td>
          <td class="num"><b>${Mraw(i.price, i.currency)}</b></td><td class="num muted">${i.currency === 'USD' ? Mraw(num(i.price) * rate, 'TRY') : ''}</td>
          <td>${i.active && can(S.meta.entities.quotes.write) ? `<button class="btn sm" data-q="${i.id}">Teklife ekle</button>` : ''}</td></tr>`))}</div>`).join('')}`;
    if ($('#nq', c)) $('#nq', c).onclick = () => openQuote(null);
    $$('[data-q]', c).forEach((b) => { b.onclick = () => openQuote(null, { lines: [{ item_id: Number(b.dataset.q) }] }); });
  }],
  ['kayit', 'Katalog kayıtları', (c) => crud(c, 'catalog_items', { defaults: { currency: 'TRY', unit: 'adet', kdv_rate: S.meta.settings.default_kdv, active: 1 } })],
]);

/* ---- Teklifler */
const QUOTE_STATUS_PILL = { taslak: '', gonderildi: 'blue', kabul: 'good', red: 'bad', faturalandi: 'good' };
PAGES.teklifler = async (el) => {
  const rows = await GET('/api/e/quotes');
  const st = fieldOpts('quotes', 'status'), kinds = fieldOpts('quotes', 'kind');
  const open = rows.filter((r) => ['taslak', 'gonderildi', 'kabul'].includes(r.status));
  const tot = (list) => list.reduce((a, r) => a + num(r.net_amount) * (r.currency === 'USD' ? num(r.fx_rate) : 1), 0);
  const writable = can(S.meta.entities.quotes.write);
  el.innerHTML = `<div class="grid g3"><div class="card kpi accent"><div class="l">Açık teklifler (KDV hariç)</div><div class="v">${M(tot(open), 0)}</div><div class="l">${open.length} teklif</div></div>
      <div class="card kpi"><div class="l">Kabul edilen, faturalanmamış</div><div class="v">${M(tot(rows.filter((r) => r.status === 'kabul')), 0)}</div></div>
      <div class="card kpi"><div class="l">Faturalanan</div><div class="v">${M(tot(rows.filter((r) => r.status === 'faturalandi')), 0)}</div></div></div>
    <div class="row mt"><input class="grow" placeholder="Ara…" id="qq" style="max-width:320px"><span class="grow small muted">LED ekran satışı, LED kiralama ve ajans hizmetleri için katalogdan teklif hazırlayın; PDF olarak indirin, kabul edilince tek tıkla faturalayın.</span>
      ${writable ? '<button class="btn primary" id="nq">+ Yeni teklif</button>' : ''}</div>
    <div class="mt">${tableHTML(['Teklif no', 'Müşteri', 'Tarih', 'Geçerlilik', 'Tür', 'Durum', 'Toplam (KDV dahil)', ''], rows.map((r, i) => `<tr data-i="${i}">
      <td><b>${esc(r.number)}</b></td><td>${esc(r._labels?.customer_id || '')}</td><td>${D(r.date)}</td><td>${D(r.valid_until)}${r.valid_until && r.valid_until < S.meta.today && ['taslak', 'gonderildi'].includes(r.status) ? ' <span class="pill warn">Süresi doldu</span>' : ''}</td>
      <td>${esc(kinds[r.kind] || '')}</td><td><span class="pill ${QUOTE_STATUS_PILL[r.status] || ''}">${esc(st[r.status])}</span></td><td class="num"><b>${Mraw(r.total_amount, r.currency)}</b></td>
      <td><div class="inline"><button class="btn sm" data-e="${i}">${writable && r.status !== 'faturalandi' ? 'Düzenle' : 'Görüntüle'}</button><a class="btn sm" href="/api/quotes/${r.id}/quote.pdf" download>PDF</a>
        ${canFin() && !r.invoice_id && r.status !== 'red' ? `<button class="btn sm primary" data-inv="${r.id}">Faturala</button>` : ''}${r.invoice_id ? `<span class="small muted">${esc(r._labels?.invoice_id || '')}</span>` : ''}</div></td></tr>`))}</div>`;
  $('#qq', el).oninput = (e) => { const q = e.target.value.toLocaleLowerCase('tr'); $$('tbody tr', el).forEach((tr) => { tr.style.display = tr.textContent.toLocaleLowerCase('tr').includes(q) ? '' : 'none'; }); };
  if ($('#nq', el)) $('#nq', el).onclick = () => openQuote(null);
  $$('[data-e]', el).forEach((b) => { b.onclick = () => openQuote(rows[b.dataset.e]); });
  $$('[data-inv]', el).forEach((b) => { b.onclick = guard(async () => {
    if (!(await confirmBox('Teklif faturaya dönüştürülsün mü? Alacak kaydı ve gelir oluşur; teklifin tutarı bundan sonra değiştirilemez.'))) return;
    const inv = await POST(`/api/quotes/${b.dataset.inv}/invoice`);
    toast(`Fatura oluşturuldu: ${inv.number}. Tahsilatı “Alacaklar ve tahsilat” ekranından işleyebilirsiniz.`); route();
  }); });
};

async function openQuote(row, preset = {}) {
  const [items, custs] = await Promise.all([catalogItems(), options('customers')]);
  const secs = fieldOpts('catalog_items', 'section'), units = fieldOpts('catalog_items', 'unit');
  const st = fieldOpts('quotes', 'status');
  const s = S.meta.settings;
  const locked = row?.status === 'faturalandi' || !can(S.meta.entities.quotes.write);
  const q = row ? { ...row } : { date: today(), status: 'taslak', currency: 'TRY', fx_rate: s.usd_try, discount_pct: '0', payment_terms: s.quote_payment_terms || 'Peşin', ...preset };
  let lines = (typeof q.lines === 'string' ? JSON.parse(q.lines || '[]') : (q.lines || [])).map((l) => ({ ...l }));
  const byId = Object.fromEntries(items.map((i) => [i.id, i]));
  const fromItem = (it) => ({ item_id: it.id, section: it.section, name: it.name, spec: it.spec || '', unit: it.unit, qty: '1', days: '', unit_price: it.price, currency: it.currency, discount_pct: '0' });
  lines = lines.map((l) => (l.name ? l : (byId[l.item_id] ? { ...fromItem(byId[l.item_id]), ...l, name: byId[l.item_id].name } : l)));
  const dis = locked ? ' disabled' : '';
  const m = modal(row ? `Teklif ${row.number}` : 'Yeni teklif', `
    <form class="form cols3" id="qf">
      <label class="f">Müşteri *${refField('customer_id', 'customers', custs, q.customer_id, true)}</label>
      <label class="f">Teklif tarihi *<input type="date" name="date" value="${esc(q.date)}" required${dis}></label>
      <label class="f">Geçerlilik sonu<input type="date" name="valid_until" value="${esc(q.valid_until || '')}"${dis}><span class="small muted">Boşsa “${esc(s.quote_validity || '3 iş günü')}” ile hesaplanır</span></label>
      <label class="f">Durum<select name="status"${row?.status === 'faturalandi' ? ' disabled' : ''}>${Object.entries(st).filter(([k]) => k !== 'faturalandi' || row?.status === 'faturalandi').map(([k, l]) => `<option value="${k}"${q.status === k ? ' selected' : ''}>${l}</option>`).join('')}</select></label>
      <label class="f">Teklif para birimi<select name="currency"${dis}><option value="TRY"${q.currency === 'TRY' ? ' selected' : ''}>TL</option><option value="USD"${q.currency === 'USD' ? ' selected' : ''}>USD</option></select></label>
      <label class="f">USD/TRY kuru<input type="number" step="any" name="fx_rate" value="${esc(q.fx_rate || s.usd_try)}"${dis}></label>
      <label class="f">Etkinlik / kiralama başlangıcı<input type="date" name="event_start" value="${esc(q.event_start || '')}"${dis}></label>
      <label class="f">Etkinlik / kiralama bitişi<input type="date" name="event_end" value="${esc(q.event_end || '')}"${dis}><span class="small muted">Kiralama gün sayısı bu tarihlerden hesaplanır</span></label>
      <label class="f">Genel indirim %<input type="number" step="any" name="discount_pct" value="${esc(q.discount_pct || '0')}"${dis}></label>
      <label class="f">Ödeme koşulu<input name="payment_terms" value="${esc(q.payment_terms || '')}"${dis}></label>
      <label class="f full">Notlar (PDF'te görünür)<textarea name="notes" rows="2"${dis}>${esc(q.notes || '')}</textarea></label>
      <div class="full"><h4 style="margin:6px 0 8px">Kalemler</h4><div id="ql"></div>
        ${locked ? '' : `<div class="row mt"><select id="qadd" class="grow"><option value="">Katalogdan ürün / hizmet ekle…</option>${Object.entries(secs).map(([k, l]) => {
          const list = items.filter((i) => i.section === k && i.active); return list.length ? `<optgroup label="${esc(l)}">${list.map((i) => `<option value="${i.id}">${esc(i.name)} – ${Mraw(i.price, i.currency)}${i.unit === 'gun_adet' ? ' / gün' : i.unit === 'ay' ? ' / ay' : ''}</option>`).join('')}</optgroup>` : '';
        }).join('')}</select><button type="button" class="btn" id="qfree">+ Serbest kalem</button></div>`}</div>
      <div class="full" id="qsum"></div>
      <div class="actions full">${row && !locked ? '<button type="button" class="btn danger" id="qdel">Sil</button>' : ''}${row ? `<a class="btn" href="/api/quotes/${row.id}/quote.pdf" download>PDF indir</a>` : ''}<span class="grow"></span>
        <button type="button" class="btn" id="qcn">Kapat</button>${can(S.meta.entities.quotes.write) && (row?.status !== 'faturalandi') ? '<button class="btn primary">Kaydet</button>' : ''}</div>
    </form>`, { wide: true });
  const form = $('#qf', m.el);
  bindAddRef(form);
  $('#qcn', m.el).onclick = m.close;
  const payload = () => {
    const f = Object.fromEntries(new FormData(form));
    return { ...f, status: f.status || q.status, lines: lines.map(({ amount, ...l }) => l) };
  };
  let timer;
  const preview = () => { clearTimeout(timer); timer = setTimeout(async () => {
    const box = $('#qsum', m.el);
    if (!lines.length) { box.innerHTML = '<div class="alert info"><span class="ic">ℹ</span><div>Teklife katalogdan en az bir kalem ekleyin.</div></div>'; return; }
    try {
      const r = await POST('/api/quotes/preview', payload());
      r.lines.forEach((l, i) => { const cell = $(`[data-amt="${i}"]`, m.el); if (cell) cell.textContent = Mraw(l.amount, r.currency); });
      if (r.days) $$('[data-days]', m.el).forEach((inp) => { inp.placeholder = String(r.days); });
      box.innerHTML = `<div class="grid g2"><div></div><div class="card"><div class="kv">
        <div>Ara toplam</div><div class="num">${Mraw(r.subtotal, r.currency)}</div>
        ${num(r.discount) > 0 ? `<div>Genel indirim</div><div class="num">−${Mraw(r.discount, r.currency)}</div>` : ''}
        <div>Toplam (KDV hariç)</div><div class="num">${Mraw(r.net, r.currency)}</div><div>KDV</div><div class="num">${Mraw(r.kdv, r.currency)}</div>
        <div class="strong">Genel toplam</div><div class="num strong">${Mraw(r.total, r.currency)}</div>
        ${r.profit !== null ? `<div>Maliyet / kâr</div><div class="num">${Mraw(r.cost, r.currency)} / <b>${Mraw(r.profit, r.currency)}</b></div>` : ''}</div></div></div>`;
    } catch (e) { box.innerHTML = `<div class="alert warning"><span class="ic">⚠</span><div>${esc(e.message)}</div></div>`; }
  }, 250); };
  const renderLines = () => {
    $('#ql', m.el).innerHTML = tableHTML(['Ürün / hizmet', 'Miktar', 'Gün', 'Birim fiyat', 'İndirim %', 'Tutar', ''], lines.map((l, i) => `<tr>
      <td class="wrap">${l.item_id ? `<b>${esc(l.name)}</b>` : `<input data-k="name" data-i="${i}" value="${esc(l.name || '')}" placeholder="Kalem adı"${dis}>`}<div class="small muted">${esc(l.spec || '')}${l.unit ? ' · ' + esc(units[l.unit] || l.unit) : ''}</div></td>
      <td><input type="number" step="any" min="0" style="width:80px" data-k="qty" data-i="${i}" value="${esc(l.qty || '1')}"${dis}></td>
      <td>${l.unit === 'gun_adet' ? `<input type="number" step="1" min="1" style="width:70px" data-k="days" data-days data-i="${i}" value="${esc(l.days || '')}"${dis}>` : '<span class="muted">–</span>'}</td>
      <td><div class="inline"><input type="number" step="0.01" min="0" style="width:120px" data-k="unit_price" data-i="${i}" value="${esc(l.unit_price || '')}"${dis}>
        ${l.item_id ? `<span class="small muted">${l.currency === 'USD' ? 'USD' : 'TL'}</span>` : `<select data-k="currency" data-i="${i}" style="width:80px"${dis}><option value="TRY"${l.currency !== 'USD' ? ' selected' : ''}>TL</option><option value="USD"${l.currency === 'USD' ? ' selected' : ''}>USD</option></select>`}</div></td>
      <td><input type="number" step="any" min="0" max="100" style="width:70px" data-k="discount_pct" data-i="${i}" value="${esc(l.discount_pct || '0')}"${dis}></td>
      <td class="num" data-amt="${i}">–</td><td>${locked ? '' : `<button type="button" class="btn sm danger" data-rm="${i}" aria-label="Kalemi kaldır">✕</button>`}</td></tr>`));
    $$('[data-k]', m.el).forEach((inp) => { inp.addEventListener('input', () => { lines[inp.dataset.i][inp.dataset.k] = inp.value; preview(); }); });
    $$('[data-rm]', m.el).forEach((b) => { b.onclick = () => { lines.splice(Number(b.dataset.rm), 1); renderLines(); }; });
    preview();
  };
  renderLines();
  form.addEventListener('input', (e) => { if (!e.target.dataset.k) preview(); });
  if ($('#qadd', m.el)) $('#qadd', m.el).onchange = (e) => { const it = byId[e.target.value]; if (it) { lines.push(fromItem(it)); renderLines(); } e.target.value = ''; };
  if ($('#qfree', m.el)) $('#qfree', m.el).onclick = () => { lines.push({ item_id: null, section: 'diger', name: '', spec: '', unit: 'adet', qty: '1', unit_price: '', currency: 'TRY', discount_pct: '0' }); renderLines(); };
  form.onsubmit = guard(async (e) => {
    e.preventDefault();
    const data = payload();
    const saved = row ? await PUT(`/api/e/quotes/${row.id}`, data) : await POST('/api/e/quotes', data);
    m.close(); toast(`Teklif kaydedildi: ${saved.number}`);
    if (location.hash !== '#/teklifler') location.hash = '#/teklifler'; else route();
  });
  if ($('#qdel', m.el)) $('#qdel', m.el).onclick = guard(async () => {
    if (!(await confirmBox('Teklif silinsin mi? İşlem geçmişine kaydedilir.'))) return;
    await DEL(`/api/e/quotes/${row.id}`); m.close(); toast('Silindi'); route();
  });
}

/* ---- Ayarlar ve yönetim */
PAGES.ayarlar = async (el) => {
  const admin = S.user.role === 'admin';
  const defs = [
    ['gen', 'Genel', async (c) => { await settingsForm(c, [['company_name', 'Şirket adı'], ['usd_try', 'USD/TRY kuru (1 USD kaç TL)'], ['display_currency', 'Varsayılan görüntüleme para birimi (TRY/USD)'],
      ['default_kdv', 'Varsayılan KDV %'], ['corporate_tax_pct', 'Kurumlar vergisi % (tahmini vergi)'], ['monthly_hours_divisor', 'Aylık çalışma saati böleni (fazla mesai)'], ['payroll_day', 'Maaş ödeme günü']],
      'Kur değişikliği, yeni USD kayıtlarına ve raporların USD görünümüne uygulanır; mevcut kayıtlar kendi kurlarıyla saklanır.');
      fxCard(c); }],
    ['quote', 'Teklif belgesi', (c) => settingsForm(c, [['quote_validity', 'Teklif geçerlilik süresi'], ['quote_payment_terms', 'Varsayılan ödeme koşulu'], ['contact_email', 'Satış e-postası'],
      ['contact_info_email', 'Genel iletişim e-postası'], ['contact_web', 'Web sitesi'], ['contact_instagram', 'Instagram'], ['brand_tagline', 'Slogan'], ['rental_note', 'Kiralama tekliflerine eklenen not']],
      'Bu bilgiler PDF teklifin alt bilgisinde görünür. Varsayılanlar “PiXeL X Ajans Hizmetleri 2026” belgesinden alınmıştır.')],
    ['cats', 'Gelir / gider kategorileri', (c) => crud(c, 'categories')],
    ['audit', 'İşlem geçmişi', async (c) => { c.innerHTML = auditTable(await GET('/api/audit?limit=300')); }],
  ];
  if (admin) defs.push(
    ['users', 'Kullanıcılar ve yetkiler', usersTab],
    ['keys', 'API anahtarları', keysTab],
    ['backup', 'Yedekleme', backupTab],
    ['sample', 'Örnek veriler', async (c) => {
      c.innerHTML = `<div class="card"><h2>Örnek veriler</h2><p>Uygulama ilk kurulumda tüm ekranları göstermek için <span class="pill sample">ÖRNEK</span> etiketli veriler oluşturur
        (11 ünite, 12 personel, 5 müşteri, kampanyalar, faturalar, hareketler). Bunlar gerçek muhasebe kaydı değildir. Yatırım tutarları (Walk 292.000 TL, Moto 1.330.450 TL)
        ve tüm tarifeler değiştirilebilir planlama varsayımlarıdır.</p>
        <p>Üst çubuktaki “Örnek veriler” kutusu ile raporlardan hariç tutabilir veya aşağıdan kalıcı olarak silebilirsiniz. Yapılandırma (kategoriler, paketler, bölgeler, senaryolar) korunur.</p>
        <button class="btn danger" id="dels">Tüm örnek verileri sil</button></div>`;
      $('#dels', c).onclick = guard(async () => {
        if (!(await confirmBox('Tüm ÖRNEK kayıtlar kalıcı olarak silinecek. Önce otomatik yedek alınması önerilir. Devam edilsin mi?'))) return;
        await POST('/api/backups'); const r = await POST('/api/sample/delete');
        toast(`Silindi: ${Object.values(r).reduce((a, b) => a + b, 0)} kayıt`); S.opts = {}; S.meta = await GET('/api/meta'); shell(); route();
      });
    }],
  );
  tabs(el, defs);
};

async function usersTab(c) {
  const rows = await GET('/api/users');
  const roles = S.meta.roles;
  c.innerHTML = `<div class="alert info small">Yönetici: tüm yetkiler · Finans: finansal kayıt ve ayarlar · Satış: müşteri, kampanya, rezervasyon · İzleyici: yalnızca görüntüleme.</div>
    ${tableHTML(['Kullanıcı', 'Ad', 'Rol', 'Durum', ''], rows.map((u) => `<tr><td>${esc(u.username)}</td><td>${esc(u.full_name)}</td>
      <td><select data-role="${u.id}" style="width:auto">${Object.entries(roles).map(([k, l]) => `<option value="${k}"${k === u.role ? ' selected' : ''}>${l}</option>`).join('')}</select></td>
      <td>${u.active ? '<span class="pill good">Aktif</span>' : '<span class="pill bad">Pasif</span>'} ${u.must_change ? '<span class="pill warn">Şifre değişecek</span>' : ''}</td>
      <td><div class="inline"><button class="btn sm" data-act="${u.id}" data-v="${u.active ? 0 : 1}">${u.active ? 'Pasifleştir' : 'Aktifleştir'}</button><button class="btn sm" data-pw="${u.id}">Şifre sıfırla</button></div></td></tr>`))}
    <h4>Yeni kullanıcı</h4><form class="form cols3" id="uf"><label class="f">Kullanıcı adı<input name="username" required></label><label class="f">Ad soyad<input name="full_name"></label>
      <label class="f">Rol<select name="role">${Object.entries(roles).map(([k, l]) => `<option value="${k}">${l}</option>`).join('')}</select></label>
      <label class="f full">Geçici şifre (ilk girişte değiştirilir)<input name="password" type="password" required></label><div class="actions full"><button class="btn primary">Oluştur</button></div></form>`;
  const reload = () => usersTab(c);
  $$('[data-role]', c).forEach((s) => { s.onchange = guard(async () => { await PUT(`/api/users/${s.dataset.role}`, { role: s.value }); toast('Rol güncellendi'); }); });
  $$('[data-act]', c).forEach((b) => { b.onclick = guard(async () => { await PUT(`/api/users/${b.dataset.act}`, { active: b.dataset.v === '1' }); reload(); }); });
  $$('[data-pw]', c).forEach((b) => { b.onclick = guard(async () => { const p = prompt('Yeni geçici şifre (en az 10 karakter, büyük/küçük harf, rakam)'); if (p) { await PUT(`/api/users/${b.dataset.pw}`, { password: p }); toast('Şifre sıfırlandı'); } }); });
  $('#uf', c).onsubmit = guard(async (e) => { e.preventDefault(); await POST('/api/users', Object.fromEntries(new FormData(e.target))); toast('Kullanıcı oluşturuldu'); reload(); });
}

async function keysTab(c) {
  const rows = await GET('/api/api-keys');
  c.innerHTML = `${tableHTML(['Ad', 'Önek', 'Yetki', 'Durum', 'Son kullanım', ''], rows.map((k) => `<tr><td>${esc(k.name)}</td><td><code>${esc(k.prefix)}…</code></td><td>${esc(k.scopes)}</td><td>${k.active ? '<span class="pill good">Aktif</span>' : '<span class="pill bad">İptal</span>'}</td><td>${esc(k.last_used || '–')}</td><td>${k.active ? `<button class="btn sm danger" data-rv="${k.id}">İptal et</button>` : ''}</td></tr>`))}
    <form class="row mt" id="kf"><input name="name" placeholder="Anahtar adı (ör. PiXeL FIELD üretim)" style="max-width:320px" required><button class="btn primary">Anahtar oluştur</button></form><div id="nk"></div>`;
  $('#kf', c).onsubmit = guard(async (e) => {
    e.preventDefault();
    const r = await POST('/api/api-keys', { name: e.target.name.value });
    await keysTab(c);
    $('#nk', c).innerHTML = `<div class="alert warning mt"><span><b>Yeni anahtar:</b> <code>${esc(r.key)}</code><br>${esc(r.note)}</span></div>`;
  });
  $$('[data-rv]', c).forEach((b) => { b.onclick = guard(async () => { await DEL(`/api/api-keys/${b.dataset.rv}`); keysTab(c); }); });
}

async function backupTab(c) {
  const rows = await GET('/api/backups');
  const s = S.meta.settings;
  c.innerHTML = `<div class="card"><h2>Otomatik yedekleme</h2><form class="form cols3" id="bs"><label class="f">Günlük yedek saati (Europe/Istanbul)<input name="backup_hour" type="number" min="0" max="23" value="${esc(s.backup_hour)}"></label>
      <label class="f">Saklanacak otomatik yedek sayısı<input name="backup_keep" type="number" min="1" value="${esc(s.backup_keep)}"></label><div class="actions"><button class="btn">Kaydet</button></div></form>
      <div class="small muted">Sunucu açıkken her gün belirtilen saatte ve son yedek 24 saatten eskiyse başlangıçta otomatik yedek alınır.</div></div>
    <div class="row mt"><button class="btn primary" id="mk">Şimdi yedek al</button></div>
    <div class="mt">${tableHTML(['Dosya', 'Boyut', 'Tarih', ''], rows.map((b) => `<tr><td>${esc(b.name)}</td><td class="num">${fmtN(b.size / 1024, 0)} KB</td><td>${esc(b.created)}</td>
      <td><div class="inline"><a class="btn sm" href="/api/backups/${encodeURIComponent(b.name)}" download>İndir</a><button class="btn sm danger" data-rs="${esc(b.name)}">Geri yükle</button></div></td></tr>`))}</div>`;
  $('#bs', c).onsubmit = guard(async (e) => { e.preventDefault(); S.meta.settings = await PUT('/api/settings', Object.fromEntries(new FormData(e.target))); toast('Kaydedildi'); });
  $('#mk', c).onclick = guard(async () => { const r = await POST('/api/backups'); toast(`Yedek alındı: ${r.name}`); backupTab(c); });
  $$('[data-rs]', c).forEach((b) => { b.onclick = guard(async () => {
    if (!(await confirmBox(`${b.dataset.rs} geri yüklenecek. Mevcut veriler önce ayrıca yedeklenir. Devam edilsin mi?`))) return;
    await POST(`/api/backups/${encodeURIComponent(b.dataset.rs)}/restore`); toast('Geri yükleme tamamlandı'); boot();
  }); });
}

boot();
