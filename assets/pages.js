// Galeri proyek + pencatatan klik CTA untuk halaman kota & layanan.
(function () {
  function track(name, params) {
    if (typeof window.gtag === 'function') window.gtag('event', name, params || {});
    if (typeof window.fbq === 'function') window.fbq('track', 'Contact', params || {});
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-cta]');
    if (a) track(a.getAttribute('data-cta') === 'telepon' ? 'klik_telepon' : 'klik_konsultasi', { lokasi: a.getAttribute('data-cta'), halaman: location.pathname });
  }, true);

  var lb = document.getElementById('lb');
  if (!lb) return;
  var img = document.getElementById('lb-img'), cnt = document.getElementById('lb-count');
  var ttl = document.getElementById('lb-title'), meta = document.getElementById('lb-meta');
  var photos = [], alts = [], idx = 0, last = null;
  function show(n) {
    idx = (n + photos.length) % photos.length;
    img.src = '/' + photos[idx]; img.alt = alts[idx] || '';
    cnt.textContent = (idx + 1) + ' / ' + photos.length;
    var pre = new Image(); pre.src = '/' + photos[(idx + 1) % photos.length];
  }
  function open(btn) {
    photos = JSON.parse(btn.getAttribute('data-photos'));
    alts = JSON.parse(btn.getAttribute('data-alts'));
    ttl.textContent = btn.getAttribute('data-title');
    meta.textContent = btn.getAttribute('data-meta');
    last = btn; lb.hidden = false; document.body.classList.add('lb-lock');
    show(0); document.getElementById('lb-close').focus();
    track('buka_galeri', { proyek: ttl.textContent });
  }
  function close() { lb.hidden = true; document.body.classList.remove('lb-lock'); img.removeAttribute('src'); if (last) last.focus(); }
  document.querySelectorAll('.pj').forEach(function (b) { b.addEventListener('click', function () { open(b); }); });
  document.getElementById('lb-close').addEventListener('click', close);
  document.getElementById('lb-prev').addEventListener('click', function () { show(idx - 1); });
  document.getElementById('lb-next').addEventListener('click', function () { show(idx + 1); });
  document.addEventListener('keydown', function (e) {
    if (lb.hidden) return;
    if (e.key === 'Escape') close(); else if (e.key === 'ArrowLeft') show(idx - 1); else if (e.key === 'ArrowRight') show(idx + 1);
  });
  var sx = null, sy = null, st = document.getElementById('lb-stage');
  st.addEventListener('click', function (e) { if (e.target === st) close(); });
  st.addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; sy = e.touches[0].clientY; }, { passive: true });
  st.addEventListener('touchend', function (e) {
    if (sx === null) return;
    var dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy;
    if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) show(idx + (dx < 0 ? 1 : -1));
    else if (dy > 90) close();
    sx = sy = null;
  });
})();
