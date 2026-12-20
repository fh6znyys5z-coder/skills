// PiXeL Ad sanal ofis istemcisi. Dış kitaplık yok. Sunucudan gelen tüm metinler textContent ile
// yazılır; SVG sahnesi yalnızca doğrulanmış renk ve sayılardan üretilir.
"use strict";

const YOKLAMA_MS = 2000;
const DURUM_ADI = { bosta: "Boşta", calisiyor: "Çalışıyor", bitti: "Bitti", hata: "Hata" };
const OLAY_FIIL = { basla: "işe başladı", bitir: "bitirdi", hata: "hata verdi" };
const SACLAR = ["#2B1B12", "#5A3825", "#C98B3E", "#151515", "#7A2E1E", "#3B2F2A", "#D9C27A"];
const TENLER = ["#F1C7A5", "#D9A07A", "#B97A56", "#8D5A3B", "#F5D6BC", "#C68A62", "#E8B48F"];

const $ = (s) => document.querySelector(s);
const odalarEl = $("#odalar");
const odaKayit = new Map(); // ajan adı → { el, anahtar }
let sonVeri = null;
let acikAyrinti = null;
let ayrintiImza = "";

function el(etiket, ozellik = {}, ...cocuklar) {
  const e = document.createElement(etiket);
  for (const [k, v] of Object.entries(ozellik)) {
    if (k === "class") e.className = v;
    else if (k === "text") e.textContent = v;
    else if (k === "style") e.setAttribute("style", v);
    else e.setAttribute(k, v);
  }
  for (const c of cocuklar) if (c) e.append(c);
  return e;
}

