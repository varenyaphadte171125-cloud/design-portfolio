"""Everything around the tower: river, banks, town, trees, bridge, ghat, temple, fog. All procedural, placed as instances."""
import bpy, math, random
from math import sin, cos, pi, radians
from mathutils import Vector, noise
import scene as S
from scene import M, _mat, link, ramp, coords, tnoise, bump, plain, haze, obj, mesh, box, prism, cyl, lathe, tube, join, inst, light

NIGHT = []          # (emission node socket, dusk strength): windows and street lamps, driven by hour()
R = random.Random(21)

# ------------------------------------------------------------------ materials (PBR)
def node(nt, kind, **kw):
    n = nt.nodes.new('ShaderNode' + kind)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def math_(nt, op, a, b=None, c=None):
    n = node(nt, 'Math', operation=op)
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: link(nt, v, n.inputs[i])
    return n.outputs[0]
def mix(nt, f, a, b, mode='MIX'):
    n = node(nt, 'Mix', data_type='RGBA', blend_type=mode)
    for i, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, tuple): n.inputs[i].default_value = (*v, 1)
        elif isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: link(nt, v, n.inputs[i])
    return n.outputs[2]
def rnd(nt): return node(nt, 'ObjectInfo').outputs['Random']

def leafmat(name, stops, trans=.42):
    """Leaves pass light through, and every tree has its own green."""
    m, nt, p = _mat(name); c = ramp(nt, rnd(nt), stops)
    v = ramp(nt, tnoise(nt, coords(nt), .9, 2), [(.35, (.62, .62, .55)), (.7, (1.15, 1.12, .95))]); c = mix(nt, 1., c, v, 'MULTIPLY')
    link(nt, c, p.inputs['Base Color']); p.inputs['Roughness'].default_value = .48; p.inputs['Specular IOR Level'].default_value = .35
    t = node(nt, 'BsdfTranslucent'); link(nt, mix(nt, 1., c, (1.7, 1.5, .55), 'MULTIPLY'), t.inputs[0])
    x = node(nt, 'MixShader'); x.inputs[0].default_value = trans; link(nt, p.outputs[0], x.inputs[1]); link(nt, t.outputs[0], x.inputs[2]); link(nt, x.outputs[0], nt.nodes['Material Output'].inputs[0])

