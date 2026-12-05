/* Shared behaviour for all Railway History articles. */
(function () {
  // Hover/focus tooltips for chart marks
  var tip = document.getElementById('tip');
  function show(t, x, y) { tip.textContent = t; tip.style.opacity = 1; tip.style.left = Math.max(4, Math.min(x, innerWidth - 270)) + 'px'; tip.style.top = y + 'px'; }
  function hide() { if (tip) tip.style.opacity = 0; }
  if (tip) {
    document.querySelectorAll('[data-tip]').forEach(function (n) {
      n.addEventListener('mousemove', function (e) { show(n.getAttribute('data-tip'), e.clientX + 14, e.clientY + 14); });
      n.addEventListener('mouseleave', hide);
      n.addEventListener('focus', function () { var r = n.getBoundingClientRect(); show(n.getAttribute('data-tip'), r.left, r.bottom + 6); });
      n.addEventListener('blur', hide);
      n.addEventListener('click', function (e) { show(n.getAttribute('data-tip'), Math.min(e.clientX, innerWidth - 270), e.clientY + 14); setTimeout(hide, 2600); });
    });
  }

  // Footnote popovers: tap [n] to read the note in place; "Go to note" jumps.
  var pop = document.createElement('div');
  pop.id = 'refpop';
  document.body.appendChild(pop);
  function closePop() { pop.style.display = 'none'; }
  document.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('sup.ref a') : null;
    if (!a) { if (!e.target.closest || !e.target.closest('#refpop')) closePop(); return; }
    var id = (a.getAttribute('href') || '').slice(1);
    var li = document.getElementById(id);
    if (!li) return;
    e.preventDefault();
    var c = li.cloneNode(true);
    var br = c.querySelector('.backrefs'); if (br) br.remove();
    pop.innerHTML = '';
    var body = document.createElement('div');
    body.innerHTML = '<b>[' + id.replace(/^n/, '') + ']</b> ' + c.innerHTML;
    pop.appendChild(body);
    var go = document.createElement('a');
    go.className = 'rp-go'; go.href = '#' + id; go.textContent = 'Go to note';
    go.addEventListener('click', closePop);
    pop.appendChild(go);
    pop.style.display = 'block';
  });
  window.addEventListener('scroll', function () { if (pop.style.display === 'block') closePop(); }, { passive: true });
})();
