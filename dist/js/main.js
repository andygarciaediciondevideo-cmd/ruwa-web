(function () {
  'use strict';

  // header con fondo al bajar
  var top = document.getElementById('top');
  function onScroll() { top.classList.toggle('is-solid', window.scrollY > 40); }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // aparición al hacer scroll
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } });
  }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' }) : null;
  document.querySelectorAll('.reveal').forEach(function (el) { io ? io.observe(el) : el.classList.add('is-in'); });

  // tarjetas de trabajos: preview al pasar el mouse (o al verse en celular)
  var works = document.querySelectorAll('.work');
  function play(w) {
    var v = w.querySelector('video');
    if (!v.src) v.src = v.dataset.src;
    var p = v.play(); if (p && p.then) p.then(function () { w.classList.add('is-playing'); }).catch(function () {});
  }
  function stop(w) { var v = w.querySelector('video'); v.pause(); w.classList.remove('is-playing'); }
  var hover = window.matchMedia('(hover: hover)').matches;
  works.forEach(function (w) {
    if (hover) {
      w.addEventListener('mouseenter', function () { play(w); });
      w.addEventListener('mouseleave', function () { stop(w); });
    }
  });
  if (!hover && 'IntersectionObserver' in window) {
    var vio = new IntersectionObserver(function (es) {
      es.forEach(function (e) { e.isIntersecting ? play(e.target) : stop(e.target); });
    }, { threshold: 0.7 });
    works.forEach(function (w) { vio.observe(w); });
  }

  // filtros
  document.querySelectorAll('.flt').forEach(function (b) {
    b.addEventListener('click', function () {
      document.querySelectorAll('.flt').forEach(function (x) { x.classList.toggle('is-on', x === b); });
      var f = b.dataset.f;
      works.forEach(function (w) {
        var show = f === '*' || (' ' + w.dataset.cats + ' ').indexOf(' ' + f + ' ') > -1;
        w.classList.toggle('is-hidden', !show);
        if (show) w.classList.add('is-in');
      });
    });
  });

  // reproductor
  var dlg = document.getElementById('player');
  var pv = dlg.querySelector('.player-video');
  function openPlayer(btn) {
    pv.poster = btn.dataset.poster || '';
    pv.src = btn.dataset.video;
    dlg.querySelector('.player-title').textContent = btn.dataset.title || '';
    dlg.querySelector('.player-desc').textContent = btn.dataset.desc || '';
    dlg.classList.remove('is-vertical');
    pv.onloadedmetadata = function () { dlg.classList.toggle('is-vertical', pv.videoHeight > pv.videoWidth); };
    if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');
    pv.muted = false;
    var p = pv.play(); if (p && p.catch) p.catch(function () {});
  }
  function closePlayer() { pv.pause(); pv.removeAttribute('src'); pv.load(); if (dlg.close) dlg.close(); else dlg.removeAttribute('open'); }
  document.querySelectorAll('[data-video]').forEach(function (b) {
    b.addEventListener('click', function () { openPlayer(b); });
  });
  dlg.querySelector('.player-close').addEventListener('click', closePlayer);
  dlg.addEventListener('click', function (e) { if (e.target === dlg) closePlayer(); });
  dlg.addEventListener('cancel', function (e) { e.preventDefault(); closePlayer(); });

  // reel kinético: botón de sonido
  var ph = document.querySelector('.phone-video'), ps = document.querySelector('.phone-sound');
  if (ph && ps) ps.addEventListener('click', function () {
    ph.muted = !ph.muted; if (!ph.muted) { ph.currentTime = 0; ph.play(); }
    ps.classList.toggle('is-on', !ph.muted);
    ps.setAttribute('aria-label', ph.muted ? 'Activar sonido' : 'Silenciar');
  });
})();