def materials():
    leafmat('lf1', [(0, (.045, .085, .018)), (.5, (.075, .12, .025)), (1, (.13, .15, .035))])
    leafmat('lf2', [(0, (.06, .10, .02)), (.6, (.10, .14, .03)), (1, (.17, .16, .04))])
    leafmat('lpalm', [(0, (.06, .11, .025)), (1, (.12, .15, .04))], .3)
    leafmat('grass', [(0, (.07, .11, .02)), (.6, (.12, .15, .035)), (1, (.22, .19, .07))], .35)
    # bark
    m, nt, p = _mat('bark'); n = tnoise(nt, coords(nt, (6, 6, 1.2)), 2.5, 6, .65, .5)
    link(nt, ramp(nt, n, [(.3, (.06, .04, .028)), (.7, (.21, .155, .11))]), p.inputs['Base Color']); p.inputs['Roughness'].default_value = .95; bump(nt, p, n, .8, .05)
    # land: turf, dry earth, and a patchwork of fields away from the town
    m, nt, p = _mat('earth'); w = coords(nt, world=True)
    big = tnoise(nt, w, .012, 6, .6); mid = tnoise(nt, w, .16, 5, .65); fine = tnoise(nt, w, 2.2, 4, .7)
    turf = ramp(nt, mid, [(.3, (.055, .075, .018)), (.52, (.105, .125, .032)), (.68, (.19, .165, .07))])
    soil = ramp(nt, fine, [(.3, (.17, .095, .05)), (.7, (.30, .19, .11))])
    c = mix(nt, ramp(nt, big, [(.50, (0, 0, 0)), (.62, (.85, .85, .85))]), turf, soil)
    vo = node(nt, 'TexVoronoi', distance='CHEBYCHEV'); link(nt, coords(nt, (1, 1.7, 0), (0, 0, .35), True), vo.inputs['Vector']); vo.inputs['Scale'].default_value = .0125; vo.inputs['Randomness'].default_value = .75
    sep = node(nt, 'SeparateColor'); link(nt, vo.outputs['Color'], sep.inputs[0])
    crop = ramp(nt, sep.outputs[0], [(0, (.06, .10, .02)), (.3, (.12, .15, .03)), (.5, (.25, .21, .07)), (.7, (.20, .12, .065)), (.85, (.09, .13, .03)), (1, (.32, .26, .11))])
    wv = node(nt, 'TexWave', bands_direction='Y'); link(nt, coords(nt, rot=(0, 0, .35), world=True), wv.inputs['Vector']); wv.inputs['Scale'].default_value = .11; wv.inputs['Distortion'].default_value = 1.5
    crop = mix(nt, .35, crop, ramp(nt, wv.outputs[0], [(0, (.55, .55, .5)), (1, (1.2, 1.2, 1.1))]), 'MULTIPLY')
    at = node(nt, 'Attribute', attribute_name='field'); c = mix(nt, at.outputs['Fac'], c, crop)
    c = mix(nt, .45, c, ramp(nt, fine, [(.3, (.62, .62, .62)), (.7, (1.2, 1.2, 1.2))]), 'MULTIPLY')
    # wet earth at the water's edge
    g = node(nt, 'NewGeometry'); xyz = node(nt, 'SeparateXYZ'); link(nt, g.outputs['Position'], xyz.inputs[0])
    wet = ramp(nt, math_(nt, 'MULTIPLY_ADD', math_(nt, 'ADD', xyz.outputs[2], math_(nt, 'MULTIPLY', mid, 1.2)), .4, 1.0), [(.52, (1, 1, 1)), (.80, (0, 0, 0))])
    c = mix(nt, wet, c, (.075, .055, .035)); link(nt, c, p.inputs['Base Color'])
    link(nt, ramp(nt, wet, [(0, (.95,) * 3), (1, (.3,) * 3)]), p.inputs['Roughness']); bump(nt, p, fine, .6, .12)
    # river: three sizes of wave, real Fresnel, silt in the shallows. Small waves fade out with distance so they do not shimmer.
    m, nt, p = _mat('river'); w = coords(nt, (1, 1, 1), (0, 0, .25), True); cam = node(nt, 'CameraData')
    near = math_(nt, 'DIVIDE', 1, math_(nt, 'ADD', 1, math_(nt, 'POWER', math_(nt, 'DIVIDE', cam.outputs['View Distance'], 130), 1.6)))
    swell = tnoise(nt, coords(nt, (.5, 1.5, 1), (0, 0, .2), True), .055, 3, .5, .6); wave = tnoise(nt, coords(nt, (.7, 1.7, 1), (0, 0, .35), True), .42, 4, .55, .5); rip = tnoise(nt, coords(nt, (1, 1.6, 1), (0, 0, -.2), True), 2.6, 3, .6, .4)
    calm = ramp(nt, tnoise(nt, coords(nt, (.35, 1.6, 1), world=True), .013, 4, .6, .7), [(.40, (.18,) * 3), (.60, (1,) * 3)])      # wind lanes
    h = math_(nt, 'ADD', math_(nt, 'MULTIPLY', swell, .9), math_(nt, 'MULTIPLY', calm, math_(nt, 'ADD', math_(nt, 'MULTIPLY', wave, .34), math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', rip, near), .055))))
    bump(nt, p, h, .55, .62)
    at = node(nt, 'Attribute', attribute_name='shallow')
    link(nt, mix(nt, at.outputs['Fac'], (.010, .028, .030), (.085, .075, .045)), p.inputs['Base Color'])
    link(nt, math_(nt, 'ADD', .035, math_(nt, 'MULTIPLY', calm, .06)), p.inputs['Roughness']); p.inputs['IOR'].default_value = 1.333
    # painted town walls with rain stains, one colour per house
    m, nt, p = _mat('wall'); c = ramp(nt, rnd(nt), [(0, (.62, .55, .44)), (.16, (.60, .40, .22)), (.30, (.64, .55, .42)), (.44, (.50, .30, .20)), (.56, (.66, .57, .38)), (.68, (.42, .50, .50)), (.80, (.68, .50, .40)), (.92, (.66, .60, .50))])
    nt.nodes[c.node.name].color_ramp.interpolation = 'CONSTANT'
    st = tnoise(nt, coords(nt, (1.6, 1.6, .22)), 1.4, 6, .68); c = mix(nt, .75, c, ramp(nt, st, [(.28, (.42, .38, .33)), (.55, (1, 1, 1))]), 'MULTIPLY')
    link(nt, c, p.inputs['Base Color']); p.inputs['Roughness'].default_value = .92; bump(nt, p, st, .15, .03)
    m, nt, p = _mat('terrace'); n = tnoise(nt, coords(nt), .8, 6, .7); link(nt, ramp(nt, n, [(.3, (.20, .175, .15)), (.7, (.42, .38, .32))]), p.inputs['Base Color']); p.inputs['Roughness'].default_value = .95
    # Mangalore tiles: rows from a wave, soot and moss from noise
    m, nt, p = _mat('tile'); wv = node(nt, 'TexWave', bands_direction='Z'); link(nt, coords(nt), wv.inputs['Vector']); wv.inputs['Scale'].default_value = 1.1
    n = tnoise(nt, coords(nt), 1.1, 6, .7); c = ramp(nt, n, [(.28, (.09, .045, .03)), (.48, (.30, .095, .045)), (.72, (.44, .165, .08))])
    c = mix(nt, .5, c, ramp(nt, rnd(nt), [(0, (.6, .6, .6)), (1, (1.15, 1.1, 1.05))]), 'MULTIPLY'); link(nt, mix(nt, .5, c, ramp(nt, wv.outputs[0], [(0, (.4, .4, .4)), (.35, (1, 1, 1))]), 'MULTIPLY'), p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .82; bump(nt, p, wv.outputs[0], .5, .06)
    # windows: dark glass by day, a different lamp behind each one at dusk
    m, nt, p = _mat('pane'); p.inputs['Base Color'].default_value = (.03, .035, .04, 1); p.inputs['Roughness'].default_value = .12
    sn = node(nt, 'VectorMath', operation='SNAP'); sn.inputs[1].default_value = (1.7, 1.7, 1.6); link(nt, node(nt, 'NewGeometry').outputs['Position'], sn.inputs[0])
    wn = node(nt, 'TexWhiteNoise', noise_dimensions='3D'); link(nt, sn.outputs[0], wn.inputs[0]); lit = math_(nt, 'MULTIPLY', math_(nt, 'GREATER_THAN', wn.outputs[0], .52), 1.)
    link(nt, ramp(nt, wn.outputs[0], [(.52, (1, .42, .12)), (.8, (1, .62, .28)), (1, (1, .82, .58))]), p.inputs['Emission Color'])
    k = math_(nt, 'MULTIPLY', lit, 0.); link(nt, k, p.inputs['Emission Strength']); NIGHT.append((k.node.inputs[1], 5.5))
    m = plain('bulb', (1, .8, .5), .5, 0, .01, (1, .62, .28)); NIGHT.append((m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 60))
    # asphalt with worn wheel lines, basalt for the ghat and bridge
    m, nt, p = _mat('asphalt'); n = tnoise(nt, coords(nt, (.05, 1, 1), world=True), 1.3, 6, .7); f = tnoise(nt, coords(nt, world=True), 40, 2)
    link(nt, ramp(nt, n, [(.3, (.045, .043, .042)), (.7, (.115, .108, .10))]), p.inputs['Base Color']); p.inputs['Roughness'].default_value = .78; bump(nt, p, f, .3, .01)
    S.stone('basalt', [(.28, (.055, .05, .046)), (.5, (.14, .125, .11)), (.75, (.25, .22, .185))], (1, 1, 2.5), .9, .85, .6)
    S.stone('lime', [(.3, (.50, .42, .33)), (.6, (.70, .62, .51)), (.8, (.78, .71, .60))], (1, 1, 1), 1.2, .8, .2)
    plain('plainland', (.14, .14, .06), .95); plain('tank', (.02, .02, .022), .45); plain('boat', (.10, .16, .19), .55); plain('boat2', (.30, .10, .05), .55); plain('iron', (.03, .03, .03), .45, .8); plain('saffron', (.75, .22, .03), .8)
    for n in ('lf1', 'lf2', 'lpalm', 'grass', 'bark', 'earth', 'river', 'wall', 'terrace', 'tile', 'pane', 'asphalt', 'basalt', 'lime', 'saffron', 'plainland'): haze(n, 3400)

# ------------------------------------------------------------------ plants
TREE, PALM, BUSH, TUFT = [], [], [], []
def cloud_leaves(cx, cy, cz, r, sq, n, size, out):
    """Leaves sit near the skin of each clump and hang outward, so light catches the edges."""
    v, f, mi = out
    for _ in range(n):
        d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1) + .25)).normalized(); q = d * r * (.55 + .45 * R.random() ** .5); p = Vector((cx + q.x, cy + q.y, cz + q.z * sq))
        a = (d + Vector((R.gauss(0, .5), R.gauss(0, .5), R.gauss(-.25, .4)))).normalized(); b = a.cross(Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1)))).normalized(); s = size * R.uniform(.6, 1.35); k = len(v)
        v += [p, p + (a + b * .45) * s, p + a * 2.1 * s - Vector((0, 0, .3 * s)), p + (a - b * .45) * s]; f.append((k, k + 1, k + 2, k + 3)); mi.append(R.random() < .4)
