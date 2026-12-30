{
  // frames/ holds the film as 000.webp to 239.webp. Every second picture is enough on a phone.
  const STEP = matchMedia('(max-width: 760px), (max-height: 480px)').matches ? 2 : 1, COUNT = 240 / STEP;
  const src = (i) => `frames/${String(i * STEP).padStart(3, '0')}.webp`;
  const $ = (s) => document.querySelector(s);
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  // Interpolate [position, value] pairs
  const along = (keys, t) => {
    let i = keys.findIndex((k) => k[0] > t);
    if (i < 0) return keys[keys.length - 1][1];
    if (!i) return keys[0][1];
    const [a, x] = keys[i - 1], [b, y] = keys[i];
    return x + (y - x) * (t - a) / (b - a);
  };

  /* ---------- the walk ---------- */
  const PARTS = [['River', 0], ['Climb', .13], ['Living', .285], ['Kitchen', .40], ['Corridor', .515], ['Bedroom', .635], ['Balcony', .755], ['Dusk', .875]];
  // Where a narrow screen should look in each wide picture (0 left, 1 right)
  const FOCUS = [[0, .5], [.27, .5], [.32, .34], [.37, .3], [.42, .55], [.48, .45], [.55, .5], [.60, .5], [.66, .42], [.72, .4], [.79, .55], [.85, .5], [.89, .62], [.94, .5], [1, .5]];
  // Minutes after 5:40 pm, following the sun in the pictures
  const TIME = [[0, 0], [.285, 6], [.525, 15], [.685, 24], [.80, 38], [.88, 50], [1, 64]];

  const walk = $('#walk'), canvas = $('#film'), ctx = canvas.getContext('2d'), caps = [...document.querySelectorAll('.cap')];
  const frames = new Array(COUNT), bar = $('.bar');
  let shown = 0, drawn = -1, ticking = false, dirty = true;

  $('#jumps').innerHTML = PARTS.map(([n], i) => `<button type="button" data-i="${i}" aria-label="${n}">${n}</button>`).join('');
  const jumps = [...$('#jumps').children];
  const range = () => walk.offsetHeight - innerHeight;
  const target = () => clamp((scrollY - walk.offsetTop) / range(), 0, 1);

  const nearest = (i) => {
    for (let d = 0; d < COUNT; d++) {
      if (frames[i - d]?.ready) return i - d;
      if (frames[i + d]?.ready) return i + d;
    }
    return -1;
  };

  const draw = (t) => {
    const i = nearest(Math.round(t * (COUNT - 1)));
    if (i < 0 || (i === drawn && !dirty)) return;
    drawn = i; dirty = false;
    const im = frames[i], W = canvas.width, H = canvas.height, k = Math.max(W / im.naturalWidth, H / im.naturalHeight);
    const w = im.naturalWidth * k, h = im.naturalHeight * k, f = along(FOCUS, i / (COUNT - 1));
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(im, clamp(W / 2 - w * f, W - w, 0), (H - h) * .45, w, h);
  };

  const label = (t) => {
    caps.forEach((c) => c.classList.toggle('on', t >= +c.dataset.from && t <= +c.dataset.to));
    const m = 40 + Math.round(along(TIME, t));
    $('#clock').textContent = `${5 + Math.floor(m / 60)}:${String(m % 60).padStart(2, '0')}`;
    PARTS.forEach(([, a], i) => {
      const b = PARTS[i + 1]?.[1] ?? 1;
      jumps[i].style.setProperty('--p', clamp((t - a) / (b - a), 0, 1));
      if (t >= a && (t < b || b === 1)) jumps[i].setAttribute('aria-current', 'step'); else jumps[i].removeAttribute('aria-current');
    });
  };

  const tick = () => {
    if (document.documentElement.classList.contains('nofilm')) { ticking = false; return; }
    const goal = target(), gap = goal - shown;
    shown = Math.abs(gap) < .0006 ? goal : shown + gap * .16;      // the camera glides to a stop
    draw(shown); label(shown);
    if (shown !== goal) requestAnimationFrame(tick); else ticking = false;
  };
  const wake = () => {
    bar.classList.toggle('solid', scrollY > walk.offsetTop + range() + innerHeight * .9);
    if (document.documentElement.classList.contains('nofilm')) return;
    if (!ticking) { ticking = true; requestAnimationFrame(tick); }
  };
  const size = () => {
    const d = Math.min(devicePixelRatio || 1, 2);
    canvas.width = canvas.clientWidth * d; canvas.height = canvas.clientHeight * d; dirty = true; wake();
  };

  const nofilm = () => { document.documentElement.classList.add('nofilm'); caps.forEach((c, i) => c.classList.toggle('on', !i)); };

  // Coarse frames first, so the whole route can be scrubbed before every picture has arrived
  let order, done, failed;
  const next = () => {
    const i = order.shift();
    if (i === undefined) return;
    const im = new Image();
    let tries = 0;
    const after = () => {
      done++;
      $('#load').textContent = done < COUNT ? `Loading the walk, ${Math.round(done / COUNT * 100)}%` : '';
      if (failed > COUNT / 2) {
        order = []; $('#load').textContent = '';
        $('#why').textContent = 'The walkthrough pictures did not load. Check your connection.';
        $('#play').textContent = 'Load the walkthrough again';
        return nofilm();
      }
      dirty = true; wake(); next();
    };
    im.onload = () => { im.ready = true; after(); };
    im.onerror = () => {
      if (tries++ < 2) setTimeout(() => { im.src = src(i); }, 700 * tries);
      else { failed++; after(); }
    };
    im.src = src(i); frames[i] = im;
  };

  const film = () => {
    document.documentElement.classList.remove('nofilm');
    order = [0]; done = failed = 0;
    for (const step of [16, 8, 4, 2, 1]) for (let i = 0; i < COUNT; i += step) if (!order.includes(i)) order.push(i);
    shown = target(); size();
    for (let n = 0; n < 6; n++) next();
  };

  addEventListener('scroll', wake, { passive: true });
  addEventListener('resize', size);
  $('#jumps').addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return;
    const [, a] = PARTS[b.dataset.i];
    scrollTo({ top: walk.offsetTop + (a ? a + .035 : 0) * range(), behavior: still ? 'auto' : 'smooth' });
  });
  $('#play').addEventListener('click', () => { film(); scrollTo(0, 0); canvas.focus({ preventScroll: true }); });
  // A device set to reduce motion gets a still picture and a button that plays the walk
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (still) nofilm(); else film();

  /* ---------- the plan ---------- */
  const ROOMS = {
    living: ['Living room', 'A curved sofa, two armchairs and a travertine table, with sliding doors to the balcony.', 'Living room with a curved cream sofa, round rug and a picture of a setting sun'],
    kitchen: ['Kitchen and dining', 'The counter runs almost the full width of the room. The tall oven units stand at the far end, away from the table.', 'Oval dining table with six chairs in front of a stone kitchen island'],
    corridor: ['Corridor', 'Nine metres long, lined in oak, with a stone niche and a round mirror at the end.', 'Corridor with oak slats on the right and two framed pictures on the left'],
    bedroom: ['Bedroom', 'Oak and linen behind the bed, and a sliding door straight out to the balcony.', 'Bedroom with a linen headboard, a terracotta throw and doors to the balcony'],
    balcony: ['Balcony', 'It runs the full width of the home and is deepest outside the bedroom.', 'The river from the balcony with the sun low over the far bank'],
  };
  const pick = (id) => {
    const [, text, alt] = ROOMS[id];
    $('#shot').src = `stills/${id === 'balcony' ? 'view' : id}.webp`; $('#shot').alt = alt; $('#note').textContent = text;
    document.querySelectorAll('#floor [data-room]').forEach((r) => r.classList.toggle('on', r.dataset.room === id));
    document.querySelectorAll('#tabs button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.room === id));
  };
  $('#tabs').innerHTML = Object.entries(ROOMS).map(([id, [n]]) => `<button type="button" data-room="${id}">${n}</button>`).join('');
  $('#tabs').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) pick(b.dataset.room); });
  $('#floor').addEventListener('click', (e) => { const r = e.target.closest('[data-room]'); if (r) pick(r.dataset.room); });
  pick('living');
}
