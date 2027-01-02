"""Kitchen / dining layout options for a 3.50 x 4.00 m room (clear inside).
x = along bottom wall (0 = left wall), y = up from bottom wall. Metres.
Writes Kitchen_Dining_Options.pdf (A3, 4 options at 1:50) and .dxf (true size, mm)."""
import math, os, random
from reportlab.lib.pagesizes import A3, landscape
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import ezdxf

# rev 4: hand-drafted ("humanised") look in the PDF - wobbly ink lines with overshooting corners,
# pencil-hatched walls, soft marker fills, hand lettering (Architects Daughter, SIL OFL), paper tone.
# The DXF stays clean CAD geometry.
_FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "ArchitectsDaughter-Regular.ttf")
pdfmetrics.registerFont(TTFont("Hand", _FONT))
FONT, FONT_B = "Hand", "Hand"
INK = (0.06, 0.06, 0.09)
PAPER = (0.992, 0.975, 0.935)
RND = random.Random(19)
MMPT = 72 / 25.4


def hand_path(c, pts, closed=False, smooth=False, jit=0.14, over=0.6, lw=0.3):
    """Draw pts (paper points) as a hand-inked stroke."""
    c.setStrokeColorRGB(*INK)
    if smooth:                                   # arcs / circles: one wobbly continuous stroke
        q = [(x + RND.uniform(-jit, jit) * MMPT * 0.5, y + RND.uniform(-jit, jit) * MMPT * 0.5) for x, y in pts]
        c.setLineWidth(lw * RND.uniform(0.85, 1.15))
        p = c.beginPath()
        p.moveTo(*q[0])
        for a in q[1:]:
            p.lineTo(*a)
        c.drawPath(p, stroke=1, fill=0)
        return
    segs = list(zip(pts, pts[1:] + ([pts[0]] if closed else [])))
    for (x0, y0), (x1, y1) in segs:
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 0.2:
            continue
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        nx, ny = -uy, ux
        o0 = RND.uniform(0.2, 1.0) * over * MMPT
        o1 = RND.uniform(0.2, 1.0) * over * MMPT
        a = (x0 - ux * o0, y0 - uy * o0)
        b = (x1 + ux * o1, y1 + uy * o1)
        n = max(1, int(L / (9 * MMPT)))
        c.setLineWidth(lw * RND.uniform(0.8, 1.2))
        p = c.beginPath()
        p.moveTo(a[0] + nx * RND.uniform(-jit, jit) * MMPT * 0.4, a[1] + ny * RND.uniform(-jit, jit) * MMPT * 0.4)
        bow = RND.uniform(-jit, jit) * MMPT * min(1.0, L / (40 * MMPT) + 0.3)
        for i in range(1, n + 1):
            t = i / n
            tm = (i - 0.5) / n
            mx = a[0] + (b[0] - a[0]) * tm + nx * bow * math.sin(math.pi * tm)
            my = a[1] + (b[1] - a[1]) * tm + ny * bow * math.sin(math.pi * tm)
            ex = a[0] + (b[0] - a[0]) * t + nx * bow * math.sin(math.pi * t)
            ey = a[1] + (b[1] - a[1]) * t + ny * bow * math.sin(math.pi * t)
            p.curveTo(mx, my, mx, my, ex, ey)
        c.drawPath(p, stroke=1, fill=0)

OUT = os.path.dirname(os.path.abspath(__file__))
NAME = "Kitchen_Dining_Options"
RW, RD, WALL = 3.50, 4.00, 0.23
# v2 (client mark-up): walls only on the left (to 3.64), bottom, verandah notch and right wall up to 3.17.
# The top edge (to stair / passage) and the right side above 3.17 (to living) are OPEN.
NOTCH = (3.00, 0.0, 3.50, 0.92)        # verandah corner (outside the room)
LWALL_TOP = 3.64                       # left wall ends here; side door D above it
DOOR = (3.64, 4.50)                    # side door on left wall (y range)
RWALL_TOP = 3.17                       # right wall ends here; open to living above
MM = 72 / 25.4
SC = 50                                # 1:50


