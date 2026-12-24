// YÖNETİM PANELİ — SAHA KONTROL SAYFALARI
// Saha durumu (canlı), sefer tarifesi, kontrol / aksaklık / uyum kayıtları ve gerçek veriye geçiş araçları.
import { api, esc, icon, fmt, badge, srcBadge, LABEL, WEEKDAYS, toast, modal, confirmDialog, formValues, on, todayLocal, addDays, download, loadBrand, BRAND, brand } from './core.js';

export function fieldPages({ view, setView, S, table, loading, fail, isAdmin, dateRange, user }) {
  const meta = async () => (S.cache.fieldMeta ||= await api.get('/api/admin/field/meta'));
  const vehicles = async (force) => { if (!S.cache.vehicles || force) S.cache.vehicles = await api.get('/api/admin/vehicles'); return S.cache.vehicles; };
  const routes = async () => (S.cache.routes ||= await api.get('/api/admin/routes'));
  const pct = v => v == null ? '<span class="muted">—</span>' : `<div class="row" style="gap:6px;min-width:96px"><div class="pbar grow" aria-hidden="true"><i style="width:${Math.min(100, v)}%"></i></div><span class="tiny" style="min-width:34px;text-align:right">%${fmt.num(v, 0)}</span></div>`;
  const nowTime = () => new Intl.DateTimeFormat('tr-TR', { timeZone: 'Europe/Istanbul', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).format(new Date());
  const isoToLocal = iso => {
    const p = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Istanbul', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(new Date(iso)).map(x => [x.type, x.value]));
    return { date: `${p.year}-${p.month}-${p.day}`, time: `${p.hour}:${p.minute}` };
  };
  const srcCell = s => s === 'simulation' ? srcBadge('simulation') : s === 'gps' ? '<span class="badge hw">GERÇEK GPS</span>' : s === 'mixed' ? '<span class="badge amber">Karışık</span>' : '<span class="muted tiny">—</span>';
  const compBadge = r => `${badge('compliance', r.status)}${r.live ? ' <span class="badge blue">Sürüyor</span>' : ''}`;

  function slotTable(rows, { showDate = false } = {}) {
    return table([
      ...(showDate ? [{ l: 'Tarih', f: r => fmt.date(r.date) }] : []),
      { l: 'Ekran', f: r => `<span class="mono">${esc(r.vehicle_code)}</span><div class="tiny muted">${LABEL.unit[r.unit_type] || ''}</div>` },
      { l: 'Sefer', f: r => `<b class="mono">${r.start_time}–${r.end_time}</b>${r.title ? `<div class="tiny muted">${esc(r.title)}</div>` : ''}` },
      { l: 'Güzergâh', f: r => esc(r.route_name || '—') },
      { l: 'Personel', f: r => r.staff ? `<span class="small">${esc(r.staff)}</span>` : '<span class="muted small">Mesai yok</span>' },
      { l: 'Mesai', f: r => pct(r.coverage_pct) }, { l: 'Güzergâhta', f: r => pct(r.route_pct) }, { l: 'Yayın', f: r => pct(r.screen_pct) },
      { l: 'Kesinti', num: true, f: r => r.downtime_min ? `<b style="color:var(--red)">${r.downtime_min} dk</b>` : (r.status === 'upcoming' ? '' : '0') },
      { l: 'Geç başl.', num: true, f: r => r.start_delay_min != null ? `${r.start_delay_min} dk` : '—' },
      { l: 'Sonuç', f: compBadge }, { l: 'Konum', f: r => r.status === 'upcoming' ? '' : srcCell(r.data_source) }
    ], rows, { empty: 'Bu gün için tanımlı sefer yok. “Sefer tarifesi” sayfasından ekleyin.' });
  }

  function incidentForm(onDone, inc = null) {
    return Promise.all([meta(), vehicles()]).then(([m, vs]) => {
      const st = inc ? isoToLocal(inc.started_at) : { date: todayLocal(), time: nowTime() };
      const en = inc?.ended_at ? isoToLocal(inc.ended_at) : null;
      modal({
        title: inc ? `Aksaklık #${inc.id}` : 'Yeni aksaklık kaydı',
        body: `${inc ? `<p class="small" style="margin-top:0">${esc(inc.description)}${inc.user_name ? `<br><span class="tiny muted">Bildiren: ${esc(inc.user_name)}</span>` : ''}</p>` : ''}
          ${inc ? '' : `<div class="field"><label>Ekran</label><select class="input" name="vehicle_id"><option value="">— Ekrandan bağımsız —</option>${vs.map(v => `<option value="${v.id}">${esc(v.code)} · ${esc(v.label)}</option>`).join('')}</select></div>`}
          <div class="field"><label>Tür</label><select class="input" name="category">${Object.entries(m.incident_categories).map(([k, l]) => `<option value="${k}" ${inc?.category === k ? 'selected' : ''}>${esc(l)}</option>`).join('')}</select></div>
          <label class="check"><input type="checkbox" name="affects_broadcast" ${!inc || inc.affects_broadcast ? 'checked' : ''}> Ekran yayını durdu (kesinti olarak sayılır)</label>
          ${inc ? '' : '<div class="field"><label>Açıklama</label><textarea class="input" name="description" maxlength="1000"></textarea></div>'}
          <div class="grid g2"><div class="field"><label>Başlangıç tarihi</label><input class="input" type="date" name="start_date" value="${st.date}"></div><div class="field"><label>Saat</label><input class="input" type="time" name="start_time" value="${st.time}"></div></div>
          <div class="grid g2"><div class="field"><label>Bitiş tarihi <span class="tiny muted">(devam ediyorsa boş)</span></label><input class="input" type="date" name="end_date" value="${en ? en.date : ''}"></div><div class="field"><label>Saat</label><input class="input" type="time" name="end_time" value="${en ? en.time : ''}"></div></div>
          <div class="field"><label>Çözüm / not</label><input class="input" name="resolution" maxlength="500" value="${esc(inc?.resolution || '')}"></div>`,
        actions: [
          { label: 'Vazgeç' },
          ...(inc && inc.status === 'open' ? [{ label: `${icon('check')} Şimdi kapat`, async onClick(b) { const f = formValues(b); await api.put(`/api/admin/field/incidents/${inc.id}`, { category: f.category, affects_broadcast: f.affects_broadcast, resolution: f.resolution, close: true }); toast('Aksaklık kapatıldı.', 'ok'); onDone(); } }] : []),
          ...(inc && inc.status === 'closed' ? [{ label: 'Yeniden aç', async onClick() { await api.put(`/api/admin/field/incidents/${inc.id}`, { reopen: true }); toast('Aksaklık yeniden açıldı.', 'ok'); onDone(); } }] : []),
          { label: `${icon('check')} Kaydet`, kind: 'primary', async onClick(b) {
            const f = formValues(b);
            if (inc) await api.put(`/api/admin/field/incidents/${inc.id}`, f); else await api.post('/api/admin/field/incidents', f);
            toast('Aksaklık kaydedildi.', 'ok'); onDone();
          } }
        ]
      });
    }).catch(e => toast(e.message, 'err'));
  }

  // ---------- Saha durumu ----------
  async function renderField(date = todayLocal()) {
    setView('/yonetim/saha', `<div class="toolbar"><label class="row small">Tarih <input class="input" type="date" id="fd" value="${date}" style="width:auto"></label>
      <button class="btn" id="fToday">Bugün</button><span class="grow"></span>
      <button class="btn" id="fInc">${icon('octagon-alert')} Aksaklık ekle</button>
      <button class="btn" id="fXlsx">${icon('file-spreadsheet')} Uyum raporu (Excel)</button></div><div id="fv">${loading()}</div>`);
    const load = async () => {
      let o;
      try { o = await api.get(`/api/admin/field/overview?date=${date}`); } catch (e) { return fail(view.querySelector('#fv'), e); }
      const sm = o.summary;
      const tile = (l, v, sub = '', href = '', color = '') => `<${href ? `a href="${href}" data-link` : 'div'} class="card kpi" style="color:var(--text)"><span class="l">${l}</span><span class="v" ${color ? `style="color:${color}"` : ''}>${v}</span>${sub ? `<span class="tiny muted">${sub}</span>` : ''}</${href ? 'a' : 'div'}>`;
      const ev = sm.evaluated;
      view.querySelector('#fv').innerHTML = `
        <div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(150px,1fr))">
          ${tile('Sefer (değerlendirilen / planlı)', `${ev}<span class="muted" style="font-size:18px"> / ${sm.planned}</span>`)}
          ${tile('Uyumlu sefer', sm.ok_pct == null ? '—' : `%${fmt.num(sm.ok_pct, 0)}`, `${sm.by_status.ok || 0} uyumlu · ${sm.by_status.partial || 0} kısmi · ${sm.by_status.missed || 0} gerçekleşmedi`)}
          ${tile('Yayın kesintisi', `${sm.downtime_min} dk`, 'aksaklıklardan', '', sm.downtime_min ? 'var(--red)' : '')}
          ${tile('Açık aksaklık', o.open_incidents.length, `bugün ${o.incidents_today} kayıt`, '/yonetim/kontrol?tab=incidents', o.open_incidents.length ? 'var(--amber)' : '')}
          ${tile('Kontrol bekleyen ekran', o.checks_due, `bugün ${o.checks_today.n || 0} kontrol · ${o.checks_today.failed || 0} sorunlu`, '/yonetim/kontrol', o.checks_due ? 'var(--amber)' : '')}
        </div>
        ${o.open_incidents.length ? `<section class="card"><div class="card-title"><h3>Devam eden aksaklıklar</h3></div><div class="list">${o.open_incidents.map(i => `<div class="item"><span style="color:${i.affects_broadcast ? 'var(--red)' : 'var(--amber)'}">${icon('octagon-alert')}</span>
          <div class="grow"><b>#${i.id} ${esc(i.category_label)}</b> · <span class="mono small">${esc(i.vehicle_code || '—')}</span>${i.affects_broadcast ? ' <span class="badge red">Yayın durdu</span>' : ''}
          <div class="small muted ellipsis">${esc(i.description)}</div><div class="tiny muted">${esc(i.user_name || i.created_by_name || '')} · ${fmt.ago(i.started_at)} başladı · ${i.duration_min} dk</div></div>
          <button class="btn sm" data-inc="${i.id}">Kapat / düzenle</button></div>`).join('')}</div></section>` : ''}
        <section class="card"><div class="card-title"><h3>Ekranlar</h3><span class="tiny muted">Kontrol aralığı: Ayarlar → Saha kontrol</span></div>
          ${table([
            { l: 'Ekran', f: u => `<b class="mono">${esc(u.code)}</b><div class="tiny muted">${esc(u.label)}</div>` },
            { l: 'Personel', f: u => u.user_name ? `${esc(u.user_name)}<div class="tiny muted">${u.on_shift ? '<span class="dot st-active"></span> mesaide' : 'mesai dışı'}</div>` : '<span class="muted small">Atanmamış</span>' },
            { l: 'Şu anki sefer', f: u => u.current_slot ? `<b class="mono small">${u.current_slot.start_time}–${u.current_slot.end_time}</b> ${badge('compliance', u.current_slot.status)}<div class="tiny muted">güzergâhta %${u.current_slot.route_pct ?? '—'}</div>` : u.next_slot ? `<span class="small">Sıradaki ${u.next_slot.start_time}</span>` : `<span class="muted small">${u.slots_today ? 'Bugünkü seferler bitti' : 'Sefer yok'}</span>` },
            { l: 'Son kontrol', f: u => u.last_check ? `${fmt.ago(u.last_check.created_at)} ${u.last_check.failed_count ? `<span class="badge red">${u.last_check.failed_count} sorun</span>` : '<span class="badge green">Tamam</span>'}` : '<span class="muted small">Hiç yok</span>' },
            { l: 'Kontrol', f: u => u.check_due ? `<span class="badge amber">${u.check_reason === 'shift_start' ? 'Mesai başı bekliyor' : 'Süresi geldi'}</span>` : u.on_shift ? '<span class="badge green">Güncel</span>' : '' },
            { l: 'Açık arıza', num: true, f: u => u.open_faults ? `<a href="/yonetim/ariza" data-link class="badge red">${u.open_faults}</a>` : '0' },
            { l: 'Aksaklık', num: true, f: u => u.open_incidents ? `<span class="badge amber">${u.open_incidents}</span>` : '0' }
          ], o.units, { empty: 'Kayıtlı ekran yok. “Araç ve cihazlar” sayfasından ekleyin.' })}</section>
        <section class="card"><div class="card-title"><h3>${date === todayLocal() ? 'Bugünkü seferler' : fmt.dateLong(date) + ' seferleri'}</h3><a href="/yonetim/tarife" data-link class="small">Sefer tarifesi ${icon('chevron-right', 'ic-sm')}</a></div>
          ${slotTable(o.slots)}
          <p class="tiny muted">Mesai: sefer süresince personelin mesaide (molada değil) olduğu oran. Güzergâhta: konum kayıtlarının güzergâha ${S.cache.fieldMeta?.corridor_m || 150} m'den yakın olanlarının oranı. Yayın: oynatıcı telemetrisinde ekranın açık ve yayında olduğu oran (cihaz verisi yoksa “—”). Kesinti: “yayın durdu” işaretli aksaklık süresi; sefer süresinin yarısını aşarsa sefer “mazeretli” sayılır. Simülasyon konumları ayrı işaretlenir.</p></section>`;
    };
    meta().catch(() => {});
    view.querySelector('#fd').onchange = e => { date = e.target.value || todayLocal(); load(); };
    view.querySelector('#fToday').onclick = () => { date = todayLocal(); view.querySelector('#fd').value = date; load(); };
    view.querySelector('#fInc').onclick = () => incidentForm(load);
    view.querySelector('#fXlsx').onclick = () => download(`/api/admin/reports/compliance?from=${date}&to=${date}&format=xlsx`, `pixel-field-sefer-uyumu-${date}.xlsx`).catch(e => toast(e.message, 'err'));
    on(view, 'click', '[data-inc]', async (e, b) => {
      const list = await api.get('/api/admin/field/incidents?status=open');
      const inc = list.find(x => x.id === Number(b.dataset.inc));
      if (inc) incidentForm(load, inc);
    });
    await load();
    S.viewTimers.push(setInterval(() => { if (!document.querySelector('.overlay') && date === todayLocal()) load(); }, 30000));
  }

  // ---------- Sefer tarifesi ----------
  async function renderTimetable() {
    setView('/yonetim/tarife', `<div class="toolbar"><select class="input" id="tv" style="width:auto"><option value="">Tüm ekranlar</option></select>
      <span class="grow"></span><button class="btn primary" id="tNew">${icon('plus')} Yeni sefer</button></div><div id="tg">${loading()}</div>`);
    let list = [], vs = [], rs = [], filter = '';
    const load = async () => {
      try { [list, vs, rs] = await Promise.all([api.get('/api/admin/timetable'), vehicles(true), routes()]); } catch (e) { return fail(view.querySelector('#tg'), e); }
      const sel = view.querySelector('#tv');
      if (sel.options.length === 1) sel.insertAdjacentHTML('beforeend', vs.map(v => `<option value="${v.id}">${esc(v.code)} · ${esc(v.label)}</option>`).join(''));
      const today = todayLocal();
      const rows = list.filter(e => !filter || String(e.vehicle_id) === filter);
      const valid = e => e.active && e.valid_from <= today && (!e.valid_to || e.valid_to >= today);
      const gridVs = vs.filter(v => !filter || String(v.id) === filter);
      view.querySelector('#tg').innerHTML = `
        <section class="card"><div class="card-title"><h3>Haftalık görünüm</h3><span class="tiny muted">Bugün geçerli, aktif seferler</span></div>
          <div class="table-wrap"><div class="tt-grid" style="min-width:760px"><div class="h">Ekran</div>${WEEKDAYS.map(([, l]) => `<div class="h">${l}</div>`).join('')}
          ${gridVs.map(v => `<div class="c" style="background:transparent"><b class="mono" style="background:transparent;color:var(--text);padding:0">${esc(v.code)}</b><span class="tiny muted">${esc(v.assigned_name || 'atanmamış')}</span></div>${WEEKDAYS.map(([d]) => `<div class="c">${list.filter(e => e.vehicle_id === v.id && valid(e) && e.weekdays.split(',').map(Number).includes(d)).map(e => `<b title="${esc(e.route_name || '')}">${e.start_time}–${e.end_time}</b>`).join('')}</div>`).join('')}`).join('') || '<div class="empty" style="grid-column:1/-1">Ekran yok.</div>'}
          </div></div></section>
        ${table([
          { l: 'Ekran', f: e => `<b class="mono">${esc(e.vehicle_code)}</b><div class="tiny muted">${esc(e.assigned_name || 'atanmamış')}</div>` },
          { l: 'Sefer', f: e => `<b class="mono">${e.start_time}–${e.end_time}</b>${e.title ? `<div class="tiny muted">${esc(e.title)}</div>` : ''}` },
          { l: 'Günler', f: e => { const ds = e.weekdays.split(',').map(Number); return WEEKDAYS.filter(([d]) => ds.includes(d)).map(([, l]) => l).join(' '); } },
          { l: 'Güzergâh', f: e => esc(e.route_name || '—') },
          { l: 'Geçerlilik', f: e => `<span class="small">${fmt.date(e.valid_from)} – ${e.valid_to ? fmt.date(e.valid_to) : 'süresiz'}</span>` },
          { l: 'Tolerans', num: true, f: e => e.corridor_m ? `${e.corridor_m} m` : '<span class="muted tiny">varsayılan</span>' },
          { l: 'Durum', f: e => e.active ? '<span class="badge green">Aktif</span>' : '<span class="badge gray">Pasif</span>' },
          { l: '', f: e => `<div class="row" style="gap:6px;justify-content:flex-end"><button class="btn sm" data-ed="${e.id}">${icon('pencil', 'ic-sm')}</button><button class="btn sm" data-act="${e.id}">${e.active ? 'Pasifleştir' : 'Etkinleştir'}</button><button class="btn sm ghost" data-del="${e.id}" aria-label="Sil">${icon('trash-2', 'ic-sm')}</button></div>` }
        ], rows, { empty: 'Henüz sefer tanımlanmadı. “Yeni sefer” ile ekranların gün ve saatlerini girin.' })}`;
    };
    const form = (e = null) => {
      const routeOpts = (type, sel) => `<option value="">— Güzergâh yok —</option>${rs.filter(r => !r.unit_type || !type || r.unit_type === type).map(r => `<option value="${r.id}" ${String(sel) === String(r.id) ? 'selected' : ''}>${esc(r.name)}</option>`).join('')}`;
      const days = e ? e.weekdays.split(',').map(Number) : [1, 2, 3, 4, 5, 6];
      const v0 = e ? vs.find(v => v.id === e.vehicle_id) : vs[0];
      modal({
        title: e ? 'Seferi düzenle' : 'Yeni sefer',
        body: `<div class="field"><label>Ekran</label><select class="input" name="vehicle_id" id="tvs">${vs.map(v => `<option value="${v.id}" data-type="${v.type}" ${v0 && v.id === v0.id ? 'selected' : ''}>${esc(v.code)} · ${esc(v.label)}</option>`).join('')}</select></div>
          <div class="field"><label>Sefer adı <span class="tiny muted">(isteğe bağlı)</span></label><input class="input" name="title" maxlength="120" value="${esc(e?.title || '')}" placeholder="Sabah seferi"></div>
          <div class="field"><label>Güzergâh</label><select class="input" name="route_id" id="trs">${routeOpts(v0?.type, e?.route_id)}</select><span class="tiny muted">Yeni güzergâhı “Görev ve güzergâh” sayfasında haritaya çizerek ekleyebilirsiniz.</span></div>
          <div class="field"><label>Günler</label><div class="days">${WEEKDAYS.map(([d, l]) => `<label><input type="checkbox" name="weekdays" data-multi="1" value="${d}" ${days.includes(d) ? 'checked' : ''}><span>${l}</span></label>`).join('')}</div></div>
          <div class="grid g2"><div class="field"><label>Başlangıç</label><input class="input" type="time" name="start_time" value="${e?.start_time || '10:00'}"></div><div class="field"><label>Bitiş</label><input class="input" type="time" name="end_time" value="${e?.end_time || '13:00'}"></div></div>
          <div class="grid g2"><div class="field"><label>Geçerlilik başlangıcı</label><input class="input" type="date" name="valid_from" value="${e?.valid_from || todayLocal()}"></div><div class="field"><label>Bitiş <span class="tiny muted">(boş = süresiz)</span></label><input class="input" type="date" name="valid_to" value="${e?.valid_to || ''}"></div></div>
          <div class="field"><label>Güzergâh toleransı (m) <span class="tiny muted">(boş = ayardaki değer)</span></label><input class="input" type="number" min="20" max="3000" name="corridor_m" value="${e?.corridor_m || ''}" placeholder="${S.cache.fieldMeta?.corridor_m || 150}"></div>
          <div class="field"><label>Not</label><input class="input" name="note" maxlength="500" value="${esc(e?.note || '')}"></div>`,
        onOpen(b) { b.querySelector('#tvs').onchange = ev => { const t = ev.target.selectedOptions[0].dataset.type; b.querySelector('#trs').innerHTML = routeOpts(t, b.querySelector('#trs').value); }; },
        actions: [{ label: 'Vazgeç' }, { label: `${icon('check')} Kaydet`, kind: 'primary', async onClick(b) {
          const f = formValues(b);
          if (e) await api.put(`/api/admin/timetable/${e.id}`, f); else await api.post('/api/admin/timetable', f);
          toast('Sefer kaydedildi.', 'ok'); load();
        } }]
      });
    };
    meta().catch(() => {});
    view.querySelector('#tv').onchange = ev => { filter = ev.target.value; load(); };
    view.querySelector('#tNew').onclick = () => { if (!vs.length) return toast('Önce “Araç ve cihazlar” sayfasından ekran ekleyin.', 'warn'); form(); };
    on(view, 'click', '[data-ed]', (ev, b) => form(list.find(x => x.id === Number(b.dataset.ed))));
    on(view, 'click', '[data-act]', async (ev, b) => {
      const e = list.find(x => x.id === Number(b.dataset.act));
      try { await api.put(`/api/admin/timetable/${e.id}`, { active: !e.active }); load(); } catch (er) { toast(er.message, 'err'); }
    });
    on(view, 'click', '[data-del]', async (ev, b) => {
      const e = list.find(x => x.id === Number(b.dataset.del));
      if (!await confirmDialog('Seferi sil', `<b>${esc(e.vehicle_code)} ${e.start_time}–${e.end_time}</b> seferi silinecek. Geçmiş uyum raporlarında bu sefer artık görünmez; yalnızca durdurmak için “Pasifleştir”i kullanın.`, 'Sil', 'danger')) return;
      try { await api.del(`/api/admin/timetable/${e.id}`); toast('Sefer silindi.', 'ok'); load(); } catch (er) { toast(er.message, 'err'); }
    });
    await load();
  }

  // ---------- Kontrol, aksaklık ve uyum kayıtları ----------
  async function renderFieldLog(tab = 'checks') {
    const t = todayLocal();
    let from = addDays(t, -6), to = t;
    setView('/yonetim/kontrol', `<div class="toolbar"><div class="seg">${[['checks', 'Ekran kontrolleri'], ['incidents', 'Aksaklıklar'], ['compliance', 'Sefer uyumu']].map(([k, l]) => `<button data-tab="${k}" class="${k === tab ? 'on' : ''}">${l}</button>`).join('')}</div>
      <form class="row wrap" id="rng" style="gap:8px">${dateRange(from, to)}</form><span class="grow"></span>
      <button class="btn" id="lx">${icon('file-spreadsheet')} Excel</button><button class="btn" id="lp">${icon('file-text')} PDF</button></div><div id="lv">${loading()}</div>`);
    let filter = '';
    const load = async () => {
      const el = view.querySelector('#lv');
      el.innerHTML = loading();
      try {
        const m = await meta();
        const label = Object.fromEntries(m.check_items.map(i => [i.key, i.label]));
        if (tab === 'checks') {
          const rows = await api.get(`/api/admin/field/checks?from=${from}&to=${to}${filter === 'failed' ? '&failed=1' : ''}`);
          el.innerHTML = `<div class="row mb"><div class="seg">${[['', 'Tümü'], ['failed', 'Yalnızca sorunlu']].map(([k, l]) => `<button data-cf="${k}" class="${k === filter ? 'on' : ''}">${l}</button>`).join('')}</div><span class="tiny muted">${rows.length} kayıt</span></div>` + table([
            { l: 'Zaman', f: c => `<span class="small">${fmt.dt(c.created_at)}</span>` }, { l: 'Ekran', f: c => `<span class="mono">${esc(c.vehicle_code || '—')}</span>` },
            { l: 'Personel', f: c => esc(c.user_name) }, { l: 'Tür', f: c => badge('checkKind', c.kind) },
            { l: 'Sonuç', f: c => c.failed_count ? `<span class="badge red">${c.failed_count} sorun</span>` : '<span class="badge green">Tamam</span>' },
            { l: 'Sorunlu maddeler', f: c => `<div style="max-width:320px" class="small">${Object.entries(c.items).filter(([, v]) => v === 'fail').map(([k]) => esc(label[k] || k)).join('<br>') || '—'}</div>${c.note ? `<div class="tiny muted">${esc(c.note)}</div>` : ''}` },
            { l: 'Batarya', num: true, f: c => c.battery_pct != null ? `%${Math.round(c.battery_pct)}` : '—' },
            { l: '', f: c => `${c.photo ? `<a class="badge blue" href="/api/files/${esc(c.photo)}" target="_blank" rel="noopener">${icon('camera', 'ic-sm')} Fotoğraf</a> ` : ''}${c.fault_id ? `<a class="badge red" href="/yonetim/ariza" data-link>Arıza #${c.fault_id}</a>` : ''}` }
          ], rows, { empty: 'Bu aralıkta ekran kontrolü yok.' });
        } else if (tab === 'incidents') {
          const rows = await api.get(`/api/admin/field/incidents?from=${from}&to=${to}${filter ? `&status=${filter}` : ''}`);
          const dt = rows.filter(r => r.affects_broadcast).reduce((a, r) => a + r.duration_min, 0);
          el.innerHTML = `<div class="row mb wrap"><div class="seg">${[['', 'Tümü'], ['open', 'Devam eden'], ['closed', 'Giderilen']].map(([k, l]) => `<button data-cf="${k}" class="${k === filter ? 'on' : ''}">${l}</button>`).join('')}</div>
            <span class="badge">${rows.length} aksaklık</span><span class="badge red">${dt} dk yayın kesintisi</span><span class="grow"></span><button class="btn sm" id="newInc">${icon('plus', 'ic-sm')} Aksaklık ekle</button></div>` + table([
            { l: 'No', f: i => `#${i.id}` }, { l: 'Başlangıç', f: i => `<span class="small">${fmt.dt(i.started_at)}</span>` },
            { l: 'Süre', num: true, f: i => `${i.duration_min} dk` }, { l: 'Ekran', f: i => `<span class="mono">${esc(i.vehicle_code || '—')}</span>` },
            { l: 'Tür', f: i => esc(i.category_label) }, { l: 'Yayın', f: i => i.affects_broadcast ? '<span class="badge red">Durdu</span>' : '<span class="badge gray">Sürdü</span>' },
            { l: 'Açıklama', f: i => `<div style="max-width:300px" class="small">${esc(i.description)}</div>${i.resolution ? `<div class="tiny muted">Çözüm: ${esc(i.resolution)}</div>` : ''}${i.photo ? `<a class="badge blue" href="/api/files/${esc(i.photo)}" target="_blank" rel="noopener">${icon('camera', 'ic-sm')} Fotoğraf</a>` : ''}` },
            { l: 'Bildiren', f: i => esc(i.user_name || i.created_by_name || '—') }, { l: 'Durum', f: i => badge('incSt', i.status) },
            { l: '', f: i => `<button class="btn sm" data-ie="${i.id}">${i.status === 'open' ? 'Kapat / düzenle' : 'Düzenle'}</button>` }
          ], rows, { empty: 'Bu aralıkta aksaklık yok.' });
          el.querySelector('#newInc').onclick = () => incidentForm(load);
          S.cache.incRows = rows;
        } else {
          const vs = await vehicles();
          const c = await api.get(`/api/admin/field/compliance?from=${from}&to=${to}${filter ? `&vehicle_id=${filter}` : ''}`);
          const sm = c.summary;
          const rows = c.rows.filter(r => r.status !== 'upcoming').reverse();
          el.innerHTML = `<div class="row mb wrap"><select class="input" id="cv" style="width:auto"><option value="">Tüm ekranlar</option>${vs.map(v => `<option value="${v.id}" ${String(v.id) === filter ? 'selected' : ''}>${esc(v.code)}</option>`).join('')}</select>
            <span class="badge green">%${fmt.num(sm.ok_pct || 0, 0)} uyumlu</span><span class="badge">${sm.evaluated} sefer</span><span class="badge amber">${sm.by_status.partial || 0} kısmi</span>
            <span class="badge red">${sm.by_status.missed || 0} gerçekleşmedi</span><span class="badge blue">${sm.by_status.excused || 0} mazeretli</span><span class="badge red">${sm.downtime_min} dk kesinti</span>
            ${sm.avg_route_pct != null ? `<span class="badge">ort. güzergâhta %${fmt.num(sm.avg_route_pct, 0)}</span>` : ''}</div>` + slotTable(rows, { showDate: true });
          el.querySelector('#cv').onchange = ev => { filter = ev.target.value; load(); };
        }
      } catch (e) { fail(el, e); }
    };
    on(view, 'click', '[data-tab]', (e, b) => { tab = b.dataset.tab; filter = ''; view.querySelectorAll('[data-tab]').forEach(x => x.classList.toggle('on', x === b)); load(); });
    on(view, 'click', '[data-cf]', (e, b) => { filter = b.dataset.cf; load(); });
    on(view, 'click', '[data-ie]', (e, b) => { const i = (S.cache.incRows || []).find(x => x.id === Number(b.dataset.ie)); if (i) incidentForm(load, i); });
    view.querySelector('#rng').addEventListener('change', () => { const f = formValues(view.querySelector('#rng')); from = f.from || from; to = f.to || to; load(); });
    const rep = () => ({ checks: 'checks', incidents: 'incidents', compliance: 'compliance' }[tab]);
    view.querySelector('#lx').onclick = () => download(`/api/admin/reports/${rep()}?from=${from}&to=${to}&format=xlsx`, `pixel-field-${rep()}-${from}_${to}.xlsx`).catch(e => toast(e.message, 'err'));
    view.querySelector('#lp').onclick = () => download(`/api/admin/reports/${rep()}?from=${from}&to=${to}&format=pdf`, `pixel-field-${rep()}-${from}_${to}.pdf`).catch(e => toast(e.message, 'err'));
    await load();
  }

  // ---------- Ayarlar: gerçek veriye geçiş, aktarım, kurumsal kimlik, sistem ----------
  async function settingsExtras(host) {
    let info;
    try { info = await api.get('/api/admin/system/info'); } catch (e) { host.innerHTML = ''; return; }
    host.innerHTML = `<div class="grid g2 stack-sm">
      ${isAdmin && info.has_demo_users ? `<section class="card" style="border-color:var(--amber)"><h3>${icon('sparkles', 'ic-sm')} Gerçek kullanıma geç</h3>
        <p class="small">Şu an <b>örnek (demo) veriler</b> yüklü. Kendi personelinizi ve ekranlarınızı girmeden önce örnek kişileri, mesaileri, görevleri, arızaları ve diğer tüm demo kayıtlarını silebilirsiniz.</p>
        <ul class="small" style="margin:0 0 10px;padding-left:18px"><li>Sizin hesabınız kalır, parolanızı yenilersiniz.</li><li>Simülasyon kapatılır.</li><li>Silmeden önce otomatik yedek alınır; gerekirse geri yüklenebilir.</li></ul>
        <button class="btn warn" id="clr">${icon('trash-2')} Demo verilerini temizle</button></section>` : ''}
      <section class="card"><h3>${icon('file-up', 'ic-sm')} Excel'den personel ve ekran aktarımı</h3>
        <p class="small">Şablonu indirin, “Personel” ve “Ekranlar” sayfalarını doldurun, sonra yükleyin. Önce kontrol edilir, onayınızla kaydedilir.</p>
        <div class="row wrap"><button class="btn" id="tpl">${icon('download')} Şablonu indir</button><label class="btn primary" style="cursor:pointer">${icon('upload')} Dosya yükle<input type="file" accept=".xlsx" id="imp" class="sr-only"></label></div>
        <p class="tiny muted">Şu an: ${info.counts.staff} aktif personel · ${info.counts.vehicles} ekran · ${info.counts.timetable} aktif sefer.</p></section>
      ${isAdmin ? `<section class="card"><h3>${icon('palette', 'ic-sm')} Kurumsal kimlik</h3>
        <p class="small">Logo ve yazı tipi tahmin edilmez; yalnızca buradan yüklediğiniz dosyalar kullanılır. Yüklenmezse yazılı “PiXeL FIELD” işareti ve sistem yazı tipi görünür.</p>
        <div class="row wrap" style="gap:12px;align-items:center"><div class="card" style="padding:10px 14px;background:var(--bg-2)" id="bprev"></div></div>
        <div class="row wrap mt"><label class="btn" style="cursor:pointer">${icon('image')} Logo yükle (SVG/PNG)<input type="file" accept=".svg,.png,.jpg,.jpeg,.webp" id="blogo" class="sr-only"></label>
          ${BRAND.logo_url ? '<button class="btn ghost" id="blogoDel">Logoyu kaldır</button>' : ''}</div>
        <div class="row wrap mt"><input class="input" id="bfname" placeholder="Yazı tipi adı (ör. kurumsal font)" style="width:auto;flex:1" value="${esc(BRAND.font_family || '')}"><label class="btn" style="cursor:pointer">${icon('type')} Yazı tipi yükle<input type="file" accept=".woff2,.woff,.ttf,.otf" id="bfont" class="sr-only"></label>
          ${BRAND.font_url ? '<button class="btn ghost" id="bfontDel">Kaldır</button>' : ''}</div>
        <p class="tiny muted">Renkler: siyah, beyaz ve #168BFF (verilen kurumsal palet). Logo en fazla 2 MB; komut içeren SVG kabul edilmez.</p></section>` : ''}
      <section class="card"><h3>${icon('info', 'ic-sm')} Sistem</h3>
        <div class="list small">
          <div class="item"><span class="grow">Sürüm</span><b class="mono">${esc(info.version)}</b></div>
          <div class="item"><span class="grow">Veri klasörü</span><span class="mono tiny">${esc(info.data_dir)}</span></div>
          <div class="item"><span class="grow">Son yedek</span><span>${info.last_backup ? fmt.dt(info.last_backup.created_at) : 'henüz yok'}</span></div>
          <div class="item"><span class="grow">Yedek kopyası (iCloud vb.)</span><span class="tiny">${info.backup_copy.dir ? `<span class="mono">${esc(info.backup_copy.dir)}</span>${info.backup_copy.last_error ? `<br><span style="color:var(--red)">${esc(info.backup_copy.last_error)}</span>` : info.backup_copy.last_copy_at ? `<br>son kopya ${fmt.dt(info.backup_copy.last_copy_at)}` : ''}` : 'tanımlı değil'}</span></div>
          <div class="item"><span class="grow">Çalışma modu</span><span>${info.demo_mode ? '<span class="badge amber">Demo</span>' : '<span class="badge green">Gerçek kullanım</span>'} ${info.simulation_enabled ? '<span class="badge sim">Simülasyon açık</span>' : ''}</span></div>
        </div></section>
    </div>`;
    const prev = () => { const el = host.querySelector('#bprev'); if (el) el.innerHTML = `<span style="font-size:22px">${(() => { const b = BRAND.logo_url ? `<span class="brand has-logo"><img src="${esc(BRAND.logo_url)}" alt="PiXeL"><span class="prod">FIELD</span></span>` : '<span class="brand"><span class="px">Pi<b>X</b>eL</span><span class="prod">FIELD</span></span>'; return b; })()}</span><div class="tiny muted" style="font-family:var(--font)">Görünürlük Gelecektir. · ${esc(BRAND.font_family || 'sistem yazı tipi')}</div>`; };
    prev();
    const refreshBrand = async () => { await loadBrand(); settingsExtras(host); const side = document.querySelector('.a-side > a'); if (side) side.innerHTML = brand(); };
    host.querySelector('#tpl')?.addEventListener('click', () => download('/api/admin/import/template', 'pixel-field-aktarim-sablonu.xlsx').catch(e => toast(e.message, 'err')));
    host.querySelector('#imp')?.addEventListener('change', async ev => {
      const file = ev.target.files[0]; ev.target.value = '';
      if (!file) return;
      try {
        const chk = await api.post('/api/admin/import?dry=1', file, { headers: { 'Content-Type': 'application/octet-stream' } });
        const row = x => `<tr><td>${x.row}</td><td class="mono">${esc(x.staff_no || x.code)}</td><td>${esc(x.name || x.label || '')}</td><td>${x.action === 'create' ? '<span class="badge green">Yeni</span>' : x.action === 'update' ? '<span class="badge blue">Güncelle</span>' : '<span class="badge red">Hata</span>'}</td><td class="small" style="color:var(--red)">${esc((x.errors || []).join('; '))}</td></tr>`;
        const tbl = (title, rows) => rows.length ? `<h3 style="margin:10px 0 6px">${title} (${rows.length})</h3><div class="table-wrap"><table class="t"><thead><tr><th>Satır</th><th>No / kod</th><th>Ad</th><th>İşlem</th><th>Sorun</th></tr></thead><tbody>${rows.map(row).join('')}</tbody></table></div>` : '';
        modal({
          title: chk.errors ? `Dosyada ${chk.errors} hata var` : 'Aktarım kontrolü tamam', wide: true,
          body: `${chk.errors ? '<p class="small" style="color:var(--red);margin-top:0">Hatalı satırları düzeltip dosyayı yeniden yükleyin. Hata varken hiçbir kayıt yapılmaz.</p>' : '<p class="small" style="margin-top:0">Aşağıdaki kayıtlar oluşturulacak / güncellenecek. Öncesinde otomatik yedek alınır.</p>'}
            ${tbl('Personel', chk.staff)}${tbl('Ekranlar', chk.vehicles)}${!chk.staff.length && !chk.vehicles.length ? '<div class="empty">Dosyada satır bulunamadı.</div>' : ''}`,
          actions: chk.errors || (!chk.staff.length && !chk.vehicles.length) ? [{ label: 'Kapat', kind: 'primary' }] : [{ label: 'Vazgeç' }, { label: `${icon('check')} Aktar`, kind: 'primary', async onClick() {
            const r = await api.post('/api/admin/import', file, { headers: { 'Content-Type': 'application/octet-stream' } });
            S.cache.users = null; S.cache.vehicles = null;
            toast(`${r.imported.staff} personel, ${r.imported.vehicles} ekran aktarıldı.`, 'ok');
            if (r.passwords.length) modal({ title: 'Geçici parolalar', wide: true,
              body: `<p class="small" style="margin-top:0"><b>Bu parolalar yalnızca bir kez gösterilir.</b> Personelinize iletin; ilk girişten sonra değiştirmelerini isteyin.</p><div class="table-wrap"><table class="t"><thead><tr><th>Personel no</th><th>Ad</th><th>Geçici parola</th></tr></thead><tbody>${r.passwords.map(p => `<tr><td class="mono">${esc(p.staff_no)}</td><td>${esc(p.name)}</td><td class="mono">${esc(p.password)}</td></tr>`).join('')}</tbody></table></div>`,
              actions: [{ label: 'Kapattım, not aldım', kind: 'primary' }] });
            settingsExtras(host);
          } }]
        });
      } catch (e) { toast(e.message, 'err'); }
    });
    host.querySelector('#clr')?.addEventListener('click', () => modal({
      title: 'Demo verilerini temizle',
      body: `<p class="small" style="margin-top:0">Örnek personel, ekran, mesai, görev, arıza, izin, hak ediş, mesaj, sefer tarifesi ve işlem geçmişi <b>silinecek</b>. Yalnızca sizin hesabınız kalacak. İşlemden önce otomatik yedek alınır.</p>
        <div class="field"><label>Adınız (yönetici hesabı)</label><input class="input" name="admin_name" maxlength="80" value="${esc(user?.name || '')}"></div>
        <div class="field"><label>Yeni parolanız</label><input class="input" type="password" name="new_password" autocomplete="new-password"><span class="tiny muted">En az 8 karakter, harf ve rakam. Demo parolası herkesçe bilindiği için zorunludur.</span></div>
        <label class="check"><input type="checkbox" name="keep_zones"> Örnek bölge ve güzergâhları koru (Kayseri, yaklaşık konumlar)</label>
        <div class="field mt"><label>Onay için <b>SİL</b> yazın</label><input class="input" name="confirm" autocomplete="off"></div>`,
      actions: [{ label: 'Vazgeç' }, { label: `${icon('trash-2')} Temizle`, kind: 'danger', async onClick(b) {
        const r = await api.post('/api/admin/system/clear-demo', formValues(b));
        toast(`Demo verileri silindi. Güvenlik yedeği: ${r.safety_backup}`, 'ok');
        setTimeout(() => location.reload(), 1200);
      } }]
    }));
    const upload = async (kind, file, extra = '') => {
      try { await api.post(`/api/admin/brand/${kind}${extra}`, file, { headers: { 'Content-Type': 'application/octet-stream' } }); toast(kind === 'logo' ? 'Logo yüklendi.' : 'Yazı tipi yüklendi.', 'ok'); await refreshBrand(); }
      catch (e) { toast(e.message, 'err'); }
    };
    host.querySelector('#blogo')?.addEventListener('change', ev => { const f = ev.target.files[0]; ev.target.value = ''; if (f) upload('logo', f); });
    host.querySelector('#bfont')?.addEventListener('change', ev => { const f = ev.target.files[0]; ev.target.value = ''; if (f) upload('font', f, `?name=${encodeURIComponent(host.querySelector('#bfname').value || f.name.replace(/\.[^.]+$/, ''))}`); });
    host.querySelector('#blogoDel')?.addEventListener('click', async () => { await api.del('/api/admin/brand/logo'); toast('Logo kaldırıldı.', 'ok'); refreshBrand(); });
    host.querySelector('#bfontDel')?.addEventListener('click', async () => { await api.del('/api/admin/brand/font'); toast('Yazı tipi kaldırıldı.', 'ok'); refreshBrand(); });
  }

  return { renderField, renderTimetable, renderFieldLog, settingsExtras };
}
