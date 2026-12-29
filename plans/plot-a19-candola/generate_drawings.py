"""
Plot A-19, Candola (Ponda, Goa) - Stilt + G+1 residential building.
Generates the TCP drawing set (v3, stilt floor added) as both PDF (A3 sheets)
and DXF (model space, true size in millimetres, one sheet after another).

    python3 generate_drawings.py  ->  Plot_A19_House_Plans_TCP_v3_Stilt.pdf / .dxf
"""
import math
import os

import ezdxf
from ezdxf.enums import TextEntityAlignment
from reportlab.lib.pagesizes import A3, landscape
from reportlab.pdfgen import canvas as rl_canvas

OUT = os.path.dirname(os.path.abspath(__file__))
NAME = "Plot_A19_House_Plans_TCP_v9_Stilt"
DATE = "29-12-2026"
PW, PH = 420.0, 297.0  # A3 landscape, mm
MM = 72 / 25.4

# ---------------------------------------------------------------- building data
L, W = 15.50, 6.37          # footprint (m), x = east (length), y = north (width)
TE, TI = 0.23, 0.115         # wall thickness external / internal
YN_IN = W - TE               # 6.14 inner face north wall
YM0, YM1 = 3.155, 3.27       # spine wall
BAL = (-1.19, 0.0, 0.0, 6.37)  # v7: GF full-width front balcony (bedroom + living)

LV = dict(GL=0.0, STILT=0.15, GF=3.15, FF=6.25, EAVES=9.35, RIDGE=11.15)

FF_FRONT = (-1.19, 0.0, 0.0, W)          # v6 full-width FF front balcony
BOW = (2.0, 4.37, -1.50)                 # bowed centre: y0, y1, max projection (x)
FRONT_COLS = [(-1.36, 2.42), (-1.36, 3.95)]  # columns under the bow (centre x, y), dia 0.28
STAIR_X0 = TE                            # v9: stair hall x 0.23-3.51 (SW, beside living room)
# v9 south band, west to east: STAIR 0.23-3.51 | TOILET 3.625-5.305 | BEDROOM 5.42-9.45 | STORE / WASHROOM
COLS_X = [0.0, 4.095, 9.30, 12.25, 15.05]   # left edge of 0.45-long columns
COLS_Y = [0.0, 3.06, 6.07]                  # bottom edge of 0.30-wide columns


class Sheet:
    """Entities are stored in paper millimetres; scale maps paper -> world."""

    def __init__(self, title, scale, number):
        self.title, self.scale, self.number = title, scale, number
        self.ents = []

    # primitive recorders -------------------------------------------------
    def line(self, p, q, layer="A-ANNO", lw=0.25, dash=False, color=(0, 0, 0)):
        self.ents.append(("line", layer, dict(p=p, q=q, lw=lw, dash=dash, color=color)))

    def poly(self, pts, layer="A-ANNO", lw=0.25, closed=True, fill=None, stroke=True,
             dash=False, color=(0, 0, 0)):
        self.ents.append(("poly", layer, dict(pts=pts, lw=lw, closed=closed, fill=fill,
                                              stroke=stroke, dash=dash, color=color)))

    def rect(self, x0, y0, x1, y1, **kw):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], **kw)

    def arc(self, c, r, a0, a1, layer="A-DOOR", lw=0.18):
        self.ents.append(("arc", layer, dict(c=c, r=r, a0=a0, a1=a1, lw=lw)))

    def circle(self, c, r, layer="A-SITE", lw=0.25, fill=None):
        self.ents.append(("circle", layer, dict(c=c, r=r, lw=lw, fill=fill)))

    def text(self, p, s, h=2.5, layer="A-TEXT", align="c", rot=0, bold=False,
             color=(0, 0, 0)):
        self.ents.append(("text", layer, dict(p=p, s=s, h=h, align=align, rot=rot,
                                              bold=bold, color=color)))

    def dim(self, p, q, off, label=None, layer="A-DIMS", h=2.2):
        """Linear dimension between paper points p and q, offset perpendicular."""
        dx, dy = q[0] - p[0], q[1] - p[1]
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln, dx / ln
        a = (p[0] + nx * off, p[1] + ny * off)
        b = (q[0] + nx * off, q[1] + ny * off)
        col = (0, 0.45, 0)
        self.line(p, (a[0] + nx * 1.5 * sgn(off), a[1] + ny * 1.5 * sgn(off)), layer, 0.13, color=col)
        self.line(q, (b[0] + nx * 1.5 * sgn(off), b[1] + ny * 1.5 * sgn(off)), layer, 0.13, color=col)
        self.line(a, b, layer, 0.18, color=col)
        ux, uy = dx / ln, dy / ln
        for c in (a, b):  # architectural ticks
            self.line((c[0] - (ux + nx) * 1.1, c[1] - (uy + ny) * 1.1),
                      (c[0] + (ux + nx) * 1.1, c[1] + (uy + ny) * 1.1), layer, 0.35, color=col)
        if label is None:
            label = f"{ln * self.scale / 1000:.2f}"
        rot = math.degrees(math.atan2(dy, dx))
        if rot > 90 or rot <= -90:
            rot += 180
        mid = ((a[0] + b[0]) / 2 + nx * 1.6 * sgn(off), (a[1] + b[1]) / 2 + ny * 1.6 * sgn(off))
        self.text(mid, label, h, layer, "c", rot, color=col)


def sgn(v):
    return 1 if v >= 0 else -1


# ---------------------------------------------------------------- sheet furniture
def frame(sh, subtitle_lines=()):
    sh.rect(5, 5, PW - 5, PH - 5, layer="A-FRAME", lw=0.5)
    sh.rect(10, 10, PW - 10, PH - 10, layer="A-FRAME", lw=0.7)
    # title block (bottom right)
    x0, x1 = 215, PW - 10
    sh.rect(x0, 10, x1, 70, layer="A-FRAME", lw=0.5)
    for y in (24, 38, 52):
        sh.line((x0, y), (x1, y), "A-FRAME", 0.35)
    sh.text((x0 + 3, 63), "PROPOSED RESIDENTIAL BUILDING (STILT + GROUND + 1 FLOOR) ON PLOT NO. A-19",
            3.0, "A-TEXT", "l")
    sh.text((x0 + 3, 57.5), "Survey No./Sub-Div. No. 17/1, Candola Village, Ponda Taluka, Goa", 2.3,
            "A-TEXT", "l")
    sh.text((x0 + 3, 45.5), sh.title, 3.6, "A-TEXT", "l", bold=True)
    sh.text((x0 + 3, 40.5), f"SCALE 1:{sh.scale}     DATE: {DATE}     SHEET {sh.number} OF 6     REV v9 (STAIR SHIFT)",
            2.3, "A-TEXT", "l")
    sh.text((x0 + 3, 29), "OWNER: ______________________", 2.6, "A-TEXT", "l")
    sh.text((x0 + 108, 29), "TCP / PANCHAYAT SEAL: ____________", 2.6, "A-TEXT", "l")
    sh.text((x0 + 3, 15), "ARCHITECT / ENGINEER (Reg. No.): ______________________", 2.6, "A-TEXT", "l")
    # revision box
    sh.rect(x0, 70, x1, 84, layer="A-FRAME", lw=0.35)
    sh.text((x0 + 3, 81.9), "REV v9 - 29-12-2026: Stair shifted to SW beside living (stilt, GF, FF); toilet & bedroom shifted E for privacy; tandem cars.", 1.6, "A-TEXT", "l")
    sh.text((x0 + 3, 79.6), "REV v8 - 29-12-2026: Windows removed - Dev Ghar (N, E), dining (N), GF bedroom & living (W), MBR 1 & MBR 2 (S).", 1.6, "A-TEXT", "l")
    sh.text((x0 + 3, 77.3), "REV v5 - 25-12-2026: Vastu - Dev Ghar kept in NE, stilt toilet out of NE, sump NE, OHT SW, kitchen fit-out.", 1.6, "A-TEXT", "l")
    sh.text((x0 + 3, 75.0), "REV v4-v7 - 25-12-2026: Client mark-up balconies, FF suite, glazed stair; front balconies & elevation per photo.", 1.6, "A-TEXT", "l")
    sh.text((x0 + 3, 72.7), "REV v3 - 12-12-2026: Stilt floor; raised 3.00 m; hipped tiled roof.  REV v2 - 07-12-2026: G+1 issue.", 1.6, "A-TEXT", "l")


def north_arrow(sh, cx, cy, r=8):
    sh.circle((cx, cy), r, "A-ANNO", 0.3)
    sh.poly([(cx, cy + r), (cx - r * 0.35, cy - r * 0.6), (cx, cy - r * 0.25)], "A-ANNO",
            fill=(0, 0, 0), lw=0.2)
    sh.poly([(cx, cy + r), (cx + r * 0.35, cy - r * 0.6), (cx, cy - r * 0.25)], "A-ANNO", lw=0.2)
    sh.text((cx, cy + r + 2.2), "N", 3.2, "A-ANNO", "c", bold=True)