class Pad:
    def __init__(self, c, msp, ox, oy, dx, sc=SC, tk=1.0, lwk=1.0):
        self.c, self.msp, self.ox, self.oy, self.dx = c, msp, ox, oy, dx   # ox, oy paper mm; dx DXF offset m
        self.sc, self.tk, self.lwk = sc, tk, lwk                            # scale, text factor, line factor

    def P(self, x, y):
        return ((self.ox + x * 1000 / self.sc) * MM, (self.oy + y * 1000 / self.sc) * MM)

    def D(self, x, y):
        return ((x + self.dx) * 1000, y * 1000)

    def poly(self, pts, layer, lw=0.25, fill=None, close=True, dash=False, smooth=None):
        c = self.c
        q = [self.P(*a) for a in pts]
        smooth = len(q) > 6 if smooth is None else smooth
        if fill and close:
            wall = tuple(fill) == (0.2, 0.2, 0.2)
            tint = (0.86, 0.84, 0.80) if wall else fill
            c.saveState()
            c.setFillColorRGB(*tint)
            c.setFillAlpha(0.7 if wall else 0.95)
            dx, dy = RND.uniform(-0.5, 0.5) * MMPT, RND.uniform(-0.5, 0.5) * MMPT   # marker slightly off the line
            p = c.beginPath()
            p.moveTo(q[0][0] + dx, q[0][1] + dy)
            for a in q[1:]:
                p.lineTo(a[0] + dx, a[1] + dy)
            p.close()
            c.drawPath(p, stroke=0, fill=1)
            c.restoreState()
            if wall:                             # pencil hatching inside walls
                c.saveState()
                p = c.beginPath()
                p.moveTo(*q[0])
                for a in q[1:]:
                    p.lineTo(*a)
                p.close()
                c.clipPath(p, stroke=0, fill=0)
                xs, ys = [a[0] for a in q], [a[1] for a in q]
                x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
                c.setStrokeColorRGB(0.22, 0.21, 0.24)
                c.setLineWidth(0.35)
                k = x0 - (y1 - y0)
                while k < x1:
                    c.line(k, y0, k + (y1 - y0), y1)
                    k += 0.9 * MMPT
                c.restoreState()
        if dash:
            c.saveState()
            c.setDash(2.5, 2.2)
            c.setStrokeColorRGB(*INK)
            c.setLineWidth(lw * 0.8)
            p = c.beginPath()
            p.moveTo(*q[0])
            for a in q[1:]:
                p.lineTo(*a)
            if close:
                p.close()
            c.drawPath(p, stroke=1, fill=0)
            c.restoreState()
        else:
            hand_path(c, q, close, smooth, lw=lw * 1.9 * self.lwk)
        self.msp.add_lwpolyline([self.D(*a) for a in pts], close=close, dxfattribs={"layer": layer})

    def rect(self, x0, y0, x1, y1, layer, lw=0.25, fill=None, dash=False):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer, lw, fill, True, dash)

    def line(self, x0, y0, x1, y1, layer, lw=0.2, dash=False):
        self.poly([(x0, y0), (x1, y1)], layer, lw, None, False, dash)

    def circle(self, x, y, r, layer, lw=0.2, fill=None):
        c = self.c
        cx, cy = self.P(x, y)
        rp = r * 1000 / self.sc * MM
        if fill:
            c.saveState()
            c.setFillColorRGB(*fill)
            c.setFillAlpha(0.95)
            c.circle(cx + RND.uniform(-0.4, 0.4) * MMPT, cy + RND.uniform(-0.4, 0.4) * MMPT, rp, stroke=0, fill=1)
            c.restoreState()
        a0 = RND.uniform(0, 360)
        sweep = 360 + RND.uniform(10, 25)          # hand circles overlap where they close
        pts = []
        for i in range(29):
            a = math.radians(a0 + sweep * i / 28)
            rr = rp * (1 + 0.04 * math.sin(3 * a + a0))
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        hand_path(c, pts, False, True, jit=0.1, lw=lw * 1.9 * self.lwk)
        self.msp.add_circle(self.D(x, y), r * 1000, dxfattribs={"layer": layer})

    def arc(self, cx, cy, r, a0, a1, layer):
        n = 16
        pts = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
        self.poly(pts, layer, 0.15, None, False)

    def text(self, x, y, s, h=2.2, bold=False, rot=0, color=(0, 0, 0)):
        h = max(h * 1.6, 2.0) * self.tk  # readable text (larger on detail pages)
        c = self.c
        c.saveState()
        c.setFillColorRGB(*(INK if color == (0, 0, 0) else color))
        c.setFont(FONT_B if bold else FONT, h * 1.1 * MM)
        px, py = self.P(x, y)
        c.translate(px, py)
        c.rotate(rot + RND.uniform(-1.2, 1.2))
        c.setStrokeColorRGB(*(INK if color == (0, 0, 0) else color))
        c.setLineWidth(0.35 if bold else 0.18)        # fill + stroke = darker, clearer letters
        tx = c.beginText()
        tx.setTextRenderMode(2)
        tx.setFont(FONT_B if bold else FONT, h * 1.1 * MM)
        tx.setTextOrigin(-c.stringWidth(s, FONT, h * 1.1 * MM) / 2, -h * MM * 0.35)
        tx.textOut(s)
        c.drawText(tx)
        c.restoreState()
        t = self.msp.add_text(s, dxfattribs={"layer": "K-TEXT", "height": h * SC, "rotation": rot})
        t.set_placement(self.D(x, y), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)

    def dim(self, x0, y0, x1, y1, off, label):
        """Hand dimension line between two points, offset perpendicular (m)."""
        L = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        nx, ny = -uy * off, ux * off
        a, b = (x0 + nx, y0 + ny), (x1 + nx, y1 + ny)
        self.line(x0, y0, a[0] + nx * 0.15 / abs(off), a[1] + ny * 0.15 / abs(off), "K-ANNO", 0.15)
        self.line(x1, y1, b[0] + nx * 0.15 / abs(off), b[1] + ny * 0.15 / abs(off), "K-ANNO", 0.15)
        self.line(a[0], a[1], b[0], b[1], "K-ANNO", 0.2)
        for p in (a, b):                                  # architect's ticks
            self.line(p[0] - 0.07, p[1] - 0.07, p[0] + 0.07, p[1] + 0.07, "K-ANNO", 0.35)
        ang = math.degrees(math.atan2(uy, ux))
        self.text((a[0] + b[0]) / 2 + nx * 0.35 / abs(off), (a[1] + b[1]) / 2 + ny * 0.35 / abs(off), label, 1.8, bold=True, rot=ang)

    # ---------------------------------------------------------------- room shell
    def shell(self):
        w, g = WALL, (0.2, 0.2, 0.2)
        self.rect(-w, -w, 0, LWALL_TOP, "K-WALL", 0.3, g)              # left wall
        self.rect(-w, DOOR[1], 0, DOOR[1] + 0.3, "K-WALL", 0.3, g)      # wall stub beyond door
        self.rect(-w, -w, NOTCH[0] + w, 0, "K-WALL", 0.3, g)           # bottom
        self.rect(NOTCH[0], -w, NOTCH[0] + w, NOTCH[3], "K-WALL", 0.3, g)   # notch wall
        self.rect(NOTCH[0], NOTCH[3] - w, RW + w, NOTCH[3], "K-WALL", 0.3, g)
        self.rect(RW, NOTCH[3] - w, RW + w, RWALL_TOP, "K-WALL", 0.3, g)    # right wall (part)
        self.text(NOTCH[0] + 0.62, 0.45, "VERANDAH", 1.0, rot=90, color=(0.4, 0.4, 0.4))
        # open edges
        self.line(0, RD, RW, RD, "K-ANNO", 0.2, True)
        self.line(RW, RWALL_TOP, RW, RD, "K-ANNO", 0.2, True)
        self.text(RW / 2, RD + 0.25, "OPEN - TO STAIR", 1.3, color=(0.2, 0.4, 0.7))
        self.text(RW + 0.35, (RWALL_TOP + RD) / 2, "TO LIVING", 1.2, rot=90, color=(0.2, 0.4, 0.7))
        # side door D
        a, b = DOOR
        r = b - a
        self.rect(-w, a, 0, b, "K-DOOR", 0.2, (1, 1, 1))
        self.line(0, b, r, b, "K-DOOR", 0.25)
        self.arc(0, b, r, 0, -90, "K-DOOR")
        self.text(-0.55, (a + b) / 2, "D", 1.8)
        self.rect(0, a, r, b, "K-ANNO", 0.1, None, True)              # keep door swing clear

    # ---------------------------------------------------------------- fittings
    def counter(self, x0, y0, x1, y1, label=None):
        self.rect(x0, y0, x1, y1, "K-FURN", 0.3, (0.91, 0.84, 0.70))
        if label:
            self.text((x0 + x1) / 2, (y0 + y1) / 2, label, 1.1, color=(0.35, 0.35, 0.35), rot=90 if (y1 - y0) > (x1 - x0) * 1.5 else 0)

    def sink(self, x, y, vertical=False):
        w, h = (0.45, 0.8) if vertical else (0.8, 0.45)
        self.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, "K-FIX", 0.25, (0.70, 0.85, 0.96))
        if vertical:
            self.rect(x - 0.17, y - 0.35, x + 0.17, y - 0.03, "K-FIX", 0.15)
            self.rect(x - 0.17, y + 0.03, x + 0.17, y + 0.35, "K-FIX", 0.15)
        else:
            self.rect(x - 0.35, y - 0.17, x - 0.03, y + 0.17, "K-FIX", 0.15)
            self.rect(x + 0.03, y - 0.17, x + 0.35, y + 0.17, "K-FIX", 0.15)
        self.text(x + (0.42 if vertical else 0), y + (0 if vertical else 0.4), "SINK", 1.1, bold=True, rot=90 if vertical else 0)

    def hob(self, x, y, vertical=False):
        w, h = (0.5, 0.75) if vertical else (0.75, 0.5)
        self.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, "K-FIX", 0.25, (0.25, 0.25, 0.25))
        d = [(-0.17, -0.12), (0.17, -0.12), (-0.17, 0.12), (0.17, 0.12)]
        for a, b in d:
            self.circle(x + (b if vertical else a), y + (a if vertical else b), 0.08, "K-FIX", 0.2, (0.9, 0.9, 0.9))
        self.rect(x - w / 2 - 0.05, y - h / 2 - 0.05, x + w / 2 + 0.05, y + h / 2 + 0.05, "K-ANNO", 0.15, None, True)
        self.text(x + (0.42 if vertical else 0), y + (0 if vertical else 0.4), "HOB", 1.2,
                  bold=True, rot=90 if vertical else 0)

    def fridge(self, x0, y0, x1, y1):
        self.rect(x0, y0, x1, y1, "K-FIX", 0.3, (0.74, 0.80, 0.88))
        self.line(x0, y0, x1, y1, "K-FIX", 0.1)
        self.text((x0 + x1) / 2, (y0 + y1) / 2, "FRIDGE", 1.1, bold=True)

    def tall(self, x0, y0, x1, y1, label):
        self.rect(x0, y0, x1, y1, "K-FURN", 0.3, (0.84, 0.76, 0.62))
        self.line(x0, y0, x1, y1, "K-FURN", 0.1)
        self.line(x0, y1, x1, y0, "K-FURN", 0.1)
        self.text((x0 + x1) / 2, (y0 + y1) / 2, label, 1.0, bold=True,
                  rot=90 if (y1 - y0) > (x1 - x0) * 1.5 else 0)

    def chair(self, x, y):
        self.rect(x - 0.21, y - 0.21, x + 0.21, y + 0.21, "K-FURN", 0.2, (1, 1, 1))

    def table(self, cx, cy, lx, ly, seats_x=2, seats_y=1, label=""):
        """Rect table lx (along x) by ly; seats_x chairs on each long (x) side, seats_y on each end."""
        for i in range(seats_x):
            xx = cx - lx / 2 + lx * (i + 0.5) / seats_x
            self.chair(xx, cy - ly / 2 - 0.2)
            self.chair(xx, cy + ly / 2 + 0.2)
        for i in range(seats_y):
            yy = cy - ly / 2 + ly * (i + 0.5) / seats_y
            self.chair(cx - lx / 2 - 0.2, yy)
            self.chair(cx + lx / 2 + 0.2, yy)
        self.rect(cx - lx / 2, cy - ly / 2, cx + lx / 2, cy + ly / 2, "K-FURN", 0.35, (0.76, 0.58, 0.38))
        self.text(cx, cy, label, 1.2, bold=True, rot=90 if ly > lx else 0)

    def round_table(self, cx, cy, r, n, label):
        for i in range(n):
            a = math.radians(45 + i * 360 / n)
            self.circle(cx + (r + 0.22) * math.cos(a), cy + (r + 0.22) * math.sin(a), 0.2, "K-FURN", 0.2, (1, 1, 1))
        self.circle(cx, cy, r, "K-FURN", 0.35, (0.76, 0.58, 0.38))
        self.text(cx, cy, label, 1.2, bold=True)

    def stool(self, x, y):
        self.circle(x, y, 0.18, "K-FURN", 0.2, (1, 1, 1))

    def triangle(self, pts):
        self.poly(pts, "K-ANNO", 0.3, None, True, True)
        d = sum(math.dist(pts[i], pts[(i + 1) % 3]) for i in range(3))
        return d


