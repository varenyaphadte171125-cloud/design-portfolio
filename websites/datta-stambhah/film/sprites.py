"""Particles, added to each film frame and hidden by the real depth: birds over the river, dust in the sunlit rooms, insects near the lamps at dusk.
They move with the film's own clock, so they drift as the visitor scrolls."""
import numpy as np, cv2
from math import *
from tween import project
G = np.random.default_rng(5)
Z0 = 62.0
# flocks: centre, heading, birds
FLOCKS = [((-60, -30, 74), (1., .25), 13, .0, .24), ((70, -60, 58), (-1., .2), 9, .02, .26), ((-120, -190, 78), (.9, -.3), 15, .72, .90), ((-150, 40, 90), (1., .1), 11, .86, 1.0)]
BIRDS = [[(G.normal(0, 7), G.normal(0, 7), G.normal(0, 2.4), G.uniform(0, 6.28), G.uniform(.85, 1.2)) for _ in range(f[2])] for f in FLOCKS]
DUST = np.stack([G.uniform(-14, 14, 1500), G.uniform(-9, 5, 1500), G.uniform(Z0 + .2, Z0 + 2.9, 1500)], -1); DP = G.uniform(0, 6.28, (1500, 3))
FLY = np.stack([G.uniform(-60, 60, 260), G.uniform(-60, -24, 260), G.uniform(1, 9, 260)], -1); FP = G.uniform(0, 6.28, (260, 3))

def spots(o, Z, pose, P, size, col, gain):
    h, w = Z.shape; x, y, z = project(P.astype('f4'), pose, w, h); f = pose[2] / 36 * w
    for i in np.nonzero((z > .5) & (x > 2) & (y > 2) & (x < w - 3) & (y < h - 3))[0]:
        a, b = int(x[i]), int(y[i])
        if z[i] > Z[b, a] * .99: continue
        r = max(.75, size * f / z[i]); g = gain[i] * min(1, (size * f / z[i] / .75) ** 1.2); k = int(r * 2.5) + 1; y0, y1, x0, x1 = max(0, b - k), min(h, b + k + 1), max(0, a - k), min(w, a + k + 1)
        Y, X = np.mgrid[y0:y1, x0:x1]; s = np.exp(-((X - x[i]) ** 2 + (Y - y[i]) ** 2) / (2 * r * r * .4))[..., None] * g; q = o[y0:y1, x0:x1]; o[y0:y1, x0:x1] = 255 - (255 - q) * (1 - s * np.array(col, 'f4') / 255)
    return o

def draw(o, Z, pose, n, N, t):
    o = o.copy(); h, w = Z.shape; T = n / 30.                                    # seconds, if the film ran at 30 frames a second
    for (c, d, _, t0, t1), birds in zip(FLOCKS, BIRDS):
        if not t0 <= t <= t1: continue
        s = (t - t0) / (t1 - t0); L = hypot(*d); d = (d[0] / L, d[1] / L); go = (T - t0 * N / 30.) * 5.5 - 20; lay = np.zeros((h, w), 'f4'); fade = min(1, s * 12, (1 - s) * 12)
        for bx, by, bz, ph, sp in birds:
            p = np.array([c[0] + bx + d[0] * go * sp, c[1] + by + d[1] * go * sp, c[2] + bz + .5 * sin(T * .7 + ph)]); flap = .32 + .42 * sin(T * 7 * sp + ph); side = np.array([-d[1], d[0], 0]); fw = np.array([d[0], d[1], 0]); up = np.array([0, 0, 1.])
            pts = [p + fw * .28, p + side * .34 + up * flap * .22 + fw * .08, p + side * .82 + up * flap * .42 - fw * .16, p + side * .32 + up * flap * .16 - fw * .12, p - fw * .34, p - side * .32 + up * flap * .16 - fw * .12, p - side * .82 + up * flap * .42 - fw * .16, p - side * .34 + up * flap * .22 + fw * .08]
            x, y, z = project(np.array(pts, 'f4'), pose, w, h)
            if z.min() < 2 or not (0 < x[0] < w - 1 and 0 < y[0] < h - 1) or z[0] > Z[int(y[0]), int(x[0])]: continue
            q = np.stack([x, y], -1); sub = np.zeros((h, w), 'u1'); cv2.fillPoly(sub, [np.round(q * 16).astype(int)], 255, cv2.LINE_AA, 4); lay = np.maximum(lay, sub * (exp(-float(z[0]) / 420) / 255.))
        if lay.any(): o = o * (1 - (lay * .82 * fade)[..., None]) + np.array((38, 40, 46), 'f4') * (lay * .82 * fade)[..., None]
    if .27 < t < .80:                                                           # motes, only where the sun comes in
        P = DUST + np.stack([.22 * np.sin(T * .21 + DP[:, 0]), .18 * np.sin(T * .17 + DP[:, 1]), .16 * np.sin(T * .13 + DP[:, 2])], -1); g = (.20 + .30 * (np.sin(T * .9 + DP[:, 0] * 3) > .2)) * np.clip((-P[:, 1] + 1) / 7, .1, 1) * min(1, (t - .27) * 30, (.80 - t) * 30)
        o = spots(o, Z, pose, P, .0035, (190, 225, 255), g)
    if t > .88:
        P = FLY + np.stack([1.1 * np.sin(T * .5 + FP[:, 0]), .8 * np.sin(T * .4 + FP[:, 1]), .6 * np.sin(T * .6 + FP[:, 2])], -1); g = np.clip(np.sin(T * 1.7 + FP[:, 0] * 5), 0, 1) * .8 * min(1, (t - .88) * 14)
        o = spots(o, Z, pose, P, .05, (90, 200, 255), g)
    return o
