{
  const pp = document.getElementById('pp');
  if (pp) {
    const scroller = document.getElementById('pp-scroll');
    const btn = document.getElementById('pp-play');
    const monthEl = document.getElementById('pp-month');
    const cap = document.getElementById('pp-caption');
    const count = document.querySelector('.pp-big b');
    const MAX = 16, DUR = 11000;
    const STORY = [
      [0, 'Conventional: interviewing architects. Portfolio: choosing a finished plan from The Collective and making it yours.'],
      [4, 'Portfolio: the home construction agreement is signed. Conventional: still interviewing architects.'],
      [5, 'Conventional: pre-design begins. Portfolio: agreement in place.'],
      [6, 'Portfolio: building permits. Conventional: conceptual design.'],
      [7, 'The Portfolio home breaks ground on your Claim. Conventional: the first design review.'],
      [8, 'Conventional: preliminary drawings and contractor interviews. Portfolio: under construction.'],
      [10, 'Conventional: final drawings, then bidding and pricing. Portfolio: still building.'],
      [14, 'Conventional: building permits at last.'],
      [15, 'The conventional home breaks ground — eight months behind the Portfolio home.'],
      [16, 'The Portfolio home has been under construction for nine months by the time the conventional home breaks ground.']
    ];
    let t = MAX, raf = 0, t0 = 0, playing = false, played = false;
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const setH = () => pp.style.setProperty('--ph', (pp.querySelector('.pp-inner').offsetHeight - 6) + 'px');
    function render() {
      pp.style.setProperty('--t', t.toFixed(3));
      const m = Math.min(MAX, Math.floor(t + 1e-6));
      monthEl.textContent = t <= 0.02 ? 'Start' : 'Month ' + m;
      let line = STORY[0][1]; for (const [k, s] of STORY) if (t >= k - 1e-6) line = s;
      if (cap.textContent !== line) cap.textContent = line;
      if (count) count.parentElement.classList.toggle('hit', t >= 15);
      if (playing && scroller.scrollWidth > scroller.clientWidth + 24) {
        const track = pp.querySelector('.pp-axis .pp-track');
        const x = track.offsetLeft + track.offsetWidth * t / MAX;
        scroller.scrollLeft = Math.max(0, x - scroller.clientWidth * 0.6);
      }
    }
    function step(now) {
      if (!t0) t0 = now;
      t = Math.min(MAX, (now - t0) / DUR * MAX);
      render();
      if (t < MAX) raf = requestAnimationFrame(step);
      else { playing = false; pp.style.setProperty('--phv', 0); btn.textContent = 'Replay the timeline'; }
    }
    function play() {
      cancelAnimationFrame(raf); setH(); playing = true; played = true; t = 0; t0 = 0;
      pp.style.setProperty('--phv', 1); btn.textContent = 'Pause'; scroller.scrollLeft = 0;
      raf = requestAnimationFrame(step);
    }
    function pause() { cancelAnimationFrame(raf); playing = false; btn.textContent = 'Resume'; }
    function resume() { playing = true; btn.textContent = 'Pause'; t0 = performance.now() - t / MAX * DUR; raf = requestAnimationFrame(step); }
    btn.addEventListener('click', () => { if (playing) pause(); else if (t > 0 && t < MAX) resume(); else play(); });
    window.addEventListener('resize', setH);
    render();
    if (!reduce && 'IntersectionObserver' in window) {
      const io = new IntersectionObserver(es => { es.forEach(e => { if (e.isIntersecting && !played) { play(); io.disconnect(); } }); }, { threshold: 0.35 });
      io.observe(pp);
    }
  }
}