def leafobj(out, mats=('lf1', 'lf2')):
    me = mesh(out[0], out[1]); o = obj('lv', me, mats[0]); me.materials.append(M[mats[1]]); me.polygons.foreach_set('material_index', [int(i) for i in out[2]]); return o
def tree(name, H, spread, clumps, n, sq, leaf):
    """Trunk, limbs that reach to each clump of leaves, then the leaves."""
    parts = []; out = ([], [], []); lean = R.uniform(-.4, .4); fork = Vector((lean * .5, 0, H * .38))
    parts.append(tube([(0, 0, -.6), (lean * .2, 0, H * .2), tuple(fork)], .10 + H * .026, 'bark', res=1))
    for j in range(clumps):
        a = j * 2.4 + R.uniform(-.3, .3); u = math.sqrt((j + .5) / clumps); rr = spread * u; z = H * (.98 - .42 * u ** 2) + R.uniform(-.5, .5); c = Vector((lean + cos(a) * rr, sin(a) * rr, z))
        parts.append(tube([tuple(fork), tuple(fork.lerp(c, .5) + Vector((0, 0, .35))), tuple(c)], .035 + H * .008, 'bark', res=0)); cloud_leaves(c.x, c.y, c.z, spread * .42 * R.uniform(.8, 1.15), sq, n, leaf, out)
    parts.append(leafobj(out)); bpy.context.view_layer.update(); return join(parts, name)