# ---------------------------------------------------------------- plan helpers
class Plan:
    def __init__(self, sh, ox, oy):
        self.sh, self.ox, self.oy = sh, ox, oy
        self.k = 1000 / sh.scale

    def P(self, x, y):
        return (self.ox + x * self.k, self.oy + y * self.k)

    def rect(self, x0, y0, x1, y1, **kw):
        a, b = self.P(x0, y0), self.P(x1, y1)
        self.sh.rect(a[0], a[1], b[0], b[1], **kw)

    def line(self, x0, y0, x1, y1, **kw):
        self.sh.line(self.P(x0, y0), self.P(x1, y1), **kw)

    def text(self, x, y, s, h=2.5, **kw):
        self.sh.text(self.P(x, y), s, h, **kw)

    def wall(self, x0, y0, x1, y1, openings=()):
        """Wall rectangle with openings [(a, b, kind, opts)] along its long axis."""
        horiz = (x1 - x0) >= (y1 - y0)
        lo, hi = (x0, x1) if horiz else (y0, y1)
        t0, t1 = (y0, y1) if horiz else (x0, x1)
        cuts = sorted(openings, key=lambda o: o[0])
        pos = lo
        segs = []
        for o in cuts:
            if o[0] > pos:
                segs.append((pos, o[0]))
            pos = max(pos, o[1])
        if pos < hi:
            segs.append((pos, hi))
        for a, b in segs:
            if horiz:
                self.rect(a, t0, b, t1, layer="A-WALL", fill=(0.13, 0.13, 0.13), lw=0.35)
            else:
                self.rect(t0, a, t1, b, layer="A-WALL", fill=(0.13, 0.13, 0.13), lw=0.35)
        for o in cuts:
            a, b, kind = o[0], o[1], o[2]
            opt = o[3] if len(o) > 3 else {}
            self.opening(horiz, a, b, t0, t1, kind, opt)

    def opening(self, horiz, a, b, t0, t1, kind, opt):
        def Q(u, v):
            return self.P(u, v) if horiz else self.P(v, u)

        sh = self.sh
        if kind in ("W", "V"):
            sh.poly([Q(a, t0), Q(b, t0), Q(b, t1), Q(a, t1)], "A-GLAZ", 0.25,
                    fill=(1, 1, 1), color=(0, 0.25, 0.6))
            tm = (t0 + t1) / 2
            for d in (-0.02, 0.02):
                sh.line(Q(a, tm + d), Q(b, tm + d), "A-GLAZ", 0.2, color=(0, 0.35, 0.8))
        elif kind == "D":
            # opt: hinge 'a'|'b', side +1 (towards +normal) / -1
            sh.line(Q(a, t0), Q(a, t1), "A-DOOR", 0.25)
            sh.line(Q(b, t0), Q(b, t1), "A-DOOR", 0.25)
            w = b - a
            side = opt.get("side", 1)
            tface = t1 if side > 0 else t0
            hinge = a if opt.get("hinge", "a") == "a" else b
            other = b if hinge == a else a
            leaf_end = (hinge, tface + side * w)
            sh.line(Q(hinge, tface), Q(*leaf_end), "A-DOOR", 0.3)
            # arc from closed position (other, tface) to leaf_end about (hinge, tface)
            c = Q(hinge, tface)
            p1 = Q(other, tface)
            p2 = Q(*leaf_end)
            a1 = math.degrees(math.atan2(p1[1] - c[1], p1[0] - c[0]))
            a2 = math.degrees(math.atan2(p2[1] - c[1], p2[0] - c[0]))
            s, e = (a1, a2) if (a2 - a1) % 360 < 180 else (a2, a1)
            sh.arc(c, w * self.k, s, e, "A-DOOR", 0.18)
        elif kind == "DD":
            # pair of leaves, one hinged at each jamb, swinging to side opt['side']
            sh.line(Q(a, t0), Q(a, t1), "A-DOOR", 0.25)
            sh.line(Q(b, t0), Q(b, t1), "A-DOOR", 0.25)
            side = opt.get("side", 1)
            tface = t1 if side > 0 else t0
            w = (b - a) / 2
            for hinge, other in ((a, a + w), (b, b - w)):
                c = Q(hinge, tface)
                p1, p2 = Q(other, tface), Q(hinge, tface + side * w)
                sh.line(c, p2, "A-DOOR", 0.3)
                a1 = math.degrees(math.atan2(p1[1] - c[1], p1[0] - c[0]))
                a2 = math.degrees(math.atan2(p2[1] - c[1], p2[0] - c[0]))
                st, en = (a1, a2) if (a2 - a1) % 360 < 180 else (a2, a1)
                sh.arc(c, w * self.k, st, en, "A-DOOR", 0.18)
        elif kind == "O":
            sh.line(Q(a, t0), Q(a, t1), "A-WALL", 0.25)
            sh.line(Q(b, t0), Q(b, t1), "A-WALL", 0.25)

    def furn(self, x0, y0, x1, y1, label=None, h=1.6):
        self.rect(x0, y0, x1, y1, layer="A-FURN", lw=0.15, color=(0.35, 0.35, 0.35))
        if label:
            self.text((x0 + x1) / 2, (y0 + y1) / 2, label, h, layer="A-FURN", color=(0.35, 0.35, 0.35))

    def room(self, x, y, name, area, h=2.6):
        self.text(x, y + 0.18, name, h, layer="A-TEXT", bold=True)
        if area:
            self.text(x, y - 0.25, area, 2.1, layer="A-TEXT")

    def stair(self, label_up, label_dn=None, risers=18, x0=None):
        """Dog-legged stair in hall x0..x0+3.28, y 0.23-3.155: landing at west (v9: SW, beside living)."""
        x0 = STAIR_X0 if x0 is None else x0
        x_land, x_end = x0 + 1.0, x0 + 3.28
        n = risers // 2 - 1
        tread = (x_end - x_land) / n
        ymid = (0.23 + YM0) / 2
        for i in range(n + 1):
            x = x_land + i * tread
            self.line(x, 0.23, x, ymid - 0.05, layer="A-STAIR", lw=0.18)
            self.line(x, ymid + 0.05, x, YM0, layer="A-STAIR", lw=0.18)
        self.rect(x_land, ymid - 0.05, x_end, ymid + 0.05, layer="A-STAIR", lw=0.25)
        self.line(x0, 0.23, x0, YM0, layer="A-STAIR", lw=0.18)
        # walking line: up along south flight (east->west), back along north flight
        yl1, yl2 = (0.23 + ymid) / 2, (ymid + YM0) / 2
        self.line(x_end - 0.15, yl1, x_land - 0.45, yl1, layer="A-STAIR", lw=0.18)
        self.line(x_land - 0.45, yl1, x_land - 0.45, yl2, layer="A-STAIR", lw=0.18)
        self.line(x_land - 0.45, yl2, x_end - 0.3, yl2, layer="A-STAIR", lw=0.18)
        tip = self.P(x_end - 0.15, yl2)
        k = self.k
        self.sh.poly([tip, (tip[0] - 0.22 * k, tip[1] + 0.09 * k), (tip[0] - 0.22 * k, tip[1] - 0.09 * k)],
                     "A-STAIR", fill=(0, 0, 0), lw=0.1)
        self.text(x_end - 0.35, yl1 + 0.22, label_up, 1.8, layer="A-STAIR")
        if label_dn:
            self.text(x0 + 0.5, ymid, label_dn, 1.6, layer="A-STAIR", rot=90)
        self.text(x0 + 2.13, ymid, "STAIR", 1.8, layer="A-STAIR")

    def balcony(self, label="BALCONY"):
        x0, y0, x1, y1 = BAL
        self.rect(x0, y0, x1, y1, layer="A-WALL", lw=0.3)
        self.rect(x0 + 0.1, y0 + 0.1, x1, y1 - 0.1, layer="A-WALL", lw=0.18)
        self.text((x0 + x1) / 2, 4.8, label, 1.7, rot=90)
        self.text((x0 + x1) / 2 - 0.3, 4.8, f"{(x1 - x0) * (y1 - y0):.1f} sq.m", 1.5, rot=90)
        self.text((x0 + x1) / 2, 1.6, "(BEDROOM)", 1.4, rot=90)

    def bow_outline(self, inset=0.0):
        x0, y0, x1, y1 = FF_FRONT
        b0, b1, bx = BOW
        xe = x0 - inset * 0 + inset
        pts = [(x1, y0 + inset), (x0 + inset, y0 + inset), (x0 + inset, b0)]
        r = (b1 - b0) / 2
        for i in range(1, 24):
            t = math.pi * i / 24
            yy = (b0 + b1) / 2 - r * math.cos(t)
            pts.append((x0 + inset + (bx - x0) * math.sin(t), yy))
        pts += [(x0 + inset, b1), (x0 + inset, y1 - inset), (x1, y1 - inset)]
        return pts

    def front_bow_balcony(self):
        self.sh.poly([self.P(*q) for q in self.bow_outline()], "A-WALL", 0.3, fill=(1, 1, 1))
        self.sh.poly([self.P(*q) for q in self.bow_outline(0.1)], "A-WALL", 0.15, closed=False)
        self.text(-0.6, 5.3, "FRONT BALCONY", 1.5, rot=90)
        self.text(-0.6, 1.0, "BALCONY", 1.4, rot=90)
        self.text(-0.95, 3.18, "BOW", 1.3, rot=90)

    def front_columns(self, label=True):
        for cx, cy in FRONT_COLS:
            self.sh.circle(self.P(cx, cy), 0.14 * self.k, "A-COLS", 0.3, fill=(0.2, 0.2, 0.2))
        if label:
            self.text(-1.36, 1.6, "COL.", 1.2, rot=90)

    def balc(self, x0, y0, x1, y1, label="BALCONY"):
        self.rect(x0, y0, x1, y1, layer="A-WALL", lw=0.3, fill=(1, 1, 1))
        vert = (y1 - y0) > (x1 - x0)
        d = 0.1
        self.rect(x0 + d, y0 + d, x1 - d, y1 - d, layer="A-WALL", lw=0.15)
        self.text((x0 + x1) / 2, (y0 + y1) / 2, label, 1.4, rot=90 if vert else 0)

    def boxwin(self, x0, y0, x1, y1):
        self.rect(x0, y0, x1, y1, layer="A-GLAZ", lw=0.25, color=(0, 0.25, 0.6))
        vert = (y1 - y0) > (x1 - x0)
        if vert:
            xm = (x0 + x1) / 2
            self.line(xm, y0, xm, y1, layer="A-GLAZ", lw=0.15, color=(0, 0.35, 0.8))
        else:
            ym = (y0 + y1) / 2
            self.line(x0, ym, x1, ym, layer="A-GLAZ", lw=0.15, color=(0, 0.35, 0.8))

    def ext_walls(self, north=(), south=(), west=(), east=(), skip=()):
        if "S" not in skip:
            self.wall(0, 0, L, TE, south)
        if "N" not in skip:
            self.wall(0, W - TE, L, W, north)
        if "W" not in skip:
            self.wall(0, TE, TE, W - TE, west)
        if "E" not in skip:
            self.wall(L - TE, TE, L, W - TE, east)

    def overall_dims(self, chain=True, bot=-14, left=26):
        sh = self.sh
        sh.dim(self.P(0, 0), self.P(L, 0), bot)
        sh.dim(self.P(0, 0), self.P(0, W), left)
        if chain:
            xs = [0, 4.375, 6.17, 9.45, 11.17, L]
            for a, b in zip(xs, xs[1:]):
                sh.dim(self.P(a, W), self.P(b, W), 31)

    def columns(self, rows=None):
        for cx in COLS_X:
            for cy in COLS_Y:
                if rows and (cx, cy) not in rows:
                    continue
                self.rect(cx, cy, cx + 0.45, cy + 0.30, layer="A-COLS", fill=(0, 0, 0), lw=0.3)