# ---------------------------------------------------------------- the 4 options
def opt_A(p):
    """L-shaped: left + bottom walls; 4-seat table on the right."""
    p.counter(0, 0, 0.6, 2.9)
    p.counter(0.6, 0, 2.3, 0.6)
    p.sink(0.3, 1.7, vertical=True)
    p.hob(1.55, 0.3)                          # bottom run
    p.fridge(0, 2.9, 0.7, LWALL_TOP)
    p.tall(RW - 0.45, 0.95, RW, 1.75, "CROCKERY")
    p.table(2.45, 2.35, 0.75, 1.2, seats_x=1, seats_y=2, label="4-SEAT")
    t = p.triangle([(0.3, 1.7), (1.55, 0.3), (0.7, 3.27)])
    return ("OPTION A - L-SHAPED KITCHEN + 4-SEAT TABLE",
            ["Counter along left wall (2.9 m) + bottom wall (1.7 m).",
             "Sink on left run, hob + chimney on bottom run,",
             "fridge at the top of the left wall; crockery on right wall.",
             "4-seat table 1.20 x 0.75 towards the open living side.",
             f"Work triangle {t:.1f} m (ideal 4.0-7.9 m). Aisle 0.9 m."])


def opt_B(p):
    """Straight kitchen on left wall; 6-seat table on the right."""
    p.counter(0, 0, 0.6, 2.9)
    p.sink(0.3, 1.7, vertical=True)
    p.hob(0.3, 0.6, vertical=True)
    p.fridge(0, 2.9, 0.7, LWALL_TOP)
    p.tall(0.9, 0, 2.5, 0.45, "CROCKERY UNIT")
    p.table(2.45, 2.15, 0.9, 1.5, seats_x=1, seats_y=2, label="6-SEAT")
    t = p.triangle([(0.3, 1.7), (0.3, 0.6), (0.7, 3.27)])
    return ("OPTION B - STRAIGHT KITCHEN + 6-SEAT TABLE",
            ["Single counter 2.9 m + fridge along the left wall.",
             "Low crockery unit on bottom wall.",
             "6-seat table 1.50 x 0.90 - largest dining.",
             "Simple and economical; less counter space.",
             f"Work triangle {t:.1f} m. Aisle 0.9 m."])