def palm(name, H, lean):
    tr = [(lean * (t / 14) ** 2, 0, H * t / 14 - .4) for t in range(15)]; parts = [tube(tr, .15, 'bark', res=1)]; v, f = [], []; top = Vector((lean, 0, H - .4))
    for j in range(24):
        a = j * 2.399; up = 1.25 - j * .088; L = R.uniform(3.7, 4.5); ax = Vector((cos(a), sin(a), 0)); sd = Vector((-sin(a), cos(a), 0)); pr = None
        for k in range(52):
            t = k / 51; c = top + ax * (L * t * cos(up * (1 - t * .5))) + Vector((0, 0, L * (sin(up) * t - 1.05 * t * t))); w = 1.0 * sin(pi * min(1, t * .9 + .1)) ** .6
            for s in (-1, 1):
                b = len(v); tip = c + sd * s * w * R.uniform(.88, 1.08) + ax * .34 + Vector((0, 0, -.5 * w)); v += [c, c + ax * .07, tip]; f.append((b, b + 1, b + 2))
    parts.append(obj('fr', mesh(v, f), 'lpalm'))
    for j in range(7): parts.append(lathe(lean + .3 * cos(j), .3 * sin(j), H - 1.0 + .1 * (j % 3), [(0, 0), (.13, .06), (.16, .17), (.1, .28), (0, .32)], 'lf2', 8))
    bpy.context.view_layer.update(); return join(parts, name)
def plants():
    TREE.extend([tree('t_mango', 9, 4.3, 13, 1500, .72, .15), tree('t_rain', 11, 6.4, 19, 1350, .5, .15), tree('t_neem', 12, 3.6, 13, 1400, .85, .13), tree('t_young', 6, 2.3, 8, 1300, .85, .12), tree('t_banyan', 10, 7.2, 24, 1300, .55, .16)])
    PALM.extend([palm('p0', 10.5, 1.0), palm('p1', 13, 2.2), palm('p2', 8.5, .4)])
    for i in range(3):
        o = ([], [], [])
        for j in range(5): cloud_leaves(cos(j * 2.4) * .6, sin(j * 2.4) * .6, .45 + .25 * (j % 2), .6, .8, 420, .10, o)
        x = leafobj(o); x.location.z = -500; x.name = 'bush'; BUSH.append(x)
    for i in range(3):                                                    # reeds and long grass
        v, f = [], []
        for j in range(170):
            a = R.random() * 6.28; r = 1.1 * math.sqrt(R.random()); h = R.uniform(.45, 1.25); b = Vector((r * cos(a), r * sin(a), 0)); d = Vector((cos(a + R.gauss(0, 1)), sin(a + R.gauss(0, 1)), 0)); s = Vector((-d.y, d.x, 0)) * .022; k = len(v)
            v += [b - s, b + s, b + d * h * .18 + Vector((0, 0, h * .65)) + s * .7, b + d * h * .18 + Vector((0, 0, h * .65)) - s * .7, b + d * h * .5 + Vector((0, 0, h))]; f += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
        o = obj('tuft', mesh(v, f), 'grass', (0, 0, -500)); TUFT.append(o)