D = lambda hinge="a", side=1: {"hinge": hinge, "side": side}


# ---------------------------------------------------------------- sheet 1: site
def sheet_site():
    sh = Sheet("SITE PLAN & AREA STATEMENT", 100, 1)
    frame(sh)
    north_arrow(sh, 395, 262)
    ox, oy = 55, 142
    p = Plan(sh, ox, oy)
    PL, PWD = 27.0, 11.37
    bx, by = 5.0, 2.0
    # plot boundary
    p.rect(0, 0, PL, PWD, layer="A-SITE", lw=0.6, color=(0.8, 0, 0))
    # setback line (dashed)
    p.rect(bx, by, bx + L, by + W, layer="A-SITE", lw=0.2, dash=True, color=(0.4, 0.4, 0.4))
    # building
    p.rect(bx, by, bx + L, by + W, layer="A-WALL", lw=0.7, fill=(0.93, 0.93, 0.93))
    # balcony projections at front
    p.rect(bx + BAL[0], by + BAL[1], bx, by + BAL[3], layer="A-WALL", lw=0.3, dash=True,
           color=(0, 0.3, 0.8))
    p.text(bx + L / 2, by + W / 2 + 0.9, "PROPOSED STILT + G+1 RESIDENTIAL BUILDING", 3.0, bold=True)
    p.text(bx + L / 2, by + W / 2 + 0.1, "Footprint 6.37 x 15.50 = 98.74 sq.m", 2.3)
    p.text(bx + L / 2, by + W / 2 - 0.6, "Stilt: 2-car parking + lobby | GF + FF residence | hipped tiled roof", 2.0)
    p.rect(bx + FF_FRONT[0], by + 0.0, bx, by + W, layer="A-WALL", lw=0.3, dash=True, color=(0, 0.3, 0.8))  # v6 FF front
    p.rect(bx + BOW[2], by + BOW[0], bx + FF_FRONT[0], by + BOW[1], layer="A-WALL", lw=0.3, dash=True, color=(0, 0.3, 0.8))
    for (x0, y0, x1, y1, _lbl) in GF_BALC + FF_BALC:  # v4 balconies
        p.rect(bx + x0, by + y0, bx + x1, by + y1, layer="A-WALL", lw=0.3, dash=True, color=(0, 0.3, 0.8))
    p.text(bx + 9.5, by + W + 0.6, "balconies (dashed)", 1.4, color=(0, 0.3, 0.8))
    p.text(bx + 2.7, by + 1.2, "2 CARS UNDER STILT", 1.8, color=(0, 0.3, 0.8))
    p.text(bx - 0.6, by + W / 2 - 1.5, "Bal. 1.19", 1.5, rot=90, color=(0, 0.3, 0.8))
    # driveway
    p.rect(0, by + 0.6, bx, by + 5.6, layer="A-SITE", lw=0.2, dash=True, color=(0.4, 0.4, 0.4))
    p.text(2.5, by + 3.1, "DRIVEWAY (paved)", 1.8)
    # compound wall + gates on west
    p.line(-0.15, 0, -0.15, PWD, layer="A-SITE", lw=0.6)
    p.rect(-0.35, by + 0.6, 0.05, by + 5.6, layer="A-SITE", lw=0.3, fill=(1, 1, 1))
    p.text(-1.0, by + 3.1, "CAR GATE 5.0 m (sliding)", 1.8, rot=90)
    p.rect(-0.35, 9.0, 0.05, 10.2, layer="A-SITE", lw=0.3, fill=(1, 1, 1))
    p.text(-1.0, 9.6, "MAIN GATE 1.2", 1.6, rot=90)
    p.text(-3.0, PWD / 2, "12.50 M WIDE ROAD", 2.6, rot=90, bold=True)
    p.line(-3.9, -1.5, -3.9, PWD + 1.5, layer="A-SITE", lw=0.25)
    p.text(-1.6, PWD / 2 + 4.5, "Compound wall 1.5 m", 1.5, rot=90)
    # services
    p.rect(1.0, 9.3, 3.2, 10.4, layer="A-SITE", lw=0.3)
    p.text(2.1, 9.85, "SEPTIC TANK", 1.5)
    sh.circle(p.P(6.2, 9.85), 0.8 * p.k, "A-SITE", 0.3)
    p.text(6.2, 9.85, "SOAK PIT", 1.4)
    p.line(3.2, 9.85, 5.4, 9.85, layer="A-SITE", lw=0.25)
    sh.circle(p.P(24.6, 9.85), 0.7 * p.k, "A-SITE", 0.3)
    p.text(24.6, 9.85, "RWH PIT", 1.4)
    # walkway from gate to stilt
    p.line(0.05, 9.3, bx + 1.0, 9.3, layer="A-SITE", lw=0.15, dash=True)
    p.line(bx + 1.0, 9.3, bx + 1.0, by + W, layer="A-SITE", lw=0.15, dash=True)
    # labels around
    p.text(PL / 2, PWD + 0.8, "N A L L A H  (north boundary - 3.00 m clear setback kept)", 2.4)
    p.text(PL / 2, PWD - 0.6, "SURVEY No. 17/1 - PLOT No. A-19 - AREA 307 SQ.M", 2.4)
    p.text(PL - 3.0, PWD + 2.2, "PLOT A-20", 2.0)
    p.line(-2.0, PWD + 1.6, PL, PWD + 1.6, layer="A-SITE", lw=0.25)
    p.text(PL / 2 + 5.0, -1.1, "PLOT A-18", 2.2)
    p.text(PL + 1.6, PWD / 2, "PLOT A-12 / OPEN SPACE", 2.0, rot=90)
    # dims
    sh.dim(p.P(0, 0), p.P(bx, 0), -6)
    sh.dim(p.P(bx, 0), p.P(bx + L, 0), -6)
    sh.dim(p.P(bx + L, 0), p.P(PL, 0), -6, "6.50 (rear)")
    sh.dim(p.P(0, 0), p.P(PL, 0), -18)
    sh.dim(p.P(PL, 0), p.P(PL, by), -8)
    sh.dim(p.P(PL, by), p.P(PL, by + W), -8)
    sh.dim(p.P(PL, by + W), p.P(PL, PWD), -8)
    p.text(-2.1, PWD / 2 - 3.3, "11.37 m mean width", 1.6, rot=90)

    # area statement
    rows = [
        ("AREA STATEMENT  (Stilt + G + 1)", None),
        ("Plot area (as per plan)", "= 307.00 sq.m"),
        ("Stilt floor gross (6.37 x 15.50)", "=  98.74 sq.m"),
        ("   - open parking / driveway under stilt (exempt)", "=  51.49 sq.m"),
        ("   - stair + entrance lobby (exempt)", "=  17.72 sq.m"),
        ("   - office + lobby + toilet + pump room (counted)", "=  29.53 sq.m"),
        ("Ground floor built-up (6.37 x 15.50)", "=  98.74 sq.m"),
        ("First floor built-up", "=  98.74 sq.m"),
        ("Total FAR area = 29.53 + 98.74 + 98.74", "= 227.01 sq.m"),
        ("Ground coverage = 98.74 / 307", "= 32.2 %"),
        ("F.A.R. achieved = 227.01 / 307", "= 0.74 (74 %)"),
        ("Height: GL to eaves +9.35 | to mid-roof +10.25 | ridge +11.15 m", ""),
        ("Parking: 2 cars (2.5 x 5.0) + 2-wheelers under stilt - provided", ""),
        ("Setbacks: front 5.00 | south 2.00 | north (nallah) 3.00 | rear 6.50", ""),
        ("Balconies (open) not counted in FAR. GF & FF front full width; FF bow projects 1.50 m.", ""),
        ("South balconies 0.90 m deep in the 2.00 m side setback - verify permissibility.", ""),
    ]
    y = 112
    for a, b in rows:
        if b is None:
            sh.text((22, y), a, 3.0, "A-TEXT", "l", bold=True)
            y -= 5
            continue
        sh.text((22, y), a, 2.25, "A-TEXT", "l")
        if b:
            sh.text((118, y), b, 2.25, "A-TEXT", "l")
        y -= 4.1
    sh.text((22, y - 1.5), "NOTE: Stilt clear height 2.55 m below beams (3.00 m floor-to-floor). Exemption of stilt parking", 2.0, "A-TEXT", "l")
    sh.text((22, y - 5.3), "and of rooms in stilt depends on ODP / GLDBCR-2010 (as amended) - values are assumed and must", 2.0, "A-TEXT", "l")
    sh.text((22, y - 9.1), "be verified with Goa TCP / Panchayat before submission.", 2.0, "A-TEXT", "l")
    vastu = [
        "Dev Ghar / pooja - NE (Ishanya), idol on E wall",
        "Kitchen - SE (Agni), cook faces E; sink NE, fridge NW",
        "Master bedroom - SW (FF Master BR 1); GF bedroom SW",
        "Living - NW | Dining - N, next to kitchen",
        "Stair - S, climbs clockwise | Toilets - S / W, none in NE",
        "Main entry - N face of stilt lobby | Parking - W / NW",
        "Sump & RWH pit - NE | Septic tank - NW | OHT - SW",
    ]
    sh.text((220, 118), "VASTU ZONING (west-facing plot, road on W)", 2.5, "A-TEXT", "l", bold=True)
    for i, v in enumerate(vastu):
        sh.text((220, 113 - i * 3.8), "- " + v, 2.0, "A-TEXT", "l")
    return sh


