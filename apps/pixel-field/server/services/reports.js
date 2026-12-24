'use strict';
// Rapor üretimi: aynı veri tanımından JSON, Excel (.xlsx) ve PDF çıktısı.
const path = require('node:path');
const ExcelJS = require('exceljs');
const PDFDocument = require('pdfkit');
const db = require('../db');
const hr = require('./hr');
const field = require('./field');
const { localParts, zonedToUtc } = require('../util');

const FONT_DIR = path.dirname(require.resolve('dejavu-fonts-ttf/package.json')) + '/ttf';
const BLUE = '#168BFF';

const fmtDT = iso => {
  if (!iso) return '—';
  const p = localParts(iso);
  return `${p.date.split('-').reverse().join('.')} ${p.time}`;
};
const fmtD = s => s ? s.split('-').reverse().join('.') : '—';
const unit = u => u === 'moto' ? 'Moto' : u === 'walk' ? 'Walk' : '—';
const ATT = { on_time: 'Zamanında', late: 'Geç', absent: 'Devamsız', leave: 'İzinli', not_started: 'Başlamadı', upcoming: 'Planlı' };
const FAULT_CAT = { screen: 'Ekran', player: 'Oynatıcı', battery: 'Batarya', vehicle: 'Araç', gps: 'GPS', other: 'Diğer' };
const SEV = { low: 'Düşük', medium: 'Orta', high: 'Yüksek', critical: 'Kritik' };
const FST = { open: 'Açık', in_progress: 'İşlemde', resolved: 'Çözüldü' };
const LEAVE = { annual: 'Yıllık', sick: 'Hastalık', excuse: 'Mazeret', unpaid: 'Ücretsiz' };
const LST = { pending: 'Bekliyor', approved: 'Onaylandı', rejected: 'Reddedildi', cancelled: 'İptal' };

