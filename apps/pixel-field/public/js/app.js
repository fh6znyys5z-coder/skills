// Uygulama girişi ve yönlendirme.
//   /            → portal seçimi
//   /personel/*  → personel mobil uygulaması
//   /yonetim/*   → yönetici paneli
import { api, esc, icon, brand, toast, navigate, toggleTheme, themeIcon, loadBrand } from './core.js';

const root = document.getElementById('app');
let session = { user: null, checked: false };
let mounted = null; // { portal, unmount }

const DEMO = {
  staff: [
    ['PW001', 'Ahmet Yılmaz · Walk'], ['PW002', 'Elif Kaya · Walk'], ['PW004', 'Zeynep Çelik · Walk'],
    ['PM001', 'Emre Koç · Moto'], ['PM005', 'Hakan Kurt · Moto'], ['PM003', 'Murat Aydın · Moto']
  ],
  admin: [['ADM001', 'Sistem Yöneticisi'], ['YNT001', 'Operasyon Müdürü']]
};
const DEMO_PW = { PW: 'Saha2026!', PM: 'Saha2026!', ADM: 'Admin2026!', YNT: 'Yonetim2026!' };

async function me() {
  try { session.user = (await api.get('/api/auth/me')).user; } catch { session.user = null; }
  session.checked = true;
  return session.user;
}

function landing() {
  root.innerHTML = `<div class="auth-wrap"><div class="grid-lines"></div>
    <div class="col" style="align-items:center;gap:22px;position:relative;width:100%">
      <div class="center col" style="align-items:center;gap:6px">
        <div style="font-size:34px">${brand()}</div>
        <div class="slogan">Görünürlük Gelecektir.</div>
      </div>
      <div class="portal-grid">
        <a class="card portal" href="/personel" data-link>
          <div class="ico">${icon('footprints', 'ic-lg')}</div>
          <h2 style="margin:0">Personel Uygulaması</h2>
          <p class="muted" style="margin:0">Mesai, görev, güzergâh, saha raporu, batarya, arıza, izin ve hak ediş. Mobil öncelikli.</p>
          <span class="row small" style="color:var(--blue);font-weight:650">Giriş yap ${icon('chevron-right', 'ic-sm')}</span>
        </a>
        <a class="card portal" href="/yonetim" data-link>
          <div class="ico">${icon('layout-dashboard', 'ic-lg')}</div>
          <h2 style="margin:0">Yönetim Paneli</h2>
          <p class="muted" style="margin:0">Canlı saha haritası, personel/araç, görev ve vardiya, devam, performans, prim, raporlar.</p>
          <span class="row small" style="color:var(--blue);font-weight:650">Giriş yap ${icon('chevron-right', 'ic-sm')}</span>
        </a>
      </div>
      <p class="tiny muted center" style="max-width:560px">Prototip sürüm · Kayseri operasyon merkezi · Saat dilimi Europe/Istanbul.
        Konum verisi yalnızca aktif mesai süresince ve iş amacıyla işlenir (KVKK).</p>
    </div></div>`;
}

