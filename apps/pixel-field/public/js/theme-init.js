// Tema, ilk boyamadan önce uygulanır (yanıp sönmeyi önler).
(function () {
  var t = localStorage.getItem('pxf-theme');
  if (!t) t = window.matchMedia && matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', t);
})();