const REPORTS = {
  attendance: {
    title: 'Geç Kalma ve Devamsızlık Raporu',
    build(from, to) {
      const rows = hr.attendance(from, to).filter(r => r.status !== 'upcoming');
      return {
        columns: [
          { key: 'date', label: 'Tarih', width: 11, map: fmtD }, { key: 'staff_no', label: 'Sicil', width: 8 },
          { key: 'name', label: 'Personel', width: 20 }, { key: 'unit_type', label: 'Birim', width: 7, map: unit },
          { key: 'planned', label: 'Plan', width: 12 }, { key: 'actual_start', label: 'Giriş', width: 16, map: fmtDT },
          { key: 'late_minutes', label: 'Gecikme (dk)', width: 11, num: true }, { key: 'status', label: 'Durum', width: 11, map: s => ATT[s] || s },
          { key: 'location_source', label: 'Konum', width: 11, map: s => s === 'gps' ? 'GPS' : s === 'simulation' ? 'Simülasyon' : s === 'none' ? 'Yok' : '—' }
        ],
        rows,
        summary: [
          ['Planlı vardiya', rows.length], ['Geç kalma', rows.filter(r => r.status === 'late').length],
          ['Devamsızlık', rows.filter(r => r.status === 'absent').length], ['İzinli', rows.filter(r => r.status === 'leave').length]
        ]
      };
    }
  },
  performance: {
    title: 'Personel Performans Raporu',
    build(from, to) {
      const rows = hr.performance(from, to);
      return {
        columns: [
          { key: 'staff_no', label: 'Sicil', width: 8 }, { key: 'name', label: 'Personel', width: 20 },
          { key: 'unit_type', label: 'Birim', width: 7, map: unit }, { key: 'worked_hours', label: 'Çalışma (sa)', width: 11, num: true },
          { key: 'overtime_hours', label: 'F. Mesai (sa)', width: 11, num: true }, { key: 'tasks_done', label: 'Görev ✓', width: 9, num: true },
          { key: 'completion_pct', label: 'Tamamlama %', width: 11, num: true }, { key: 'late_count', label: 'Geç', width: 6, num: true },
          { key: 'absent_count', label: 'Devamsız', width: 8, num: true }, { key: 'gps_km', label: 'GPS km', width: 8, num: true },
          { key: 'sim_km', label: 'Sim. km', width: 8, num: true }, { key: 'score', label: 'Skor', width: 7, num: true }
        ],
        rows,
        summary: [['Toplam çalışma (sa)', Math.round(rows.reduce((s, r) => s + r.worked_hours, 0) * 10) / 10],
          ['Tamamlanan görev', rows.reduce((s, r) => s + r.tasks_done, 0)],
          ['Gerçek GPS mesafesi (km)', Math.round(rows.reduce((s, r) => s + r.gps_km, 0) * 10) / 10],
          ['Simülasyon mesafesi (km)', Math.round(rows.reduce((s, r) => s + r.sim_km, 0) * 10) / 10]]
      };
    }
  },
  payroll: {
    title: 'Hak Ediş ve Prim Raporu (Brüt)',
    periodOnly: true,
    build(from) {
      const period = from.slice(0, 7);
      const users = db.get().prepare("SELECT id FROM users WHERE role = 'staff' ORDER BY staff_no").all();
      const rows = users.map(u => {
        const p = hr.computePayroll(u.id, period);
        const sum = code => p.lines.filter(l => l.code === code).reduce((s, l) => s + l.amount, 0);
        return {
          staff_no: p.user.staff_no, name: p.user.name, unit_type: p.user.unit_type, worked: p.stats.worked_hours,
          base: sum('base'), overtime: sum('overtime'), bonus: sum('task_bonus') + sum('punctuality') + sum('km_bonus') + sum('adjustment'),
          advance: -sum('advance'), deductions: -(sum('absence') + sum('unpaid_leave')), net: p.net, status: p.approved ? 'Onaylı' : 'Taslak'
        };
      });
      const tl = n => Math.round(n * 100) / 100;
      return {
        columns: [
          { key: 'staff_no', label: 'Sicil', width: 8 }, { key: 'name', label: 'Personel', width: 20 }, { key: 'unit_type', label: 'Birim', width: 7, map: unit },
          { key: 'worked', label: 'Saat', width: 8, num: true }, { key: 'base', label: 'Temel (TL)', width: 12, num: true, money: true },
          { key: 'overtime', label: 'F. Mesai (TL)', width: 12, num: true, money: true }, { key: 'bonus', label: 'Prim (TL)', width: 11, num: true, money: true },
          { key: 'deductions', label: 'Kesinti (TL)', width: 11, num: true, money: true }, { key: 'advance', label: 'Avans (TL)', width: 11, num: true, money: true },
          { key: 'net', label: 'Net Hak Ediş (TL)', width: 14, num: true, money: true }, { key: 'status', label: 'Durum', width: 8 }
        ],
        rows,
        summary: [['Dönem', period], ['Toplam net hak ediş (TL)', tl(rows.reduce((s, r) => s + r.net, 0)).toLocaleString('tr-TR')],
          ['Not', 'Brüt tutarlar; SGK/vergi kesintileri dahil değildir.']]
      };
    }
  },
  faults: {
    title: 'Arıza ve Bakım Raporu',
    build(from, to) {
      const rows = db.get().prepare(`SELECT f.*, u.name, u.staff_no, v.code vehicle_code FROM faults f JOIN users u ON u.id = f.user_id
        LEFT JOIN vehicles v ON v.id = f.vehicle_id WHERE f.created_at BETWEEN ? AND ? ORDER BY f.created_at DESC`)
        .all(zonedToUtc(from).toISOString(), zonedToUtc(to, '23:59').toISOString());
      return {
        columns: [
          { key: 'id', label: 'No', width: 6, num: true }, { key: 'created_at', label: 'Bildirim', width: 16, map: fmtDT },
          { key: 'vehicle_code', label: 'Araç', width: 8 }, { key: 'category', label: 'Kategori', width: 10, map: c => FAULT_CAT[c] },
          { key: 'severity', label: 'Önem', width: 8, map: s => SEV[s] }, { key: 'description', label: 'Açıklama', width: 34 },
          { key: 'name', label: 'Bildiren', width: 18 }, { key: 'status', label: 'Durum', width: 9, map: s => FST[s] },
          { key: 'resolved_at', label: 'Çözüm', width: 16, map: fmtDT }
        ],
        rows,
        summary: [['Toplam', rows.length], ['Açık', rows.filter(r => r.status === 'open').length],
          ['İşlemde', rows.filter(r => r.status === 'in_progress').length], ['Çözüldü', rows.filter(r => r.status === 'resolved').length]]
      };
    }
  },
  leaves: {
    title: 'İzin Raporu',
    build(from, to) {
      const rows = db.get().prepare(`SELECT l.*, u.name, u.staff_no FROM leave_requests l JOIN users u ON u.id = l.user_id
        WHERE l.start_date <= ? AND l.end_date >= ? ORDER BY l.start_date`).all(to, from);
      return {
        columns: [
          { key: 'staff_no', label: 'Sicil', width: 8 }, { key: 'name', label: 'Personel', width: 20 }, { key: 'type', label: 'Tür', width: 10, map: t => LEAVE[t] },
          { key: 'start_date', label: 'Başlangıç', width: 11, map: fmtD }, { key: 'end_date', label: 'Bitiş', width: 11, map: fmtD },
          { key: 'reason', label: 'Gerekçe', width: 30 }, { key: 'status', label: 'Durum', width: 11, map: s => LST[s] }
        ],
        rows, summary: [['Toplam talep', rows.length], ['Onaylı', rows.filter(r => r.status === 'approved').length]]
      };
    }
  },
  compliance: {
    title: 'Sefer Tarifesi Uyum Raporu',
    build(from, to) {
      const rows = field.compliance(from, to).filter(r => r.status !== 'upcoming');
      const sm = field.complianceSummary(rows);
      const pctv = v => (v == null ? '—' : v);
      const src = s => ({ gps: 'GPS', simulation: 'Simülasyon', mixed: 'Karışık', none: '—' }[s] || '—');
      return {
        columns: [
          { key: 'date', label: 'Tarih', width: 11, map: fmtD }, { key: 'vehicle_code', label: 'Ekran', width: 9 },
          { key: 'start_time', label: 'Sefer', width: 11, map: (v, r) => `${r.start_time}–${r.end_time}` }, { key: 'route_name', label: 'Güzergâh', width: 22, map: v => v || '—' },
          { key: 'staff', label: 'Personel', width: 20, map: v => v || '—' }, { key: 'coverage_pct', label: 'Mesai %', width: 8, num: true, map: pctv },
          { key: 'route_pct', label: 'Güzergâh %', width: 9, num: true, map: pctv }, { key: 'screen_pct', label: 'Yayın %', width: 8, num: true, map: pctv },
          { key: 'downtime_min', label: 'Kesinti dk', width: 9, num: true }, { key: 'start_delay_min', label: 'Geç başl. dk', width: 9, num: true, map: pctv },
          { key: 'status', label: 'Sonuç', width: 13, map: s => field.COMPLIANCE[s] || s }, { key: 'data_source', label: 'Konum', width: 9, map: src }
        ],
        rows,
        summary: [['Değerlendirilen sefer', sm.evaluated], ['Uyumlu', sm.by_status.ok || 0], ['Kısmi', sm.by_status.partial || 0],
          ['Gerçekleşmedi', sm.by_status.missed || 0], ['Aksaklık (mazeretli)', sm.by_status.excused || 0], ['Toplam kesinti (dk)', sm.downtime_min],
          ['Not', 'Simülasyon konumları ayrı işaretlenir; gerçek GPS ile karıştırılmaz.']]
      };
    }
  },
  incidents: {
    title: 'Aksaklık ve Yayın Kesintisi Raporu',
    build(from, to) {
      const rows = field.listIncidents({ from, to, limit: 5000 });
      return {
        columns: [
          { key: 'id', label: 'No', width: 6, num: true }, { key: 'started_at', label: 'Başlangıç', width: 16, map: fmtDT },
          { key: 'ended_at', label: 'Bitiş', width: 16, map: v => v ? fmtDT(v) : 'Devam ediyor' }, { key: 'duration_min', label: 'Süre (dk)', width: 9, num: true },
          { key: 'vehicle_code', label: 'Ekran', width: 9, map: v => v || '—' }, { key: 'category_label', label: 'Tür', width: 20 },
          { key: 'affects_broadcast', label: 'Yayın', width: 8, map: v => v ? 'Durdu' : 'Etkilenmedi' }, { key: 'description', label: 'Açıklama', width: 30 },
          { key: 'user_name', label: 'Bildiren', width: 16, map: (v, r) => v || r.created_by_name || '—' }, { key: 'resolution', label: 'Çözüm', width: 20, map: v => v || '' }
        ],
        rows,
        summary: [['Toplam aksaklık', rows.length], ['Açık', rows.filter(r => r.status === 'open').length],
          ['Yayın kesintisi (dk)', rows.filter(r => r.affects_broadcast).reduce((a, r) => a + r.duration_min, 0)]]
      };
    }
  },
  checks: {
    title: 'Ekran Kontrol Raporu',
    build(from, to) {
      const rows = field.listChecks({ from, to, limit: 5000 });
      const label = Object.fromEntries(field.CHECK_ITEMS.map(i => [i.key, i.label]));
      const KIND = { shift_start: 'Mesai başı', periodic: 'Ara kontrol', shift_end: 'Mesai sonu' };
      return {
        columns: [
          { key: 'created_at', label: 'Zaman', width: 16, map: fmtDT }, { key: 'vehicle_code', label: 'Ekran', width: 9, map: v => v || '—' },
          { key: 'user_name', label: 'Personel', width: 18 }, { key: 'kind', label: 'Tür', width: 11, map: k => KIND[k] || k },
          { key: 'failed_count', label: 'Sorunlu', width: 8, num: true },
          { key: 'items', label: 'Sorunlu maddeler', width: 40, map: it => Object.entries(it || {}).filter(([, v]) => v === 'fail').map(([k]) => label[k] || k).join('; ') || '—' },
          { key: 'battery_pct', label: 'Batarya %', width: 9, num: true, map: v => v ?? '—' }, { key: 'fault_id', label: 'Arıza no', width: 8, map: v => v ? '#' + v : '' },
          { key: 'note', label: 'Not', width: 24, map: v => v || '' }
        ],
        rows,
        summary: [['Kontrol sayısı', rows.length], ['Sorunlu kontrol', rows.filter(r => r.failed_count > 0).length]]
      };
    }
  },
  audit: {
    title: 'İşlem Geçmişi ve Denetim Kayıtları',
    build(from, to) {
      const rows = db.get().prepare(`SELECT a.*, u.name, u.staff_no FROM audit_log a LEFT JOIN users u ON u.id = a.user_id
        WHERE a.created_at BETWEEN ? AND ? ORDER BY a.created_at DESC LIMIT 5000`).all(zonedToUtc(from).toISOString(), zonedToUtc(to, '23:59').toISOString());
      return {
        columns: [
          { key: 'created_at', label: 'Zaman', width: 16, map: fmtDT }, { key: 'name', label: 'Kullanıcı', width: 18, map: v => v || 'Sistem' },
          { key: 'action', label: 'İşlem', width: 20 }, { key: 'entity', label: 'Kayıt', width: 12 }, { key: 'entity_id', label: 'ID', width: 6 },
          { key: 'detail', label: 'Ayrıntı', width: 40 }, { key: 'ip', label: 'IP', width: 14 }
        ],
        rows, summary: [['Kayıt sayısı', rows.length]]
      };
    }
  }
};

