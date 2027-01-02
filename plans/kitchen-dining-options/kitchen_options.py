"""Kitchen / dining layout options for a 3.50 x 4.00 m room (clear inside).
x = along bottom wall (0 = left wall), y = up from bottom wall. Metres.
Writes Kitchen_Dining_Options.pdf (A3, 4 options at 1:50) and .dxf (true size, mm)."""
import math, os
from reportlab.lib.pagesizes import A3, landscape
from reportlab.pdfgen import canvas
import ezdxf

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
    def __init__(self, c, msp, ox, oy, dx):
        self.c, self.msp, self.ox, self.oy, self.dx = c, msp, ox, oy, dx   # ox, oy paper mm; dx DXF offset m

    def P(self, x, y):
        return ((self.ox + x * 1000 / SC) * MM, (self.oy + y * 1000 / SC) * MM)

    def D(self, x, y):
        return ((x + self.dx) * 1000, y * 1000)

    def poly(self, pts, layer, lw=0.25, fill=None, close=True, dash=False):
        c = self.c
        c.setLineWidth(lw)
        c.setDash(3, 2) if dash else c.setDash()
        p = c.beginPath()
        q = [self.P(*a) for a in pts]
        p.moveTo(*q[0])
        for a in q[1:]:
            p.lineTo(*a)
        if close:
            p.close()
        if fill:
            c.setFillColorRGB(*fill)
        c.drawPath(p, stroke=1, fill=1 if fill else 0)
        c.setDash()
        self.msp.add_lwpolyline([self.D(*a) for a in pts], close=close, dxfattribs={"layer": layer})

    def rect(self, x0, y0, x1, y1, layer, lw=0.25, fill=None, dash=False):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer, lw, fill, True, dash)

    def line(self, x0, y0, x1, y1, layer, lw=0.2, dash=False):
        self.poly([(x0, y0), (x1, y1)], layer, lw, None, False, dash)

    def circle(self, x, y, r, layer, lw=0.2, fill=None):
        self.c.setLineWidth(lw)
        if fill:
            self.c.setFillColorRGB(*fill)
        self.c.circle(*self.P(x, y), r * 1000 / SC * MM, stroke=1, fill=1 if fill else 0)
        self.msp.add_circle(self.D(x, y), r * 1000, dxfattribs={"layer": layer})

    def arc(self, cx, cy, r, a0, a1, layer):
        n = 16
        pts = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
        self.poly(pts, layer, 0.15, None, False)

    def text(self, x, y, s, h=2.2, bold=False, rot=0, color=(0, 0, 0)):
        h = max(h * 1.6, 2.0)          # rev 3: larger, readable text
        c = self.c
        c.saveState()
        c.setFillColorRGB(*color)
        c.setFont("Helvetica-Bold" if bold else "Helvetica", h * MM)
        px, py = self.P(x, y)
        c.translate(px, py)
        c.rotate(rot)
        c.drawCentredString(0, -h * MM * 0.35, s)
        c.restoreState()
        t = self.msp.add_text(s, dxfattribs={"layer": "K-TEXT", "height": h * SC, "rotation": rot})
        t.set_placement(self.D(x, y), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)

    # ---------------------------------------------------------------- room shell
    def shell(self):
        w, g = WALL, (0.2, 0.2, 0.2)
        self.rect(-w, -w, 0, LWALL_TOP, "K-WALL", 0.3, g)              # left wall
        self.rect(-w, DOOR[1], 0, DOOR[1] + 0.3, "K-WALL", 0.3, g)      # wall stub beyond door
        self.rect(-w, -w, NOTCH[0] + w, 0, "K-WALL", 0.3, g)           # bottom
        self.rect(NOTCH[0], -w, NOTCH[0] + w, NOTCH[3], "K-WALL", 0.3, g)   # notch wall
        self.rect(NOTCH[0], NOTCH[3] - w, RW + w, NOTCH[3], "K-WALL", 0.3, g)
        self.rect(RW, NOTCH[3] - w, RW + w, RWALL_TOP, "K-WALL", 0.3, g)    # right wall (part)
        self.text(NOTCH[0] + 0.45, 0.45, "VERANDAH", 1.0, rot=90, color=(0.4, 0.4, 0.4))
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
        self.rect(x0, y0, x1, y1, "K-FURN", 0.3, (0.93, 0.90, 0.84))
        if label:
            self.text((x0 + x1) / 2, (y0 + y1) / 2, label, 1.1, color=(0.35, 0.35, 0.35), rot=90 if (y1 - y0) > (x1 - x0) * 1.5 else 0)

    def sink(self, x, y, vertical=False):
        w, h = (0.45, 0.8) if vertical else (0.8, 0.45)
        self.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, "K-FIX", 0.25, (0.85, 0.92, 0.97))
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
        self.rect(x0, y0, x1, y1, "K-FIX", 0.3, (0.82, 0.86, 0.90))
        self.line(x0, y0, x1, y1, "K-FIX", 0.1)
        self.text((x0 + x1) / 2, (y0 + y1) / 2, "FRIDGE", 1.1, bold=True)

    def tall(self, x0, y0, x1, y1, label):
        self.rect(x0, y0, x1, y1, "K-FURN", 0.3, (0.88, 0.84, 0.76))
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
        self.rect(cx - lx / 2, cy - ly / 2, cx + lx / 2, cy + ly / 2, "K-FURN", 0.35, (0.80, 0.66, 0.48))
        self.text(cx, cy, label, 1.2, bold=True, rot=90 if ly > lx else 0)

    def round_table(self, cx, cy, r, n, label):
        for i in range(n):
            a = math.radians(45 + i * 360 / n)
            self.circle(cx + (r + 0.22) * math.cos(a), cy + (r + 0.22) * math.sin(a), 0.2, "K-FURN", 0.2, (1, 1, 1))
        self.circle(cx, cy, r, "K-FURN", 0.35, (0.80, 0.66, 0.48))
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
    p.tall(RW - 0.45, 1.0, RW, 2.0, "CROCKERY")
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
    pdf.setLineWidth(0.6)
    pdf.rect(10 * MM, 10 * MM, (W - 20) * MM, (H - 20) * MM)
    pdf.setFont("Helvetica-Bold", 6.0 * MM)
    pdf.drawString(18 * MM, (H - 21) * MM, "KITCHEN / DINING - LAYOUT OPTIONS (3.50 x 4.00 m, open plan) - REV 3")
    pdf.setFont("Helvetica", 3.2 * MM)
    pdf.drawString(18 * MM, (H - 28) * MM,
                   "Scale 1:50.  Counter 600 deep, 850 high.  Walls as marked by client (left, bottom, verandah, right up to "
                   "3.17 m); top & upper right OPEN. Windows not shown.")
    opts = (opt_A, opt_B, opt_C, opt_D)
    for i, fn in enumerate(opts):
        ox = 32 + (i % 2) * 200
        oy = 160 if i < 2 else 38
        p = Pad(pdf, msp, ox, oy, i * 5.0)
        p.shell()
        title, notes = fn(p)
        pdf.setFillColorRGB(0, 0, 0)
        nx = ox + 92
        pdf.setFont("Helvetica-Bold", 5.0 * MM)
        pdf.drawString(nx * MM, (oy + 88) * MM, title[:9])
        words, lines, cur = title[11:].split(), [], ""
        for wd in words:
            if len(cur) + len(wd) > 24:
                lines.append(cur); cur = wd
            else:
                cur = (cur + " " + wd).strip()
        lines.append(cur)
        pdf.setFont("Helvetica-Bold", 3.4 * MM)
        for k, ln in enumerate(lines):
            pdf.drawString(nx * MM, (oy + 81 - k * 5) * MM, ln)
        pdf.setFont("Helvetica", 3.0 * MM)
        y0 = oy + 81 - len(lines) * 5 - 4
        k2 = 0
        for n in notes:
            for part in [n[j:j + 38] for j in range(0, len(n), 38)] if len(n) <= 38 else wrap(n, 38):
                pdf.drawString(nx * MM, (y0 - k2 * 4.8) * MM, part)
                k2 += 1
        t = msp.add_text(title, dxfattribs={"layer": "K-TEXT", "height": 120})
        t.set_placement((i * 5000, RD * 1000 + 700))
    pdf.setFont("Helvetica", 3.0 * MM)
    legend = ["LEGEND:  beige = counter  |  blue = sink  |  black = hob (dashed = chimney)  |  grey-blue = fridge  |",
              "brown = table, white = chairs / stools  |  dashed triangle = work triangle  |  dashed box = door swing"]
    for k, s in enumerate(legend):
        pdf.drawString(120 * MM, (145 - k * 4.5) * MM, s)
    pdf.drawString(120 * MM, 136 * MM, "Vastu (if the plan's top is north): cook facing east, hob SE, sink NE of hob, fridge SW / W.")
    pdf.showPage()
    pdf.save()
    doc.saveas(os.path.join(OUT, NAME + ".dxf"))
    print("written", NAME)


if __name__ == "__main__":
    main()