# ------------------------------------------------------------------ buildings
def house(kind):
    """Flat terraces with parapets, stair rooms and tanks, or tiled roofs with deep eaves."""
    fl = {'tile': R.choice((1, 1, 2)), 'flat': R.choice((1, 2, 2, 3)), 'block': R.choice((4, 5, 6))}[kind]; a = R.uniform(4.2, 6) * (1.35 if kind == 'block' else 1); b = R.uniform(3.6, 5) * (1.2 if kind == 'block' else 1); h = fl * 3.1; P = [box(0, 0, -1.5, 2 * a, 2 * b, h + 1.5, 'wall')]
    for s in range(fl):
        z = s * 3.1
        for side, (L, off) in enumerate(((a, b), (a, b), (b, a), (b, a))):
            n = max(2, int(2 * L / 2.7))
            for i in range(n):
                if R.random() < .14: continue
                u = -L + (i + .5) * 2 * L / n; sg = 1 if side % 2 else -1; door = s == 0 and side == 0 and i == n // 2; ww, wh, wz = (1.1, 2.1, .05) if door else (1.25, 1.3, .95)
                at = (lambda d: (u, sg * (off + d))) if side < 2 else (lambda d: (sg * (off + d), u)); sz = (lambda w_, t: (w_, t)) if side < 2 else (lambda w_, t: (t, w_))
                P.append(box(*at(.0), z + wz, *sz(ww, .08), wh, 'pane')); P.append(box(*at(.28), z + wz + wh + .08, *sz(ww + .5, .6), .09, 'terrace'))           # rain shade
                P.append(box(*at(.03), z + wz - .1, *sz(ww + .2, .2), .1, 'lime')); P.append(box(*at(.04), z + wz, *sz(.06, .05), wh, 'lime'))
            if s and side == 0 and R.random() < .7:                      # balcony
                P.append(box(0, -b - .6, z - .1, a * 1.3, 1.2, .14, 'terrace')); P.append(box(0, -b - 1.17, z + .04, a * 1.3, .07, .9, 'lime'))
        P.append(box(0, 0, z + 3.0, 2 * a + .16, 2 * b + .16, .14, 'lime'))
    if kind == 'tile':
        e = .9; rh = R.uniform(1.9, 2.6); g = a * R.choice((.45, .55, 1.0)); v = [(-a - e, -b - e, h - .15), (a + e, -b - e, h - .15), (a + e, b + e, h - .15), (-a - e, b + e, h - .15), (-g, 0, h + rh), (g, 0, h + rh)]
        P.append(obj('rf', mesh(v, [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (3, 2, 1, 0)]), 'tile')); P.append(box(0, 0, h + rh - .1, 2 * g + .3, .3, .22, 'tile'))
    else:
        P.append(box(0, 0, h + .1, 2 * a - .1, 2 * b - .1, .06, 'terrace'))
        for x, y, sx, sy in ((0, -b, 2 * a, .16), (0, b, 2 * a, .16), (-a, 0, .16, 2 * b), (a, 0, .16, 2 * b)): P.append(box(x, y, h + .1, sx + .1, sy + .1, .95, 'wall'))
        P.append(box(a * .45, b * .4, h + .1, 3, 2.8, 2.4, 'wall')); P.append(box(a * .45, b * .4, h + 2.5, 3.5, 3.3, .14, 'terrace')); P.append(cyl(-a * .5, b * .45, h + .5, .62, 1.3, 'tank', n=14)); P.append(box(-a * .5, b * .45, h + .1, 1.2, 1.2, .4, 'terrace'))
    bpy.context.view_layer.update(); return join(P, 'house_' + kind)

def temple():
    """A Nagara temple: hall, and a curved tower that steps up to a ribbed disc and a finial."""
    P = [box(0, 0, -.5, 20, 13, 1.9, 'basalt', .06), box(0, 0, 1.4, 18, 11, .4, 'lime', .05)]
    pr = [(4.0, 0), (4.0, 4.2), (4.25, 4.3), (4.25, 4.7)] + [(4.0 * (1 - (t / 14) ** 2.2 * .72), 4.8 + 12 * t / 14) for t in range(15)]
    for i in range(14):                                                  # stacked, notched courses
        t = i / 14; w = 4.0 * (1 - t ** 2.2 * .72); z = 6.4 + 11 * t
        for k, (q, s) in enumerate(((1, .62), (.86, .86), (.62, 1))): P.append(box(4, 0, z, 2 * w * q, 2 * w * s, .60, 'lime', .05))
    P.append(box(4, 0, 1.8, 7.6, 7.6, 4.7, 'lime', .06)); P.append(lathe(4, 0, 17.4, [(0, 0), (1.1, 0), (1.9, .35), (1.9, .7), (1.1, 1.05), (.5, 1.2), (.7, 1.6), (.35, 2.0), (.1, 2.6), (0, 2.9)], 'lime', 20))
    for x in (-7.2, -4.4, -1.6):
        for y in (-4.2, 4.2): P.append(lathe(x, y, 1.8, [(.45, 0), (.45, .4), (.28, .6), (.28, 2.9), (.5, 3.2), (.5, 3.5)], 'lime', 12))
    P.append(box(-4.4, 0, 5.3, 8, 10, .5, 'lime', .05))
    for i in range(5): P.append(box(-4.4, 0, 5.8 + i * .5, 7.6 - i * 1.4, 9.4 - i * 1.7, .5, 'lime', .05))
    P += [tube([(4, 0, 20), (4, 0, 24)], .05, 'iron', res=1), obj('flag', mesh([(4, 0, 23.9), (4, 0, 22.8), (6.1, .5, 23.2)], [(0, 1, 2)]), 'saffron')]
    P += [box(-8.4 + 0, 0, 1.8, .1, 3, 2.6, 'bulb')]
    bpy.context.view_layer.update(); return join(P, 'temple')