function build(type, from, to) {
  const def = REPORTS[type];
  if (!def) throw Object.assign(new Error('Bilinmeyen rapor türü.'), { status: 400 });
  const out = def.build(from, to);
  return { type, title: def.title, from, to, generated_at: new Date().toISOString(), ...out };
}

function cellValue(col, row) {
  const v = row[col.key];
  return col.map ? col.map(v, row) : (v ?? '');
}

async function toXlsx(rep) {
  const wb = new ExcelJS.Workbook();
  wb.creator = 'PiXeL FIELD';
  wb.created = new Date();
  const ws = wb.addWorksheet(rep.title.slice(0, 31), { views: [{ state: 'frozen', ySplit: 4 }] });
  ws.mergeCells(1, 1, 1, rep.columns.length);
  ws.getCell(1, 1).value = `PiXeL FIELD — ${rep.title}`;
  ws.getCell(1, 1).font = { bold: true, size: 14, color: { argb: 'FF168BFF' } };
  ws.mergeCells(2, 1, 2, rep.columns.length);
  ws.getCell(2, 1).value = `Dönem: ${fmtD(rep.from)} – ${fmtD(rep.to)} · Oluşturma: ${fmtDT(rep.generated_at)} (Europe/Istanbul)`;
  ws.getCell(2, 1).font = { size: 9, color: { argb: 'FF666666' } };
  const header = ws.getRow(4);
  rep.columns.forEach((c, i) => {
    header.getCell(i + 1).value = c.label;
    ws.getColumn(i + 1).width = c.width + 2;
  });
  header.font = { bold: true, color: { argb: 'FFFFFFFF' } };
  header.eachCell(cell => { cell.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: 'FF0A0A0A' } }; });
  rep.rows.forEach(r => {
    const row = ws.addRow(rep.columns.map(c => cellValue(c, r)));
    rep.columns.forEach((c, i) => { if (c.money) row.getCell(i + 1).numFmt = '#,##0.00'; });
  });
  ws.autoFilter = { from: { row: 4, column: 1 }, to: { row: 4, column: rep.columns.length } };
  if (rep.summary?.length) {
    ws.addRow([]);
    for (const [k, v] of rep.summary) { const r = ws.addRow([k, v]); r.getCell(1).font = { bold: true }; }
  }
  return Buffer.from(await wb.xlsx.writeBuffer());
}