# ---------------------------------------------------------------- sheet 2: stilt
def sheet_stilt():
    sh = Sheet("STILT FLOOR PLAN (NEW)", 50, 2)
    frame(sh)
    north_arrow(sh, 395, 262)
    p = Plan(sh, 62, 128)
    # paving / open stilt
    p.rect(0, 0, L, W, layer="A-HATCH", lw=0.1, fill=(0.95, 0.95, 0.93), stroke=False)
    p.rect(0, 0, L, W, layer="A-ANNO", lw=0.2, dash=True)
    p.columns()
    p.front_columns()
    # enclosed block walls
    # v9: stair + entrance lobby enclosure at SW
    p.wall(0, 0, 5.42, TE, [(0.9, 2.6, "W")])
    p.wall(0, TE, TE, YM0, [(1.0, 2.2, "W")])
    p.wall(0, YM0, 5.42, YM1, [(3.9, 4.9, "D", D("a", -1))])
    p.wall(5.305, TE, 5.42, YM0)
    # office block (old lobby kept as office lobby)
    p.wall(9.45, 0, L, TE, [(9.9, 10.7, "W"), (12.4, 14.0, "W")])
    p.wall(L - TE, TE, L, W - TE, [(1.2, 2.4, "W"), (5.0, 5.6, "V")])
    p.wall(12.355, W - TE, L, W)
    p.wall(9.45, TE, 9.565, YM1)
    p.wall(9.565, YM0, 12.355, YM1, [(9.85, 10.85, "D", D("a", -1))])
    p.wall(12.355, YM0, L - TE, YM1)
    p.wall(11.055, TE, 11.17, YM0, [(0.5, 1.25, "D", D("a", 1)), (2.25, 3.05, "D", D("b", 1))])
    p.wall(11.17, 2.0, 12.785, 2.115)            # stilt toilet moved out of NE (Vastu)
    p.wall(12.67, TE, 12.785, 2.0)
    p.wall(12.355, YM1, 12.47, W - TE, [(4.4, 5.2, "D", D("a", 1))])
    p.stair("UP to GF (+3.15)", risers=18)
    # cars - v9: tandem in the north bay (stair now at SW)
    for x0, n in ((0.45, 1), (5.75, 2)):
        p.furn(x0, 3.5, x0 + 5.0, 6.0)
        p.text(x0 + 2.5, 4.9, f"CAR PARKING {n}", 2.0, bold=True)
        p.text(x0 + 2.5, 4.45, "2.50 x 5.00 (tandem)", 1.7)
    p.furn(5.7, 0.45, 9.25, 2.9)
    p.text(7.47, 1.85, "2-WHEELER /", 1.9)
    p.text(7.47, 1.4, "VISITOR PARKING", 1.9)
    p.room(4.47, 1.6, "ENTRANCE", "LOBBY 4.9 sq.m", 2.2)
    p.room(10.31, 1.6, "OFFICE", "LOBBY 4.4 sq.m", 1.9)
    p.room(14.0, 2.3, "HOME OFFICE", "9.0 sq.m", 2.3)
    p.furn(13.2, 0.4, 14.9, 1.05, "DESK (face N/E)", 1.3)
    p.room(11.9, 1.25, "TOILET", "2.6 sq.m", 1.8)
    p.furn(11.3, 0.35, 11.9, 0.9, "WC", 1.1)
    p.room(14.25, 5.0, "PUMP ROOM", "+ SUMP (UG tank)", 1.9)
    sh.circle(p.P(13.87, 4.0), 0.35 * p.k, "A-ANNO", 0.25)
    p.text(13.87, 4.0, "SUMP", 1.2)
    p.text(7.47, 3.25, "OPEN STILT", 1.6, color=(0.3, 0.3, 0.3))
    # ramp at front (north bay only - stair enclosure at SW)
    p.rect(-0.9, 3.4, 0, 6.0, layer="A-ANNO", lw=0.2)
    for i in range(1, 3):
        p.line(-0.9, 3.4 + i * 0.87, 0, 3.4 + i * 0.87, layer="A-ANNO", lw=0.1)
    p.text(-0.45, 4.7, "RAMP 1:6", 1.5, rot=90)
    p.text(7.75, 6.65, "STILT FLOOR LEVEL +0.15 | FLOOR-TO-FLOOR 3.00 m | CLEAR BELOW BEAMS 2.55 m | COLUMNS 300 x 450 RCC (typ.)", 1.8)
    p.overall_dims(chain=False)
    for a, b in zip(COLS_X, COLS_X[1:] + [L - 0.45]):
        pass
    xs = [0, 3.625, 5.42, 9.45, 11.17, 12.355, L]
    for a, b in zip(xs, xs[1:]):
        sh.dim(p.P(a, W), p.P(b, W), 12)

    notes = [
        "STILT FLOOR - NEW (v3).  Wall: 230 mm external / 115 mm internal masonry. Columns & beams RCC as per structural design.",
        "v9: STAIR moved to SW (below GF living-room side). 2 cars in TANDEM in north bay + 2-wheelers in south bay. Paver / IPS floor.",
        "Main entrance via ENTRANCE LOBBY (door from N) next to the stair - dog-legged stair, 18 x 167 mm risers to GF (+3.15).",
        "VASTU: no toilet in NE - stilt toilet moved to S (off lobby); NE corner = pump room with sump (water in NE); main entry faces N.",
    ]
    for i, n in enumerate(notes):
        sh.text((22, 108 - i * 5), n, 2.1, "A-TEXT", "l")
    sh.text((22, 80), "ROOM SCHEDULE - STILT FLOOR (clear sizes, approx.)", 2.7, "A-TEXT", "l", bold=True)
    sched = [("CAR PARKING (2, tandem)", "2.50 x 5.00 each"), ("ENTRANCE LOBBY", "1.68 x 2.93 = 4.9 sq.m"),
             ("HOME OFFICE", "4.10 x 2.93 - WC = 9.0 sq.m"), ("TOILET", "1.50 x 1.77 = 2.6 sq.m"),
             ("PUMP ROOM + SUMP (NE)", "2.80 x 2.87 = 8.0 sq.m"), ("STAIR (SW) / OFFICE LOBBY", "3.28 x 2.93 / 4.4 sq.m")]
    for i, (a, b) in enumerate(sched):
        x = 22 if i < 3 else 115
        y = 73 - (i % 3) * 5
        sh.text((x, y), a, 2.1, "A-TEXT", "l")
        sh.text((x + 45, y), b, 2.1, "A-TEXT", "l")
    return sh


# ---------------------------------------------------------------- sheet 3: GF
GF_BALC = [  # (x0, y0, x1, y1, label)  - v4 balconies from client mark-up
    (0.9, W, 3.1, W + 1.19, "BALCONY (LIVING)"),
    (8.3, W, 10.7, W + 1.19, "BALCONY (DINING)"),
    (L, 2.9, L + 1.19, 4.6, "BALCONY (E)"),
    (12.9, -0.90, L, 0.0, "KITCHEN BALCONY"),
]
FF_BALC = [
    (5.5, -0.90, 8.3, 0.0, "BALCONY (MBR 1)"),
    (12.2, -0.90, 15.0, 0.0, "BALCONY (SUITE)"),
]