def bridge(x0, y0, y1):
    """Stone arch bridge across the river."""
    n = 11; L = (y1 - y0) / n; zt = 9.5; P = []
    for i in range(n):
        c = y0 + (i + .5) * L; r = L * .41; pts = [(c - L / 2, -6), (c - r, -6)] + [(c - r * cos(pi * k / 18), -1.5 + (r * .72) * sin(pi * k / 18)) for k in range(19)] + [(c + r, -6), (c + L / 2, -6), (c + L / 2, zt), (c - L / 2, zt)]
        m = len(pts); v = [(-4.5, y, z) for y, z in pts] + [(4.5, y, z) for y, z in pts]; P.append(obj('arch', mesh(v, [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(j, m + j, m + (j + 1) % m, (j + 1) % m) for j in range(m)]), 'basalt'))
        for s in (-1, 1): P.append(prism([(-1.6, 0), (0, -2.4), (1.6, 0)] if s < 0 else [(1.6, 0), (0, 2.4), (-1.6, 0)], -6, 8, 'basalt', loc=(0, 0, 0))); P[-1].location = (s * 4.5, c - L / 2, -6); P[-1].rotation_euler = (0, 0, -pi / 2)
    P += [box(0, (y0 + y1) / 2, zt, 10, y1 - y0 + 60, .5, 'lime')] + [box(s * 4.8, (y0 + y1) / 2, zt + .5, .4, y1 - y0 + 60, 1.0, 'lime') for s in (-1, 1)]
    for i in range(n * 2 + 1):
        for s in (-1, 1): P += [tube([(s * 4.8, y0 + i * L / 2, zt + 1.4), (s * 4.8, y0 + i * L / 2, zt + 5)], .07, 'iron', res=1), lathe(s * 4.8, y0 + i * L / 2, zt + 5, [(0, 0), (.24, .1), (.24, .4), (0, .5)], 'bulb', 8)]
    bpy.context.view_layer.update(); o = join(P, 'bridge'); o.location = (x0, 0, 0); return o

def boat(mat):
    v, f, n = [], [], 13
    for i in range(n):
        t = i / (n - 1) * 2 - 1; w = .85 * (1 - abs(t) ** 2.6) + .03; up = .45 * t * t
        v += [(t * 3.4, -w, .55 + up), (t * 3.3, -w * .55, -.1 + up * .5), (t * 3.3, w * .55, -.1 + up * .5), (t * 3.4, w, .55 + up)]
    for i in range(n - 1): k = i * 4; f += [(k + j, k + j + 1, k + j + 5, k + j + 4) for j in range(3)]
    o = obj('b', mesh(v, f), mat); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .07; P = [o] + [box(x, 0, .35, .3, 1.3, .06, 'bark') for x in (-1.4, 0, 1.4)]
    bpy.context.view_layer.update(); return join(P, 'boat')

# ------------------------------------------------------------------ the place
bank = lambda x: -62 + 7 * sin(x * .011)
far = lambda x: -330 + 38 * sin(x * .004 + 1)
def hn(x, y): return noise.noise(Vector((x * .0011, y * .0011, 1))) + .22 * noise.noise(Vector((x * .003, y * .003, 4)))
def rough(x, y): return .5 * noise.noise(Vector((x * .06, y * .06, 2)))
def near(x, y):
    d = y - bank(x); return max(-5, min(0, d * .35) + (rough(x, y) if -14 < d < 0 else 0)) if d < 0 else -.02 + 95 * math.tanh(max(0, y - 420) / 1100) * (1 + .7 * hn(x, y))
def farf(x, y):
    d = far(x) - y; return max(-5, min(1.6, d * .12) + (rough(x, y) if -8 < d < 40 else 0)) if d < 40 else 1.6 + 120 * math.tanh(max(0, d - 420) / 1500) * (1 + .75 * hn(x, y))
def attr(o, name, fn):
    a = o.data.attributes.new(name, 'FLOAT', 'POINT'); a.data.foreach_set('value', [fn(v.co.x, v.co.y) for v in o.data.vertices])
def grid(xs, ys, fn, mat):
    nx = len(xs); v = [(x, y, fn(x, y)) for y in ys for x in xs]; return obj('land', mesh(v, [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(len(ys) - 1) for i in range(nx - 1)]), mat, smooth=True)
def span(a, b, n, p=1.): return [a + (b - a) * (i / n) ** p for i in range(n + 1)]
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))

def street(x, y, k):
    """True on a street. Two families of lanes, bent by noise, so the houses line up in crooked rows."""
    w = 9 * noise.noise(Vector((x * .008, y * .008, k))); u, v = x + w, y + w * .7; return abs((u + 24) % 48 - 24) < 3.2 or abs((v + 17) % 34 - 17) < 2.8