def opt_C(p):
    """Left counter + island with breakfast stools."""
    p.counter(0, 0, 0.6, 2.9)
    p.counter(0.6, 0, 2.3, 0.6)
    p.sink(0.3, 1.7, vertical=True)
    p.hob(1.5, 0.3)
    p.counter(1.5, 1.5, 2.2, 3.0, "ISLAND")
    for yy in (1.75, 2.25, 2.75):
        p.stool(2.5, yy)
    p.fridge(0, 2.9, 0.7, LWALL_TOP)
    p.counter(3.05, 1.0, RW, 1.8, "BAR")
    t = p.triangle([(0.3, 1.7), (1.5, 0.3), (0.7, 3.27)])
    return ("OPTION C - L-KITCHEN + ISLAND (BREAKFAST COUNTER)",
            ["L-counter (left + bottom) + island 1.50 x 0.70.",
             "Island = extra work top + 3 breakfast stools (dining).",
             "Open to stair & living - island faces the open side.",
             "Best if main dining is in the living room.",
             f"Work triangle {t:.1f} m. Aisle 0.9 m."])


def opt_D(p):
    """Straight kitchen on bottom wall under window; round table top."""
    p.fridge(0, 0, 0.7, 0.7)
    p.counter(0.7, 0, NOTCH[0], 0.6)
    p.sink(1.5, 0.3)
    p.hob(2.45, 0.3)
    p.counter(0, 0.7, 0.6, 1.05)
    p.tall(RW - 0.45, 1.05, RW, 2.9, "PANTRY")
    p.round_table(1.8, 2.6, 0.5, 4, "4-SEAT")
    t = p.triangle([(1.5, 0.3), (2.45, 0.3), (0.35, 0.7)])
    return ("OPTION D - STRAIGHT KITCHEN (BOTTOM WALL) + ROUND TABLE",
            ["Counter 3.0 m along bottom wall (sink + hob).",
             "Fridge in corner; pantry / crockery on right wall.",
             "Round 4-seat table (dia 1.0 m) in the middle - easy flow",
             "from stair / side door to the open living side.",
             f"Work triangle {t:.1f} m (compact). Left wall kept free."])


