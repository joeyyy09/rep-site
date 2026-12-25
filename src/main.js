import { next, fmt } from './rules.js';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, cl = x => Math.min(1, Math.max(0, x)), lerp = (a, b, p) => a + (b - a) * p;
if (!calm) document.documentElement.classList.add('on');

// Slide sections into place as they arrive
if (!calm) { const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' }); $$('.rv').forEach(e => io.observe(e)); }

// Hero: a dumbbell on springs. Tap it to do a rep; ten reps and the weight goes up, like in the app.
const lift = $('.lift');
if (lift) {
  const parts = $$('.plate', lift).map(el => ({ el, k: ((+el.dataset.x - 54) / 21) ** 2, y: 0, v: 0 }));
  let y = 0, v = 0, reps = 0, kg = 25, mine = false, seen = true, raf = 0, last = 0;
  const n = $('.tally b'), msg = $('.tally > span'), extra = $$('.extra', lift);
  const frame = now => {
    const dt = Math.min(.032, (now - last) / 1000 || .016); last = now; let busy = 0;
    for (let s = 0; s < 4; s++) { const h = dt / 4; v += (-190 * y - 13 * v) * h; y += v * h;
      for (const p of parts) { p.v += (-(620 / (1 + p.k)) * (p.y - y) - 15 * p.v + 15 * v) * h; p.y += p.v * h; } }
    for (const p of parts) { p.el.style.transform = `translateY(${p.y.toFixed(3)}px)`; busy += Math.abs(p.v) + Math.abs(p.y); }
    raf = busy + Math.abs(v) > .05 && seen ? requestAnimationFrame(frame) : 0;
  };
  const push = f => { v -= f; if (!raf && !calm) { last = performance.now(); raf = requestAnimationFrame(frame); } };
  const rep = () => { reps++; push(150);
    if (reps > 10) { reps = 1; }
    if (reps === 10) { kg += 2.5; const e = extra.shift(); if (e) e.style.opacity = 1; msg.textContent = `of 10. Next time: ${fmt(kg)} kg`; } else msg.textContent = `of 10 at ${fmt(kg)} kg`;
    n.textContent = reps; };
  lift.addEventListener('click', () => { mine = true; rep(); });
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; }).observe(lift);
  // A few reps to show it moves, then it stays still until you tap
  if (!calm) { let demo = 0; const id = setInterval(() => { if (mine || ++demo > 4) clearInterval(id); else if (seen && !document.hidden) push(95); }, 1400); }
}

// Scroll stage: scenes sit exactly on top of each other, and scrolling wipes from one to the next
const stage = $('.stage');
if (stage && !calm) {
  const sc = $$('.scene', stage), top = () => $('.nav').offsetHeight; let cur = 0, raf = 0;
  const target = () => { const r = stage.getBoundingClientRect(); return cl((top() - r.top) / (r.height - innerHeight + top())) * (sc.length - 1); };
  const paint = () => { const t = target(); cur += (t - cur) * .16; if (Math.abs(t - cur) < .001) cur = t;
    sc.forEach((el, i) => { const raw = cl((cur - (i - 1) - .28) / .6), p = raw * raw * (3 - 2 * raw); // dwell on each scene, wipe between
      if (i) el.style.clipPath = `inset(${((1 - p) * 100).toFixed(2)}% 0 0 0)`; el.style.visibility = i && !p ? 'hidden' : 'visible';
      const m = $('.mk', el); m.style.transform = `translateY(${((innerWidth < 821 ? -8 : -16) * Math.sin(Math.PI * (cur % 1))).toFixed(1)}px)`; });
    dots.forEach((d, i) => i === Math.round(cur) ? d.setAttribute('aria-current', 'step') : d.removeAttribute('aria-current'));
    raf = cur === t ? 0 : requestAnimationFrame(paint); };
  const dots = $$('.dots button', stage);
  dots.forEach((d, i) => d.addEventListener('click', () => { const r = stage.getBoundingClientRect(); scrollTo({ top: scrollY + r.top - top() + i / (sc.length - 1) * (r.height - innerHeight + top()), behavior: 'smooth' }); }));
  const kick = () => { if (!raf) raf = requestAnimationFrame(paint); };
  addEventListener('scroll', kick, { passive: true }); addEventListener('resize', kick); cur = target(); paint();
}

