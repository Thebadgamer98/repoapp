/* Zoomable schematic maps. Tapping a map in an article opens it full screen; pinch, double-tap, drag, +/- and Reset.
   The map stays vector (we move the SVG viewBox), so labels stay sharp at any zoom. Injected by ReaderActivity. */
(function () {
  if (window.__rhZoomMaps) return; window.__rhZoomMaps = 1;
  var MAXZ = 14, overlay = null, svg = null, base = null, vb = null, ptrs = {}, last = null, lastTap = null;

  function isMap(s) {
    if (s.closest('#rh-zm')) return false;
    var c = s.classList;
    if (c.contains('fig-map') || c.contains('lead-svg') || c.contains('sm-svg') || c.contains('map')) return true;
    return !!s.querySelector('.sm-town,.sm-name');
  }
  function setup() {
    [].forEach.call(document.querySelectorAll('svg'), function (s) {
      if (s.__zm || !isMap(s) || !s.getAttribute('viewBox')) return;
      s.__zm = 1; s.classList.add('zm-src');
      s.addEventListener('click', function (e) { e.preventDefault(); open(s); });
      var b = document.createElement('button'); b.type = 'button'; b.className = 'zm-hint';
      b.textContent = 'Tap map to zoom'; b.addEventListener('click', function () { open(s); });
      s.parentNode.insertBefore(b, s.nextSibling);
    });
  }
  function titleOf(s) {
    var f = s.closest('figure');
    var t = f && f.querySelector('figcaption b');
    if (t) return t.textContent.trim();
    var ib = s.closest('.infobox'); t = ib && ib.querySelector('.ib-title');
    if (t) return t.textContent.trim() + ' (map)';
    return ((s.getAttribute('aria-label') || 'Map').split('. ')[0]);
  }
  function captionOf(s) {
    var f = s.closest('figure'), c;
    if (f) { c = f.querySelector('figcaption'); if (c) { c = c.cloneNode(true); var b = c.querySelector('b'); if (b) b.remove(); return c.textContent.trim(); } }
    c = s.parentNode.querySelector('.ib-cap'); return c ? c.textContent.trim() : '';
  }
  function parseVB(s) { var a = s.getAttribute('viewBox').split(/[\s,]+/).map(Number); return { x: a[0], y: a[1], w: a[2], h: a[3] }; }
  function apply() { svg.setAttribute('viewBox', vb.x + ' ' + vb.y + ' ' + vb.w + ' ' + vb.h); }
  function clamp() {
    vb.w = Math.min(base.w, Math.max(base.w / MAXZ, vb.w)); vb.h = vb.w * base.h / base.w;
    vb.x = Math.min(base.x + base.w - vb.w, Math.max(base.x, vb.x));
    vb.y = Math.min(base.y + base.h - vb.h, Math.max(base.y, vb.y));
  }
  function toSvg(cx, cy) { var p = svg.createSVGPoint(); p.x = cx; p.y = cy; return p.matrixTransform(svg.getScreenCTM().inverse()); }
  function zoomAt(f, cx, cy) {            // f > 1 zooms in; keeps the point under the finger fixed
    var p = toSvg(cx, cy), nw = vb.w / f; nw = Math.min(base.w, Math.max(base.w / MAXZ, nw)); var k = nw / vb.w;
    vb.x = p.x - (p.x - vb.x) * k; vb.y = p.y - (p.y - vb.y) * k; vb.w = nw; vb.h = nw * base.h / base.w; clamp(); apply(); level();
  }
  function reset() { vb = { x: base.x, y: base.y, w: base.w, h: base.h }; apply(); level(); }
  function level() { var z = overlay.querySelector('.zm-lvl'); if (z) z.textContent = (base.w / vb.w).toFixed(1).replace(/\.0$/, '') + '×'; svg.style.setProperty('--zk', base.w / vb.w); }
  function unitsPerPx() { var r = svg.getBoundingClientRect(); return Math.max(vb.w / r.width, vb.h / r.height); }

  function down(e) { svg.setPointerCapture && svg.setPointerCapture(e.pointerId); ptrs[e.pointerId] = { x: e.clientX, y: e.clientY }; last = null;
    if (Object.keys(ptrs).length === 2) lastTap = null; }
  function move(e) {
    var p = ptrs[e.pointerId]; if (!p) return; var ids = Object.keys(ptrs);
    if (ids.length === 1) { var u = unitsPerPx(); vb.x -= (e.clientX - p.x) * u; vb.y -= (e.clientY - p.y) * u; clamp(); apply(); }
    else if (ids.length === 2) {
      var o = ptrs[ids[0] == e.pointerId ? ids[1] : ids[0]];
      var d0 = Math.hypot(p.x - o.x, p.y - o.y), d1 = Math.hypot(e.clientX - o.x, e.clientY - o.y);
      var u2 = unitsPerPx(), mx = (e.clientX + o.x) / 2, my = (e.clientY + o.y) / 2, pmx = (p.x + o.x) / 2, pmy = (p.y + o.y) / 2;
      vb.x -= (mx - pmx) * u2; vb.y -= (my - pmy) * u2; clamp();
      if (d0 > 0) zoomAt(d1 / d0, mx, my); else apply();
    }
    p.x = e.clientX; p.y = e.clientY; if (ids.length === 1) last = last || { moved: 0 }; 
  }
  function up(e) {
    var p = ptrs[e.pointerId], wasOne = Object.keys(ptrs).length === 1; delete ptrs[e.pointerId];
    if (!p || !wasOne) return;
    var t = Date.now();
    if (lastTap && t - lastTap.t < 320 && Math.hypot(e.clientX - lastTap.x, e.clientY - lastTap.y) < 30) {
      lastTap = null; if (vb.w < base.w * 0.95) reset(); else zoomAt(3, e.clientX, e.clientY);
    } else if (!moved(e)) lastTap = { t: t, x: e.clientX, y: e.clientY };
  }
  var downAt = null;
  function moved(e) { return downAt && Math.hypot(e.clientX - downAt.x, e.clientY - downAt.y) > 12; }

  function open(src) {
    close(); setup();
    overlay = document.createElement('div'); overlay.id = 'rh-zm';
    overlay.innerHTML = '<div class="zm-bar"><button class="zm-x" aria-label="Close">✕</button><div class="zm-title"></div>' +
      '<button class="zm-b" data-z="out" aria-label="Zoom out">−</button><span class="zm-lvl">1×</span>' +
      '<button class="zm-b" data-z="in" aria-label="Zoom in">+</button><button class="zm-b zm-reset">Reset</button></div>' +
      '<div class="zm-stage"></div><div class="zm-cap"></div>';
    overlay.querySelector('.zm-title').textContent = titleOf(src);
    var cap = captionOf(src), cp = overlay.querySelector('.zm-cap'); cp.textContent = cap ? cap + '  Pinch, double-tap or drag to explore.' : 'Pinch, double-tap or drag to explore.';
    svg = src.cloneNode(true); svg.classList.remove('zm-src'); svg.removeAttribute('width'); svg.removeAttribute('height'); svg.removeAttribute('style');
    svg.classList.add('zm-svg'); overlay.querySelector('.zm-stage').appendChild(svg);
    document.body.appendChild(overlay); document.documentElement.classList.add('zm-open');
    base = parseVB(src); vb = { x: base.x, y: base.y, w: base.w, h: base.h };
    svg.addEventListener('pointerdown', function (e) { if (!Object.keys(ptrs).length) downAt = { x: e.clientX, y: e.clientY }; down(e); });
    svg.addEventListener('pointermove', move); svg.addEventListener('pointerup', up); svg.addEventListener('pointercancel', function (e) { delete ptrs[e.pointerId]; });
    svg.addEventListener('wheel', function (e) { e.preventDefault(); zoomAt(e.deltaY < 0 ? 1.25 : 0.8, e.clientX, e.clientY); }, { passive: false });
    overlay.querySelector('.zm-x').onclick = close;
    overlay.querySelector('.zm-reset').onclick = reset;
    [].forEach.call(overlay.querySelectorAll('[data-z]'), function (b) { b.onclick = function () {
      var r = svg.getBoundingClientRect(); zoomAt(b.dataset.z === 'in' ? 1.6 : 1 / 1.6, r.left + r.width / 2, r.top + r.height / 2); }; });
    level(); if (window.RHPhotos && RHPhotos.zoomState) RHPhotos.zoomState(true);
  }
  function close() {
    if (!overlay) return false; overlay.remove(); overlay = svg = null; ptrs = {}; lastTap = null;
    document.documentElement.classList.remove('zm-open'); if (window.RHPhotos && RHPhotos.zoomState) RHPhotos.zoomState(false); return true;
  }
  window.__rhZoomClose = close; window.__rhZoomOpen = function (i) { setup(); var l = document.querySelectorAll('svg.zm-src'); if (l[i]) { l[i].scrollIntoView({ block: 'center', behavior: 'instant' }); open(l[i]); } };
  setup();
})();
