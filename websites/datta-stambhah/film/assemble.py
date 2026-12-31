"""Rendered frames + depth -> an evenly paced film.
Usage: python assemble.py pace DEPTHS OUT.json COUNT      choose COUNT route positions that move evenly on screen
       python assemble.py frames DEPTHS IMAGES PACE.json OUT_DIR WIDTH HEIGHT START STOP [RENDERED]      RENDERED: folder of film frames from "render.py film", used as they are"""
import sys, os, json, numpy as np, cv2, route
from math import *
from tween import *
import sprites
cv2.setNumThreads(1)

def flow(D, a, b):
    """How far the picture moves between two views, as a share of its width."""
    h, w = D.shape; x, y, z = project(world(D, a)[::12, ::12], b, w, h); X, Y = np.meshgrid(np.arange(w)[::12], np.arange(h)[::12]); ok = z > .1
    return float(np.percentile(np.hypot(x - X, y - Y)[ok], 70)) / w

def pace(dep, out, n):
    """Even out the speed on screen, but keep part of the slower, deliberate timing of the route."""
    n = int(n); T = np.array(route.times()); keys = len(T); f = np.array([flow(np.load(f'{dep}/{i:04d}.npy'), route.pose(T[i]), route.pose(T[i + 1])) for i in range(keys - 1)])
    k = np.exp(-.5 * (np.arange(-12, 13) / 4) ** 2); k /= k.sum(); f = np.convolve(np.pad(f, 12, 'edge'), k, 'valid'); w = .82 * f / f.mean() + .18 * np.diff(T) * (keys - 1)
    s = np.concatenate([[0], np.cumsum(w)]); s /= s[-1]; t = np.interp(np.linspace(0, 1, n), s, T); json.dump([round(float(v), 6) for v in t], open(out, 'w'))
    print('widest step, share of picture width: was', round(float(f.max()), 4), 'per rendered frame; now', round(float((np.interp(t[1:], T[1:], f) * np.diff(t) / np.interp(t[1:], T[1:], np.diff(T))).max()), 4), 'per film frame')

def frames(dep, img, pj, out, W, H, a, b, real=''):
    W, H, a, b = map(int, (W, H, a, b)); T = route.times(); keys = len(T); ts = json.load(open(pj)); os.makedirs(out, exist_ok=True); C = {}
    def far(i, tail=''):
        return cv2.morphologyEx(np.load(f'{dep}/{i:04d}{tail}.npy'), cv2.MORPH_OPEN, np.ones((3, 3)))     # close hairline gaps
    def key(i):
        if i not in C:
            if len(C) > 5: C.pop(min(C))
            C[i] = (route.pose(T[i]), cv2.imread(f'{img}/{i:04d}.jpg').astype('f4'), far(i), far(i, 'g'))
        return C[i]
    for n in range(a, min(b, len(ts))):
        p = f'{out}/{n:04d}.png'
        if os.path.exists(p): continue
        x = float(np.interp(ts[n], T, range(keys))); i = min(int(x), keys - 2); u = x - i; A, B = key(i), key(i + 1); h, w = A[2].shape; ps = route.pose(ts[n])
        Z = splat(ps, (A, B), w, h); spare = [key(j) for j in (i - 1, i + 2) if 0 <= j < keys]; o, _ = tween(Z, panes(ps, (A, B), w, h), ps, A, B, u, spare)
        if os.path.exists(f'{real}/{n:04d}.jpg'): o = cv2.imread(f'{real}/{n:04d}.jpg').astype('f4')
        o = sprites.draw(o, Z, ps, n, len(ts), ts[n])
        if (W, H) != (w, h): o = cv2.resize(o, (W, H), interpolation=cv2.INTER_AREA if W < w else cv2.INTER_CUBIC)
        g = cv2.GaussianBlur(o, (0, 0), 1.0); o = o + .35 * (o - g)
        cv2.imwrite(p, np.clip(o + np.random.default_rng(n).uniform(-.5, .5, o.shape), 0, 255).round().astype('u1'), [cv2.IMWRITE_PNG_COMPRESSION, 1])

if __name__ == '__main__':
    m, *r = sys.argv[1:]
    if m == 'pace': pace(*r)
    else: frames(*r)