// Phone screens: the lifter presses and the rest ring runs, only while visible
const arm = $('#arm'), ring = $('#rest'), clock = $('#clock');
if (arm && !calm) {
  const io2 = { on: false }; new IntersectionObserver(([e]) => { io2.on = e.isIntersecting; if (e.isIntersecting) requestAnimationFrame(tick); }).observe(stage);
  const ease = x => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2;
  function tick(now) { if (!io2.on) return; const c = now / 1900 % 1, p = c < .4 ? ease(c / .4) : 1 - ease((c - .4) / .6);
    const a = [-16, -128], h = [lerp(36, 101, p), -118], dx = h[0] - a[0], dy = h[1] - a[1], d = Math.hypot(dx, dy), m = Math.sqrt(Math.max(0, 3600 - d * d / 4)), e = [a[0] + dx / 2 - dy / d * m, a[1] + dy / 2 + dx / d * m];
    arm.setAttribute('d', `M${a}L${e}L${h}`); $('#lever').setAttribute('d', `M40-262L${h[0] + 4}-160V-92`); $('#stack').setAttribute('transform', `translate(0 ${-46 * p})`);
    const s = 120 - now / 90 % 121 | 0; ring.style.strokeDashoffset = 100 - s / 1.2; clock.textContent = `${s / 60 | 0}:${String(s % 60).padStart(2, '0')}`;
    requestAnimationFrame(tick); }
}

// Meals: tick one, the rings fill
const meals = $$('.meal');
if (meals.length) {
  const upd = () => { const on = meals.filter(m => m.getAttribute('aria-pressed') === 'true'), k = on.reduce((s, m) => s + +m.dataset.k, 0), p = on.reduce((s, m) => s + +m.dataset.p, 0);
    $('#k').textContent = k.toLocaleString('en-US'); $('#p').textContent = p + ' g'; $('#rk').style.strokeDashoffset = 100 - cl(k / 2800) * 100; $('#rp').style.strokeDashoffset = 100 - cl(p / 120) * 100; };
  meals.forEach(m => m.addEventListener('click', () => { m.setAttribute('aria-pressed', m.getAttribute('aria-pressed') !== 'true'); upd(); })); upd();
}

// Next-weight calculator
const form = $('#calc');
if (form) {
  const run = () => { const f = new FormData(form), num = k => parseFloat(f.get(k)), o = $('#out'), sets = f.getAll('r').map(parseFloat);
    const v = { kg: num('kg'), step: num('step'), lo: num('lo'), hi: num('hi'), sets, rir: f.get('rir'), toughBefore: f.has('tough') };
    if ([v.kg, v.step, v.lo, v.hi, ...sets].some(x => !(x >= 0)) || v.hi < v.lo) { $('b i', o).textContent = '–'; $('p', o).textContent = 'Fill in every box. The low end of the range can’t be above the high end.'; return; }
    const r = next(v); $('b i', o).textContent = fmt(r.kg); $('p', o).textContent = r.why; o.style.setProperty('--c', { up: 'var(--ember)', stay: 'var(--legs)', down: 'var(--pull)' }[r.kind]);
    if (!calm) $('b', o).animate([{ transform: 'translateY(-14px)' }, { transform: 'none' }], { duration: 450, easing: 'cubic-bezier(.2,1.6,.4,1)' }); };
  form.addEventListener('input', run); form.addEventListener('submit', e => e.preventDefault()); run();
}

// Form videos load from YouTube only after a click
$$('button.yt').forEach(b => b.addEventListener('click', () => { const f = document.createElement('iframe'); f.className = 'yt'; f.title = b.dataset.t; f.allow = 'autoplay; encrypted-media; fullscreen'; f.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(b.dataset.id)}?autoplay=1&rel=0`; b.replaceWith(f); f.focus(); }));

// Tour: our own play button first, the browser's controls once it's playing
const vid = $('.tour video');
if (vid) { vid.controls = false; const b = document.createElement('button'); b.type = 'button'; b.className = 'play'; b.innerHTML = '<i></i>'; b.setAttribute('aria-label', 'Play the tour, 98 seconds'); vid.after(b);
  b.addEventListener('click', () => { b.remove(); vid.controls = true; vid.play(); vid.focus({ preventScroll: true }); }); }

// The phone menu closes after a choice, a tap elsewhere or Escape
const menu = $('.menu');
document.addEventListener('click', e => { if (menu.open && (!menu.contains(e.target) || e.target.closest('a'))) menu.open = false; });
document.addEventListener('keydown', e => { if (e.key === 'Escape' && menu.open) { menu.open = false; $('summary', menu).focus(); } });

// Feature groups fold up on phones
const small = matchMedia('(max-width: 820px)'), fold = () => $$('.grp').forEach((g, i) => { g.open = !small.matches || i === 0; }); fold(); small.addEventListener('change', fold);

// An APK is no use on a computer or an iPhone, so there the hero button leads to the QR code and install notes instead
if (!/Android/i.test(navigator.userAgent)) $$('[data-get]').forEach(a => { a.href = '#get'; });