function loginView(portal) {
  const isAdmin = portal === 'admin';
  root.innerHTML = `<div class="auth-wrap"><div class="grid-lines"></div>
    <div class="auth-card" style="position:relative">
      <div class="center mb"><a href="/" data-link style="font-size:28px;color:var(--text)">${brand()}</a><div class="slogan">Görünürlük Gelecektir.</div></div>
      <form class="card col" id="login" autocomplete="on" novalidate>
        <div class="row between"><h2 style="margin:0;font-size:19px">${isAdmin ? 'Yönetim Paneli' : 'Personel Girişi'}</h2>
          <button type="button" class="btn ghost icon-btn" id="theme" aria-label="Temayı değiştir">${themeIcon()}</button></div>
        <div class="field"><label for="sn">Personel numarası</label>
          <input class="input" id="sn" name="staff_no" autocomplete="username" autocapitalize="characters" required placeholder="${isAdmin ? 'ADM001' : 'PW001'}"></div>
        <div class="field"><label for="pw">Parola</label>
          <input class="input" id="pw" name="password" type="password" autocomplete="current-password" required></div>
        <div id="err" class="small" style="color:var(--red);min-height:18px" role="alert"></div>
        <button class="btn primary lg block" type="submit">${icon('lock')} Güvenli giriş</button>
        <p class="tiny muted" style="margin:4px 0 0">Oturum 12 saat geçerlidir. 5 hatalı denemede hesap 5 dakika kilitlenir.</p>
      </form>
      <div class="card mt">
        <div class="row between mb"><b class="small">Demo hesapları</b><span class="badge sim">ÖRNEK VERİ</span></div>
        <div class="demo-users">${DEMO[isAdmin ? 'admin' : 'staff'].map(([n, l]) => `<button type="button" data-demo="${n}"><b>${n}</b><br><span class="muted">${esc(l)}</span></button>`).join('')}</div>
        <p class="tiny muted" style="margin:10px 0 0">Parolalar: personel <span class="mono">Saha2026!</span> · yönetici <span class="mono">Yonetim2026!</span> · admin <span class="mono">Admin2026!</span></p>
      </div>
      <p class="center small mt"><a href="${isAdmin ? '/personel' : '/yonetim'}" data-link>${isAdmin ? 'Personel uygulamasına geç' : 'Yönetim paneline geç'}</a></p>
    </div></div>`;
  const f = root.querySelector('#login');
  root.querySelector('#theme').onclick = e => { toggleTheme(); e.currentTarget.innerHTML = themeIcon(); };
  root.querySelectorAll('[data-demo]').forEach(b => b.onclick = () => {
    f.staff_no.value = b.dataset.demo; f.password.value = DEMO_PW[b.dataset.demo.slice(0, b.dataset.demo.startsWith('P') ? 2 : 3)];
    f.requestSubmit();
  });
  f.onsubmit = async e => {
    e.preventDefault();
    const err = root.querySelector('#err');
    err.textContent = '';
    const btn = f.querySelector('button[type=submit]');
    btn.disabled = true;
    try {
      const r = await api.post('/api/auth/login', { staff_no: f.staff_no.value.trim(), password: f.password.value, portal });
      session.user = r.user;
      if (r.user.role === 'staff' && isAdmin) throw new Error('Bu hesap yönetim paneline erişemez.');
      navigate(r.user.role === 'staff' ? '/personel' : '/yonetim', true);
    } catch (ex) { err.textContent = ex.message; }
    finally { btn.disabled = false; }
  };
}

async function route() {
  const path = location.pathname;
  const portal = path.startsWith('/yonetim') ? 'admin' : path.startsWith('/personel') ? 'staff' : null;
  if (mounted && mounted.portal !== portal) { mounted.unmount?.(); mounted = null; }
  if (!portal) { landing(); return; }
  if (path.endsWith('/giris')) { mounted?.unmount?.(); mounted = null; loginView(portal); return; }
  if (!session.checked || !session.user) await me();
  const u = session.user;
  if (!u) { navigate(portal === 'admin' ? '/yonetim/giris' : '/personel/giris', true); return; }
  if (portal === 'admin' && u.role === 'staff') { toast('Personel hesabıyla yönetim paneline erişilemez.', 'warn'); navigate('/personel', true); return; }
  if (portal === 'staff' && u.role !== 'staff') { toast('Yönetici hesapları personel uygulamasını kullanmaz; yönetim paneline yönlendirildiniz.', 'warn'); navigate('/yonetim', true); return; }
  if (!mounted) {
    const mod = portal === 'admin' ? await import('./admin.js') : await import('./staff.js');
    mounted = { portal, ...mod.mount(root, u, { logout }) };
  }
  mounted.render(path);
}

async function logout() {
  try { await api.post('/api/auth/logout'); } catch { /* çevrimdışı olabilir */ }
  const portal = mounted?.portal;
  mounted?.unmount?.(); mounted = null;
  session.user = null;
  navigate(portal === 'admin' ? '/yonetim/giris' : '/personel/giris', true);
}

document.addEventListener('click', e => {
  const a = e.target.closest('a[data-link]');
  if (!a || e.metaKey || e.ctrlKey || a.target) return;
  e.preventDefault();
  navigate(a.getAttribute('href'));
});
window.addEventListener('popstate', route);
window.addEventListener('pxf:unauth', () => {
  if (!session.user) return;
  session.user = null;
  toast('Oturumunuz sona erdi. Lütfen tekrar giriş yapın.', 'warn');
  const portal = mounted?.portal; mounted?.unmount?.(); mounted = null;
  navigate(portal === 'admin' ? '/yonetim/giris' : '/personel/giris', true);
});

if ('serviceWorker' in navigator && location.protocol !== 'file:') {
  navigator.serviceWorker.register('/sw.js').catch(() => { /* HTTP (localhost dışı) ortamda SW çalışmaz */ });
}
loadBrand().finally(route);
