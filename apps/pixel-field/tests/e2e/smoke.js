'use strict';
// Uçtan uca duman testi: gerçek tarayıcıda (Chromium) personel ve yönetici akışları.
// Kullanım: npm run e2e   (geçici veritabanıyla kendi sunucusunu başlatır)
// Ekran görüntüleri: test-results/screens/
const { spawn } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { chromium, devices } = require('playwright');

const ROOT = path.join(__dirname, '..', '..');
const OUT = path.join(ROOT, 'test-results', 'screens');
const PORT = 3300 + Math.floor(Math.random() * 500);
const BASE = `http://localhost:${PORT}`;
const results = [];
const consoleErrors = [];

async function step(name, fn) {
  const t0 = Date.now();
  try { await fn(); results.push({ name, ok: true, ms: Date.now() - t0 }); console.log(`  ✔ ${name}`); }
  catch (e) { results.push({ name, ok: false, error: e.message.split('\n')[0] }); console.log(`  ✘ ${name}: ${e.message.split('\n')[0]}`); }
}

function watch(page, who) {
  page.on('pageerror', e => consoleErrors.push(`[${who}] ${e.message}`));
  page.on('console', m => {
    if (m.type() !== 'error') return;
    const t = m.text();
    if (/tile\.openstreetmap|ERR_|net::|Failed to load resource/.test(t)) return; // harita altlığı (internet) hataları
    consoleErrors.push(`[${who}] ${t}`);
  });
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const dataDir = fs.mkdtempSync(path.join(os.tmpdir(), 'pxf-e2e-'));
  const srv = spawn(process.execPath, ['--disable-warning=ExperimentalWarning', 'server/index.js'], {
    cwd: ROOT, env: { ...process.env, PORT: String(PORT), PIXEL_DATA_DIR: dataDir, PIXEL_DB: path.join(dataDir, 'e2e.db') }, stdio: ['ignore', 'pipe', 'pipe']
  });
  srv.stderr.on('data', d => process.stderr.write(d));
  for (let i = 0; i < 60; i++) { try { if ((await fetch(BASE + '/api/health')).ok) break; } catch { /* bekle */ } await new Promise(r => setTimeout(r, 250)); }

  const browser = await chromium.launch();
  const shot = (p, n) => p.screenshot({ path: path.join(OUT, n + '.png') });

  // ---------------- PERSONEL (iPhone) ----------------
  console.log('Personel uygulaması (iPhone 13):');
  const sctx = await browser.newContext({ ...devices['iPhone 13'], locale: 'tr-TR', timezoneId: 'Europe/Istanbul', colorScheme: 'dark' });
  const sp = await sctx.newPage();
  watch(sp, 'personel');
  sp.on('dialog', d => d.accept());

  await step('Karşılama ekranı', async () => { await sp.goto(BASE); await sp.getByText('Personel Uygulaması').waitFor(); await shot(sp, '01-karsilama'); });
  await step('Personel girişi (PW001)', async () => {
    await sp.goto(BASE + '/personel/giris');
    await shot(sp, '02-personel-giris');
    await sp.fill('#sn', 'PW001'); await sp.fill('#pw', 'Saha2026!');
    await sp.click('button[type=submit]');
    await sp.getByText('Kişisel verilerin işlenmesi').waitFor();
  });
  await step('KVKK aydınlatma onayı', async () => { await shot(sp, '03-kvkk'); await sp.getByRole('button', { name: /Okudum/ }).click(); await sp.getByText('Mesai başlamadı').waitFor(); await shot(sp, '04-personel-ana'); });
  await step('Mesai başlatma (simülasyon konumu, bölge doğrulama)', async () => {
    await sp.click('#startShift');
    await sp.check('input[name=src][value=simulation]');
    await sp.click('.modal-foot button.primary');
    await sp.locator('#timer').waitFor();
    await sp.getByText('Bölge doğrulandı').waitFor();
    await shot(sp, '05-mesai-aktif');
  });
  await step('Mola başlat / bitir', async () => {
    await sp.click('#break'); await sp.getByText('Moladasınız').waitFor(); await shot(sp, '06-molada');
    await sp.click('#break'); await sp.getByText('Mesai devam ediyor').waitFor();
  });
  await step('Görev başlat ve tamamlandı bildirimi', async () => {
    await sp.locator('a[href^="/personel/gorev/"]').first().click();
    await sp.getByText('Görev detayı').waitFor();
    await sp.click('#tStart'); await sp.getByText('Devam ediyor').first().waitFor();
    await shot(sp, '07-gorev-detay');
    await sp.click('#tDone');
    await sp.fill('textarea[name=note]', 'Rota tamamlandı, yoğunluk yüksekti.');
    await sp.click('.modal-foot button.primary');
    await sp.locator('.badge', { hasText: 'Tamamlandı' }).first().waitFor();
  });
  await step('Fotoğraflı arıza bildirimi', async () => {
    await sp.click('#plus'); await sp.getByRole('button', { name: /Arıza bildir/ }).click();
    await sp.locator('[data-cat]').first().click();
    await sp.click('[data-sev=high]');
    await sp.fill('textarea[name=description]', 'Ekranın sağ üst köşesinde titreme var.');
    await sp.setInputFiles('[data-photo]', path.join(ROOT, 'public', 'icons', 'icon-192.png'));
    await sp.locator('[data-prev]:not(.hidden)').waitFor();
    await shot(sp, '08-ariza-formu');
    await sp.click('.modal-foot button.primary');
    await sp.getByText(/Arıza bildirimi #\d+ oluşturuldu/).waitFor();
  });
  await step('İzin talebi oluşturma', async () => {
    await sp.click('#plus'); await sp.getByRole('button', { name: /İzin talebi/ }).click();
    await sp.fill('textarea[name=reason]', 'Aile ziyareti');
    await sp.click('.modal-foot button.primary');
    await sp.getByText('İzin talebiniz yöneticinize iletildi.').waitFor();
  });
  await step('Çevrimdışı batarya kaydı + otomatik senkronizasyon', async () => {
    await sctx.setOffline(true);
    await sp.evaluate(() => window.dispatchEvent(new Event('offline')));
    await sp.click('#plus'); await sp.getByRole('button', { name: /Batarya değişimi/ }).click();
    await sp.fill('input[name=battery_code]', 'BT-W999');
    await sp.click('.modal-foot button.primary');
    await sp.getByText(/Çevrimdışısınız/).waitFor();
    await sp.getByText(/1 bekleyen işlem/).waitFor();
    await shot(sp, '09-cevrimdisi-kuyruk');
    await sctx.setOffline(false);
    await sp.evaluate(() => window.dispatchEvent(new Event('online')));
    await sp.getByText(/çevrimdışı kayıt sunucuya gönderildi/).waitFor({ timeout: 15000 });
  });
  await step('Hak ediş ekranı', async () => { await sp.click('[data-go="/personel/hakedis"]'); await sp.getByText(/net hak ediş/i).first().waitFor(); await shot(sp, '10-hakedis'); });
  await step('Yöneticiye mesaj', async () => {
    await sp.goto(BASE + '/personel/mesajlar'); await sp.fill('input[name=body]', 'Merhaba, arıza bildirdim.'); await sp.click('#mf button');
    await sp.locator('.bubble.me', { hasText: 'Merhaba, arıza bildirdim.' }).waitFor();
  });
  await step('Mesaiyi bitir', async () => {
    await sp.click('[data-go="/personel"]'); await sp.click('#endShift');
    await sp.click('.modal-foot button.danger');
    await sp.getByText('Mesai başlamadı').waitFor();
  });
  await step('Aydınlık tema', async () => { await sp.click('#theme'); await shot(sp, '11-personel-aydinlik'); await sp.click('#theme'); });

  // Motosiklet personeli: aktif simülasyon mesaisi
  console.log('Motosiklet personeli (Pixel 7):');
  const mctx = await browser.newContext({ ...devices['Pixel 7'], locale: 'tr-TR', timezoneId: 'Europe/Istanbul' });
  const mp = await mctx.newPage();
  watch(mp, 'moto');
  await step('PM001 girişi ve sürüş kilidi kontrolü', async () => {
    await mp.goto(BASE + '/personel/giris'); await mp.fill('#sn', 'PM001'); await mp.fill('#pw', 'Saha2026!'); await mp.click('button[type=submit]');
    await mp.locator('#timer').waitFor();
    await mp.waitForTimeout(800);
    const locked = await mp.locator('#drivelock').count();
    console.log(`    (sürüş kilidi şu an ${locked ? 'AÇIK — araç hareket hâlinde' : 'kapalı — araç duruyor'})`);
    await shot(mp, '12-moto-personel');
  });

  // ---------------- YÖNETİCİ (masaüstü) ----------------
  console.log('Yönetim paneli (1440×900):');
  const actx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale: 'tr-TR', timezoneId: 'Europe/Istanbul', colorScheme: 'dark', acceptDownloads: true });
  const ap = await actx.newPage();
  watch(ap, 'yönetim');
  await step('Personel hesabı yönetim paneline giremez', async () => {
    await ap.goto(BASE + '/yonetim/giris'); await ap.fill('#sn', 'PW002'); await ap.fill('#pw', 'Saha2026!'); await ap.click('button[type=submit]');
    await ap.getByText(/yönetim paneline erişemez/).waitFor();
  });
  await step('Yönetici girişi (ADM001) ve genel bakış', async () => {
    await ap.fill('#sn', 'ADM001'); await ap.fill('#pw', 'Admin2026!'); await ap.click('button[type=submit]');
    await ap.getByText('Bugünkü görevler').waitFor(); await ap.waitForTimeout(600); await shot(ap, '20-genel-bakis');
  });
  await step('Canlı saha haritası', async () => { await ap.goto(BASE + '/yonetim/harita'); await ap.locator('.marker').first().waitFor(); await ap.waitForTimeout(800); await shot(ap, '21-canli-harita'); });
  await step('Personel listesi ve yeni personel', async () => {
    await ap.goto(BASE + '/yonetim/personel'); await ap.getByText('Ahmet Yılmaz').waitFor();
    await ap.click('#add'); await ap.fill('input[name=name]', 'Deniz Test'); await ap.selectOption('select[name=unit_type]', 'moto');
    await ap.fill('input[name=base_salary]', '34000');
    await ap.getByRole('button', { name: 'Kaydet' }).click(); await ap.getByText('İlk giriş bilgileri').waitFor();
    await ap.getByRole('button', { name: 'Tamam' }).click();
    await ap.getByText('Deniz Test').waitFor(); await shot(ap, '22-personel');
  });
  await step('Görev atama (PW001, günlük, güzergâhlı)', async () => {
    await ap.goto(BASE + '/yonetim/gorevler'); await ap.locator('table').waitFor();
    await ap.click('#newT'); await ap.fill('.modal input[name=title]', 'E2E kampanya turu');
    await ap.selectOption('#rsel', { index: 1 });
    await ap.locator('.modal input[name=user_ids]').first().check();
    await shot(ap, '23-gorev-atama');
    await ap.getByRole('button', { name: /Ata/ }).last().click(); await ap.getByText(/görev oluşturuldu/).waitFor();
  });
  await step('Vardiya planlama takvimi', async () => {
    await ap.goto(BASE + '/yonetim/vardiya'); await ap.locator('.cal').waitFor();
    await ap.locator('[data-row]').first().click(); await ap.click('#assign');
    await ap.fill('.modal input[name=start_time]', '08:30');
    await ap.getByRole('button', { name: 'Kaydet' }).click(); await ap.getByText(/vardiya kaydedildi/).waitFor(); await shot(ap, '24-vardiya');
  });
  await step('Mesai kayıtları ve GPS geçmişi', async () => {
    await ap.goto(BASE + '/yonetim/mesai'); await ap.locator('[data-track]').first().click();
    await ap.getByText(/GPS geçmişi ·/).waitFor(); await ap.waitForTimeout(500); await shot(ap, '25-gps-gecmisi');
    await ap.keyboard.press('Escape');
    await ap.click('[data-tab=attendance]'); await ap.getByText('Dakiklik').waitFor(); await shot(ap, '26-devam');
  });
  await step('Performans analizi', async () => { await ap.goto(BASE + '/yonetim/performans'); await ap.getByText('Performans skoru').waitFor(); await shot(ap, '27-performans'); });
  await step('İzin onayı', async () => {
    await ap.goto(BASE + '/yonetim/izinler'); await ap.locator('[data-ok]').first().click();
    await ap.getByRole('button', { name: 'Onayla' }).last().click(); await ap.getByText('Karar kaydedildi.').waitFor(); await shot(ap, '28-izinler');
  });
  await step('Arıza çözümü', async () => {
    await ap.goto(BASE + '/yonetim/ariza'); await ap.locator('[data-fx]').first().click();
    await ap.selectOption('.modal select[name=status]', 'resolved'); await ap.fill('.modal textarea[name=resolution]', 'Modül değiştirildi.');
    await ap.getByRole('button', { name: 'Kaydet' }).click(); await ap.getByText(/Arıza kaydı güncellendi/).waitFor(); await shot(ap, '29-ariza');
  });
  await step('Prim hesaplama, avans ve dönem onayı', async () => {
    await ap.goto(BASE + '/yonetim/hakedis'); await ap.getByText('Toplam net hak ediş').waitFor();
    await ap.click('#adv'); await ap.fill('.modal input[name=amount]', '500'); await ap.fill('.modal input[name=note]', 'E2E avans');
    await ap.getByRole('button', { name: 'Kaydet' }).click(); await ap.getByText('Avans kaydedildi.').waitFor();
    await shot(ap, '30-hakedis');
    await ap.click('#appr'); await ap.getByRole('button', { name: 'Onayla' }).last().click(); await ap.getByText(/hak ediş onaylandı/).waitFor();
  });
  await step('Excel ve PDF rapor indirme', async () => {
    await ap.goto(BASE + '/yonetim/raporlar');
    const [dx] = await Promise.all([ap.waitForEvent('download'), ap.click('[data-f=xlsx]')]);
    const px = path.join(OUT, '..', 'rapor.xlsx'); await dx.saveAs(px);
    const [dp] = await Promise.all([ap.waitForEvent('download'), ap.click('[data-f=pdf]')]);
    const pp = path.join(OUT, '..', 'rapor.pdf'); await dp.saveAs(pp);
    if (fs.readFileSync(px).subarray(0, 2).toString() !== 'PK') throw new Error('xlsx geçersiz');
    if (fs.readFileSync(pp).subarray(0, 5).toString() !== '%PDF-') throw new Error('pdf geçersiz');
    await ap.click('[data-f=json]'); await ap.locator('#prev table').waitFor(); await shot(ap, '31-raporlar');
  });
  await step('Toplu bildirim ve mesaj yanıtı', async () => {
    await ap.goto(BASE + '/yonetim/iletisim'); await ap.fill('#bf input[name=title]', 'E2E duyuru'); await ap.click('#bf button');
    await ap.getByText(/personele bildirim gönderildi/).waitFor();
    await ap.locator('[data-th]').first().click(); await ap.fill('#mf input', 'Teşekkürler, ekip yolda.'); await ap.click('#mf button');
    await ap.locator('.bubble.me', { hasText: 'Teşekkürler' }).waitFor(); await shot(ap, '32-iletisim');
  });
  await step('Araç ve cihaz telemetrisi (simülasyon/gerçek ayrımı)', async () => { await ap.goto(BASE + '/yonetim/araclar'); await ap.getByText('HW-PLAYER-TEST').waitFor(); await shot(ap, '33-araclar'); });
  await step('Ayarlar, yedekleme ve denetim kaydı', async () => {
    await ap.goto(BASE + '/yonetim/ayarlar'); await ap.click('#bk'); await ap.getByText(/Yedek alındı/).waitFor(); await shot(ap, '34-ayarlar');
    await ap.goto(BASE + '/yonetim/denetim'); await ap.getByText('payroll_approve').first().waitFor(); await shot(ap, '35-denetim');
  });
  await step('Tablet görünümü (iPad)', async () => {
    const tctx = await browser.newContext({ ...devices['iPad (gen 7) landscape'], locale: 'tr-TR', timezoneId: 'Europe/Istanbul' });
    const cookies = await actx.cookies(); await tctx.addCookies(cookies);
    const tp = await tctx.newPage(); watch(tp, 'ipad');
    await tp.goto(BASE + '/yonetim'); await tp.getByText('Bugünkü görevler').waitFor(); await tp.waitForTimeout(500); await shot(tp, '36-ipad-yonetim');
    await tctx.close();
  });
  await step('Tarayıcı konsolunda JS hatası yok', async () => { if (consoleErrors.length) throw new Error(consoleErrors.slice(0, 5).join(' | ')); });

  await browser.close();
  srv.kill();
  fs.rmSync(dataDir, { recursive: true, force: true });
  const failed = results.filter(r => !r.ok);
  console.log(`\nE2E: ${results.length - failed.length}/${results.length} adım başarılı. Ekran görüntüleri: ${OUT}`);
  fs.writeFileSync(path.join(OUT, '..', 'e2e-sonuc.json'), JSON.stringify({ at: new Date().toISOString(), results, consoleErrors }, null, 2));
  process.exit(failed.length ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
