/* ==========================================================================
   Moona Architect — interaksi & animasi situs (Desember 2026)
   Dipakai beranda dan halaman SEO. Tanpa framework.
   Lenis (smooth scroll) hanya dimuat di komputer dengan mouse.
   ========================================================================== */
(function () {
  'use strict';

  var doc = document;
  var root = doc.documentElement;
  root.classList.add('js');
  window.MOONA = true;

  // ---------------------------------------------------------------- utilitas
  var $ = function (s, c) { return (c || doc).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); };
  var clamp = function (v, a, b) { return Math.min(b, Math.max(a, v)); };
  var mm = function (q) { return window.matchMedia(q); };
  var onMQ = function (q, fn) { if (q.addEventListener) q.addEventListener('change', fn); else if (q.addListener) q.addListener(fn); };
  var pad2 = function (n) { return (n < 10 ? '0' : '') + n; };
  var safe = function (name, fn) {
    try { return fn(); } catch (e) { if (window.console) console.warn('[moona] ' + name, e); }
  };

  var REDUCED = mm('(prefers-reduced-motion: reduce)').matches;
  var FINE = mm('(hover: hover) and (pointer: fine)').matches;
  var DESKTOP = mm('(min-width: 900px)');
  var HAS_IO = 'IntersectionObserver' in window;
  var VERSION = '20261214';

  var vw = window.innerWidth;
  var vh = window.innerHeight;
  var heroH = 0;
  var lenis = null;
  var setFilter = null;
  var closeLb = null;
  var lbOpen = false;
  var menuOpen = false;

  // Daftar fungsi yang dijalankan saat scroll (tasks), animasi kecil per frame (anims),
  // dan hitung ulang ukuran saat layar berubah (measures).
  var tasks = [];
  var anims = [];
  var measures = [];
  var dirty = true;
  var lastY = -1;
  var lastT = 0;
  var vel = 0;
  var scheduled = false;
  var loopRunning = false;

  function frame(t) {
    scheduled = false;
    t = t || performance.now();
    var y = window.scrollY || window.pageYOffset || 0;
    var dt = lastT ? clamp(t - lastT, 1, 100) : 16.7;
    lastT = t;
    var dy = lastY < 0 ? 0 : y - lastY;
    vel = (dy / dt) * 1000;
    if (dy !== 0 || dirty) {
      dirty = false;
      lastY = y;
      for (var i = 0; i < tasks.length; i++) tasks[i](y, dy);
    }
    var more = false;
    for (var j = 0; j < anims.length; j++) if (anims[j](t, dt)) more = true;
    if (more) request();
  }
  function request() {
    if (loopRunning || scheduled) return;
    scheduled = true;
    requestAnimationFrame(frame);
  }
  function invalidate() { dirty = true; request(); }

  function measure() {
    vw = window.innerWidth;
    vh = window.innerHeight;
    for (var i = 0; i < measures.length; i++) safe('measure', measures[i]);
    invalidate();
  }
  var measureTimer = 0;
  function measureSoon() { clearTimeout(measureTimer); measureTimer = setTimeout(measure, 140); }

  // Kunci scroll halaman saat menu / galeri terbuka
  var locks = {};
  function lock(on, why) {
    if (on) locks[why] = 1; else delete locks[why];
    var any = Object.keys(locks).length > 0;
    root.classList.toggle('is-locked', any);
    if (lenis) { if (any) lenis.stop(); else lenis.start(); }
  }

  // ---------------------------------------------------------------- tombol WhatsApp & pelacakan
  var WA_NUMBER = '6282336699007';
  // Alur CTA: 'form' = semua tombol ke whatsform (keputusan 13 Des 2026),
  // 'wa' = chat WhatsApp langsung dengan pesan terisi.
  var CTA_MODE = 'form';
  var FORM_URL = 'https://whatsform.com/v5mrrk';

  // Simpan sumber kunjungan (UTM) supaya admin tahu lead datang dari mana
  try {
    var q = new URLSearchParams(location.search);
    if (q.get('utm_source')) sessionStorage.setItem('moona_src', [q.get('utm_source'), q.get('utm_campaign')].filter(Boolean).join(' / '));
  } catch (e) { /* abaikan */ }
  function source() {
    var s = null;
    try { s = sessionStorage.getItem('moona_src'); } catch (e) { /* abaikan */ }
    return s ? 'website, ' + s : 'website';
  }
  function waText(el) {
    var key = el.getAttribute('data-wa');
    var item = el.getAttribute('data-wa-item') || '';
    var t;
    switch (key) {
      case 'harga': t = 'Halo Moona, saya mau tanya harga untuk rumah saya.'; break;
      case 'kunjungan': t = 'Halo Moona, saya mau atur jadwal kunjungan ke workshop Situbondo.'; break;
      case 'tanya': t = 'Halo Moona, saya ada pertanyaan.'; break;
      case 'paket': t = 'Halo Moona, saya tertarik dengan paket ' + item + '.'; break;
      case 'proyek': t = 'Halo Moona, saya lihat proyek "' + item + '" di website dan ingin konsultasi untuk rumah saya.'; break;
      case 'estimasi':
        var d = $('#est-r-detail');
        var tot = $('#est-min-full');
        t = 'Halo Moona, saya sudah coba hitung estimasi di website.';
        if (d && d.textContent.trim()) t += '\n' + d.textContent.trim();
        if (tot && tot.textContent.trim()) t += '\nPerkiraan: Rp ' + tot.textContent.trim();
        t += '\nMohon info lebih lanjut.';
        break;
      default: t = 'Halo Moona, saya mau konsultasi untuk rumah saya.';
    }
    return t + '\n\n(Sumber: ' + source() + ')';
  }
  function track(name, params, contact) {
    if (typeof window.gtag === 'function') window.gtag('event', name, params || {});
    if (contact && typeof window.fbq === 'function') window.fbq('track', 'Contact', params || {});
  }
  doc.addEventListener('click', function (e) {
    if (!e.target.closest) return;
    var a = e.target.closest('a[data-wa]');
    if (a) {
      a.href = CTA_MODE === 'form' ? FORM_URL : 'https://wa.me/' + WA_NUMBER + '?text=' + encodeURIComponent(waText(a));
      track('klik_konsultasi', { mode: CTA_MODE, lokasi: a.getAttribute('data-wa') }, true);
      return;
    }
    var c = e.target.closest('a[data-track]');
    if (c) track('klik_' + c.getAttribute('data-track'), null, true);
  }, true);

  // ---------------------------------------------------------------- muncul saat scroll
  var revealIO = HAS_IO ? new IntersectionObserver(function (entries) {
    var list = entries.filter(function (en) { return en.isIntersecting; });
    list.sort(function (a, b) {
      return (a.boundingClientRect.top - b.boundingClientRect.top) || (a.boundingClientRect.left - b.boundingClientRect.left);
    });
    var k = 0;
    list.forEach(function (en) {
      var el = en.target;
      if (el.classList.contains('pj')) el.style.setProperty('--d', (Math.min(k++, 6) * 0.08).toFixed(2) + 's');
      el.classList.add('is-in');
      revealIO.unobserve(el);
      if (el.hasAttribute('data-count')) countUp(el);
    });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0 }) : null;

  function observe(el) {
    if (revealIO) revealIO.observe(el);
    else el.classList.add('is-in');
  }

  function countUp(el) {
    var to = parseFloat(el.getAttribute('data-count')) || 0;
    if (REDUCED || !to) { el.textContent = String(to); return; }
    var t0 = performance.now();
    var dur = 1700;
    (function step(t) {
      var p = Math.min(1, (t - t0) / dur);
      var e = p >= 1 ? 1 : 1 - Math.pow(2, -10 * p);
      el.textContent = String(Math.round(to * e));
      if (p < 1) requestAnimationFrame(step);
    })(t0);
  }

  // Pecah judul menjadi kata supaya bisa muncul satu per satu.
  function splitWords(el) {
    var i = 0;
    var lastWi = null;
    var gap = true;
    function word(text) {
      var w = doc.createElement('span');
      w.className = 'w';
      var wi = doc.createElement('span');
      wi.className = 'wi';
      wi.style.setProperty('--i', i++);
      if (text) wi.textContent = text;
      w.appendChild(wi);
      lastWi = wi;
      gap = false;
      return w;
    }
    function walk(node, out) {
      Array.prototype.slice.call(node.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          n.textContent.split(/(\s+)/).forEach(function (p) {
            if (!p) return;
            if (/^\s+$/.test(p)) { out.appendChild(doc.createTextNode(' ')); gap = true; }
            else if (!gap && lastWi) lastWi.appendChild(doc.createTextNode(p));
            else out.appendChild(word(p));
          });
        } else if (n.nodeType === 1) {
          // Titik biru (atau elemen yang menempel tanpa spasi) ikut kata sebelumnya
          if (n.classList.contains('dot') || (!gap && lastWi)) {
            if (!lastWi) out.appendChild(word(''));
            lastWi.appendChild(n.cloneNode(true));
            gap = false;
          } else {
            var c = n.cloneNode(false);
            out.appendChild(c);
            walk(n, c);
          }
        }
      });
    }
    var frag = doc.createDocumentFragment();
    walk(el, frag);
    el.textContent = '';
    el.appendChild(frag);
  }

  safe('reveal', function () {
    $$('[data-split]').forEach(function (el) {
      splitWords(el);
      if (!el.hasAttribute('data-split-now')) observe(el);
    });
    $$('[data-reveal], [data-img], [data-draw]').forEach(observe);

    // Foto di dalam logo (SVG) dimuat saat mendekati layar
    $$('image[data-href]').forEach(function (im) {
      var load = function () { im.setAttribute('href', im.getAttribute('data-href')); im.removeAttribute('data-href'); };
      if (!HAS_IO) { load(); return; }
      var o = new IntersectionObserver(function (es) {
        if (es[0].isIntersecting) { load(); o.disconnect(); }
      }, { rootMargin: '900px 0px' });
      o.observe(im.ownerSVGElement || im);
    });
    $$('[data-count]').forEach(function (el) {
      if (revealIO && !REDUCED) { el.textContent = '0'; revealIO.observe(el); }
    });

    // Judul hero tampil setelah font siap (maksimal 0,7 detik menunggu)
    var now = $$('[data-split-now]');
    if (now.length) {
      var shown = false;
      var show = function () {
        if (shown) return;
        shown = true;
        requestAnimationFrame(function () { now.forEach(function (el) { el.classList.add('is-in'); }); });
      };
      if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(show);
      setTimeout(show, 700);
    }
  });

  // ---------------------------------------------------------------- header, menu & scrollspy
  var hd = $('[data-hd]');
  var heroEl = $('[data-hero]') || $('.pg-hero');
  measures.push(function () { heroH = heroEl ? heroEl.offsetHeight : 0; });

  safe('header', function () {
    if (!hd) return;
    var solid = null;
    var hidden = false;
    tasks.push(function (y, dy) {
      var s = y > Math.max(8, heroH - 84);
      if (s !== solid) { solid = s; hd.classList.toggle('is-solid', s); }
      var h = hidden;
      if (menuOpen || y < 240) h = false;
      else if (dy > 4) h = true;
      else if (dy < -4) h = false;
      if (h !== hidden) { hidden = h; hd.classList.toggle('is-hidden', h); }
    });

    // Tanda menu aktif sesuai bagian yang sedang dibaca
    var links = $$('.hd-nav a[href^="#"]');
    var spots = [];
    measures.push(function () {
      var sy = window.scrollY;
      spots = links.map(function (a) {
        var id = a.getAttribute('href').slice(1);
        var s = doc.getElementById(id);
        if (!s) return null;
        var r = s.getBoundingClientRect();
        var bottom = r.bottom;
        if (id === 'portofolio') { var all = doc.getElementById('semua-proyek'); if (all) bottom = all.getBoundingClientRect().bottom; }
        return { a: a, top: r.top + sy, bottom: bottom + sy };
      }).filter(Boolean);
    });
    var active = null;
    tasks.push(function (y) {
      var line = y + vh * 0.35;
      var cur = null;
      for (var i = 0; i < spots.length; i++) if (line >= spots[i].top && line < spots[i].bottom) cur = spots[i].a;
      if (cur !== active) {
        if (active) active.classList.remove('is-active');
        if (cur) cur.classList.add('is-active');
        active = cur;
      }
    });
  });

  var burger = $('[data-burger]');
  var menu = $('#menu');
  function setMenu(open) {
    if (!menu || !burger || open === menuOpen) return;
    menuOpen = open;
    menu.classList.toggle('is-open', open);
    menu.setAttribute('aria-hidden', open ? 'false' : 'true');
    burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    var lbl = $('[data-burger-label]', burger);
    if (lbl) lbl.textContent = open ? 'Tutup' : 'Menu';
    root.classList.toggle('menu-open', open);
    lock(open, 'menu');
    if (open && hd) hd.classList.remove('is-hidden');
    if (open) setTimeout(function () { var f = $('.menu-nav a', menu); if (f) f.focus({ preventScroll: true }); }, 380);
  }
  if (burger) burger.addEventListener('click', function () { setMenu(!menuOpen); });

  function trapFocus(e, box, extra) {
    var f = $$('a[href], button:not([disabled]), input:not([disabled])', box).filter(function (x) {
      return x.offsetWidth || x.offsetHeight || x.getClientRects().length;
    });
    if (extra) f.unshift(extra);
    if (!f.length) return;
    var first = f[0];
    var last = f[f.length - 1];
    var a = doc.activeElement;
    if (f.indexOf(a) < 0) { e.preventDefault(); first.focus(); }
    else if (e.shiftKey && a === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && a === last) { e.preventDefault(); first.focus(); }
  }
  doc.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' || e.key === 'Esc') {
      if (lbOpen && closeLb) closeLb();
      else if (menuOpen) { setMenu(false); if (burger) burger.focus(); }
    } else if (e.key === 'Tab') {
      if (lbOpen) trapFocus(e, $('#lb'));
      else if (menuOpen) trapFocus(e, menu, burger);
    }
  });

  // ---------------------------------------------------------------- scroll halus ke bagian halaman
  function scrollToTarget(t, instant) {
    var y = 0;
    if (t && t !== 0) {
      var padTop = parseFloat(getComputedStyle(t).paddingTop) || 0;
      y = t.getBoundingClientRect().top + window.scrollY + Math.min(0, padTop - 100);
    }
    y = Math.max(0, y);
    if (lenis && !instant) {
      lenis.scrollTo(y, { duration: clamp(0.9 + Math.abs(y - window.scrollY) / 5000, 0.9, 2.2), force: true });
    } else if (lenis) {
      lenis.scrollTo(y, { immediate: true, force: true });
    } else {
      window.scrollTo({ top: y, behavior: instant || REDUCED ? 'auto' : 'smooth' });
    }
  }
  doc.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || !e.target.closest) return;
    var a = e.target.closest('a[href^="#"]');
    if (!a || a.classList.contains('skip')) return;
    var id = a.getAttribute('href').slice(1);
    if (!id) return;
    var t = (id === 'main' || id === 'beranda') ? 0 : doc.getElementById(id);
    if (t === null) return;
    e.preventDefault();
    var fl = a.getAttribute('data-filter-link');
    if (fl && setFilter) setFilter(fl);
    if (menuOpen) { setMenu(false); setTimeout(function () { scrollToTarget(t); }, 80); }
    else scrollToTarget(t);
  });

  // ---------------------------------------------------------------- hero: slideshow & efek scroll
  safe('hero', function () {
    var hero = $('[data-hero]');
    var media = $('[data-hero-media]') || $('.pg-hero-bg');
    var inner = $('[data-hero-in]') || $('.pg-hero > .wrap');
    if (heroEl && media && inner && !REDUCED) {
      var off = false;
      tasks.push(function (y) {
        if (y > heroH + 40) {
          if (!off) { off = true; inner.style.opacity = '0'; }
          return;
        }
        off = false;
        var p = heroH ? clamp(y / heroH, 0, 1) : 0;
        media.style.transform = 'translate3d(0,' + (y * 0.32).toFixed(1) + 'px,0) scale(' + (1 + p * 0.06).toFixed(4) + ')';
        inner.style.transform = 'translate3d(0,' + (y * 0.16).toFixed(1) + 'px,0)';
        inner.style.opacity = String(1 - clamp(p * 1.3, 0, 1));
      });
    }
    if (!hero) return;

    var slides = $$('.hero-slide', hero);
    var bars = $('[data-hero-bars]', hero);
    var capEl = $('[data-hero-cap]', hero);
    var nEl = $('[data-hero-n]', hero);
    var mob = mm('(max-width: 760px)');
    var DUR = 7000;
    var cur = 0;
    var timer = 0;
    var remain = DUR;
    var startedAt = 0;
    var running = false;
    var playing = false;
    var inView = true;
    var loaded = false;
    if (slides.length < 2) return;

    slides.forEach(function (s) { var im = $('img', s); s._alt = im ? im.alt : ''; });
    if (bars) bars.style.setProperty('--dur', DUR / 1000 + 's');
    var btns = slides.map(function (s, i) {
      var b = doc.createElement('button');
      b.type = 'button';
      b.setAttribute('aria-label', 'Tampilkan foto ' + (i + 1));
      b.appendChild(doc.createElement('i'));
      b.addEventListener('click', function () { go(i, true); });
      if (bars) bars.appendChild(b);
      return b;
    });

    function setCap() {
      var s = slides[cur];
      if (capEl) capEl.textContent = (mob.matches && s.getAttribute('data-cap-m')) || s.getAttribute('data-cap') || '';
      if (nEl) nEl.textContent = pad2(cur + 1);
    }
    function applyMob() {
      slides.forEach(function (s) {
        var im = $('img', s);
        if (im) im.alt = mob.matches && s.getAttribute('data-alt-m') ? s.getAttribute('data-alt-m') : s._alt;
      });
      setCap();
    }
    applyMob();
    onMQ(mob, applyMob);

    function loadAll() {
      if (loaded) return;
      loaded = true;
      slides.forEach(function (s) {
        $$('source[data-srcset]', s).forEach(function (so) { so.srcset = so.getAttribute('data-srcset'); so.removeAttribute('data-srcset'); });
        var im = $('img[data-src]', s);
        if (im) { im.src = im.getAttribute('data-src'); im.removeAttribute('data-src'); }
      });
    }
    function ready(i) {
      var im = $('img', slides[i]);
      return im && !im.hasAttribute('data-src') && im.complete && im.naturalWidth > 0;
    }
    function paintBars() {
      btns.forEach(function (b, k) { b.classList.remove('is-active'); b.classList.toggle('is-done', k < cur); });
      var b = btns[cur];
      if (b) { void b.offsetWidth; b.classList.add('is-active'); }
    }
    function schedule() {
      clearTimeout(timer);
      startedAt = performance.now();
      running = true;
      timer = setTimeout(next, remain);
    }
    function restart() {
      clearTimeout(timer);
      running = false;
      remain = DUR;
      paintBars();
      if (playing) schedule();
    }
    function show(i) {
      var prev = slides[cur];
      if (prev === slides[i]) return;
      prev.classList.remove('is-active');
      prev.classList.add('is-leaving');
      setTimeout(function () { prev.classList.remove('is-leaving'); }, 1700);
      slides[i].classList.add('is-active');
      cur = i;
      setCap();
      restart();
    }
    var waiting = -1;
    function go(i, user) {
      i = (i + slides.length) % slides.length;
      if (i === cur) { if (user) restart(); return; }
      loadAll();
      if (ready(i)) { waiting = -1; show(i); return; }
      if (!user) return;
      waiting = i;
      var im = $('img', slides[i]);
      var done = function () { if (waiting === i) { waiting = -1; show(i); } };
      im.addEventListener('load', done, { once: true });
      im.addEventListener('error', done, { once: true });
    }
    function next() {
      running = false;
      for (var k = 1; k < slides.length; k++) {
        var i = (cur + k) % slides.length;
        if (ready(i)) { show(i); return; }
      }
      restart();
    }
    function setPlaying(p) {
      if (p === playing) return;
      playing = p;
      if (bars) bars.classList.toggle('is-paused', !p);
      if (p) schedule();
      else {
        clearTimeout(timer);
        if (running) remain = Math.max(400, remain - (performance.now() - startedAt));
        running = false;
      }
    }
    function check() { setPlaying(!REDUCED && loaded && inView && !doc.hidden); }

    paintBars();
    if (bars) bars.classList.add('is-paused');
    if (HAS_IO) new IntersectionObserver(function (es) { inView = es[0].isIntersecting; check(); }, { threshold: 0.25 }).observe(hero);
    doc.addEventListener('visibilitychange', check);
    var boot = function () { setTimeout(function () { loadAll(); check(); }, 500); };
    if (doc.readyState === 'complete') boot(); else window.addEventListener('load', boot);
  });

  // ---------------------------------------------------------------- pita teks berjalan
  safe('marquee', function () {
    var list = $$('[data-mq]').map(function (mq) {
      return {
        mq: mq,
        track: $('.mq-track', mq),
        group: $('.mq-group', mq),
        dir: parseFloat(mq.getAttribute('data-mq-dir') || '1') < 0 ? -1 : 1,
        speed: mq.classList.contains('mq--press') ? 48 : 62,
        key: '',
        anim: null,
        rate: 1,
        vis: true
      };
    }).filter(function (m) { return m.track && m.group; });
    if (!list.length) return;

    measures.push(function () {
      list.forEach(function (m) {
        var gw = m.group.getBoundingClientRect().width;
        if (!gw) return;
        var key = Math.round(gw) + ':' + vw;
        if (key === m.key) return;
        m.key = key;
        $$('[data-clone]', m.track).forEach(function (n) { n.parentNode.removeChild(n); });
        var per = Math.max(1, Math.ceil(vw / gw));
        for (var i = 1; i < per * 2; i++) {
          var c = m.group.cloneNode(true);
          c.setAttribute('data-clone', '');
          c.setAttribute('aria-hidden', 'true');
          m.track.appendChild(c);
        }
        m.track.style.setProperty('--mq-dur', ((per * gw) / m.speed).toFixed(2) + 's');
        if (m.dir < 0) m.track.style.animationDirection = 'reverse';
        m.anim = null;
      });
    });

    if (REDUCED) return;
    var getAnim = function (m) {
      if (!m.anim && m.track.getAnimations) m.anim = m.track.getAnimations()[0] || null;
      return m.anim;
    };
    if (HAS_IO) {
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (en) {
          list.forEach(function (m) {
            if (m.mq !== en.target) return;
            m.vis = en.isIntersecting;
            var a = getAnim(m);
            if (a) { if (m.vis) a.play(); else a.pause(); }
            else m.track.style.animationPlayState = m.vis ? 'running' : 'paused';
          });
        });
      });
      list.forEach(function (m) { io.observe(m.mq); });
    }
    // Pita berjalan lebih cepat saat halaman di-scroll
    anims.push(function () {
      var target = 1 + Math.min(Math.abs(vel) / 650, 4);
      var more = false;
      list.forEach(function (m) {
        if (!m.vis) return;
        var a = getAnim(m);
        if (!a) return;
        m.rate += (target - m.rate) * 0.09;
        if (Math.abs(m.rate - target) < 0.005) m.rate = target;
        a.playbackRate = m.rate;
        if (m.rate !== 1) more = true;
      });
      return more;
    });
  });

  // ---------------------------------------------------------------- paragraf menyala per kata
  safe('scrub', function () {
    $$('[data-scrub]').forEach(function (el) {
      var words = [];
      (function wrap(node) {
        Array.prototype.slice.call(node.childNodes).forEach(function (n) {
          if (n.nodeType === 3) {
            var frag = doc.createDocumentFragment();
            n.textContent.split(/(\s+)/).forEach(function (p) {
              if (!p) return;
              if (/^\s+$/.test(p)) frag.appendChild(doc.createTextNode(p));
              else {
                var s = doc.createElement('span');
                s.className = 'sw';
                s.textContent = p;
                frag.appendChild(s);
                words.push(s);
              }
            });
            node.replaceChild(frag, n);
          } else if (n.nodeType === 1) wrap(n);
        });
      })(el);
      if (REDUCED) { words.forEach(function (w) { w.classList.add('on'); }); return; }
      var lit = -1;
      tasks.push(function () {
        var r = el.getBoundingClientRect();
        var p = clamp((vh * 0.82 - r.top) / (vh * 0.4 + r.height), 0, 1);
        var n = Math.round(p * words.length);
        if (n === lit) return;
        var a = Math.min(n, lit < 0 ? 0 : lit);
        var b = Math.max(n, lit < 0 ? words.length : lit);
        for (var i = a; i < b; i++) words[i].classList.toggle('on', i < n);
        lit = n;
      });
    });
  });

  // ---------------------------------------------------------------- parallax foto
  safe('parallax', function () {
    if (REDUCED) return;
    var items = $$('[data-parallax]').map(function (el) {
      var svg = el.ownerSVGElement || null;
      return { el: el, f: parseFloat(el.getAttribute('data-parallax')) || 0.1, svg: svg, box: svg || el.parentElement, max: 60, scale: 1 };
    });
    if (!items.length) return;
    measures.push(function () {
      items.forEach(function (it) {
        if (it.svg) {
          var vb = it.svg.viewBox && it.svg.viewBox.baseVal;
          var w = it.svg.getBoundingClientRect().width;
          it.scale = vb && vb.width && w ? w / vb.width : 1;
          it.max = 120;
          return;
        }
        var c = it.el.parentElement;
        while (c && c !== doc.body && getComputedStyle(c).overflow.indexOf('hidden') < 0 && getComputedStyle(c).overflow.indexOf('clip') < 0) c = c.parentElement;
        var ch = c ? c.getBoundingClientRect().height : 0;
        it.max = Math.max(0, (it.el.offsetHeight - ch) / 2 - 1);
      });
    });
    tasks.push(function () {
      var vals = items.map(function (it) {
        var r = it.box.getBoundingClientRect();
        if (r.bottom < -200 || r.top > vh + 200) return null;
        var v = -(r.top + r.height / 2 - vh / 2) * it.f;
        if (it.svg) v /= it.scale;
        return clamp(v, -it.max, it.max);
      });
      items.forEach(function (it, i) { if (vals[i] !== null) it.el.style.setProperty('--py', vals[i].toFixed(1) + 'px'); });
    });
  });

  // ---------------------------------------------------------------- kartu layanan bertumpuk (desktop)
  safe('stack', function () {
    var list = $('[data-stack]');
    if (!list || REDUCED) return;
    var cards = $$('.svc-card', list);
    var on = false;
    var tops = [];
    var hs = [];
    measures.push(function () {
      on = DESKTOP.matches;
      if (!on) {
        cards.forEach(function (c) { c.style.removeProperty('--s'); c.style.removeProperty('--b'); });
        return;
      }
      tops = cards.map(function (c) { return parseFloat(getComputedStyle(c).top) || 96; });
      hs = cards.map(function (c) { return c.offsetHeight; });
    });
    tasks.push(function () {
      if (!on) return;
      var lr = list.getBoundingClientRect();
      if (lr.bottom < -50 || lr.top > vh + 50) return;
      var q = cards.map(function (c, j) {
        if (!j) return 0;
        var start = tops[j - 1] + hs[j - 1];
        var t = c.getBoundingClientRect().top;
        return clamp((start - t) / Math.max(1, start - tops[j]), 0, 1);
      });
      cards.forEach(function (c, i) {
        var depth = 0;
        for (var j = i + 1; j < cards.length; j++) depth += q[j];
        depth = Math.min(depth, 3);
        c.style.setProperty('--s', (1 - depth * 0.04).toFixed(4));
        c.style.setProperty('--b', (1 - depth * 0.14).toFixed(3));
      });
    });
  });

  // ---------------------------------------------------------------- proyek pilihan: geser menyamping
  safe('showcase', function () {
    var show = $('[data-show]');
    if (!show) return;
    var pin = $('.show-pin', show);
    var track = $('[data-show-track]', show);
    var bar = $('.show-bar i', show);
    var hint = $('.show-hint', show);
    if (!pin || !track) return;
    var pinned = null;
    var dist = 0;
    var top = 0;
    measures.push(function () {
      var want = DESKTOP.matches && !REDUCED;
      if (want !== pinned) {
        pinned = want;
        show.classList.toggle('is-pinned', want);
        if (!want) { track.style.removeProperty('--tx'); pin.style.removeProperty('--pin-h'); }
        if (hint) hint.textContent = want ? 'Scroll untuk menjelajah →' : 'Geser untuk melihat lainnya →';
      }
      if (!pinned) return;
      var last = track.lastElementChild;
      var padR = parseFloat(getComputedStyle(track).paddingRight) || 0;
      dist = last ? Math.max(0, last.offsetLeft + last.offsetWidth + padR - track.clientWidth) : 0;
      pin.style.setProperty('--pin-h', Math.round(vh + dist) + 'px');
      top = pin.getBoundingClientRect().top + window.scrollY;
    });
    tasks.push(function (y) {
      if (!pinned) return;
      var p = dist ? clamp((y - top) / dist, 0, 1) : 0;
      track.style.setProperty('--tx', (-p * dist).toFixed(1) + 'px');
      if (bar) bar.style.setProperty('--p', p.toFixed(4));
    });
    track.addEventListener('scroll', function () {
      if (pinned || !bar) return;
      var m = track.scrollWidth - track.clientWidth;
      bar.style.setProperty('--p', m > 0 ? (track.scrollLeft / m).toFixed(4) : '0');
    }, { passive: true });
  });

  // ---------------------------------------------------------------- semua proyek: filter & muat lagi
  function colize(grid) {
    var k = 0;
    Array.prototype.forEach.call(grid.children, function (c) {
      if (c.classList.contains('is-hide')) return;
      c.classList.toggle('is-col2', k % 3 === 1);
      k++;
    });
  }
  safe('works', function () {
    $$('.works-grid').forEach(colize);
    var grid = $('[data-works]');
    if (!grid) return;
    var cards = $$('.pj', grid);
    var btns = $$('[data-filter]');
    var moreWrap = $('[data-more-wrap]');
    var more = $('[data-more]');
    var small = mm('(max-width: 639px)');
    var per = function () { return small.matches ? 6 : 9; };
    var filter = 'all';
    var limit = per();

    function apply() {
      var n = 0;
      var fresh = [];
      cards.forEach(function (c) {
        var match = filter === 'all' || c.getAttribute('data-cat') === filter;
        var vis = match && n < limit;
        if (match) n++;
        var was = !c.classList.contains('is-hide');
        c.classList.toggle('is-hide', !vis);
        if (vis && !was) fresh.push(c);
      });
      colize(grid);
      var rest = n - limit;
      if (moreWrap) moreWrap.hidden = rest <= 0;
      if (more && rest > 0 && more.firstChild && more.firstChild.nodeType === 3) {
        more.firstChild.nodeValue = 'Tampilkan ' + Math.min(rest, per()) + ' proyek lainnya ';
      }
      return fresh;
    }
    function replay() {
      if (REDUCED) return;
      var k = 0;
      cards.forEach(function (c) {
        if (c.classList.contains('is-hide')) return;
        c.classList.remove('is-in');
        var r = c.getBoundingClientRect();
        if (r.top < vh && r.bottom > 0) {
          c.style.setProperty('--d', (Math.min(k++, 6) * 0.07).toFixed(2) + 's');
        } else if (revealIO) {
          revealIO.observe(c);
        } else c.classList.add('is-in');
      });
      void grid.offsetWidth;
      requestAnimationFrame(function () {
        cards.forEach(function (c) {
          if (c.classList.contains('is-hide')) return;
          var r = c.getBoundingClientRect();
          if (r.top < vh && r.bottom > 0) c.classList.add('is-in');
        });
      });
    }
    setFilter = function (f) {
      if (!btns.some(function (b) { return b.getAttribute('data-filter') === f; })) f = 'all';
      filter = f;
      limit = per();
      var act = null;
      btns.forEach(function (b) {
        var on = b.getAttribute('data-filter') === f;
        b.classList.toggle('is-active', on);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
        if (on) act = b;
      });
      apply();
      replay();
      var bar = act && act.parentElement;
      if (bar && bar.scrollWidth > bar.clientWidth) {
        bar.scrollTo({ left: act.offsetLeft - bar.clientWidth / 2 + act.offsetWidth / 2, behavior: REDUCED ? 'auto' : 'smooth' });
      }
      measureSoon();
    };
    btns.forEach(function (b) {
      b.addEventListener('click', function () { setFilter(b.getAttribute('data-filter')); });
    });
    if (more) more.addEventListener('click', function () {
      limit += per();
      var fresh = apply();
      fresh.forEach(function (c) { c.classList.remove('is-in'); observe(c); });
      if (fresh[0]) { var b = $('button', fresh[0]); if (b) b.focus({ preventScroll: true }); }
      measureSoon();
    });
    apply();
  });

  // ---------------------------------------------------------------- galeri layar penuh
  safe('lightbox', function () {
    var lb = $('#lb');
    var dataEl = $('#pj-data');
    if (!lb || !dataEl) return;
    var data = {};
    try { data = JSON.parse(dataEl.textContent || '{}'); } catch (e) { return; }
    var img = $('#lb-img');
    var cnt = $('#lb-count');
    var thumbs = $('#lb-thumbs');
    var ttl = $('#lb-title');
    var meta = $('#lb-meta');
    var wa = $('#lb-wa');
    var stage = $('#lb-stage');
    var prevBtn = $('[data-lb-prev]', lb);
    var nextBtn = $('[data-lb-next]', lb);
    var closeBtn = $('[data-lb-close]', lb);
    var cur = null;
    var idx = 0;
    var lastFocus = null;
    var token = 0;

    function show(i, dir) {
      var ph = cur.p;
      idx = (i + ph.length) % ph.length;
      var src = ph[idx][0];
      var alt = ph[idx][1];
      cnt.textContent = pad2(idx + 1) + ' / ' + pad2(ph.length);
      Array.prototype.forEach.call(thumbs.children, function (b, k) {
        b.classList.toggle('is-on', k === idx);
        if (k === idx) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
      });
      var tb = thumbs.children[idx];
      if (tb && thumbs.scrollWidth > thumbs.clientWidth) {
        thumbs.scrollTo({ left: tb.offsetLeft - thumbs.clientWidth / 2 + tb.offsetWidth / 2, behavior: 'smooth' });
      }
      var my = ++token;
      var step = (dir || 0) * 36;
      img.style.setProperty('--dx', -step + 'px');
      img.classList.add('is-out');
      var t0 = performance.now();
      var pre = new Image();
      var swap = function () {
        if (my !== token) return;
        img.style.transition = 'none';
        img.style.setProperty('--dx', step + 'px');
        img.src = src;
        img.alt = alt;
        void img.offsetWidth;
        img.style.transition = '';
        requestAnimationFrame(function () { if (my === token) img.classList.remove('is-out'); });
      };
      pre.onload = pre.onerror = function () { setTimeout(swap, Math.max(0, (dir ? 200 : 60) - (performance.now() - t0))); };
      pre.src = src;
      var nx = ph[(idx + 1) % ph.length];
      if (nx && ph.length > 1) { var n = new Image(); n.src = nx[0]; }
    }
    function open(id, start) {
      cur = data[id];
      if (!cur || !cur.p || !cur.p.length) return;
      lastFocus = doc.activeElement;
      ttl.textContent = cur.t || '';
      meta.textContent = cur.m || '';
      if (wa) wa.setAttribute('data-wa-item', cur.t || '');
      thumbs.textContent = '';
      cur.p.forEach(function (p, k) {
        var b = doc.createElement('button');
        b.type = 'button';
        b.setAttribute('aria-label', 'Foto ' + (k + 1) + ' dari ' + cur.p.length);
        var im = doc.createElement('img');
        im.src = p[2] || p[0];
        im.alt = '';
        im.loading = 'lazy';
        im.decoding = 'async';
        b.appendChild(im);
        b.addEventListener('click', function () { if (k !== idx) show(k, k > idx ? 1 : -1); });
        thumbs.appendChild(b);
      });
      var multi = cur.p.length > 1;
      thumbs.hidden = !multi;
      if (prevBtn) prevBtn.hidden = !multi;
      if (nextBtn) nextBtn.hidden = !multi;
      img.classList.add('is-out');
      img.removeAttribute('src');
      lb.classList.add('is-open');
      lb.setAttribute('aria-hidden', 'false');
      root.classList.add('lb-open');
      lbOpen = true;
      lock(true, 'lb');
      show(start || 0, 0);
      setTimeout(function () { if (closeBtn) closeBtn.focus({ preventScroll: true }); }, 60);
      track('buka_galeri', { proyek: cur.t || id });
    }
    closeLb = function () {
      if (!lbOpen) return;
      lbOpen = false;
      token++;
      lb.classList.remove('is-open');
      lb.setAttribute('aria-hidden', 'true');
      root.classList.remove('lb-open');
      lock(false, 'lb');
      setTimeout(function () { if (!lbOpen) img.removeAttribute('src'); }, 550);
      if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true });
    };
    doc.addEventListener('click', function (e) {
      var t = e.target.closest && e.target.closest('[data-open]');
      if (!t) return;
      e.preventDefault();
      open(t.getAttribute('data-open'), parseInt(t.getAttribute('data-start') || '0', 10) || 0);
    });
    if (closeBtn) closeBtn.addEventListener('click', closeLb);
    if (prevBtn) prevBtn.addEventListener('click', function () { show(idx - 1, -1); });
    if (nextBtn) nextBtn.addEventListener('click', function () { show(idx + 1, 1); });
    doc.addEventListener('keydown', function (e) {
      if (!lbOpen || !cur || cur.p.length < 2) return;
      if (e.key === 'ArrowRight') { e.preventDefault(); show(idx + 1, 1); }
      else if (e.key === 'ArrowLeft') { e.preventDefault(); show(idx - 1, -1); }
    });
    // Geser foto dengan jari
    var sx = 0, sy0 = 0, swiping = false;
    if (stage) {
      stage.addEventListener('pointerdown', function (e) {
        if (e.pointerType === 'mouse') return;
        swiping = true; sx = e.clientX; sy0 = e.clientY;
      }, { passive: true });
      stage.addEventListener('pointerup', function (e) {
        if (!swiping) return;
        swiping = false;
        var dx = e.clientX - sx;
        var dy = e.clientY - sy0;
        if (cur && cur.p.length > 1 && Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.2) show(idx + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
        else if (dy > 110 && Math.abs(dy) > Math.abs(dx) * 1.5) closeLb();
      }, { passive: true });
      stage.addEventListener('pointercancel', function () { swiping = false; });
    }
  });

  // ---------------------------------------------------------------- estimasi biaya
  safe('estimator', function () {
    var box = $('[data-est]');
    if (!box) return;
    var cats = $$('.est-cat', box);
    var tabs = $('.est-tabs', box);
    var compsEl = $('#est-components');
    var compsField = $('#est-components-field');
    var sizeEl = $('#est-size');
    var rangeEl = $('#est-range');
    var presetsEl = $('#est-presets');
    var unitLbl = $('#est-unit-lbl');
    var inputUnit = $('#est-input-unit');
    var hintEl = $('#est-hint');
    var widthField = $('#est-width-field');
    var widthEl = $('#est-width');
    var widthRange = $('#est-width-range');
    var widthPresets = $('#est-width-presets');
    var photoEl = $('#est-photo');
    var minEl = $('#est-min');
    var minFull = $('#est-min-full');
    var detail = $('#est-r-detail');
    var scope = $('#est-scope');
    if (!cats.length || !sizeEl) return;

    var RP = function (n) { return Math.round(n).toLocaleString('id-ID'); };
    var fmtJt = function (n) {
      var v = n / 1000000;
      return v >= 100 ? String(Math.round(v)) : v.toFixed(1).replace(/\.0$/, '').replace('.', ',');
    };
    var sizeStr = function (s, unit) { return (Number.isInteger(s) ? String(s) : s.toFixed(1).replace('.', ',')) + ' ' + unit; };

    // Harga & komponen sama persis dengan versi sebelumnya
    var DATA = {
      kitchen: {
        label: 'Kitchen Set', unit: "m'", unitLong: 'meter linear',
        hint: 'Ukur sepanjang dinding tempat kabinet akan dipasang.',
        photo: '/assets/material/est-kitchen.webp',
        photoCaption: 'Kitchen Set Moona · ragam layout & finishing',
        presets: [{ label: '2,4 m', val: 2.4 }, { label: '3 m', val: 3 }, { label: '3,6 m', val: 3.6 }, { label: '4,8 m', val: 4.8 }],
        comps: [
          { id: 'atas', name: 'Kabinet Atas', desc: 'Standar ketinggian 60-70 cm', price: 2300000 },
          { id: 'bawah', name: 'Kabinet Bawah', desc: 'Standar ketinggian 80-85 cm', price: 2700000 },
          { id: 'bawah-top', name: 'Kabinet Bawah + Top Table', desc: 'Top Table Keramik Platinum, ketinggian 80-85 cm', price: 3000000, mutexWith: 'bawah' }
        ],
        defaultActive: ['atas', 'bawah-top']
      },
      wardrobe: {
        label: 'Wardrobe', unit: "m'", unitLong: 'meter linear',
        hint: 'Ukur lebar dinding tempat wardrobe akan dipasang.',
        photo: '/assets/material/est-wardrobe.webp',
        photoCaption: 'Wardrobe Moona · swing, sliding, & built-in',
        presets: [{ label: '1,2 m', val: 1.2 }, { label: '2 m', val: 2 }, { label: '2,4 m', val: 2.4 }, { label: '3,2 m', val: 3.2 }],
        flat: { name: 'Wardrobe Custom', desc: 'Standar tinggi 200 cm × lebar 50 cm', price: 7000000 }
      },
      backdrop: {
        label: 'Backdrop', unit: 'm²', unitLong: 'meter persegi',
        hint: 'Centang komponen yang dibutuhkan, lalu isi luas area.',
        photo: '/assets/material/est-backdrop.webp',
        photoCaption: 'Backdrop Moona · TV wall & built-in storage',
        presets: [{ label: '2 m²', val: 2 }, { label: '4 m²', val: 4 }, { label: '6 m²', val: 6 }, { label: '9 m²', val: 9 }],
        comps: [
          { id: 'backdrop', name: 'Backdrop Custom', desc: 'Multipleks 18 mm + HPL setara Taco + List U 10 mm', price: 950000, unit: 'm²' },
          { id: 'tv-gantung', name: 'TV Kabinet Gantung', desc: 'Standar ketinggian 20 cm × lebar 40 cm · dihitung per m′ lebar', price: 2500000, unit: "m'", useWidth: true },
          { id: 'tv-duduk', name: 'TV Kabinet Duduk', desc: 'Standar ketinggian 60 cm × lebar 50 cm · dihitung per m′ lebar', price: 2800000, unit: "m'", useWidth: true, mutexWith: 'tv-gantung' }
        ],
        defaultActive: ['backdrop']
      }
    };
    var SPEC_COMMON = 'Multipleks 18/15/9 mm · HPL setara Taco · Engsel & rel Soft Close Taco/Huben';
    var WIDTH_PRESETS = [{ label: '1,2 m', val: 1.2 }, { label: '1,6 m', val: 1.6 }, { label: '2 m', val: 2 }, { label: '2,4 m', val: 2.4 }];
    var state = { cat: 'kitchen', active: {} };
    DATA.kitchen.defaultActive.forEach(function (id) { state.active[id] = true; });

    function presetHTML(list) {
      return list.map(function (p) { return '<button class="est-preset" type="button" data-val="' + p.val + '">' + p.label + '</button>'; }).join('');
    }
    function renderComps() {
      var cfg = DATA[state.cat];
      if (!cfg.comps) { compsField.hidden = true; compsEl.textContent = ''; return; }
      compsField.hidden = false;
      compsEl.innerHTML = cfg.comps.map(function (c) {
        return '<label class="est-comp" data-id="' + c.id + '"><input type="checkbox" data-id="' + c.id + '" />' +
          '<span class="est-comp-body"><span class="est-comp-name">' + c.name + '</span><span class="est-comp-desc">' + c.desc + '</span></span></label>';
      }).join('');
      syncComps();
    }
    function syncComps() {
      $$('.est-comp', compsEl).forEach(function (l) {
        var on = !!state.active[l.getAttribute('data-id')];
        l.classList.toggle('active', on);
        var inp = $('input', l);
        if (inp) inp.checked = on;
      });
    }
    function renderPhoto() {
      var cfg = DATA[state.cat];
      if (!photoEl) return;
      photoEl.innerHTML = '<img src="' + cfg.photo + '" alt="' + cfg.photoCaption + '" loading="lazy" decoding="async" /><span class="est-photo-cap">' + cfg.photoCaption + '</span>';
    }
    function fill(r) {
      if (!r) return;
      var min = parseFloat(r.min) || 0;
      var max = parseFloat(r.max) || 1;
      var v = clamp(parseFloat(r.value) || 0, min, max);
      r.style.setProperty('--fill', ((v - min) / (max - min || 1)) * 100 + '%');
    }
    function markPresets(el, val) {
      if (!el) return;
      $$('.est-preset', el).forEach(function (b) { b.classList.toggle('is-on', Math.abs(parseFloat(b.getAttribute('data-val')) - val) < 0.001); });
    }

    var shownVal = null;
    var raf = 0;
    function showTotal(to) {
      var txt = function (v) { return v > 0 ? fmtJt(v) : '0'; };
      if (shownVal === null || REDUCED) { shownVal = to; minEl.textContent = txt(to); return; }
      var from = shownVal;
      var t0 = performance.now();
      cancelAnimationFrame(raf);
      (function step(t) {
        var p = Math.min(1, (t - t0) / 520);
        var e = 1 - Math.pow(1 - p, 3);
        shownVal = p >= 1 ? to : from + (to - from) * e;
        minEl.textContent = txt(shownVal);
        if (p < 1) raf = requestAnimationFrame(step);
      })(t0);
    }

    function update() {
      var cfg = DATA[state.cat];
      var size = parseFloat(sizeEl.value) || 0;
      var width = parseFloat(widthEl.value) || 0;
      unitLbl.textContent = '(' + cfg.unitLong + ')';
      inputUnit.textContent = cfg.unit;
      hintEl.textContent = cfg.hint;

      var total = 0;
      var parts = [];
      var needsWidth = false;
      if (cfg.comps) {
        var active = cfg.comps.filter(function (c) { return state.active[c.id]; });
        active.forEach(function (c) {
          if (c.useWidth) { total += c.price * width; needsWidth = true; }
          else total += c.price * size;
        });
        parts = active.map(function (c) { return c.useWidth ? c.name + ' ' + String(width).replace('.', ',') + ' m′' : c.name; });
      } else {
        total = cfg.flat.price * size;
        parts = [cfg.flat.name];
      }
      widthField.hidden = !needsWidth;
      showTotal(total);
      minFull.textContent = RP(total);
      var sStr = sizeStr(size, cfg.unit);
      detail.textContent = parts.length
        ? cfg.label + ' · ' + parts.join(' + ') + ' · ' + sStr
        : cfg.label + ' · ' + sStr + ' · belum ada komponen dipilih';
      scope.textContent = SPEC_COMMON;
      fill(rangeEl);
      fill(widthRange);
      markPresets(presetsEl, size);
      markPresets(widthPresets, width);
    }

    function setCat(c, k) {
      var id = c.getAttribute('data-cat');
      if (id === state.cat || !DATA[id]) return;
      cats.forEach(function (x) {
        var on = x === c;
        x.classList.toggle('active', on);
        x.setAttribute('aria-selected', on ? 'true' : 'false');
        x.tabIndex = on ? 0 : -1;
      });
      if (tabs) tabs.style.setProperty('--t', k);
      state.cat = id;
      var cfg = DATA[id];
      state.active = {};
      (cfg.defaultActive || []).forEach(function (a) { state.active[a] = true; });
      var def = cfg.presets[Math.floor(cfg.presets.length / 2)].val;
      var max = cfg.unit === 'm²' ? 30 : 10;
      [sizeEl, rangeEl].forEach(function (el) { if (!el) return; el.min = 1; el.max = max; el.step = 0.1; el.value = def; });
      presetsEl.innerHTML = presetHTML(cfg.presets);
      renderComps();
      renderPhoto();
      update();
    }
    cats.forEach(function (c, k) {
      c.tabIndex = k === 0 ? 0 : -1;
      c.addEventListener('click', function () { setCat(c, k); });
      c.addEventListener('keydown', function (e) {
        var d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
        if (!d) return;
        e.preventDefault();
        var n = (k + d + cats.length) % cats.length;
        cats[n].focus();
        setCat(cats[n], n);
      });
    });

    compsEl.addEventListener('change', function (e) {
      var input = e.target;
      if (!input || input.type !== 'checkbox') return;
      var cfg = DATA[state.cat];
      var id = input.getAttribute('data-id');
      var comp = null;
      cfg.comps.forEach(function (c) { if (c.id === id) comp = c; });
      if (!comp) return;
      if (input.checked) {
        state.active[id] = true;
        if (comp.mutexWith) delete state.active[comp.mutexWith];
        cfg.comps.forEach(function (c) { if (c.mutexWith === id) delete state.active[c.id]; });
      } else delete state.active[id];
      syncComps();
      update();
    });

    presetsEl.addEventListener('click', function (e) {
      var b = e.target.closest && e.target.closest('.est-preset');
      if (!b) return;
      sizeEl.value = b.getAttribute('data-val');
      if (rangeEl) rangeEl.value = sizeEl.value;
      update();
    });
    if (rangeEl) rangeEl.addEventListener('input', function () { sizeEl.value = rangeEl.value; update(); });
    sizeEl.addEventListener('input', function () { if (rangeEl) rangeEl.value = sizeEl.value; update(); });

    if (widthPresets) {
      widthPresets.innerHTML = presetHTML(WIDTH_PRESETS);
      widthPresets.addEventListener('click', function (e) {
        var b = e.target.closest && e.target.closest('.est-preset');
        if (!b) return;
        widthEl.value = b.getAttribute('data-val');
        if (widthRange) widthRange.value = widthEl.value;
        update();
      });
    }
    if (widthRange) widthRange.addEventListener('input', function () { widthEl.value = widthRange.value; update(); });
    widthEl.addEventListener('input', function () { if (widthRange) widthRange.value = widthEl.value; update(); });

    presetsEl.innerHTML = presetHTML(DATA.kitchen.presets);
    renderComps();
    renderPhoto();
    update();
  });

  // ---------------------------------------------------------------- FAQ buka-tutup halus
  safe('faq', function () {
    if (REDUCED) return;
    $$('[data-faq] .faq-item').forEach(function (d) {
      var sum = $('summary', d);
      var body = $('.faq-body', d);
      if (!sum || !body || !body.animate) return;
      var isOpen = d.open;
      var anim = null;
      sum.addEventListener('click', function (e) {
        e.preventDefault();
        var from = body.offsetHeight;
        if (anim) { anim.cancel(); anim = null; }
        isOpen = !isOpen;
        if (isOpen) {
          d.open = true;
          var h = body.scrollHeight;
          anim = body.animate([{ height: from + 'px', opacity: from ? 1 : 0 }, { height: h + 'px', opacity: 1 }], { duration: 560, easing: 'cubic-bezier(.19,1,.22,1)' });
        } else {
          anim = body.animate([{ height: from + 'px', opacity: 1 }, { height: '0px', opacity: 0 }], { duration: 420, easing: 'cubic-bezier(.77,0,.18,1)' });
        }
        anim.onfinish = function () {
          anim = null;
          if (!isOpen) d.open = false;
          measureSoon();
        };
      });
    });
  });

  // ---------------------------------------------------------------- tombol kontak mengambang
  safe('dock', function () {
    var dock = $('[data-dock]');
    if (!dock) return;
    var blocked = 0;
    var on = null;
    // Sembunyikan saat ajakan konsultasi besar sedang tampil (tombolnya sudah ada di sana)
    var blockers = $$('.cta-final, .cta-box');
    if (HAS_IO && blockers.length) {
      var seen = [];
      var bio = new IntersectionObserver(function (es) {
        es.forEach(function (en) {
          var i = seen.indexOf(en.target);
          if (en.isIntersecting && i < 0) seen.push(en.target);
          if (!en.isIntersecting && i >= 0) seen.splice(i, 1);
        });
        blocked = seen.length;
        invalidate();
      }, { rootMargin: '-30% 0px -30% 0px' });
      blockers.forEach(function (b) { bio.observe(b); });
    }
    tasks.push(function (y) {
      var want = y > Math.max(360, heroH * 0.7) && !blocked;
      if (want !== on) { on = want; dock.classList.toggle('is-on', want); }
    });
  });

  // ---------------------------------------------------------------- garis proses
  safe('process', function () {
    var tr = $('[data-proc]');
    var line = tr && $('.proc-line i', tr);
    if (!line) return;
    if (REDUCED) { line.style.setProperty('--p', '1'); return; }
    tasks.push(function () {
      var r = tr.getBoundingClientRect();
      if (r.bottom < -50 || r.top > vh + 50) return;
      line.style.setProperty('--p', clamp((vh * 0.8 - r.top) / (r.height * 0.75), 0, 1).toFixed(3));
    });
  });

  // ---------------------------------------------------------------- kursor "Lihat" & sorotan kartu
  safe('cursor', function () {
    if (!FINE || REDUCED) return;
    var cur = $('#cur');
    $$('[data-spot]').forEach(function (g) {
      g.addEventListener('pointermove', function (e) {
        var c = e.target.closest && e.target.closest('.why-card');
        if (!c) return;
        var r = c.getBoundingClientRect();
        c.style.setProperty('--mx', (e.clientX - r.left).toFixed(0) + 'px');
        c.style.setProperty('--my', (e.clientY - r.top).toFixed(0) + 'px');
      }, { passive: true });
    });
    if (!cur) return;
    var x = -200, y = -200, cx = -200, cy = -200, on = false, seen = false;
    var setOn = function (v) { if (v !== on) { on = v; cur.classList.toggle('is-on', v); } };
    doc.addEventListener('pointermove', function (e) {
      if (e.pointerType && e.pointerType !== 'mouse') return;
      x = e.clientX; y = e.clientY;
      if (!seen) { seen = true; cx = x; cy = y; }
      setOn(!!(e.target.closest && e.target.closest('[data-cursor]')) && !lbOpen);
      request();
    }, { passive: true });
    doc.addEventListener('mouseout', function (e) { if (!e.relatedTarget) setOn(false); });
    // Saat halaman bergeser, cek lagi elemen di bawah kursor
    tasks.push(function () {
      if (!seen || lbOpen) { setOn(false); return; }
      var el = doc.elementFromPoint(x, y);
      setOn(!!(el && el.closest && el.closest('[data-cursor]')));
    });
    anims.push(function () {
      if (!seen) return false;
      cx += (x - cx) * 0.22;
      cy += (y - cy) * 0.22;
      cur.style.transform = 'translate3d(' + cx.toFixed(1) + 'px,' + cy.toFixed(1) + 'px,0)';
      return Math.abs(x - cx) > 0.2 || Math.abs(y - cy) > 0.2;
    });
  });

  // ---------------------------------------------------------------- mulai
  measure();
  window.addEventListener('scroll', request, { passive: true });
  window.addEventListener('resize', measureSoon);
  window.addEventListener('load', function () {
    measure();
    if (location.hash.length > 1) {
      var t = doc.getElementById(decodeURIComponent(location.hash.slice(1)));
      if (t) scrollToTarget(t, true);
    }
  });
  if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(measure);
  if ('ResizeObserver' in window) {
    var lastH = 0;
    new ResizeObserver(function () {
      var h = doc.body.scrollHeight;
      if (Math.abs(h - lastH) > 2) { lastH = h; measureSoon(); }
    }).observe(doc.body);
  }
  onMQ(DESKTOP, measure);
  request();

  // Lenis: scroll halus khusus komputer dengan mouse/trackpad
  if (FINE && !REDUCED) {
    var s = doc.createElement('script');
    s.src = '/assets/js/lenis.min.js?v=' + VERSION;
    s.async = true;
    s.onload = function () {
      safe('lenis', function () {
        if (!window.Lenis) return;
        lenis = new window.Lenis({ lerp: 0.1, smoothWheel: true, wheelMultiplier: 1, autoRaf: false });
        if (Object.keys(locks).length) lenis.stop();
        loopRunning = true;
        (function loop(t) {
          lenis.raf(t);
          frame(t);
          requestAnimationFrame(loop);
        })(performance.now());
      });
    };
    doc.head.appendChild(s);
  }
})();
