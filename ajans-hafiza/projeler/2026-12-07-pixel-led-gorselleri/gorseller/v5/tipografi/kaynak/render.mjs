// PiXeL v5 tipografi — HTML → şeffaf PNG (Playwright, omitBackground) + sayfa içi öz-denetim.
// Kullanım: node render.mjs isler.json sonuc.json
//   isler.json: [{"html": "/abs/a.html", "png": "/abs/a.png", "w": 1080, "h": 1350}]
// Her sayfada window.qa() çağrılır; sonuç (öğe kutuları, taşma, font yüklü mü) sonuc.json'a yazılır.
import { readFileSync, writeFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { createRequire } from "node:module";

const require = createRequire("/opt/node22/lib/node_modules/");
const { chromium } = require("playwright");

const [, , islerYol, sonucYol] = process.argv;
const isler = JSON.parse(readFileSync(islerYol, "utf8"));
let tarayici;
try { tarayici = await chromium.launch(); }
catch { tarayici = await chromium.launch({ executablePath: "/opt/pw-browsers/chromium" }); }
const sonuc = {};
for (const is of isler) {
  const sayfa = await tarayici.newPage({ viewport: { width: is.w, height: is.h }, deviceScaleFactor: 1 });
  await sayfa.goto(pathToFileURL(is.html).href, { waitUntil: "networkidle" });
  await sayfa.evaluate(() => document.fonts.ready);
  sonuc[is.png] = await sayfa.evaluate(() => (window.qa ? window.qa() : {}));
  await sayfa.screenshot({ path: is.png, omitBackground: true, clip: { x: 0, y: 0, width: is.w, height: is.h } });
  await sayfa.close();
}
await tarayici.close();
writeFileSync(sonucYol, JSON.stringify(sonuc, null, 1));
