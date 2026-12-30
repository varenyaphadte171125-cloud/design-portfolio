{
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
  // Positions below are places on the camera's route, 0 to 1. The film moves at an even speed on screen,
  // so its index (film.json) says which place each frame shows.
  const PARTS = [['River', 0], ['Climb', .13], ['Living', .285], ['Kitchen', .40], ['Corridor', .515], ['Bedroom', .635], ['Balcony', .755], ['Dusk', .875]];
  // Where a narrow screen should look in each wide picture (0 left, 1 right)
  const FOCUS = [[0, .5], [.27, .5], [.32, .34], [.37, .3], [.42, .55], [.48, .45], [.55, .5], [.60, .5], [.66, .42], [.72, .4], [.79, .55], [.85, .5], [.89, .62], [.94, .5], [1, .5]];
  // Minutes after 5:40 pm, following the sun in the pictures
  const TIME = [[0, 0], [.285, 6], [.525, 15], [.685, 24], [.80, 38], [.88, 50], [1, 64]];


  const small = matchMedia('(max-width: 760px), (max-height: 480px)').matches;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const root = document.documentElement, walk = $('#walk'), canvas = $('#film'), ctx = canvas.getContext('2d', { alpha: false });
  const caps = [...document.querySelectorAll('.cap')], bar = $('.bar');
  let film = null, places = [0, 1], shown = 0, last = 0, drawn = -1, ticking = false, dirty = true;

  $('#jumps').innerHTML = PARTS.map(([n], i) => `<button type="button" data-i="${i}" aria-label="${n}">${n}</button>`).join('');
  const jumps = [...$('#jumps').children];
  const range = () => walk.offsetHeight - innerHeight;
  const target = () => clamp((scrollY - walk.offsetTop) / range(), 0, 1);
  const place = (s) => { const x = s * (places.length - 1), i = Math.min(Math.floor(x), places.length - 2); return places[i] + (places[i + 1] - places[i]) * (x - i); };
  const scrollFor = (t) => { if (places.length < 3) return t; let i = places.findIndex((p) => p >= t); if (i < 0) i = places.length - 1; return i / (places.length - 1); };

  const paint = (im, w0, h0, t) => {
    const W = canvas.width, H = canvas.height, k = Math.max(W / w0, H / h0), w = w0 * k, h = h0 * k;
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(im, clamp(W / 2 - w * along(FOCUS, t), W - w, 0), (H - h) * .45, w, h);
  };
  const draw = (s) => {
    if (!film) return;
    const i = Math.round(s * (film.count - 1)), got = film.get(i);
    if (!got || (got.i === drawn && !dirty)) return;
    drawn = got.i; dirty = false; paint(got.im, film.w, film.h, place(s));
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

  const stopped = () => root.classList.contains('nofilm');
  const tick = (now) => {
    if (stopped()) { ticking = false; return; }
    const goal = target(), dt = Math.min(now - last || 16, 50); last = now;
    shown += (goal - shown) * (1 - Math.exp(-dt / 110));                // the camera glides to a stop, at the same pace on any screen
    if (Math.abs(goal - shown) < .0003) shown = goal;
    draw(shown); label(place(shown));
    if (shown !== goal) requestAnimationFrame(tick); else ticking = false;
  };
  const wake = () => {
    bar.classList.toggle('solid', scrollY > walk.offsetTop + range() + innerHeight * .9);
    if (!stopped() && !ticking) { ticking = true; last = performance.now(); requestAnimationFrame(tick); }
  };
  const size = () => {
    // No sharper than the film itself: more pixels only slow the drawing down
    const w = canvas.clientWidth, h = canvas.clientHeight, fw = film ? film.w : 1600;
    const d = Math.min(devicePixelRatio || 1, Math.max(1, 1.3 * Math.min(fw / Math.max(w, h * 1.5), 2)), 2);
    canvas.width = Math.round(w * d); canvas.height = Math.round(h * d); dirty = true; wake();
  };
  const loading = (p) => { $('#load').textContent = p < 1 ? `Loading the walk, ${Math.floor(p * 100)}%` : ''; };
  const nofilm = () => { root.classList.add('nofilm'); caps.forEach((c, i) => c.classList.toggle('on', !i)); };

  /* The film is one video file. Frames are decoded in groups of eight, a little ahead of the scroll and
     behind it, and kept as ready pictures, so moving either way never waits for the decoder. */
  const video = async (name) => {
    if (typeof VideoDecoder === 'undefined') throw new Error('no decoder');
    const ix = await (await fetch(name + '.json')).json(), config = { codec: ix.codec, codedWidth: ix.w, codedHeight: ix.h, description: Uint8Array.from(atob(ix.desc), (c) => c.charCodeAt(0)), optimizeForLatency: true };
    if (!(await VideoDecoder.isConfigSupported(config)).supported) throw new Error('format');
    const res = await fetch(name + '.mp4'); if (!res.ok) throw new Error('file');
    const data = new Uint8Array(ix.bytes), count = ix.at.length, G = ix.gop, groups = Math.ceil(count / G), kept = new Map();
    let have = 0, busy = false, want = 0, dir = 1, sink = null, broken = null;
    const dec = new VideoDecoder({ output: (f) => sink(f), error: (e) => { broken = e; } });
    dec.configure(config);
    const ready = (g) => { const e = Math.min(count, (g + 1) * G) - 1; return ix.at[e] + ix.size[e] <= have; };
    const decode = async (g) => {
      const pics = []; kept.set(g, pics);
      const jobs = [];
      sink = (f) => { const i = f.timestamp; jobs.push(createImageBitmap(f).then((b) => { pics[i - g * G] = b; f.close(); if (kept.get(g) !== pics) b.close(); })); };
      for (let i = g * G; i < Math.min(count, (g + 1) * G); i++) dec.decode(new EncodedVideoChunk({ type: i % G ? 'delta' : 'key', timestamp: i, data: data.subarray(ix.at[i], ix.at[i] + ix.size[i]) }));
      await dec.flush(); await Promise.all(jobs);
    };
    const work = async () => {
      if (busy) return; busy = true;
      try {
        for (;;) {
          const near = [0, dir, 2 * dir, -dir, 3 * dir].map((d) => want + d).filter((g) => g >= 0 && g < groups);
          const g = near.find((g) => !kept.has(g) && ready(g));
          if (g === undefined) break;
          await decode(g); if (broken) throw broken;
          for (const [k, p] of kept) if (Math.abs(k - want) > 4) { p.forEach((b) => b.close()); kept.delete(k); }
          dirty = true; wake();
        }
      } catch (e) { busy = false; if (film === self) start(true); return; }
      busy = false;
    };
    const self = {
      count, w: ix.w, h: ix.h,
      get(i) {
        const g = Math.floor(i / G); if (g !== want) { dir = g > want ? 1 : -1; want = g; } work();
        for (let d = 0; d < G * 5; d++) for (const j of [i - d, i + d]) { const im = kept.get(Math.floor(j / G))?.[j % G]; if (im) return { i: j, im }; }
        return null;
      },
    };
    places = ix.t;
    (async () => {
      try {
        const r = res.body.getReader();
        for (;;) { const { done, value } = await r.read(); if (done) break; data.set(value, have); have += value.length; loading(have / ix.bytes); work(); }
        if (have < ix.bytes) throw new Error('cut short');
        loading(1); work();
      } catch (e) { if (film === self) start(true); }
    })();
    return self;
  };

  /* Browsers without a video decoder get separate pictures: every second one of 000 to 239, evenly spaced along the route. */
  const pictures = async () => {
    places = [0, 1];
    const STEP = 2, count = 240 / STEP, pics = new Array(count), order = [0];
    for (const s of [16, 8, 4, 2, 1]) for (let i = 0; i < count; i += s) if (!order.includes(i)) order.push(i);
    let done = 0, failed = 0;
    const next = () => {
      const i = order.shift(); if (i === undefined) return;
      const im = new Image(); let tries = 0;
      const after = () => { loading(++done / count); if (failed > count / 2) { order.length = 0; return fail(); } dirty = true; wake(); next(); };
      im.onload = () => { pics[i] = im; after(); };
      im.onerror = () => { if (tries++ < 2) setTimeout(() => { im.src = im.src; }, 700 * tries); else { failed++; after(); } };
      im.src = `frames/${String(i * STEP).padStart(3, '0')}.webp`;
    };
    for (let n = 0; n < 6; n++) next();
    return { count, w: 1260, h: 840, get(i) { for (let d = 0; d < count; d++) for (const j of [i - d, i + d]) if (pics[j]) return { i: j, im: pics[j] }; return null; } };
  };

  const fail = () => {
    $('#load').textContent = ''; film = null;
    $('#why').textContent = 'The walkthrough did not load. Check your connection.'; $('#play').textContent = 'Load the walkthrough again';
    nofilm();
  };
  const start = async (plain) => {
    root.classList.remove('nofilm'); film = null; drawn = -1; loading(0); shown = target(); size();
    try { film = plain ? await pictures() : await video(small ? 'film-small' : 'film'); }
    catch (e) { return plain ? fail() : start(true); }
    shown = target(); size();
  };

  addEventListener('scroll', wake, { passive: true });
  addEventListener('resize', size);
  $('#jumps').addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return;
    const [, a] = PARTS[b.dataset.i];
    scrollTo({ top: walk.offsetTop + (a ? scrollFor(a + .035) : 0) * range(), behavior: reduced ? 'auto' : 'smooth' });
  });
  $('#play').addEventListener('click', () => { start(); scrollTo(0, 0); canvas.focus({ preventScroll: true }); });
  // A device set to reduce motion gets a still picture and a button that plays the walk
  if (reduced) nofilm(); else start();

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
