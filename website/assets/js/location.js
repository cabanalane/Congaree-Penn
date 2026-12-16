// "Farm Location": tabs scroll the map strip; swiping the strip updates the tabs.
(function () {
  var strip = document.getElementById('loc-strip');
  if (!strip) return;
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.loc-tab'));
  var smooth = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function select(i, focus) {
    tabs.forEach(function (t, k) {
      var on = k === i;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.tabIndex = on ? 0 : -1;
      if (on && focus) t.focus();
    });
  }
  function go(i, focus) {
    select(i, focus);
    strip.scrollTo({ left: i * strip.clientWidth, behavior: smooth ? 'smooth' : 'auto' });
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { go(i, false); });
    t.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
        e.preventDefault();
        go((i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length, true);
      }
    });
  });
  var timer;
  strip.addEventListener('scroll', function () {
    clearTimeout(timer);
    timer = setTimeout(function () { select(Math.round(strip.scrollLeft / strip.clientWidth), false); }, 80);
  }, { passive: true });
})();
