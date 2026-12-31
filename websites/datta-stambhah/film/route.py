"""One camera move with no cuts: river, climb, living, kitchen, corridor, bedroom, balcony, and back out at dusk."""
from math import atan2, asin, cos, sin, pi, dist
from bisect import bisect_right
from scene import Z0

E_ = Z0 + 1.5
FRAMES = 240
# t, camera, look-at, lens mm, exposure, hour (0 golden .. 1 dusk)
KEYS = [
 (.000, (-64, -160, 5),        (0, 0, 47),            23,  .1, 0),
 (.085, (-48, -116, 18),       (0, 0, 52),            25,  .1, 0),
 (.170, (-25, -56, Z0 - 12),   (-3, -4, Z0),          27,  .1, 0),
 (.235, (-10.5, -23, Z0 + 1.4),(-6.5, -6, Z0 + 1.4),  24,  .3, .02),
 (.285, (-6.0, -11.4, E_),     (-7.6, -3, Z0 + 1.35), 21,  .7, .04),
 (.345, (-5.4, -8.0, E_),      (-10.8, -3.0, Z0 + 1), 20, 1.0, .05),
 (.415, (-4.2, -5.9, E_),      (-7.4, -1.2, Z0 + 1.1),20, 1.05, .07),
 (.475, (-2.9, -3.9, E_),      (-2.7, 1, Z0 + 1.3),   20, 1.1, .09),
 (.525, (-1.3, -1.9, E_),      (3, -.9, Z0 + 1.42),   20, 1.25, .11),
 (.580, (2.6, -1.35, E_),      (9, -1.4, Z0 + 1.45),  20, 1.35, .13),
 (.625, (5.7, -1.6, E_),       (10, -3.4, Z0 + 1.3),  20, 1.25, .16),
 (.685, (7.1, -3.5, E_),       (13.8, -6.0, Z0 + .9), 20, 1.0, .20),
 (.745, (7.4, -6.6, E_),       (9.4, -13, Z0 + 1.2),  21,  .8, .30),
 (.800, (7.4, -10.0, E_ + .15),(3, -60, Z0 - 9),      23,  .05, .44),
 (.840, (9.4, -15.5, E_ + 1.6),(-30, -34, Z0 - 6),    24,  .4, .58),
 (.880, (19, -30, Z0 + 5),     (-4, -11, Z0 + 1),     25,  .7, .72),
 (.930, (40, -78, Z0 + 2),     (0, 0, 60),            27, 1.0, .88),
 (1.00, (72, -176, 44),        (-4, 0, 48),           26, 1.2, 1),
]

def channels():
    rows = []; prev = None
    for t, p, q, lens, ev, k in KEYS:
        d = [b - a for a, b in zip(p, q)]; l = dist(p, q); yaw = atan2(d[1], d[0]); pitch = asin(d[2] / l)
        if prev is not None:
            while yaw - prev > pi: yaw -= 2 * pi
            while yaw - prev < -pi: yaw += 2 * pi
        prev = yaw; rows.append((*p, yaw, pitch, lens, ev, k))
    return [k[0] for k in KEYS], list(zip(*rows))

def pchip(x, y, t):
    """Monotone cubic: eases through each key and never overshoots, so the camera never drifts back."""
    n = len(x); h = [x[i + 1] - x[i] for i in range(n - 1)]; d = [(y[i + 1] - y[i]) / h[i] for i in range(n - 1)]; m = [d[0] * .6] + [0] * (n - 2) + [0]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    i = min(max(bisect_right(x, t) - 1, 0), n - 2); s = (t - x[i]) / h[i]
    return ((2*s**3 - 3*s*s + 1) * y[i] + (s**3 - 2*s*s + s) * h[i] * m[i] + (3*s*s - 2*s**3) * y[i + 1] + (s**3 - s*s) * h[i] * m[i + 1])

X, CH = channels()
def pose(t):
    x, y, z, yaw, pitch, lens, ev, k = (pchip(X, c, t) for c in CH)
    return (x, y, z), (x + cos(yaw) * cos(pitch), y + sin(yaw) * cos(pitch), z + sin(pitch)), lens, ev, min(max(k, 0), 1)

def times():
    """When each rendered frame happens. keys.json spaces them evenly on screen; without it they are even in time."""
    import json, os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'keys.json')
    return json.load(open(p)) if os.path.exists(p) else [i / (FRAMES - 1) for i in range(FRAMES)]
def at(x):
    """Route position of rendered frame x; x may fall between two frames."""
    T = _T; i = min(int(x), len(T) - 2); return T[i] + (T[i + 1] - T[i]) * (x - i)

STILLS = {
 'tower':    ((-64, -160, 5), (0, 0, 47), 23, .1, 0),
 'arcade':   ((-15, -39, 3.0), (3, -12, 9.0), 22, .2, 0),
 'facade':   ((-17, -31, Z0 + 1), (-5, -9, Z0 + 1.2), 30, .2, 0),
 'living':   ((-5.4, -8.2, E_), (-10.8, -2.8, Z0 + .95), 20, 1.0, .05),
 'kitchen':  ((-9.4, -6.2, E_), (-6.0, .4, Z0 + 1.1), 23, 1.05, .05),
 'corridor': ((.5, -1.35, E_), (9, -1.35, Z0 + 1.45), 22, 1.35, .12),
 'bedroom':  ((8.0, -3.4, E_), (14.6, -5.9, Z0 + .85), 20, 1.0, .15),
 'view':     ((7.4, -9.6, E_), (-14, -60, Z0 - 7), 24, .05, .42),
 'dusk':     ((72, -176, 44), (-4, 0, 48), 26, 1.2, 1),
}
_T = times()