function toPdf(rep) {
  return new Promise((resolve, reject) => {
    const doc = new PDFDocument({ size: 'A4', layout: 'landscape', margin: 32, bufferPages: true, info: { Title: rep.title, Author: 'PiXeL FIELD' } });
    const chunks = [];
    doc.on('data', c => chunks.push(c));
    doc.on('end', () => resolve(Buffer.concat(chunks)));
    doc.on('error', reject);
    doc.registerFont('R', path.join(FONT_DIR, 'DejaVuSans.ttf'));
    doc.registerFont('B', path.join(FONT_DIR, 'DejaVuSans-Bold.ttf'));
    const W = doc.page.width - 64;
    const totalW = rep.columns.reduce((s, c) => s + c.width, 0);
    const colW = rep.columns.map(c => c.width / totalW * W);
    const head = () => {
      doc.rect(0, 0, doc.page.width, 6).fill(BLUE);
      doc.fillColor('#000').font('B').fontSize(15).text('PiXeL', 32, 22, { continued: true }).fillColor(BLUE).text(' FIELD', { continued: false });
      doc.fillColor('#000').font('B').fontSize(12).text(rep.title, 32, 44);
      doc.font('R').fontSize(8).fillColor('#555').text(`Dönem: ${fmtD(rep.from)} – ${fmtD(rep.to)}   ·   Oluşturma: ${fmtDT(rep.generated_at)} (Europe/Istanbul)`, 32, 62);
      return 82;
    };
    const tableHeader = y => {
      doc.rect(32, y, W, 16).fill('#0A0A0A');
      let x = 32;
      doc.font('B').fontSize(7).fillColor('#fff');
      rep.columns.forEach((c, i) => { doc.text(c.label, x + 3, y + 4, { width: colW[i] - 6, ellipsis: true, lineBreak: false }); x += colW[i]; });
      return y + 16;
    };
    let y = tableHeader(head());
    doc.font('R').fontSize(7);
    rep.rows.forEach((r, idx) => {
      const vals = rep.columns.map(c => {
        const v = cellValue(c, r);
        return c.money && typeof v === 'number' ? v.toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : String(v);
      });
      const h = Math.max(14, ...vals.map((v, i) => doc.heightOfString(v, { width: colW[i] - 6 }) + 6));
      if (y + h > doc.page.height - 40) { doc.addPage(); y = tableHeader(head()); doc.font('R').fontSize(7); }
      if (idx % 2) doc.rect(32, y, W, h).fill('#F2F6FB');
      let x = 32;
      doc.fillColor('#111');
      vals.forEach((v, i) => { doc.text(v, x + 3, y + 3, { width: colW[i] - 6, align: rep.columns[i].num ? 'right' : 'left' }); x += colW[i]; });
      y += h;
    });
    if (!rep.rows.length) { doc.fillColor('#555').text('Bu dönem için kayıt yok.', 32, y + 8); y += 24; }
    if (rep.summary?.length) {
      y += 12;
      if (y + rep.summary.length * 12 > doc.page.height - 40) { doc.addPage(); y = head(); }
      for (const [k, v] of rep.summary) { doc.font('B').fillColor('#000').text(`${k}: `, 32, y, { continued: true }).font('R').text(String(v)); y += 12; }
    }
    const range = doc.bufferedPageRange();
    for (let i = range.start; i < range.start + range.count; i++) {
      doc.switchToPage(i);
      doc.page.margins.bottom = 0;
      doc.font('R').fontSize(7).fillColor('#888').text(`PiXeL FIELD · Görünürlük Gelecektir. · Sayfa ${i + 1}/${range.count} · Gizli — KVKK kapsamında kişisel veri içerir`,
        32, doc.page.height - 24, { width: W, align: 'center', lineBreak: false });
    }
    doc.end();
  });
}

module.exports = { build, toXlsx, toPdf, REPORTS, fmtDT };
