// "Farm Location": tabs scroll the map strip; swiping updates the tabs.
// A gentle tour moves through the four maps while the section is in view,
// and stops for good once a visitor takes over (tap, swipe, key, or Pause).
(function () {
  var strip = document.getElementById('loc-strip');
  if (!strip) return;
  var box = strip.closest('.loc');
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.loc-tab'));
  var play = document.getElementById('loc-play');
  var count = document.getElementById('loc-count');
  var prev = document.getElementById('loc-prev'), next = document.getElementById('loc-next');
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var STEP = 3000, cur = 0, timer = null, visible = false, stopped = false, auto = false;
  box.style.setProperty('--loc-step', STEP / 1000 + 's');
  function select(i, focus) {
    cur = i;
    tabs.forEach(function (t, k) {
      var on = k === i;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.tabIndex = on ? 0 : -1;
      if (on && focus) t.focus();
    });
    if (count) count.textContent = 'Map ' + (i + 1) + ' of ' + tabs.length;
  }
  function go(i, focus) {
    select(i, focus);
    auto = true;
    strip.scrollTo({ left: i * strip.clientWidth, behavior: reduced ? 'auto' : 'smooth' });
    setTimeout(function () { auto = false; }, 900);
  }
  function restartBar() {
    var t = tabs[cur]; box.classList.remove('is-touring'); void t.offsetWidth; box.classList.add('is-touring');
  }
  function tick() { go((cur + 1) % tabs.length, false); restartBar(); }
  function start() {
    if (stopped || timer || !visible || document.hidden) return;
    restartBar(); timer = setInterval(tick, STEP);
  }
  function pause() { clearInterval(timer); timer = null; box.classList.remove('is-touring'); }
  function stop() {
    stopped = true; pause();
    if (play) { play.textContent = 'Play'; play.setAttribute('aria-pressed', 'true'); play.setAttribute('aria-label', 'Play the map tour'); }
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { stop(); go(i, false); });
    t.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
        e.preventDefault(); stop();
        go((i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length, true);
      }
    });
  });
  if (next) next.addEventListener('click', function () { stop(); go((cur + 1) % tabs.length, false); });
  if (prev) prev.addEventListener('click', function () { stop(); go((cur + tabs.length - 1) % tabs.length, false); });
  if (play) play.addEventListener('click', function () {
    if (stopped) {
      stopped = false; play.textContent = 'Pause'; play.setAttribute('aria-pressed', 'false'); play.setAttribute('aria-label', 'Pause the map tour');
      tick(); start();
    } else stop();
  });
  ['pointerdown', 'wheel', 'touchstart'].forEach(function (ev) {
    strip.addEventListener(ev, stop, { passive: true });
  });
  box.addEventListener('mouseenter', pause);
  box.addEventListener('mouseleave', start);
  box.addEventListener('focusin', pause);
  box.addEventListener('focusout', start);
  document.addEventListener('visibilitychange', function () { document.hidden ? pause() : start(); });
  var t2;
  strip.addEventListener('scroll', function () {
    if (auto) return;
    clearTimeout(t2);
    t2 = setTimeout(function () { select(Math.round(strip.scrollLeft / strip.clientWidth), false); }, 80);
  }, { passive: true });
  if (reduced) { stop(); return; }
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (es) {
      visible = es[0].isIntersecting; visible ? start() : pause();
    }, { threshold: 0.5 }).observe(strip);
  }
})();