function guvenliRenk(r) { return /^#[0-9a-fA-F]{6}$/.test(r || "") ? r : "#1F7BFF"; }

function karma(metin) {
  let h = 0;
  for (const ch of metin) h = (h * 31 + ch.codePointAt(0)) >>> 0;
  return h;
}

function goreliZaman(iso) {
  if (!iso) return "";
  const sn = Math.max(0, (Date.now() - new Date(iso).getTime()) / 1000);
  if (sn < 45) return "az önce";
  if (sn < 3600) return `${Math.round(sn / 60)} dk önce`;
  if (sn < 86400) return `${Math.round(sn / 3600)} sa önce`;
  return `${Math.round(sn / 86400)} gün önce`;
}

function sure(iso) {
  const sn = Math.max(0, (Date.now() - new Date(iso).getTime()) / 1000);
  if (sn < 60) return `${Math.floor(sn)} sn`;
  if (sn < 3600) return `${Math.floor(sn / 60)} dk ${Math.floor(sn % 60)} sn`;
  return `${Math.floor(sn / 3600)} sa ${Math.floor((sn % 3600) / 60)} dk`;
}

function saat(iso) {
  if (!iso) return "";
  return new Date(iso).toLocaleTimeString("tr-TR", { hour: "2-digit", minute: "2-digit" });
}

// ---------- Piksel sahne ----------
function sahneSVG(ajan, genis) {
  const W = genis ? 128 : 64, H = 48;
  const renk = guvenliRenk(ajan.renk);
  const h = karma(ajan.ad);
  const sac = SACLAR[h % SACLAR.length], ten = TENLER[(h >>> 3) % TENLER.length];
  const id = "z" + h.toString(36);
  const p = [];
  const r = (x, y, w, hh, f, c = "") => p.push(`<rect x="${x}" y="${y}" width="${w}" height="${hh}" fill="${f}"${c ? ` class="${c}"` : ""}/>`);

  p.push(`<defs><pattern id="${id}" width="8" height="8" patternUnits="userSpaceOnUse">` +
    `<rect width="8" height="8" fill="#121726"/><rect width="4" height="4" fill="#0F1320"/>` +
    `<rect x="4" y="4" width="4" height="4" fill="#0F1320"/></pattern></defs>`);
  // duvar, süpürgelik, zemin
  r(0, 0, W, 26, "#171C2D");
  r(0, 0, W, 2, "#1D2338");
  r(0, 24, W, 2, renk);
  p.push(`<rect x="0" y="26" width="${W}" height="${H - 26}" fill="url(#${id})"/>`);
  // pencere (gece şehir manzarası)
  const px = genis ? 96 : 46, pw = genis ? 26 : 14;
  r(px - 1, 3, pw + 2, 15, "#2A3150");
  r(px, 4, pw, 13, "#0A1630");
  for (let i = 0; i < pw; i += 3) r(px + i, 10 + ((h >>> i) % 4), 2, 7 - ((h >>> i) % 4), "#111F3F");
  for (let i = 1; i < pw - 1; i += 4) r(px + i, 12 + ((h >>> (i + 2)) % 3), 1, 1, "#F5D76E");
  r(px + Math.floor(pw / 2), 4, 1, 13, "#2A3150");
  // afiş
  r(5, 5, 11, 13, "#0D1120");
  r(6, 6, 9, 11, renk);
  r(7, 8, 7, 1, "#FFFFFF");
  r(7, 10, 5, 1, "rgba(255,255,255,.6)");
  r(7, 14, 3, 2, "#06070C");
  // saksı bitkisi
  r(3, 36, 6, 6, "#7A4B2A"); r(4, 42, 4, 2, "#5C3820");
  r(4, 30, 2, 6, "#2FBF71"); r(6, 28, 2, 8, "#27A862"); r(2, 32, 2, 4, "#27A862"); r(8, 31, 2, 4, "#2FBF71");

  if (genis) {
    // kitaplık ve koltuk (müdür odası)
    r(70, 6, 18, 20, "#3A2A1E"); r(71, 7, 16, 18, "#2A1E15");
    [[71, 8], [71, 14], [71, 20]].forEach(([x, y], i) => {
      ["#EC4899", "#22D3EE", "#F59E0B", "#8B5CF6", "#2FBF71"].forEach((c, j) => r(x + 1 + j * 3, y + (j % 2), 2, 5 - (j % 2), c));
      r(x, y + 5, 16, 1, "#3A2A1E");
    });
    r(94, 33, 28, 8, "#3B2F5C"); r(94, 29, 28, 5, "#4A3B73"); r(92, 30, 3, 11, "#4A3B73"); r(121, 30, 3, 11, "#4A3B73");
    r(98, 41, 2, 3, "#222"); r(116, 41, 2, 3, "#222");
    r(60, 34, 10, 2, "#6B4F3A"); r(64, 36, 2, 6, "#4A3627"); // sehpa
    r(62, 32, 2, 2, "#F4F6FB");
  }

  const cx = 24; // karakter sol kenarı
  // karakter
  r(cx + 1, 12, 10, 3, sac);
  r(cx, 14, 12, 2, sac);
  r(cx + 1, 15, 10, 7, ten);
  r(cx, 16, 1, 3, sac); r(cx + 11, 16, 1, 3, sac);
  r(cx + 3, 18, 2, 1, "#1B1B1B"); r(cx + 7, 18, 2, 1, "#1B1B1B");
  r(cx + 4, 20, 4, 1, "#B5654A");
  r(cx + 4, 22, 4, 1, ten);
  r(cx - 1, 23, 14, 8, renk);
  r(cx + 4, 23, 4, 2, "#F4F6FB");
  // sandalye arkalığı
  r(cx - 3, 20, 2, 12, "#2B3350"); r(cx + 13, 20, 2, 12, "#2B3350");
  // masa
  r(14, 30, 36, 3, "#8A6446");
  r(14, 33, 36, 7, "#5C4230");
  r(16, 40, 2, 5, "#3E2C20"); r(46, 40, 2, 5, "#3E2C20");
  r(30, 35, 4, 1, "#3E2C20");
  // eller
  r(cx + 1, 29, 3, 2, ten, "el-sol");
  r(cx + 8, 29, 3, 2, ten, "el-sag");
  // monitör
  const mx = 37;
  r(mx, 19, 12, 9, "#2A3150");
  const ekran = ajan.durum === "calisiyor" ? "#06142B" : ajan.durum === "bitti" ? "#0B2A1C" : ajan.durum === "hata" ? "#2B0B12" : "#05070D";
  r(mx + 1, 20, 10, 7, ekran);
  if (ajan.durum === "calisiyor") {
    p.push(`<g>`);
    r(mx + 2, 21, 7, 1, "#22D3EE", "ekran-satir");
    r(mx + 2, 23, 5, 1, renk, "ekran-satir");
    r(mx + 2, 25, 6, 1, "#8B5CF6", "ekran-satir");
    p.push(`</g>`);
  } else if (ajan.durum === "bitti") {
    r(mx + 4, 24, 1, 1, "#2FBF71"); r(mx + 5, 25, 1, 1, "#2FBF71"); r(mx + 6, 24, 1, 1, "#2FBF71"); r(mx + 7, 23, 1, 1, "#2FBF71"); r(mx + 8, 22, 1, 1, "#2FBF71");
  } else if (ajan.durum === "hata") {
    r(mx + 5, 21, 2, 3, "#F43F5E"); r(mx + 5, 25, 2, 1, "#F43F5E");
  }
  r(mx + 5, 28, 2, 2, "#2A3150");
  // kupa ve buhar
  r(17, 27, 4, 3, "#F4F6FB"); r(21, 28, 1, 1, "#F4F6FB"); r(18, 27, 2, 1, "#6B3E26");
  if (ajan.durum !== "calisiyor") {
    p.push(`<g class="buhar">`); r(18, 24, 1, 2, "rgba(255,255,255,.35)"); r(19, 22, 1, 2, "rgba(255,255,255,.25)"); p.push(`</g>`);
  }
  // konuşma balonu
  const bx = cx + 12, by = 4;
  const balon = (icerik) => {
    p.push(`<g class="balon">`);
    r(bx, by, 11, 7, "#F4F6FB"); r(bx + 1, by - 1, 9, 1, "#F4F6FB"); r(bx + 1, by + 7, 9, 1, "#F4F6FB");
    r(bx - 1, by + 7, 2, 2, "#F4F6FB");
    icerik();
    p.push(`</g>`);
  };
  if (ajan.durum === "calisiyor") {
    balon(() => { r(bx + 2, by + 3, 2, 2, "#1F7BFF"); r(bx + 5, by + 3, 2, 2, "#22D3EE"); r(bx + 8, by + 3, 1, 2, "#8B5CF6"); });
  } else if (ajan.durum === "bitti") {
    balon(() => { r(bx + 2, by + 3, 2, 2, "#2FBF71"); r(bx + 4, by + 5, 2, 1, "#2FBF71"); r(bx + 5, by + 4, 2, 1, "#2FBF71"); r(bx + 7, by + 2, 2, 2, "#2FBF71"); r(bx + 6, by + 3, 1, 1, "#2FBF71"); });
  } else if (ajan.durum === "hata") {
    balon(() => { r(bx + 5, by + 1, 2, 4, "#F43F5E"); r(bx + 5, by + 6, 2, 1, "#F43F5E"); });
  } else {
    p.push(`<g class="zz"><text x="${bx + 1}" y="${by + 6}" font-family="monospace" font-size="6" font-weight="700" fill="#9AA4BD">z</text>` +
      `<text x="${bx + 5}" y="${by + 3}" font-family="monospace" font-size="5" font-weight="700" fill="#6B7590">z</text></g>`);
  }
  return `<svg class="sahne" viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">${p.join("")}</svg>`;
}

// ---------- Oda kartları ----------
function rozet(durum) {
  return el("span", { class: `rozet ${durum}`, text: DURUM_ADI[durum] || durum });
}

function gorevMetni(ajan) {
  const g = ajan.son_gorev;
  if (!g) return { text: "Henüz görev almadı", bos: true };
  const onek = ajan.durum === "calisiyor" ? "" : "Son görev: ";
  const ek = ajan.paralel > 1 ? ` (+${ajan.paralel - 1} paralel)` : "";
  return { text: onek + (g.gorev || "Adsız görev") + ek, bos: false };
}

function zamanMetni(ajan) {
  const g = ajan.son_gorev;
  if (!g) return "";
  if (ajan.durum === "calisiyor") return `⏱ ${sure(g.baslangic)}`;
  return goreliZaman(g.bitis || g.baslangic);
}

function odaAnahtari(a) {
  const g = a.son_gorev || {};
  return [a.durum, a.paralel, g.id, g.gorev, g.baslangic, g.bitis, g.proje].join("|");
}

function odaOlustur(ajan) {
  const mudur = ajan.ad === "ajans-muduru";
  const kart = el("button", { class: `oda ${ajan.durum}${mudur ? " mudur" : ""}`, type: "button",
    style: `--renk:${guvenliRenk(ajan.renk)}`, "aria-label": `${ajan.baslik} odası: ${DURUM_ADI[ajan.durum]}` });
  kart.innerHTML = sahneSVG(ajan, mudur);
  kart.append(el("span", { class: "kapi-tabelasi", text: `${ajan.simge} ${ajan.ad}` }));
  const gm = gorevMetni(ajan);
  const g = ajan.son_gorev;
  kart.append(el("div", { class: "bilgi" },
    el("div", { class: "bilgi-ust" },
      el("div", {}, el("div", { class: "ad", text: ajan.baslik }), el("div", { class: "rol", text: ajan.rol })),
      rozet(ajan.durum)),
    el("div", { class: `gorev${gm.bos ? " bos" : ""}`, text: gm.text, title: gm.text }),
    el("div", { class: "alt-satir" },
      el("span", { class: "proje", text: g && g.proje ? `📁 ${g.proje}` : `✓ ${ajan.tamamlanan} iş` }),
      el("span", { class: "zaman", text: zamanMetni(ajan) }))));
  kart.addEventListener("click", () => ayrintiAc(ajan.ad));
  return kart;
}

function odalariCiz(ajanlar) {
  const gorulen = new Set();
  ajanlar.forEach((ajan, i) => {
    gorulen.add(ajan.ad);
    const anahtar = odaAnahtari(ajan);
    let kayit = odaKayit.get(ajan.ad);
    if (!kayit || kayit.anahtar !== anahtar) {
      const yeni = odaOlustur(ajan);
      if (kayit) kayit.el.replaceWith(yeni);
      kayit = { el: yeni, anahtar };
      odaKayit.set(ajan.ad, kayit);
    } else {
      kayit.el.querySelector(".zaman").textContent = zamanMetni(ajan);
    }
    if (odalarEl.children[i] !== kayit.el) odalarEl.insertBefore(kayit.el, odalarEl.children[i] || null);
  });
  for (const [ad, kayit] of odaKayit) {
    if (!gorulen.has(ad)) { kayit.el.remove(); odaKayit.delete(ad); }
  }
}

function sayaclariCiz(veri) {
  const kutu = $("#sayaclar");
  kutu.replaceChildren(
    el("span", { class: "sayac" }, el("b", { text: String(veri.ajanlar.length) }), document.createTextNode(" oda")),
    ...["calisiyor", "bitti", "bosta", "hata"].filter((d) => d !== "hata" || veri.sayac.hata)
      .map((d) => el("span", { class: "sayac" }, rozet(d), el("b", { text: String(veri.sayac[d] || 0) }))));
}

function akisiCiz(veri) {
  const ol = $("#akis");
  const renk = Object.fromEntries(veri.ajanlar.map((a) => [a.ad, guvenliRenk(a.renk)]));
  const baslik = Object.fromEntries(veri.ajanlar.map((a) => [a.ad, a.baslik]));
  if (!veri.akis.length) {
    ol.replaceChildren(el("li", { class: "bos", text: "Henüz hareket yok." }));
    return;
  }
  ol.replaceChildren(...veri.akis.map((o) => el("li", { style: `--renk:${renk[o.ajan] || "#9AA4BD"}` },
    el("span", { class: "cizgi" }),
    el("div", {},
      el("div", { class: "zaman", text: `${saat(o.zaman)} · ${goreliZaman(o.zaman)}` }),
      el("div", {}, el("span", { class: "kim", text: baslik[o.ajan] || o.ajan }),
        document.createTextNode(` ${OLAY_FIIL[o.olay] || o.olay}`)),
      o.gorev ? el("div", { class: "rol", text: o.gorev }) : null))));
}

function uyariCiz(veri) {
  const kutu = $("#uyari");
  const parcalar = [];
  if (veri.demo) parcalar.push(el("div", { text: "Demo modu: olaylar örnek olarak üretiliyor." }));
  if (!veri.kayit_var) {
    parcalar.push(el("div", {}, document.createTextNode("Henüz ajan kaydı yok. Ajanlar çalıştıkça eklentinin hook'u şu dosyaya yazar: "),
      el("code", { text: `${veri.hafiza}/ofis/olaylar.jsonl` })));
  }
  if (veri.bilinmeyen_ajanlar.length) {
    parcalar.push(el("div", { text: `Kayıtta olup ajan klasöründe bulunmayanlar: ${veri.bilinmeyen_ajanlar.join(", ")}` }));
  }
  kutu.hidden = !parcalar.length;
  kutu.replaceChildren(...parcalar);
}

// ---------- Ayrıntı ----------
function ayrintiAc(ad) {
  acikAyrinti = ad;
  ayrintiImza = "";
  ayrintiCiz();
  const d = $("#ayrinti");
  if (!d.open) d.showModal();
}

function ayrintiCiz() {
  if (!acikAyrinti || !sonVeri) return;
  const ajan = sonVeri.ajanlar.find((a) => a.ad === acikAyrinti);
  if (!ajan) return;
  const imza = JSON.stringify(ajan);
  if (imza === ayrintiImza) return;
  ayrintiImza = imza;
  const kutu = $("#ayrinti-icerik");
  const sahne = el("div", { class: `oda ${ajan.durum}`, style: `--renk:${guvenliRenk(ajan.renk)};cursor:default;border:0;border-radius:0` });
  sahne.innerHTML = sahneSVG(ajan, true);
  const g = ajan.son_gorev;
  const govde = el("div", { class: "ayrinti-govde" },
    el("div", { class: "bilgi-ust" },
      el("div", {}, el("h3", { text: `${ajan.simge} ${ajan.baslik}` }), el("div", { class: "rol", text: `${ajan.rol} · ${ajan.ad}` })),
      rozet(ajan.durum)),
    el("p", { text: ajan.aciklama }),
    ajan.araclar.length ? el("div", { class: "etiketler" }, ...ajan.araclar.map((t) => el("span", { class: "etiket", text: t }))) : null,
    el("h4", { text: ajan.durum === "calisiyor" ? "Şu anki görev" : "Son görev" }),
    g ? el("div", {},
      el("p", { text: g.gorev || "Adsız görev" }),
      g.ayrinti ? el("p", { class: "rol", text: g.ayrinti }) : null,
      g.ozet ? el("p", { class: "rol", text: `Sonuç: ${g.ozet}` }) : null)
      : el("p", { class: "rol", text: "Bu ajan henüz görev almadı." }),
    el("h4", { text: `Geçmiş (${ajan.tamamlanan} tamamlanan)` }),
    ajan.gecmis.length
      ? el("ol", { class: "gecmis" }, ...ajan.gecmis.map((x) => el("li", {},
        el("div", { class: "ust-satir" }, el("strong", { text: x.gorev || "Adsız görev" }),
          rozet(x.durum === "zaman-asimi" ? "bosta" : x.durum)),
        el("div", { class: "meta", text: [saat(x.baslangic), x.bitis ? `→ ${saat(x.bitis)}` : "", x.proje ? `· ${x.proje}` : "", x.durum === "zaman-asimi" ? "· yanıt alınamadı" : ""].filter(Boolean).join(" ") }),
        x.ozet ? el("div", { class: "ozet", text: x.ozet }) : null)))
      : el("p", { class: "rol", text: "Kayıt yok." }));
  kutu.replaceChildren(sahne, govde);
}

$("#ayrinti").addEventListener("close", () => { acikAyrinti = null; });

// ---------- Yoklama ----------
async function yenile() {
  const b = $("#baglanti");
  try {
    const yanit = await fetch("/api/ofis", { cache: "no-store" });
    if (!yanit.ok) throw new Error(String(yanit.status));
    const veri = await yanit.json();
    sonVeri = veri;
    odalariCiz(veri.ajanlar);
    sayaclariCiz(veri);
    akisiCiz(veri);
    uyariCiz(veri);
    if (acikAyrinti) ayrintiCiz();
    b.className = "baglanti canli";
    $("#baglanti-metin").textContent = `Canlı · ${saat(veri.guncelleme)}`;
  } catch (e) {
    b.className = "baglanti kopuk";
    $("#baglanti-metin").textContent = "Sunucuya ulaşılamıyor";
  } finally {
    setTimeout(yenile, YOKLAMA_MS);
  }
}
yenile();