def page_frame(pdf, W, H, title):
    pdf.setFillColorRGB(*PAPER)
    pdf.rect(0, 0, W * MM, H * MM, stroke=0, fill=1)
    hand_path(pdf, [(10 * MM, 10 * MM), ((W - 10) * MM, 10 * MM), ((W - 10) * MM, (H - 10) * MM), (10 * MM, (H - 10) * MM)],
              True, lw=0.9, over=2.5)
    pdf.setFillColorRGB(*INK)
    pdf.setFont(FONT_B, 6.0 * MM)
    pdf.drawString(18 * MM, (H - 21) * MM, "KITCHEN / DINING (3.50 x 4.00 m, open plan) - " + title)


def wrap(t, n):
    out, cur = [], ""
    for wd in t.split():
        if len(cur) + len(wd) + 1 > n:
            out.append(cur); cur = wd
        else:
            cur = (cur + " " + wd).strip()
    out.append(cur)
    return out


def main():
    pdf = canvas.Canvas(os.path.join(OUT, NAME + ".pdf"), pagesize=landscape(A3))
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 4
    for lay, col in (("K-WALL", 7), ("K-GLAZ", 4), ("K-DOOR", 3), ("K-FURN", 30), ("K-FIX", 5),
                     ("K-ANNO", 8), ("K-TEXT", 7)):
        doc.layers.add(lay, color=col)
    msp = doc.modelspace()
    W, H = 420, 297
    pdf.setFillColorRGB(*PAPER)
    pdf.rect(0, 0, W * MM, H * MM, stroke=0, fill=1)
    b = [(10 * MM, 10 * MM), ((W - 10) * MM, 10 * MM), ((W - 10) * MM, (H - 10) * MM), (10 * MM, (H - 10) * MM)]
    hand_path(pdf, b, True, lw=0.7, over=2.5)
    hand_path(pdf, [(12 * MM, 12 * MM), ((W - 12) * MM, 12 * MM), ((W - 12) * MM, (H - 12) * MM), (12 * MM, (H - 12) * MM)],
              True, lw=0.25, over=2.0)
    pdf.setFillColorRGB(*INK)
    pdf.setFont(FONT_B, 6.0 * MM)
    pdf.drawString(18 * MM, (H - 21) * MM, "KITCHEN / DINING - LAYOUT OPTIONS (3.50 x 4.00 m, open plan) - REV 5 (overview 1:50)")
    pdf.setFont(FONT, 3.6 * MM)
    pdf.drawString(18 * MM, (H - 29) * MM,
                   "Scale 1:50.  Counter 600 deep, 850 high.  Walls as marked by client (left, bottom, verandah, right up to "
                   "3.17 m); top & upper right OPEN. Windows not shown.")
    opts = (opt_A, opt_B, opt_C, opt_D)
    details = []
    for i, fn in enumerate(opts):
        ox = 32 + (i % 2) * 200
        oy = 160 if i < 2 else 38
        p = Pad(pdf, msp, ox, oy, i * 5.0)
        details.append(fn)
        p.shell()
        title, notes = fn(p)
        pdf.setFillColorRGB(*INK)
        nx = ox + 92
        pdf.setFont(FONT_B, 5.0 * MM)
        pdf.drawString(nx * MM, (oy + 88) * MM, title[:9])
        words, lines, cur = title[11:].split(), [], ""
        for wd in words:
            if len(cur) + len(wd) > 24:
                lines.append(cur); cur = wd
            else:
                cur = (cur + " " + wd).strip()
        lines.append(cur)
        pdf.setFont(FONT_B, 3.4 * MM)
        for k, ln in enumerate(lines):
            pdf.drawString(nx * MM, (oy + 81 - k * 5) * MM, ln)
        pdf.setFont(FONT, 3.0 * MM)
        y0 = oy + 81 - len(lines) * 5 - 4
        k2 = 0
        for n in notes:
            for part in [n[j:j + 38] for j in range(0, len(n), 38)] if len(n) <= 38 else wrap(n, 38):
                pdf.drawString(nx * MM, (y0 - k2 * 4.8) * MM, part)
                k2 += 1
        t = msp.add_text(title, dxfattribs={"layer": "K-TEXT", "height": 120})
        t.set_placement((i * 5000, RD * 1000 + 700))
    pdf.setFont(FONT, 3.0 * MM)
    legend = ["LEGEND:  hatched = wall  |  beige = counter  |  blue = sink  |  dark = hob (dashed = chimney)  |  grey-blue = fridge  |",
              "brown = table, white = chairs / stools  |  dashed triangle = work triangle  |  dashed box = door swing"]
    for k, s in enumerate(legend):
        pdf.drawString(120 * MM, (151 - k * 4.5) * MM, s)
    pdf.drawString(120 * MM, 142 * MM, "Vastu (if the plan's top is north): cook facing east, hob SE, sink NE of hob, fridge SW / W.")
    pdf.setFont(FONT, 3.0 * MM)
    pdf.drawString(120 * MM, 137.5 * MM, "Pages 2-5: each option enlarged to 1:25 with dimensions.")
    # ---- detail pages, one option each at 1:25 (PDF only; DXF already has all four)
    scratch = ezdxf.new("R2010").modelspace()
    for i, fn in enumerate(opts):
        pdf.showPage()
        page_frame(pdf, W, H, f"OPTION {'ABCD'[i]} - ENLARGED (scale 1:25)")
        p = Pad(pdf, scratch, 60, 50, 0, sc=25, tk=1.5, lwk=1.3)
        p.shell()
        title, notes = fn(p)
        p.dim(0, 0, NOTCH[0], 0, -0.55, "3.00")
        p.dim(0, 0, 0, RD, 0.8, "4.00")
        p.dim(0, RD, RW, RD, 0.7, "3.50")
        nx = 240
        pdf.setFillColorRGB(*INK)
        pdf.setFont(FONT_B, 9 * MM)
        pdf.drawString(nx * MM, 235 * MM, f"OPTION {'ABCD'[i]}")
        pdf.setFont(FONT_B, 5.2 * MM)
        for k, ln in enumerate(wrap(title[11:], 30)):
            pdf.drawString(nx * MM, (222 - k * 7.5) * MM, ln)
        pdf.setFont(FONT, 4.4 * MM)
        yy = 198
        for n in notes:
            for part in wrap(n, 40):
                pdf.drawString(nx * MM, yy * MM, part)
                yy -= 7
        pdf.setFont(FONT, 3.6 * MM)
        yy -= 8
        for ln in ("Counter 600 deep, 850 high; wall units 350 deep above.",
                   "Clear walkway min 0.9 m between counter and furniture.",
                   "Hatched = wall.  Dashed edge = open side.",
                   "Windows: place to suit this layout."):
            pdf.drawString(nx * MM, yy * MM, ln)
            yy -= 6
    pdf.showPage()
    pdf.save()
    doc.saveas(os.path.join(OUT, NAME + ".dxf"))
    print("written", NAME)


if __name__ == "__main__":
    main()