def sheet_gf():
    sh = Sheet("GROUND FLOOR PLAN (+3.15)", 50, 3)
    frame(sh)
    north_arrow(sh, 395, 262)
    p = Plan(sh, 62, 122)
    p.balcony("FRONT BALCONY")
    p.front_columns()
    for b in GF_BALC:
        p.balc(*b)
    p.ext_walls(
        north=[(1.5, 2.5, "D", D("a", 1)), (4.4, 6.0, "W"), (9.0, 10.0, "D", D("a", 1))],
        south=[(0.46, 3.28, "W"), (4.1, 4.8, "V"), (6.7, 8.1, "W"), (9.95, 10.65, "V"), (11.5, 12.6, "W"),
               (13.3, 14.1, "D", D("a", -1))],
        west=[(1.2, 2.4, "W"), (4.8, 6.0, "DD", {"side": -1})],
        east=[(1.2, 2.4, "W"), (3.38, 4.16, "D", D("b", 1))],
    )
    # v9 spine: stair (door from living) | lobby + common toilet | bedroom (door from dining) | store
    p.wall(TE, YM0, 11.17, YM1, [(2.5, 3.4, "D", D("b", 1)), (3.85, 4.75, "D", D("a", -1)),
                                 (8.45, 9.35, "D", D("b", -1)), (9.8, 10.6, "D", D("a", -1))])
    p.wall(11.17, YM0, L - TE, YM1, [(13.0, 13.9, "D", D("a", -1))])
    p.wall(3.51, TE, 3.625, YM0)
    p.wall(5.305, TE, 5.42, YM0)
    p.wall(3.625, 2.36, 5.305, 2.475, [(3.85, 4.65, "D", D("a", -1))])
    p.wall(9.45, TE, 9.565, YM0)
    p.wall(11.055, TE, 11.17, YM0)
    # living / dining partition with door; DEV GHAR kept in its original NE corner (Vastu: Ishanya)
    p.wall(6.94, YM1, 7.055, YN_IN, [(3.35, 4.15, "D", D("a", 1))])
    p.wall(12.355, 4.16, 12.47, YN_IN, [(4.6, 5.5, "D", D("b", -1))])
    p.wall(12.47, 4.16, L - TE, 4.27)
    p.stair("UP to FF", "DN to STILT")
    p.text(1.87, 1.0, "GLAZED - STEPS VISIBLE", 1.4, layer="A-STAIR", color=(0, 0.3, 0.7))
    p.room(3.6, 4.6, "LIVING ROOM", "19.3 sq.m")
    p.room(13.87, 5.4, "DEV GHAR (NE)", "5.2 sq.m", 2.0)
    p.room(13.5, 3.72, "WASH / PASSAGE", "", 1.7)
    p.room(11.2, 3.95, "DINING AREA", "15.2 sq.m", 2.3)
    p.room(7.5, 2.65, "BEDROOM", "11.8 sq.m", 2.2)
    p.room(4.47, 1.35, "COMMON", "TOILET 3.6 sq.m", 1.9)
    p.text(4.47, 2.85, "LOBBY", 1.7)
    p.room(10.31, 1.6, "STORE", "4.3 sq.m", 2.1)
    p.room(13.22, 1.8, "U-SHAPED KITCHEN", "12.0 sq.m", 2.2)
    p.furn(3.0, 5.45, 5.4, 6.05, "SOFA")
    p.furn(0.6, 3.4, 2.4, 3.8, "TV UNIT")
    p.furn(4.6, 4.3, 5.7, 4.9, "TABLE", 1.3)
    p.furn(14.65, 4.4, 15.15, 6.0, "MANDIR", 1.2)
    p.furn(8.6, 4.75, 10.8, 5.55, "DINING TABLE (6)")
    p.furn(12.55, 3.32, 13.25, 3.9, "BASIN", 1.1)
    p.furn(5.5, 0.4, 6.1, 2.6, "WARDROBE", 1.2)
    p.furn(6.6, 0.35, 8.4, 2.15, "BED")
    p.furn(11.3, 0.35, 15.1, 0.95, "COUNTER")
    p.furn(13.95, 2.35, 15.1, 2.95, "SINK (NE)", 1.2)
    p.furn(14.5, 1.0, 15.1, 2.2, "HOB (E)", 1.2)
    p.furn(11.3, 2.2, 11.9, 2.9, "FRIDGE", 1.2)
    p.overall_dims(bot=-24, left=37)
    notes = [
        "v5 VASTU: Dev Ghar kept in NE (idol on E wall, devotee faces E); kitchen SE, cook faces E, sink NE / fridge NW of kitchen;",
        "v9: STAIR shifted to SW beside living room (heavy SW, climbs clockwise); common toilet & bedroom shifted E towards store for",
        "privacy - bedroom entered from dining, toilet via lobby. Front balcony (W) full width; French doors to living, fixed glazing to stair.",
        "Stair south wall fully glazed (steps visible). Doors D 1.00 / 0.90 / 0.80 m | Windows sill 0.90 m | Floor-to-floor 3.10 m",
    ]
    for i, n in enumerate(notes):
        sh.text((22, 94 - i * 5), n, 2.1, "A-TEXT", "l")
    sh.text((22, 71), "ROOM SCHEDULE - GROUND FLOOR (clear sizes, approx.)", 2.7, "A-TEXT", "l", bold=True)
    sched = [("LIVING ROOM", "6.71 x 2.87 = 19.3 sq.m"), ("BEDROOM", "4.03 x 2.93 = 11.8 sq.m"),
             ("COMMON TOILET", "1.68 x 2.13 = 3.6 sq.m"), ("DINING AREA", "5.30 x 2.87 = 15.2 sq.m"),
             ("U-SHAPED KITCHEN", "4.10 x 2.93 = 12.0 sq.m"), ("STORE", "1.49 x 2.93 = 4.3 sq.m"),
             ("DEV GHAR (NE)", "2.80 x 1.87 = 5.2 sq.m"), ("WASH / PASSAGE", "2.80 x 0.88 = 2.5 sq.m"),
             ("FRONT BALCONY", "1.19 x 6.37 = 7.6 sq.m")]
    for i, (a, b) in enumerate(sched):
        x = 22 + (i // 3) * 64
        y = 64 - (i % 3) * 5
        sh.text((x, y), a, 2.0, "A-TEXT", "l")
        sh.text((x + 28, y), b, 2.0, "A-TEXT", "l")
    return sh


# ---------------------------------------------------------------- sheet 4: FF
def sheet_ff():
    sh = Sheet("FIRST FLOOR PLAN (+6.25)", 50, 4)
    frame(sh)
    north_arrow(sh, 395, 262)
    p = Plan(sh, 62, 122)
    p.front_bow_balcony()
    p.front_columns(label=False)
    for b in FF_BALC:
        p.balc(*b)
    p.boxwin(L, 0.5, L + 0.6, 1.6)       # suite east (bed side)
    p.boxwin(L, 4.4, L + 0.6, 5.6)       # suite east (sitting)
    p.ext_walls(
        north=[(1.0, 2.6, "W"), (4.4, 6.0, "W"), (7.8, 9.4, "W"), (12.0, 13.6, "W")],
        south=[(0.46, 3.28, "W"), (4.1, 4.8, "V"), (5.6, 6.4, "D", D("a", 1)),
               (9.95, 10.65, "V"), (12.5, 13.5, "D", D("a", 1))],
        west=[(0.4, 1.1, "W"), (1.5, 2.7, "W"), (3.67, 4.87, "DD", {"side": -1}), (5.27, 5.97, "W")],
        east=[(0.5, 1.6, "W"), (4.4, 5.6, "W")],
    )
    # v9: stair SW (open to hall) | toilet 1 | master bedroom 1 | washroom
    p.wall(3.51, TE, 3.625, YM0)
    p.wall(3.625, 2.36, 5.305, 2.475)
    p.wall(5.305, TE, 5.42, YM0, [(1.5, 2.25, "D", D("a", 1))])
    p.wall(5.305, YM0, 9.565, YM1, [(8.5, 9.3, "D", D("b", -1))])
    p.wall(9.45, TE, 9.565, YM0)
    p.wall(9.565, 2.36, 11.055, 2.475)
    p.wall(11.055, TE, 11.17, YN_IN, [(0.6, 1.35, "D", D("b", 1)), (4.4, 5.3, "D", D("a", 1))])
    p.stair("DN to GF", None)
    p.line(TE, YM0, 3.0, YM0, layer="A-STAIR", lw=0.35)
    p.text(1.6, YM0 + 0.12, "SS RAILING 1.0 m", 1.4, layer="A-STAIR")
    p.text(1.87, 1.0, "GLAZED - STEPS VISIBLE", 1.4, layer="A-STAIR", color=(0, 0.3, 0.7))
    p.room(5.6, 4.9, "FAMILY LIVING HALL", "31.1 sq.m")
    p.room(7.5, 2.65, "MASTER BEDROOM 1", "11.8 sq.m", 1.9)
    p.room(4.47, 1.35, "TOILET 1", "3.6 sq.m", 1.9)
    p.room(10.31, 1.35, "WASHROOM", "(suite) 3.2 sq.m", 1.8)
    p.room(12.9, 4.55, "MASTER SUITE", "24.2 sq.m", 2.1)
    p.furn(1.0, 5.3, 3.5, 6.0, "SOFA 3-SEAT")
    p.furn(4.6, 3.4, 6.4, 3.8, "TV UNIT")
    p.furn(8.85, 0.4, 9.4, 2.0, "WARDROBE", 1.1)
    p.furn(6.65, 0.35, 8.45, 2.15, "BED")
    # master suite fit-out (client notes: wardrobe, washroom, dressing, balcony, study table)
    p.furn(13.1, 1.75, 15.2, 3.55, "BED")
    p.furn(11.2, 1.5, 11.8, 3.2, "WARDROBE", 1.2)
    p.furn(11.3, 0.3, 12.3, 0.75, "DRESSER", 1.2)
    p.text(12.45, 1.95, "DRESSING", 1.4)
    p.furn(12.1, 5.5, 13.9, 6.1, "STUDY TABLE", 1.3)
    p.furn(14.1, 4.3, 15.15, 5.4, "SITTING", 1.3)
    p.text(L + 0.35, 3.0, "BOX WINDOWS", 1.2, rot=90)
    p.overall_dims(bot=-24, left=37)
    notes = [
        "v4 (client mark-up): Master Bedroom 2 merged with sitting area into a MASTER SUITE (wardrobe, dressing area, attached",
        "washroom, study table, south balcony); new wall with door between hall and suite. New south balcony to Master BR 1.",
        "v6: full-width FRONT BALCONY (W) to hall & MBR 1 with bowed centre on 2 columns, arched French doors (as photo); box windows E.",
        "v9: STAIR shifted to SW (as GF); Toilet 1 & Master BR 1 shifted E towards washroom; MBR 1 entered off hall, bed head S. OHT SW.",
    ]
    for i, n in enumerate(notes):
        sh.text((22, 94 - i * 5), n, 2.1, "A-TEXT", "l")
    sh.text((22, 71), "ROOM SCHEDULE - FIRST FLOOR (clear sizes, approx.)", 2.7, "A-TEXT", "l", bold=True)
    sched = [("FAMILY LIVING HALL", "10.83 x 2.87 = 31.1 sq.m"), ("MASTER BEDROOM 1", "4.03 x 2.93 = 11.8 sq.m"),
             ("TOILET 1", "1.68 x 2.13 = 3.6 sq.m"), ("MASTER SUITE", "4.10 x 5.91 = 24.2 sq.m"),
             ("WASHROOM (suite)", "1.49 x 2.13 = 3.2 sq.m"), ("BALCONIES", "front full-width + 2 south")]
    for i, (a, b) in enumerate(sched):
        x = 22 + (i // 3) * 80
        y = 64 - (i % 3) * 5
        sh.text((x, y), a, 2.0, "A-TEXT", "l")
        sh.text((x + 33, y), b, 2.0, "A-TEXT", "l")
    return sh


# ---------------------------------------------------------------- sheet 5: elevations
class Elev(Plan):
    """u = horizontal (m), z = height (m)."""

    def win(self, u0, u1, z_floor, sill=0.9, spring=1.9, door=False, fill=(0.80, 0.86, 0.92)):
        zb = z_floor + (0.0 if door else sill)
        zs = z_floor + spring
        r = (u1 - u0) / 2
        pts = [self.P(u0, zb), self.P(u1, zb), self.P(u1, zs)]
        for i in range(1, 16):
            a = math.radians(i * 180 / 16)
            pts.append(self.P((u0 + u1) / 2 + r * math.cos(a), zs + r * math.sin(a)))
        pts.append(self.P(u0, zs))
        self.sh.poly(pts, "A-ELEV", 0.3, fill=fill)
        # frame + mullion + transom
        self.line((u0 + u1) / 2, zb, (u0 + u1) / 2, zs + r, layer="A-ELEV", lw=0.15)
        self.line(u0, zs, u1, zs, layer="A-ELEV", lw=0.15)
        # moulded surround
        pts2 = [self.P(u0 - 0.1, zb), self.P(u0 - 0.1, zs)]
        for i in range(0, 17):
            a = math.radians(180 - i * 180 / 16)
            pts2.append(self.P((u0 + u1) / 2 + (r + 0.1) * math.cos(a), zs + (r + 0.1) * math.sin(a)))
        pts2.append(self.P(u1 + 0.1, zb))
        self.sh.poly(pts2, "A-ELEV", 0.18, closed=False)
        if not door:
            self.rect(u0 - 0.15, zb - 0.08, u1 + 0.15, zb, layer="A-ELEV", lw=0.2, fill=(1, 1, 1))

    def french(self, a, b, z, stone=(0.93, 0.89, 0.80)):
        """Arched French door pair with sunburst bars and keystone."""
        self.win(a, b, z, door=True, spring=2.0, fill=(0.35, 0.32, 0.30))
        r, cu = (b - a) / 2, (a + b) / 2
        for k in (1, 3):
            self.line(a + k * (b - a) / 4, z, a + k * (b - a) / 4, z + 2.0, layer="A-ELEV", lw=0.1)
        for ang in (30, 60, 120, 150):
            t = math.radians(ang)
            self.line(cu, z + 2.0, cu + r * math.cos(t), z + 2.0 + r * math.sin(t), layer="A-ELEV", lw=0.1)
        self.rect(cu - 0.08, z + 2.0 + r + 0.02, cu + 0.08, z + 2.0 + r + 0.2, layer="A-ELEV", lw=0.2, fill=stone)

    def balustrade(self, u0, u1, z, h=1.05):
        self.rect(u0, z + h - 0.12, u1, z + h, layer="A-ELEV", lw=0.25, fill=(1, 1, 1))
        self.rect(u0, z, u1, z + 0.12, layer="A-ELEV", lw=0.25, fill=(1, 1, 1))
        n = int((u1 - u0) / 0.16)
        for i in range(n):
            uc = u0 + (i + 0.5) * (u1 - u0) / n
            self.rect(uc - 0.04, z + 0.12, uc + 0.04, z + h - 0.12, layer="A-ELEV", lw=0.1)

    def iron_railing(self, u0, u1, z, h=1.05, piers=()):
        dark = (0.12, 0.12, 0.12)
        self.rect(u0, z + h - 0.06, u1, z + h, layer="A-ELEV", lw=0.25, fill=dark)
        self.rect(u0, z + 0.05, u1, z + 0.1, layer="A-ELEV", lw=0.2, fill=dark)
        n = int((u1 - u0) / 0.1)
        for i in range(n + 1):
            uu = u0 + i * (u1 - u0) / n
            self.line(uu, z + 0.1, uu, z + h - 0.06, layer="A-ELEV", lw=0.08)
        m = int((u1 - u0) / 0.3)
        for i in range(m):  # scrollwork
            uc = u0 + (i + 0.5) * (u1 - u0) / m
            self.sh.circle(self.P(uc, z + h * 0.55), 0.11 * self.k, "A-ELEV", 0.15)
            self.sh.circle(self.P(uc, z + h * 0.25), 0.06 * self.k, "A-ELEV", 0.12)
        for pu in piers:  # stone piers with planters
            self.rect(pu, z, pu + 0.2, z + h + 0.08, layer="A-ELEV", lw=0.25, fill=(0.93, 0.89, 0.80))
            self.sh.poly([self.P(pu - 0.02, z + h + 0.08), self.P(pu + 0.22, z + h + 0.08),
                          self.P(pu + 0.17, z + h + 0.25), self.P(pu + 0.03, z + h + 0.25)],
                         "A-ELEV", 0.15, fill=(0.75, 0.40, 0.25))

    def cornice(self, u0, u1, z, proj=0.15, depth=0.3):
        self.rect(u0 - proj, z - depth, u1 + proj, z, layer="A-ELEV", lw=0.3, fill=(1, 1, 1))
        self.line(u0 - proj, z - depth / 2, u1 + proj, z - depth / 2, layer="A-ELEV", lw=0.12)

    def hip_roof(self, u0, u1, hip_len, ov=0.6):
        z0, z1 = LV["EAVES"], LV["RIDGE"]
        pts = [self.P(u0 - ov, z0), self.P(u1 + ov, z0), self.P(u1 - hip_len, z1),
               self.P(u0 + hip_len, z1)] if (u1 - u0) > 2 * hip_len else \
              [self.P(u0 - ov, z0), self.P(u1 + ov, z0), self.P((u0 + u1) / 2, z1)]
        self.sh.poly(pts, "A-ROOF", 0.4, fill=(0.55, 0.25, 0.20))
        # tile courses
        n = 8
        for i in range(1, n):
            z = z0 + (z1 - z0) * i / n
            t = i / n
            self.line(u0 - ov + (hip_len + ov) * t, z, u1 + ov - (hip_len + ov) * t, z,
                      layer="A-ROOF", lw=0.08)


def draw_front(sh, ox, oy, big=False):
    """Front (west) elevation; u = 6.37 - y (north on the left)."""
    e = Elev(sh, ox, oy)
    gl, st, gf, ff, ev = LV["GL"], LV["STILT"], LV["GF"], LV["FF"], LV["EAVES"]
    cream, stone = (0.96, 0.93, 0.86), (0.93, 0.89, 0.80)
    e.line(-3.0 if not big else -2.0, gl, 10.0 if not big else 7.4, gl, layer="A-ELEV", lw=0.6)
    # ---- stilt
    e.rect(0, st, W, gf - 0.45, layer="A-ELEV", lw=0.1, fill=(0.25, 0.25, 0.27))
    e.rect(-1.6, gl, W, st, layer="A-ELEV", lw=0.2, fill=(0.7, 0.7, 0.7))
    for uc in (0.0, 3.16, W - 0.30):
        e.rect(uc, st, uc + 0.30, gf - 0.45, layer="A-ELEV", lw=0.3, fill=cream)
        e.rect(uc - 0.05, st, uc + 0.35, st + 0.3, layer="A-ELEV", lw=0.2, fill=cream)
        e.rect(uc - 0.05, gf - 0.75, uc + 0.35, gf - 0.45, layer="A-ELEV", lw=0.2, fill=cream)
    e.rect(0.5, st + 0.2, 2.75, st + 1.5, layer="A-ELEV", lw=0.2, fill=(0.5, 0.5, 0.55))  # car (tandem, N bay)
    # v9: stair + entrance lobby enclosure at SW (right half of this view)
    e.rect(6.37 - YM1, st, W, gf - 0.45, layer="A-ELEV", lw=0.3, fill=stone)
    for i in range(1, 6):
        e.line(6.37 - YM1, st + i * 0.42, W, st + i * 0.42, layer="A-ELEV", lw=0.08)
    e.win(6.37 - 2.2, 6.37 - 1.0, st, sill=0.9, spring=1.75)
    # ---- walls, bands
    e.rect(0, gf - 0.45, W, ev, layer="A-ELEV", lw=0.45, fill=cream)
    e.cornice(0, W, gf + 0.05, 0.12, 0.25)
    # ---- GF as photo: pilasters, arched French doors (bedroom & living), arched windows
    for pu in (0.0, 3.08, W - 0.22):
        e.rect(pu, gf, pu + 0.22, ff - 0.45, layer="A-ELEV", lw=0.25, fill=stone)
        e.rect(pu + 0.06, gf + 2.0, pu + 0.16, gf + 2.3, layer="A-ELEV", lw=0.15, fill=(1.0, 0.85, 0.45))
    for a, b in ((6.37 - 2.4, 6.37 - 1.2), (6.37 - 6.0, 6.37 - 4.8)):
        e.french(a, b, gf, stone)
    # GF full-width front balcony: cast balusters between stone piers with planters
    u0, u1 = 6.37 - BAL[3], 6.37 - BAL[1]
    e.rect(u0, gf - 0.25, u1, gf, layer="A-ELEV", lw=0.3, fill=(1, 1, 1))
    e.balustrade(u0, u1, gf)
    for pu in (u0, 3.08, u1 - 0.24):
        e.rect(pu, gf, pu + 0.24, gf + 1.15, layer="A-ELEV", lw=0.3, fill=stone)
        e.rect(pu - 0.03, gf + 1.15, pu + 0.27, gf + 1.22, layer="A-ELEV", lw=0.2, fill=stone)
        sh.poly([e.P(pu - 0.02, gf + 1.22), e.P(pu + 0.26, gf + 1.22),
                 e.P(pu + 0.2, gf + 1.42), e.P(pu + 0.04, gf + 1.42)], "A-ELEV", 0.15, fill=(0.75, 0.40, 0.25))
    # ---- FF as photo: pilasters with lamps, arched French doors & windows
    for pu in (0.0, 3.08, W - 0.22):
        e.rect(pu, ff, pu + 0.22, ev - 0.4, layer="A-ELEV", lw=0.25, fill=stone)
        e.rect(pu - 0.03, ev - 0.55, pu + 0.25, ev - 0.4, layer="A-ELEV", lw=0.2, fill=stone)
        e.rect(pu + 0.06, ff + 2.0, pu + 0.16, ff + 2.3, layer="A-ELEV", lw=0.15, fill=(1.0, 0.85, 0.45))
    for a, b in ((0.4, 1.1), (5.27, 5.97)):
        e.win(a, b, ff, sill=0.9, spring=1.9, fill=(0.35, 0.32, 0.30))
        e.line((a + b) / 2 - 0.12, ff + 0.9, (a + b) / 2 - 0.12, ff + 2.1, layer="A-ELEV", lw=0.1)
        e.line((a + b) / 2 + 0.12, ff + 0.9, (a + b) / 2 + 0.12, ff + 2.1, layer="A-ELEV", lw=0.1)
    for a, b in ((1.5, 2.7), (3.67, 4.87)):
        e.french(a, b, ff, stone)
    # ---- FF full-width balcony with bowed centre on two columns
    b0, b1 = 6.37 - BOW[1], 6.37 - BOW[0]          # bow in u
    cu = (b0 + b1) / 2
    e.rect(0, ff - 0.25, W, ff, layer="A-ELEV", lw=0.3, fill=(1, 1, 1))
    pts = [e.P(b0, ff)]
    for i in range(0, 21):
        t = math.pi * i / 20
        pts.append(e.P(b0 + (b1 - b0) * i / 20, ff - 0.25 - 0.35 * math.sin(t)))
    pts.append(e.P(b1, ff))
    sh.poly(pts, "A-ELEV", 0.35, fill=(1, 1, 1))
    for cxu in (6.37 - FRONT_COLS[0][1], 6.37 - FRONT_COLS[1][1]):
        e.rect(cxu - 0.14, st, cxu + 0.14, ff - 0.45, layer="A-ELEV", lw=0.3, fill=cream)
        e.rect(cxu - 0.22, st, cxu + 0.22, st + 0.35, layer="A-ELEV", lw=0.25, fill=stone)
        e.rect(cxu - 0.22, ff - 0.6, cxu + 0.22, ff - 0.45, layer="A-ELEV", lw=0.25, fill=stone)
        e.rect(cxu - 0.18, ff - 0.68, cxu + 0.18, ff - 0.6, layer="A-ELEV", lw=0.2, fill=stone)
    e.iron_railing(0, W, ff, piers=(0.0, cu - 0.1, W - 0.2))
    # ---- side balconies in profile (north left, south right)
    e.rect(-1.19, gf - 0.2, 0, gf, layer="A-ELEV", lw=0.3, fill=(1, 1, 1))
    e.balustrade(-1.19, 0, gf)
    for z in (gf, ff):
        e.rect(W, z - 0.2, W + 0.9, z, layer="A-ELEV", lw=0.3, fill=(1, 1, 1))
        e.balustrade(W, W + 0.9, z)
    # ---- eaves cornice with dentils, hipped roof, central pediment
    e.cornice(0, W, ev, 0.35, 0.4)
    for i in range(int((W + 0.6) / 0.18)):
        uu = -0.3 + i * 0.18
        e.rect(uu, ev - 0.38, uu + 0.09, ev - 0.26, layer="A-ELEV", lw=0.08, fill=(1, 1, 1))
    e.hip_roof(0, W, 3.185)
    pc0, pc1 = cu - 1.35, cu + 1.35
    e.rect(pc0, ev, pc1, ev + 1.0, layer="A-ELEV", lw=0.35, fill=cream)
    sh.circle(e.P(cu, ev + 0.5), 0.28 * e.k, "A-ELEV", 0.25)        # relief medallion
    e.line(cu - 0.85, ev + 0.5, cu - 0.32, ev + 0.5, layer="A-ELEV", lw=0.15)
    e.line(cu + 0.32, ev + 0.5, cu + 0.85, ev + 0.5, layer="A-ELEV", lw=0.15)
    e.cornice(pc0, pc1, ev + 1.15, 0.2, 0.15)
    sh.poly([e.P(pc0 - 0.35, ev + 1.15), e.P(pc1 + 0.35, ev + 1.15), e.P(cu, LV["RIDGE"] + 0.05)],
            "A-ROOF", 0.35, fill=(0.55, 0.25, 0.20))
    # ---- level marks, title
    for k, z in LV.items():
        if big and k in ("GL", "STILT"):
            continue  # would run into the title block
        e.line(W + 1.2, z, W + 2.4, z, layer="A-DIMS", lw=0.15)
        e.text(W + 2.5, z + (0.12 if k != "GL" else -0.2), f"{k} {z:+.2f}", 1.6, layer="A-DIMS", align="l")
    e.text(W / 2, -2.0 if not big else -1.0, "FRONT ELEVATION (WEST - ROAD SIDE)", 2.8 if not big else 3.6, bold=True)
    e.text(W / 2, -2.8 if not big else -1.6, f"SCALE 1:{sh.scale}", 1.8 if not big else 2.4)
    sh.dim(e.P(0, gl), e.P(W, gl), -7 if not big else -9)
    return e


def sheet_front_detail():
    sh = Sheet("FRONT ELEVATION (WEST) - GF & FF AS REFERENCE PHOTO", 50, 6)
    frame(sh)
    draw_front(sh, 52, 50, big=True)
    notes = [
        "FF FRONT (v6, per client photo): full-width balcony 1.19 m to family hall & Master BR 1, with a",
        "bowed centre (1.50 m) carried on 2 classical columns 280 dia. from GL; ornamental wrought-iron",
        "railing 1.05 m between stone piers with planters; arched French doors with sunburst glazing bars",
        "and keystones; arched side windows; stone pilasters with wall lamps; dentil eaves cornice;",
        "central pediment with relief medallion and tiled gable. Bow projection in 5.00 m front setback",
        "and column foundations to be verified with TCP / structural engineer.",
        "",
        "GF FRONT (v7/v9, per photo): front balcony full width (1.19 m) to living & stair hall (v9 stair at SW);",
        "cast classical balustrade between stone piers with planters; arched French doors to living, arched",
        "fixed glazing to stair, keystones; stone pilasters with wall lamps. Stilt: stair block (R), tandem cars (L).",
    ]
    for i, n in enumerate(notes):
        sh.text((250, 150 - i * 5), n, 2.0, "A-TEXT", "l")
    return sh


def sheet_elev():
    sh = Sheet("ELEVATIONS - FRONT (WEST) & SIDE (SOUTH)", 100, 5)
    frame(sh)
    draw_front(sh, 40, 135)
    gl = LV["GL"]

    # ---------------- south elevation; u = x
    s = Elev(sh, 175, 135)
    s.line(-3.0, gl, L + 2.0, gl, layer="A-ELEV", lw=0.6)
    s.rect(0, gl, L, LV["STILT"], layer="A-ELEV", lw=0.2, fill=(0.7, 0.7, 0.7))
    s.rect(0, LV["STILT"], L, LV["GF"] - 0.45, layer="A-ELEV", lw=0.3, fill=(0.93, 0.89, 0.80))
    s.rect(5.42, LV["STILT"], 9.45, LV["GF"] - 0.45, layer="A-ELEV", lw=0.1, fill=(0.25, 0.25, 0.27))  # open bay
    # rustication lines on enclosed stilt (v9: stair block SW + office block E)
    for i in range(1, 6):
        z = LV["STILT"] + i * 0.42
        s.line(0, z, 5.42, z, layer="A-ELEV", lw=0.08)
        s.line(9.45, z, L, z, layer="A-ELEV", lw=0.08)
    s.rect(9.30, LV["STILT"], 9.75, LV["GF"] - 0.45, layer="A-ELEV", lw=0.3, fill=(0.96, 0.93, 0.86))
    for a, b in ((0.9, 2.6), (9.9, 10.7), (12.4, 14.0)):
        s.win(a, b, LV["STILT"], spring=1.75)
    s.rect(0, LV["GF"] - 0.45, L, LV["EAVES"], layer="A-ELEV", lw=0.45, fill=(0.96, 0.93, 0.86))
    for z in (LV["GF"], LV["FF"]):
        s.cornice(0, L, z + 0.05, 0.12, 0.25)
    s.cornice(0, L, LV["EAVES"], 0.35, 0.4)
    for a, b in ((6.7, 8.1), (4.1, 4.8), (9.95, 10.65), (11.5, 12.6)):
        s.win(a, b, LV["GF"], sill=(1.5 if b - a < 1 else 0.9))
    s.win(13.3, 14.1, LV["GF"], door=True)
    for a, b in ((4.1, 4.8), (9.95, 10.65)):
        s.win(a, b, LV["FF"], sill=(1.5 if b - a < 1 else 0.9))
    for a, b in ((5.6, 6.4), (12.5, 13.5)):
        s.win(a, b, LV["FF"], door=True)
    # v4: glazed stair - steps visible on both floors
    for z in (LV["GF"], LV["FF"]):
        s.rect(0.46, z + 0.1, 3.28, z + 2.75, layer="A-ELEV", lw=0.35, fill=(0.78, 0.85, 0.92))
        for k in range(1, 4):
            s.line(0.46 + k * 0.705, z + 0.1, 0.46 + k * 0.705, z + 2.75, layer="A-ELEV", lw=0.12)
        s.line(3.28, z + 0.1, 0.46, z + 1.55, layer="A-ELEV", lw=0.3)       # flight going up (west)
        s.line(0.46, z + 1.55, 3.28, z + 3.0 if z == LV["GF"] else z + 2.75, layer="A-ELEV", lw=0.3)
    # v4: south balconies (seen face-on)
    for (a, b, z) in ((12.9, L, LV["GF"]), (5.5, 8.3, LV["FF"]), (12.2, 15.0, LV["FF"])):
        s.rect(a, z - 0.2, b, z, layer="A-ELEV", lw=0.3, fill=(1, 1, 1))
        s.balustrade(a, b, z)
    # v4: east balcony (GF) and box windows (FF) in profile
    s.rect(L, LV["GF"] - 0.2, L + 1.19, LV["GF"], layer="A-ELEV", lw=0.3, fill=(1, 1, 1))
    s.balustrade(L, L + 1.19, LV["GF"])
    s.rect(L, LV["FF"] + 0.75, L + 0.6, LV["FF"] + 2.75, layer="A-ELEV", lw=0.4, fill=(0.78, 0.85, 0.92))
    s.rect(BAL[0], LV["GF"] - 0.2, 0, LV["GF"], layer="A-ELEV", lw=0.3, fill=(1, 1, 1))  # GF front balcony
    s.balustrade(BAL[0], 0, LV["GF"])
    s.rect(BOW[2], LV["FF"] - 0.6, 0, LV["FF"], layer="A-ELEV", lw=0.3, fill=(1, 1, 1))   # FF bowed balcony
    s.iron_railing(BOW[2], 0, LV["FF"])
    s.rect(-1.5, LV["STILT"], -1.22, LV["FF"] - 0.6, layer="A-ELEV", lw=0.3, fill=(0.96, 0.93, 0.86))  # columns
    s.hip_roof(0, L, 3.185)
    s.text(L / 2, -2.0, "SIDE ELEVATION (SOUTH)", 2.8, bold=True)
    s.text(L / 2, -2.8, "SCALE 1:100", 1.8)
    sh.dim(s.P(0, gl), s.P(L, gl), -7)
    sh.dim(s.P(L + 1.6, gl), s.P(L + 1.6, LV["GF"]), -6)
    sh.dim(s.P(L + 1.6, LV["GF"]), s.P(L + 1.6, LV["FF"]), -6)
    sh.dim(s.P(L + 1.6, LV["FF"]), s.P(L + 1.6, LV["EAVES"]), -6)
    sh.dim(s.P(L + 1.6, LV["EAVES"]), s.P(L + 1.6, LV["RIDGE"]), -6)

    notes = [
        "FINISHES: external walls smooth cement plaster, ivory / cream acrylic emulsion; moulded cornice bands at floor levels and eaves;",
        "arched window & door heads with moulded surrounds; classical cast balusters to balconies; hipped roof - Mangalore clay tiles",
        "(terracotta red) on RCC sloping slab; stilt columns with base & capital mouldings; MS / powder-coated window frames.",
        "LEVELS: GL 0.00 | stilt +0.15 | GF +3.15 | FF +6.25 | eaves +9.35 | ridge +11.15 | height to mid-roof +10.25 m.",
    ]
    for i, n in enumerate(notes):
        sh.text((22, 88 - i * 5), n, 2.0, "A-TEXT", "l")
    return sh


# ---------------------------------------------------------------- writers
def write_pdf(sheets, path):
    c = rl_canvas.Canvas(path, pagesize=landscape(A3))
    c.setTitle("Plot A-19 Candola - House Plans v3 (Stilt + G+1)")
    for sh in sheets:
        for kind, layer, d in sh.ents:
            if kind == "line":
                c.setStrokeColorRGB(*d["color"])
                c.setLineWidth(d["lw"] * MM)
                c.setDash(3, 2) if d["dash"] else c.setDash()
                c.line(d["p"][0] * MM, d["p"][1] * MM, d["q"][0] * MM, d["q"][1] * MM)
            elif kind == "poly":
                pth = c.beginPath()
                pts = d["pts"]
                pth.moveTo(pts[0][0] * MM, pts[0][1] * MM)
                for x, y in pts[1:]:
                    pth.lineTo(x * MM, y * MM)
                if d["closed"]:
                    pth.close()
                c.setDash(3, 2) if d["dash"] else c.setDash()
                c.setStrokeColorRGB(*d["color"])
                c.setLineWidth(d["lw"] * MM)
                if d["fill"] is not None:
                    c.setFillColorRGB(*d["fill"])
                c.drawPath(pth, stroke=1 if d["stroke"] else 0, fill=1 if d["fill"] is not None else 0)
            elif kind == "arc":
                c.setDash()
                c.setStrokeColorRGB(0, 0, 0)
                c.setLineWidth(d["lw"] * MM)
                (x, y), r = d["c"], d["r"]
                ext = (d["a1"] - d["a0"]) % 360
                c.arc((x - r) * MM, (y - r) * MM, (x + r) * MM, (y + r) * MM, d["a0"], ext)
            elif kind == "circle":
                c.setDash()
                c.setStrokeColorRGB(0, 0, 0)
                c.setLineWidth(d["lw"] * MM)
                if d["fill"]:
                    c.setFillColorRGB(*d["fill"])
                c.circle(d["c"][0] * MM, d["c"][1] * MM, d["r"] * MM, stroke=1, fill=1 if d["fill"] else 0)
            elif kind == "text":
                c.saveState()
                c.setFillColorRGB(*d["color"])
                font = "Helvetica-Bold" if d["bold"] else "Helvetica"
                size = d["h"] * MM * 1.35
                c.setFont(font, size)
                c.translate(d["p"][0] * MM, d["p"][1] * MM)
                c.rotate(d["rot"])
                if d["align"] == "c":
                    c.drawCentredString(0, -size * 0.35, d["s"])
                elif d["align"] == "l":
                    c.drawString(0, -size * 0.35, d["s"])
                else:
                    c.drawRightString(0, -size * 0.35, d["s"])
                c.restoreState()
        c.showPage()
    c.save()


LAYERS = {
    "A-WALL": 7, "A-COLS": 7, "A-DOOR": 1, "A-GLAZ": 5, "A-FURN": 8, "A-TEXT": 7, "A-DIMS": 3,
    "A-ANNO": 7, "A-SITE": 1, "A-FRAME": 7, "A-ELEV": 7, "A-ROOF": 30, "A-HATCH": 9, "A-STAIR": 4,
}


def write_dxf(sheets, path):
    doc = ezdxf.new("R2010", setup=True)
    doc.header["$INSUNITS"] = 4  # millimetres
    doc.header["$MEASUREMENT"] = 1
    for n, col in LAYERS.items():
        doc.layers.add(n, color=col)
    msp = doc.modelspace()
    offset_x = 0.0
    for sh in sheets:
        s = sh.scale

        def T(p):
            return (offset_x + p[0] * s, p[1] * s)

        for kind, layer, d in sh.ents:
            attrs = {"layer": layer}
            if kind == "line":
                if d["dash"]:
                    attrs["linetype"] = "DASHED"
                    attrs["ltscale"] = s / 10
                msp.add_line(T(d["p"]), T(d["q"]), dxfattribs=attrs)
            elif kind == "poly":
                pts = [T(p) for p in d["pts"]]
                if d["fill"] is not None and layer in ("A-WALL", "A-COLS", "A-ROOF", "A-HATCH", "A-ANNO", "A-STAIR") \
                        and d["fill"] != (1, 1, 1):
                    h = msp.add_hatch(dxfattribs={"layer": layer if layer != "A-ANNO" else "A-HATCH"})
                    h.paths.add_polyline_path(pts, is_closed=True)
                    if layer == "A-HATCH":
                        h.dxf.color = 254
                if d["stroke"]:
                    if d["dash"]:
                        attrs["linetype"] = "DASHED"
                        attrs["ltscale"] = s / 10
                    msp.add_lwpolyline(pts, close=d["closed"], dxfattribs=attrs)
            elif kind == "arc":
                c = T(d["c"])
                msp.add_arc(c, d["r"] * s, d["a0"], d["a1"], dxfattribs=attrs)
            elif kind == "circle":
                msp.add_circle(T(d["c"]), d["r"] * s, dxfattribs=attrs)
            elif kind == "text":
                al = {"c": TextEntityAlignment.MIDDLE_CENTER, "l": TextEntityAlignment.MIDDLE_LEFT,
                      "r": TextEntityAlignment.MIDDLE_RIGHT}[d["align"]]
                t = msp.add_text(d["s"], height=d["h"] * s * 0.9, rotation=d["rot"], dxfattribs=attrs)
                t.set_placement(T(d["p"]), align=al)
        offset_x += (PW + 40) * s
    doc.saveas(path)


def main():
    sheets = [sheet_site(), sheet_stilt(), sheet_gf(), sheet_ff(), sheet_elev(), sheet_front_detail()]
    write_pdf(sheets, os.path.join(OUT, NAME + ".pdf"))
    write_dxf(sheets, os.path.join(OUT, NAME + ".dxf"))
    print("written", NAME)


if __name__ == "__main__":
    main()
