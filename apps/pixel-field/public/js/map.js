// Leaflet harita yardımcıları. Altlık: OpenStreetMap (internet gerektirir).
// Üretimde ticari bir harita sağlayıcısı (ör. kendi tile sunucusu / Mapbox / HERE) önerilir.
import { esc, icon } from './core.js';

const KAYSERI = [38.7205, 35.4877];
export const STATUS_COLOR = { active: '#22C55E', on_task: '#168BFF', on_break: '#F59E0B', no_signal: '#EF4444', off_duty: '#8A94A6' };

export function createMap(el, { center = KAYSERI, zoom = 13 } = {}) {
  if (!window.L) { el.innerHTML = '<div class="empty">Harita kütüphanesi yüklenemedi.</div>'; return null; }
  const map = L.map(el, { zoomControl: true, attributionControl: true, zoomAnimation: false, fadeAnimation: false, markerZoomAnimation: false }).setView(center, zoom);
  let alive = true;
  map.on('unload', () => { alive = false; });
  const tiles = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19, attribution: '&copy; OpenStreetMap katkıda bulunanlar'
  }).addTo(map);
  let warned = false;
  tiles.on('tileerror', () => {
    if (warned) return; warned = true;
    const n = L.control({ position: 'bottomleft' });
    n.onAdd = () => { const d = L.DomUtil.create('div', 'badge amber'); d.textContent = 'Harita altlığı yüklenemedi (internet yok) — konumlar yine gösterilir'; return d; };
    n.addTo(map);
  });
  setTimeout(() => { if (alive) map.invalidateSize(); }, 50);
  return map;
}

export function zoneLayer(zones) {
  return L.layerGroup(zones.map(z => L.circle([z.lat, z.lng], {
    radius: z.radius_m, color: z.color || '#168BFF', weight: 1.5, fillOpacity: 0.06, dashArray: '4 4'
  }).bindTooltip(esc(z.name))));
}

export function routeLayer(points, color = '#168BFF') {
  const g = L.layerGroup();
  L.polyline(points, { color, weight: 5, opacity: 0.85 }).addTo(g);
  L.circleMarker(points[0], { radius: 7, color: '#fff', weight: 2, fillColor: '#22C55E', fillOpacity: 1 }).bindTooltip('Başlangıç').addTo(g);
  L.circleMarker(points[points.length - 1], { radius: 7, color: '#fff', weight: 2, fillColor: '#EF4444', fillOpacity: 1 }).bindTooltip('Bitiş').addTo(g);
  return g;
}

export function personMarker(latlng, { status = 'active', unit = 'walk', sos = false, label = '' } = {}) {
  const html = `<div class="marker ${sos ? 'sos' : ''}" style="--c:${STATUS_COLOR[status] || '#168BFF'}" title="${esc(label)}">${icon(unit === 'moto' ? 'bike' : 'footprints')}</div>`;
  return L.marker(latlng, { icon: L.divIcon({ html, className: '', iconSize: [34, 34], iconAnchor: [17, 17] }), keyboard: true, title: label, alt: label });
}

export function meMarker(latlng) {
  return L.circleMarker(latlng, { radius: 9, color: '#fff', weight: 3, fillColor: '#168BFF', fillOpacity: 1 });
}
