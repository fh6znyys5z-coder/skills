'use strict';
// Lucide (ISC lisansı) ikonlarından yalnızca kullanılanlarla tek bir SVG sprite üretir.
const fs = require('node:fs');
const path = require('node:path');

const ICONS = `clipboard-check octagon-alert calendar-range cloud-rain shield-alert construction car-front zap heart-pulse badge-check circle-alert image file-up palette type traffic-cone list-todo circle-dot sparkles house list-checks map clock coffee play square circle-stop battery-charging triangle-alert camera wallet
calendar-days megaphone message-circle siren wifi-off wifi bell user log-out sun moon plus check x chevron-right chevron-left
users bike footprints route radar file-spreadsheet file-text shield settings database download upload refresh-cw activity
gauge wrench clipboard-list navigation map-pin send history key-round trash-2 pencil eye monitor cpu filter search lock
circle-check circle-x hourglass timer layout-dashboard calendar-clock trending-up banknote scroll-text ellipsis menu
battery-low battery-full plane info cloud-off`.split(/\s+/).filter(Boolean);

let cache = null;
function sprite() {
  if (cache) return cache;
  const dir = path.join(path.dirname(require.resolve('lucide-static/package.json')), 'icons');
  const symbols = ICONS.map(name => {
    const svg = fs.readFileSync(path.join(dir, `${name}.svg`), 'utf8');
    const inner = svg.replace(/^[\s\S]*?<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '').trim();
    return `<symbol id="i-${name}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${inner}</symbol>`;
  });
  cache = `<svg xmlns="http://www.w3.org/2000/svg"><!-- Lucide icons, ISC license -->${symbols.join('')}</svg>`;
  return cache;
}
module.exports = { sprite, ICONS };
