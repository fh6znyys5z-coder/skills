// Ortak yardımcılar: API, biçimlendirme (tr-TR, Europe/Istanbul), arayüz bileşenleri, yönlendirme.
export const TZ = 'Europe/Istanbul';

export const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
export const icon = (name, cls = '') => `<svg class="ic ${cls}" aria-hidden="true"><use href="/vendor/icons.svg#i-${name}"></use></svg>`;

// ---------- Biçimlendirme ----------
const dtf = (o) => new Intl.DateTimeFormat('tr-TR', { timeZone: TZ, ...o });
const F = {
  date: dtf({ day: '2-digit', month: '2-digit', year: 'numeric' }),
  dateLong: dtf({ day: 'numeric', month: 'long', weekday: 'long' }),
  dayShort: dtf({ weekday: 'short', day: 'numeric', month: 'short' }),
  time: dtf({ hour: '2-digit', minute: '2-digit' }),
  dt: dtf({ day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' }),
  month: dtf({ month: 'long', year: 'numeric' })
};
export const fmt = {
  date: v => v ? F.date.format(new Date(v.length === 10 ? v + 'T12:00:00Z' : v)) : '—',
  dateLong: v => v ? F.dateLong.format(new Date(v.length === 10 ? v + 'T12:00:00Z' : v)) : '—',
  dayShort: v => F.dayShort.format(new Date(v + 'T12:00:00Z')),
  time: v => v ? F.time.format(new Date(v)) : '—',
  dt: v => v ? F.dt.format(new Date(v)) : '—',
  month: p => F.month.format(new Date(p + '-15T12:00:00Z')),
  money: n => (Number(n) || 0).toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' ₺',
  num: (n, d = 1) => (Number(n) || 0).toLocaleString('tr-TR', { maximumFractionDigits: d }),
  dur(ms) {
    const s = Math.max(0, Math.floor(ms / 1000));
    const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), ss = s % 60;
    return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(ss).padStart(2, '0')}`;
  },
  hm(ms) { const m = Math.round(ms / 60000); return `${Math.floor(m / 60)} sa ${m % 60} dk`; },
  ago(v) {
    if (!v) return '—';
    const s = Math.round((Date.now() - new Date(v)) / 1000);
    if (s < 60) return 'az önce'; if (s < 3600) return `${Math.floor(s / 60)} dk önce`;
    if (s < 86400) return `${Math.floor(s / 3600)} sa önce`; return fmt.dt(v);
  }
};
export function todayLocal() {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: TZ, year: 'numeric', month: '2-digit', day: '2-digit' }).formatToParts(new Date()).map(x => [x.type, x.value]));
  return `${p.year}-${p.month}-${p.day}`;
}
export function addDays(ds, n) { const [y, m, d] = ds.split('-').map(Number); return new Date(Date.UTC(y, m - 1, d + n)).toISOString().slice(0, 10); }

export const LABEL = {
  unit: { walk: 'PiXeL Walk', moto: 'PiXeL Moto' },
  status: { active: 'Aktif', on_task: 'Görevde', on_break: 'Molada', no_signal: 'Çevrim dışı', off_duty: 'Mesai dışı' },
  task: { assigned: 'Atandı', in_progress: 'Devam ediyor', done: 'Tamamlandı', cancelled: 'İptal' },
  period: { daily: 'Günlük', weekly: 'Haftalık', monthly: 'Aylık', once: 'Tek seferlik' },
  leave: { annual: 'Yıllık izin', sick: 'Hastalık izni', excuse: 'Mazeret izni', unpaid: 'Ücretsiz izin' },
  leaveSt: { pending: 'Bekliyor', approved: 'Onaylandı', rejected: 'Reddedildi', cancelled: 'İptal edildi' },
  faultCat: { screen: 'Ekran', player: 'Oynatıcı', battery: 'Batarya', vehicle: 'Araç', gps: 'GPS', other: 'Diğer' },
  sev: { low: 'Düşük', medium: 'Orta', high: 'Yüksek', critical: 'Kritik' },
  faultSt: { open: 'Açık', in_progress: 'İşlemde', resolved: 'Çözüldü' },
  role: { admin: 'Sistem Yöneticisi', manager: 'Yönetici', staff: 'Saha Personeli' },
  att: { on_time: 'Zamanında', late: 'Geç', absent: 'Devamsız', leave: 'İzinli', not_started: 'Başlamadı', upcoming: 'Planlı' },
  vehicle: { active: 'Aktif', maintenance: 'Bakımda', passive: 'Pasif' },
  incCat: { weather: 'Hava koşulu', authority: 'Zabıta / polis uyarısı', route_blocked: 'Güzergâh kapalı', traffic: 'Yoğun trafik / kalabalık', vehicle: 'Araç / ünite sorunu', screen: 'Ekran sorunu', content: 'İçerik / yayın sorunu', power: 'Batarya / enerji bitti', health: 'Sağlık / güvenlik', other: 'Diğer' },
  incSt: { open: 'Devam ediyor', closed: 'Giderildi' },
  compliance: { ok: 'Uyumlu', partial: 'Kısmi', missed: 'Gerçekleşmedi', excused: 'Mazeretli', no_data: 'Konum yok', upcoming: 'Planlı' },
  checkKind: { shift_start: 'Mesai başı', periodic: 'Ara kontrol', shift_end: 'Mesai sonu' }
};
export const WEEKDAYS = [[1, 'Pzt'], [2, 'Sal'], [3, 'Çar'], [4, 'Per'], [5, 'Cum'], [6, 'Cmt'], [7, 'Paz']];
export const TONE = {
  task: { assigned: 'gray', in_progress: 'blue', done: 'green', cancelled: 'gray' },
  leaveSt: { pending: 'amber', approved: 'green', rejected: 'red', cancelled: 'gray' },
  sev: { low: 'gray', medium: 'amber', high: 'red', critical: 'red' },
  faultSt: { open: 'red', in_progress: 'amber', resolved: 'green' },
  att: { on_time: 'green', late: 'amber', absent: 'red', leave: 'blue', not_started: 'red', upcoming: 'gray' },
  vehicle: { active: 'green', maintenance: 'amber', passive: 'gray' },
  incSt: { open: 'red', closed: 'green' },
  compliance: { ok: 'green', partial: 'amber', missed: 'red', excused: 'blue', no_data: 'gray', upcoming: 'gray' },
  checkKind: { shift_start: 'blue', periodic: 'gray', shift_end: 'gray' }
};
export const badge = (group, v) => `<span class="badge ${TONE[group]?.[v] || ''}">${esc(LABEL[group]?.[v] || v)}</span>`;
export const srcBadge = s => s === 'simulation' ? `<span class="badge sim" title="Simülasyon verisi — gerçek donanım değildir">SİMÜLASYON</span>`
  : s === 'hardware' || s === 'gps' ? `<span class="badge hw" title="Gerçek cihaz verisi">${s === 'gps' ? 'GERÇEK GPS' : 'GERÇEK CİHAZ'}</span>` : `<span class="badge gray">Konum yok</span>`;

// ---------- API ----------
export class ApiError extends Error { constructor(msg, status, code) { super(msg); this.status = status; this.code = code; } }
async function request(method, url, body, opts = {}) {
  let res;
  try {
    res = await fetch(url, {
      method, credentials: 'same-origin',
      headers: body !== undefined && !(body instanceof Blob) ? { 'Content-Type': 'application/json' } : (opts.headers || {}),
      body: body === undefined ? undefined : (body instanceof Blob ? body : JSON.stringify(body))
    });
  } catch (e) {
    throw new ApiError('Sunucuya ulaşılamıyor. İnternet bağlantınızı kontrol edin.', 0, 'network');
  }
  if (opts.raw) { if (!res.ok) throw new ApiError((await res.json().catch(() => ({}))).error || 'İşlem başarısız.', res.status); return res; }
  const data = await res.json().catch(() => ({}));
  if (res.status === 401 && !url.includes('/auth/')) { window.dispatchEvent(new CustomEvent('pxf:unauth')); }
  if (!res.ok) throw new ApiError(data.error || 'İşlem başarısız.', res.status, data.code);
  return data;
}
export const api = {
  get: (u, o) => request('GET', u, undefined, o), post: (u, b, o) => request('POST', u, b ?? {}, o),
  put: (u, b) => request('PUT', u, b ?? {}), del: u => request('DELETE', u)
};
export async function download(url, filename) {
  const res = await api.get(url, { raw: true });
  const blob = await res.blob();
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob); a.download = filename; document.body.appendChild(a); a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
}

// ---------- Arayüz ----------
export function toast(msg, kind = '') {
  const el = document.createElement('div');
  el.className = `toast ${kind}`; el.setAttribute('role', kind === 'err' ? 'alert' : 'status'); el.textContent = msg;
  const box = document.getElementById('toasts');
  while (box.children.length >= 2) box.firstElementChild.remove();
  box.appendChild(el);
  setTimeout(() => el.remove(), kind === 'err' ? 6000 : 3500);
}

// modal({ title, body, actions:[{label, kind, value, onClick}], wide }) -> { el, close, done(Promise) }
export function modal({ title, body, actions = [], wide = false, onOpen } = {}) {
  const ov = document.createElement('div');
  ov.className = 'overlay';
  ov.innerHTML = `<div class="modal ${wide ? 'wide' : ''}" role="dialog" aria-modal="true" aria-label="${esc(title)}">
    <div class="modal-head"><h2>${esc(title)}</h2><button class="btn ghost icon-btn" data-x aria-label="Kapat">${icon('x')}</button></div>
    <div class="modal-body">${body}</div>
    ${actions.length ? `<div class="modal-foot">${actions.map((a, i) => `<button class="btn ${a.kind || ''}" data-i="${i}">${a.label}</button>`).join('')}</div>` : ''}
  </div>`;
  let resolve;
  const done = new Promise(r => (resolve = r));
  const prevFocus = document.activeElement;
  const close = v => { ov.remove(); document.removeEventListener('keydown', onKey); prevFocus?.focus?.(); resolve(v); };
  const onKey = e => { if (e.key === 'Escape') close(null); };
  document.addEventListener('keydown', onKey);
  ov.addEventListener('click', async e => {
    if (e.target === ov || e.target.closest('[data-x]')) return close(null);
    const b = e.target.closest('[data-i]');
    if (!b) return;
    const a = actions[+b.dataset.i];
    if (a.onClick) {
      b.disabled = true;
      try { const r = await a.onClick(ov.querySelector('.modal-body'), b); if (r !== false) close(r ?? a.value ?? true); }
      catch (err) { toast(err.message, 'err'); }
      finally { b.disabled = false; }
    } else close(a.value ?? null);
  });
  document.body.appendChild(ov);
  setTimeout(() => (ov.querySelector('input,select,textarea,button.primary') || ov.querySelector('button'))?.focus(), 30);
  onOpen?.(ov.querySelector('.modal-body'), close);
  return { el: ov, close, done };
}
export function confirmDialog(title, text, okLabel = 'Onayla', kind = 'primary') {
  return modal({ title, body: `<p style="margin:0">${text}</p>`, actions: [{ label: 'Vazgeç', value: false }, { label: okLabel, kind, value: true }] }).done;
}
export function formValues(root) {
  const o = {};
  root.querySelectorAll('[name]').forEach(el => {
    if (el.type === 'checkbox') { if (el.dataset.multi) { o[el.name] = o[el.name] || []; if (el.checked) o[el.name].push(el.value); } else o[el.name] = el.checked; }
    else if (el.type === 'radio') { if (el.checked) o[el.name] = el.value; }
    else if (el.multiple) o[el.name] = [...el.selectedOptions].map(x => x.value);
    else o[el.name] = el.value;
  });
  return o;
}
export const on = (root, ev, sel, fn) => root.addEventListener(ev, e => { const t = e.target.closest(sel); if (t && root.contains(t)) fn(e, t); });

export function setTheme(t) {
  document.documentElement.setAttribute('data-theme', t);
  localStorage.setItem('pxf-theme', t);
  document.querySelector('meta[name=theme-color]')?.setAttribute('content', t === 'light' ? '#F3F5F8' : '#050607');
}
export const toggleTheme = () => setTheme(document.documentElement.getAttribute('data-theme') === 'light' ? 'dark' : 'light');
export const themeIcon = () => icon(document.documentElement.getAttribute('data-theme') === 'light' ? 'moon' : 'sun');

// Kurumsal kimlik: yönetici logo/yazı tipi yüklediyse onlar kullanılır; yoksa yazılı işaret ve sistem fontu.
export const BRAND = { logo_url: null, font_url: null, font_family: null };
export async function loadBrand() {
  try {
    Object.assign(BRAND, await (await fetch('/api/brand', { credentials: 'same-origin' })).json());
  } catch { /* çevrimdışı: varsayılan işaret */ }
  document.getElementById('brand-font')?.remove();
  if (BRAND.font_url) {
    const st = document.createElement('style');
    st.id = 'brand-font';
    const fam = String(BRAND.font_family || 'PiXeL Kurumsal').replace(/["\\]/g, '');
    st.textContent = `@font-face{font-family:"${fam}";src:url("${BRAND.font_url}");font-display:swap}:root{--font:"${fam}",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif}`;
    document.head.appendChild(st);
  }
  return BRAND;
}
export const brand = (prod = 'FIELD') => BRAND.logo_url
  ? `<span class="brand has-logo" aria-label="PiXeL ${prod}"><img src="${esc(BRAND.logo_url)}" alt="PiXeL"><span class="prod">${prod}</span></span>`
  : `<span class="brand" aria-label="PiXeL ${prod}"><span class="px">Pi<b>X</b>eL</span><span class="prod">${prod}</span></span>`;

// Fotoğrafı tarayıcıda küçültüp JPEG'e çevirir (veri ve depolama tasarrufu).
export function compressImage(file, max = 1280, q = 0.8) {
  return new Promise((resolve, reject) => {
    if (!file) return resolve(null);
    if (!/^image\//.test(file.type)) return reject(new Error('Lütfen bir fotoğraf seçin.'));
    const img = new Image();
    img.onload = () => {
      const s = Math.min(1, max / Math.max(img.width, img.height));
      const c = document.createElement('canvas');
      c.width = Math.round(img.width * s); c.height = Math.round(img.height * s);
      c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
      URL.revokeObjectURL(img.src);
      resolve(c.toDataURL('image/jpeg', q));
    };
    img.onerror = () => reject(new Error('Fotoğraf okunamadı.'));
    img.src = URL.createObjectURL(file);
  });
}

export function getPosition(timeout = 10000) {
  return new Promise((resolve, reject) => {
    if (!navigator.geolocation) return reject(new Error('Cihaz konum desteği yok.'));
    navigator.geolocation.getCurrentPosition(
      p => resolve({ lat: p.coords.latitude, lng: p.coords.longitude, accuracy: p.coords.accuracy, speed_kmh: p.coords.speed != null ? p.coords.speed * 3.6 : null }),
      e => reject(new Error(e.code === 1 ? 'Konum izni verilmedi.' : 'Konum alınamadı.')),
      { enableHighAccuracy: true, timeout, maximumAge: 15000 });
  });
}

export function navigate(path, replace = false) {
  if (location.pathname + location.search === path) return window.dispatchEvent(new Event('popstate'));
  history[replace ? 'replaceState' : 'pushState']({}, '', path);
  window.dispatchEvent(new Event('popstate'));
}