def land():
    materials(); plants()
    xs = sorted(set([-3500, -2600, -1900] + span(-1500, -420, 60) + span(-420, 420, 280) + span(420, 1500, 60) + [1900, 2600, 3500]))
    g = grid(xs, span(-80, -52, 28) + span(-51, 160, 60) + span(170, 3200, 110, 1.5), near, 'earth'); attr(g, 'field', lambda x, y: sm(420, 800, y) * .9)
    xs2 = [-4500, -3400, -2600] + span(-2000, 2000, 260) + [2600, 3400, 4500]
    g = grid(xs2, [-4600 + 3400 * (i / 90) for i in range(90)] + span(-1200, -282, 200), farf, 'earth'); attr(g, 'field', lambda x, y: sm(140, 330, far(x) - y))
    xs3 = [-4500, -3000, -2000] + span(-1400, 1400, 280) + [2000, 3000, 4500]; g = grid(xs3, span(-420, -40, 90), lambda x, y: -2.3, 'river'); attr(g, 'shallow', lambda x, y: 1 - sm(0, 34, min(bank(x) - 5 - y, y - far(x) - 12)))
    box(0, 0, -9, 60000, 60000, 3, 'plainland')                            # land carries on past the horizon
    # river road: kerbs, planted median, footpath, low wall, lamps
    box(0, -45, .02, 2600, 12, .06, 'asphalt'); box(0, -36.8, .02, 2600, 4, .17, 'pave'); box(0, -53.4, .02, 2600, 4.4, .17, 'pave'); box(0, -45, .05, 2600, 1.3, .22, 'lime'); box(0, -56, 0, 2600, .45, 1.0, 'laterite'); box(0, -56, 1.0, 2600, .6, .1, 'lime')
    for s in (-42.2, -47.8):
        for i in range(-90, 90): box(i * 7, s, .083, 2.6, .13, .01, 'ceramic')
    lamp = [tube([(0, 0, 0), (0, 0, 7.2), (0, .5, 7.9), (0, 1.7, 8.1)], .07, 'iron', res=1), lathe(0, 0, 0, [(.2, 0), (.2, .5), (.1, .8)], 'iron', 10), box(0, 1.6, 7.98, .28, .8, .08, 'bulb')]; bpy.context.view_layer.update(); lamp = join(lamp, 'lamp')
    for i in range(-32, 33):
        inst(lamp, (i * 19 + 5, -51.6, .1)); o = inst(lamp, (i * 19 - 4, -38.4, .1), pi)
        if abs(i) < 9: l = light('SPOT', (i * 19 + 5, -50, 7.8), 1, (1, .62, .30), .3); l.data.spot_size = 2.5; l.data.spot_blend = .8; NIGHT.append((l.data, 900))
        if i % 2: inst(R.choice(BUSH), (i * 9.5, -45, .25), i, (1.4, .7, .8))
    for i in range(-150, 150): inst(BUSH[i % 3], (i * 3.1, -45 + R.uniform(-.1, .1), .2), i, (1.0, .55, R.uniform(.5, .75)))
    # forecourt: paving, lawns, hedges, pool, avenue trees
    box(0, 0, .0, 78, 62, .13, 'pave', .02)
    for sx in (-1, 1):
        prism([(sx * q, y) for q, y in ((9, -30), (36.5, -30), (36.5, -19), (13, -19))][::sx], .1, .16, 'turf' if 'turf' in M else 'earth'); tf = [(sx * R.uniform(11, 36), R.uniform(-29.6, -19.4)) for _ in range(420)]
        for x, y in tf: inst(R.choice(TUFT), (x, y, .24), R.random() * 6, (1, 1, R.uniform(.16, .28)))
        for i in range(24): inst(BUSH[i % 3], (sx * (13 + i), -30.2, .15), i, (.8, .6, .75))
        for x, y, k, s in ((17, -26, 3, 1.05), (24, -23, 0, .8), (31, -27, 2, .75), (41, -12, 0, .9), (42, 4, 1, .8), (41, 19, 2, .9)): inst(TREE[k], (sx * x, y, .1), x, s)
    box(0, -23.5, .1, 13, 7, .35, 'laterite', .05); box(0, -23.5, .4, 12.2, 6.2, .08, 'pool')
    # riverbank: palms, reeds, bushes, and a stone ghat with boats
    GX = -118
    for i in range(-60, 61):
        x = i * 10.4 + R.uniform(-3, 3)
        if abs(x - GX) > 30: inst(R.choice(PALM), (x, -58.3 + R.uniform(-.9, .9), -.3), R.random() * 6, R.uniform(.8, 1.15))
        if abs(i) > 4 and i % 2 == 0 and abs(x - GX) > 36: inst(TREE[R.choice((0, 2, 3))], (x + 4, -32.6, 0), i, R.uniform(.7, .95))
    for _ in range(5200):
        x = R.uniform(-420, 420); d = R.uniform(-9, -.5)
        if abs(x - GX) < 27: continue
        y = min(bank(x) + d, -56.8); z = near(x, y)
        if z > -2.5: inst(R.choice(TUFT) if R.random() < .86 else R.choice(BUSH), (x, y, z - .05), R.random() * 6, R.uniform(.7, 1.5))
    for i in range(16): box(GX, -57.2 - i * .72, -.15 - i * .24 - 3, 50, .74, 3, 'basalt', .03)
    box(GX, -51, .1, 54, 12, .25, 'basalt')
    for sx in (-1, 1): cyl(GX + sx * 26, -62, -4, 3.2, 5.2, 'basalt', .1, 8); cyl(GX + sx * 26, -62, 1.2, .3, .5, 'lime')
    t = temple(); inst(t, (GX - 2, -22, .3), pi / 2 + pi, 1.25); inst(TREE[4], (GX + 24, -24, 0), 1, 1.2); inst(TREE[4], (GX - 30, -20, 0), 3, 1.1)
    B = [boat('boat'), boat('boat2')]
    for x, y, a in ((-131, -71.5, 1.5), (-124, -72.2, 1.7), (-108, -71, 1.4), (-101, -72.5, 1.65), (-84, -104, .3), (-30, -101, .5), (22, -112, -.2), (-210, -150, .5), (-290, -205, .2), (-160, -240, -.3), (60, -205, .3)): inst(B[int(x) % 2], (x, y, -2.32), a, 1.15)
    bridge(-520, far(-520) + 4, bank(-520) - 4)
    # town, orchards and fields
    H = [house(k) for k in ('tile',) * 5 + ('flat',) * 7 + ('block',) * 3]; low, mid_, tall = H[:5], H[5:12], H[12:]
    clear = lambda x, y: not (abs(x) < 46 and y < 40) and y > -29 and not (abs(x - GX) < 34 and y < 2) and not (abs(x + 520) < 9 and y < 60)
    def town(x0, x1, y0, y1, fn, ok, dens, dx=15.5, dy=11.5):
        """Plots on a crooked grid; built where the town is dense, planted where it is not."""
        for j in range(int((y1 - y0) / dy)):
            for i in range(int((x1 - x0) / dx)):
                x = x0 + (i + .5 + R.uniform(-.22, .22)) * dx; y = y0 + (j + .5 + R.uniform(-.2, .2)) * dy
                if not ok(x, y): continue
                d = dens(x, y) + .45 * noise.noise(Vector((x * .007, y * .007, 9))); z = fn(x, y)
                if R.random() < d and not street(x, y, 3):
                    inst(R.choice(low) if R.random() < .42 else (R.choice(tall) if R.random() < .10 else R.choice(mid_)), (x, y, z - .3), 9 * .04 * noise.noise(Vector((x * .008, y * .008, 3))) + R.choice((0, pi / 2, pi, -pi / 2)), R.uniform(.85, 1.08))
                    if R.random() < .5: inst(R.choice(TREE[:4]), (x + dx * .5, y + R.uniform(-4, 4), z - .3), R.random() * 6, R.uniform(.5, .85))
                elif R.random() < .72:
                    inst(R.choice(TREE + PALM[:2] + TREE[:3]), (x + R.uniform(-4, 4), y + R.uniform(-4, 4), z - .3), R.random() * 6, R.uniform(.75, 1.35))
    town(-620, 620, -28, 760, near, clear, lambda x, y: .95 - y / 1000 - abs(x) / 1700)
    town(-1500, 1500, 760, 1700, near, lambda x, y: True, lambda x, y: .18, 20, 17); town(-1500, -620, -28, 760, near, clear, lambda x, y: .35, 21, 17); town(620, 1500, -28, 760, near, clear, lambda x, y: .35, 21, 17)
    town(-1000, 1000, -760, -300, farf, lambda x, y: far(x) - y > 16, lambda x, y: .34 + .4 * math.exp(-((x + 260) / 190) ** 2), 17, 13)
    town(-1900, 1900, -1500, -760, farf, lambda x, y: True, lambda x, y: .02, 18, 15); town(-2600, 2600, -2900, -1500, farf, lambda x, y: True, lambda x, y: -.2, 30, 26)
    for i in range(330):
        x = -1000 + i * 6 + R.uniform(-3, 3); y = far(x) - R.uniform(5, 17); inst(R.choice(PALM + [TREE[1], TREE[4]] + BUSH), (x, y, farf(x, y) - .3), i, R.uniform(.85, 1.35))
    t2 = inst(t, (-250, far(-250) - 34, 1.6), pi / 2, 1.2)

# ------------------------------------------------------------------ air
FOG = []
def fog():
    """River mist: real light-scattering volumes in thin layers, denser near the water."""
    for z0, z1, d in ((-2.2, 3, .0011), (3, 9, .0006), (9, 22, .00022)):
        m = bpy.data.materials.new('fog'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); v = nt.nodes.new('ShaderNodeVolumeScatter')
        v.inputs['Density'].default_value = d; v.inputs['Anisotropy'].default_value = .55; v.inputs['Color'].default_value = (1, .95, .9, 1); link(nt, v.outputs[0], o.inputs['Volume']); M['fog%d' % z0] = m
        b = box(0, -190, z0, 5200, 262, z1 - z0, 'fog%d' % z0); FOG.append((v, d)); b.visible_shadow = False

def hour(k):
    e = k ** 2.4
    for s, p in NIGHT:
        if hasattr(s, 'default_value'): s.default_value = p * e
        else: s.energy = p * e
    for v, d in FOG: v.inputs['Density'].default_value = d * (1 + 1.6 * k)
