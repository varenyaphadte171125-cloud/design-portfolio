"""Datta Stambhah: a concept tower, one connected home, and the land around it. Units: metres.
Front of the tower faces -Y (the river). The home is on residential floor HERO."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
from math import sin, cos, pi, radians

random.seed(7)
FLOORS, FH, POD, HERO = 28, 3.5, 13.0, 14
A, B = 15.0, 9.0                      # half size of the glass line
Z0 = POD + HERO * FH                  # finished floor level of the home
TOP = POD + FLOORS * FH
CEIL = 3.05

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

# ------------------------------------------------------------------ materials
M = {}
HAZE = []                              # haze colour nodes, updated per frame

def _mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    M[name] = m
    return m, nt, nt.nodes['Principled BSDF']

def link(nt, a, b): nt.links.new(a, b)

def ramp(nt, fac, stops):
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(0.5)
    for el, (p, c) in zip(e, stops): el.position = p; el.color = (*c, 1)
    link(nt, fac, r.inputs[0]); return r.outputs[0]

def coords(nt, scale=(1, 1, 1), rot=(0, 0, 0), world=False):
    t = nt.nodes.new('ShaderNodeNewGeometry' if world else 'ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    link(nt, t.outputs['Position' if world else 'Object'], mp.inputs[0])
    mp.inputs['Scale'].default_value = scale; mp.inputs['Rotation'].default_value = rot
    return mp.outputs[0]

def tnoise(nt, vec, scale, detail=4, rough=.55, dist=0):
    n = nt.nodes.new('ShaderNodeTexNoise'); link(nt, vec, n.inputs['Vector'])
    n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
    n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = dist
    return n.outputs[0]

def bump(nt, p, h, strength=.2, dist=.01):
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = strength
    b.inputs['Distance'].default_value = dist
    link(nt, h, b.inputs['Height']); link(nt, b.outputs[0], p.inputs['Normal'])

def plain(name, col, rough=.6, metal=0, emit=0, ecol=None):
    m, nt, p = _mat(name)
    p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if emit:
        p.inputs['Emission Color'].default_value = (*(ecol or col), 1)
        p.inputs['Emission Strength'].default_value = emit
    return m

def stone(name, stops, scale=(1, 1, 7), nscale=1.3, rough=.45, b=.15, world=True, rot=(0, 0, 0)):
    m, nt, p = _mat(name)
    v = coords(nt, scale, rot, world)
    n = tnoise(nt, v, nscale, 7, .62, .35)
    link(nt, ramp(nt, n, stops), p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    if b: bump(nt, p, n, b)
    return m

def fabric(name, col, sc=260, b=.5, dist=.004, rough=.95):
    m, nt, p = _mat(name)
    v = coords(nt)
    n = tnoise(nt, v, sc, 2); big = tnoise(nt, v, 3, 2)
    c2 = tuple(x * .86 for x in col)
    link(nt, ramp(nt, big, [(.35, c2), (.65, col)]), p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    p.inputs['Sheen Weight'].default_value = .25
    bump(nt, p, n, b, dist)
    return m

def wood(name, dark, light, axis='z', rough=.5, planks=None):
    m, nt, p = _mat(name)
    sc = {'z': (9, 9, .55), 'x': (.55, 9, 9), 'y': (9, .55, 9)}[axis]
    v = coords(nt, sc, world=True)
    n = tnoise(nt, v, 1.6, 6, .6, .8)
    col = ramp(nt, n, [(.28, dark), (.72, light)])
    if planks:
        br = nt.nodes.new('ShaderNodeTexBrick'); link(nt, coords(nt, world=True), br.inputs['Vector'])
        br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = planks[0]
        br.inputs['Row Height'].default_value = planks[1]; br.inputs['Mortar Size'].default_value = .003
        br.inputs['Color1'].default_value = (1, 1, 1, 1); br.inputs['Color2'].default_value = (.8, .79, .77, 1)
        br.inputs['Mortar'].default_value = (.35, .3, .26, 1)
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        mx.inputs[0].default_value = 1; link(nt, col, mx.inputs[6]); link(nt, br.outputs[0], mx.inputs[7])
        col = mx.outputs[2]
    link(nt, col, p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough
    bump(nt, p, n, .08, .003)
    return m

def glass(name, tint=(1, 1, 1), refl=.5):
    """Thin architectural glass: clear straight on, reflective at an angle, no caustic noise."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; M[name] = m
    nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
    t = nt.nodes.new('ShaderNodeBsdfTransparent'); g = nt.nodes.new('ShaderNodeBsdfGlossy')
    f = nt.nodes.new('ShaderNodeLayerWeight'); f.inputs[0].default_value = .35
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'
    mu.inputs[1].default_value = refl; mu.inputs[2].default_value = .035
    t.inputs[0].default_value = (*tint, 1); g.inputs['Roughness'].default_value = .02
    link(nt, f.outputs[0], mu.inputs[0]); link(nt, mu.outputs[0], mix.inputs[0])
    link(nt, t.outputs[0], mix.inputs[1]); link(nt, g.outputs[0], mix.inputs[2]); link(nt, mix.outputs[0], o.inputs[0])

def haze(name, dist=2600):
    """Aerial perspective for exterior materials: blend to the horizon colour with ray length."""
    nt = M[name].node_tree; o = nt.nodes['Material Output']; src = o.inputs[0].links[0].from_socket
    lp = nt.nodes.new('ShaderNodeLightPath'); cam = nt.nodes.new('ShaderNodeCameraData')
    d = nt.nodes.new('ShaderNodeMath'); d.operation = 'DIVIDE'; d.inputs[1].default_value = -dist
    link(nt, cam.outputs['View Distance'], d.inputs[0])
    e = nt.nodes.new('ShaderNodeMath'); e.operation = 'EXPONENT'; link(nt, d.outputs[0], e.inputs[0])
    i = nt.nodes.new('ShaderNodeMath'); i.operation = 'SUBTRACT'; i.inputs[0].default_value = 1; link(nt, e.outputs[0], i.inputs[1])
    k = nt.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; link(nt, i.outputs[0], k.inputs[0]); link(nt, lp.outputs['Is Camera Ray'], k.inputs[1])
    em = nt.nodes.new('ShaderNodeEmission'); mix = nt.nodes.new('ShaderNodeMixShader')
    HAZE.append(em)
    link(nt, k.outputs[0], mix.inputs[0]); link(nt, src, mix.inputs[1]); link(nt, em.outputs[0], mix.inputs[2]); link(nt, mix.outputs[0], o.inputs[0])

def materials():
    stone('slab', [(.3, (.66, .56, .43)), (.7, (.78, .69, .56))], (1, 1, 1), .5, .7, .05)
    stone('travertine', [(.3, (.52, .41, .29)), (.48, (.72, .62, .48)), (.7, (.82, .74, .61))], (.6, .6, 6), 1.5, .32, .12)
    stone('travfloor', [(.3, (.40, .315, .22)), (.5, (.53, .435, .325)), (.75, (.61, .52, .40))], (.5, 3.2, 1), 1.0, .28, .04)
    stone('laterite', [(.3, (.20, .075, .042)), (.55, (.36, .145, .083)), (.75, (.45, .21, .125))], (1, 1, 1), 2.2, .9, .7)
    nt = M['laterite'].node_tree; p = nt.nodes['Principled BSDF']; g = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, g.outputs['Position'], sp.inputs[0])
    ad = nt.nodes.new('ShaderNodeMath'); link(nt, sp.outputs[0], ad.inputs[0]); link(nt, sp.outputs[1], ad.inputs[1]); cb = nt.nodes.new('ShaderNodeCombineXYZ'); link(nt, ad.outputs[0], cb.inputs[0]); link(nt, sp.outputs[2], cb.inputs[1])
    br = nt.nodes.new('ShaderNodeTexBrick'); link(nt, cb.outputs[0], br.inputs['Vector']); br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = .9; br.inputs['Row Height'].default_value = .42; br.inputs['Mortar Size'].default_value = .012
    br.inputs['Color1'].default_value = (1, .95, .9, 1); br.inputs['Color2'].default_value = (.66, .66, .66, 1); br.inputs['Mortar'].default_value = (.5, .45, .4, 1)
    src = p.inputs['Base Color'].links[0].from_socket; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    link(nt, src, mx.inputs[6]); link(nt, br.outputs[0], mx.inputs[7]); link(nt, mx.outputs[2], p.inputs['Base Color'])
    stone('plaster', [(.3, (.50, .44, .365)), (.7, (.61, .55, .465))], (1, 1, 1), 1.1, .85, .12)
    stone('ceiling', [(.3, (.74, .68, .60)), (.7, (.78, .73, .65))], (1, 1, 1), .6, .95, 0)
    wood('oak', (.27, .175, .10), (.45, .315, .20), 'z')
    wood('oakx', (.27, .175, .10), (.45, .315, .20), 'x')
    wood('walnut', (.10, .05, .025), (.20, .11, .06), 'z', .45)
    wood('oakfloor', (.24, .165, .105), (.40, .295, .20), 'x', .38, (2.2, .19))
    fabric('linen', (.80, .73, .63)); fabric('boucle', (.82, .77, .69), 70, .9, .012)
    fabric('rug', (.36, .295, .225), 140, 1, .012); fabric('sheet', (.86, .82, .76), 120, .15)
    fabric('terracotta', (.50, .20, .10)); fabric('sage', (.24, .27, .18)); fabric('taupe', (.33, .27, .215))
    plain('leather', (.17, .075, .035), .42); plain('bronze', (.36, .20, .085), .32, 1)
    plain('dark', (.02, .018, .016), .35); plain('ceramic', (.82, .77, .70), .35); plain('clay', (.36, .14, .07), .8)
    plain('mirror', (.9, .88, .85), .02, 1); plain('petal', (.80, .70, .58), .9)
    plain('paint1', (.55, .22, .08), .9); plain('paint2', (.84, .56, .22), .9); plain('canvas', (.80, .72, .60), .95)
    plain('led', (1, .8, .55), .5, 0, 5, (1, .85, .66)); plain('lampglow', (1, .85, .65), .5, 0, 3, (1, .86, .68))
    plain('leaf', (.07, .12, .03), .6); plain('leaf2', (.11, .16, .045), .6); plain('palm', (.09, .15, .04), .5); plain('trunk', (.17, .11, .07), .9)
    plain('road', (.16, .15, .14), .85); plain('win', (.03, .028, .025), .3); plain('pave', (.52, .44, .35), .8); plain('pool', (.02, .22, .24), .05)
    plain('roof', (.40, .13, .06), .85); plain('wall1', (.72, .62, .48), .9); plain('wall2', (.62, .42, .26), .9)
    stone('ground', [(.3, (.10, .13, .04)), (.6, (.19, .20, .075)), (.8, (.30, .25, .13))], (1, 1, 1), .02, .95, 0)
    glass('glass'); glass('rail', (.97, .98, .97), .3); glass('fglass', (.86, .82, .76), .42)
    # curtains let light through
    m, nt, p = _mat('sheer'); p.inputs['Base Color'].default_value = (.86, .79, .69, 1); p.inputs['Roughness'].default_value = 1
    tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = (.9, .82, .7, 1)
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .45
    link(nt, p.outputs[0], mx.inputs[1]); link(nt, tr.outputs[0], mx.inputs[2]); link(nt, mx.outputs[0], nt.nodes['Material Output'].inputs[0])
    # river
    m, nt, p = _mat('water'); p.inputs['Base Color'].default_value = (.025, .05, .055, 1); p.inputs['Roughness'].default_value = .07
    p.inputs['IOR'].default_value = 1.33
    v = coords(nt, (1, 2.2, 1), (0, 0, .2), True); bump(nt, p, tnoise(nt, v, .22, 5, .6, .4), .45, .5)
    # other homes: each flat gets its own lamp level, brighter toward dusk (LIT drives it)
    m, nt, p = _mat('homes')
    oi = nt.nodes.new('ShaderNodeObjectInfo'); g = nt.nodes.new('ShaderNodeNewGeometry')
    wn = nt.nodes.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'
    sn = nt.nodes.new('ShaderNodeVectorMath'); sn.operation = 'SNAP'; sn.inputs[1].default_value = (5, 40, 3.5)
    off = nt.nodes.new('ShaderNodeVectorMath'); off.inputs[1].default_value = (0, 20.3, -POD % 3.5 + .02)
    link(nt, g.outputs['Position'], off.inputs[0]); link(nt, off.outputs[0], sn.inputs[0]); link(nt, sn.outputs[0], wn.inputs[0])
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6; link(nt, wn.outputs[0], pw.inputs[0])
    lit = nt.nodes.new('ShaderNodeMath'); lit.name = 'LIT'; lit.operation = 'MULTIPLY'; lit.inputs[1].default_value = .4; fl = nt.nodes.new('ShaderNodeMath'); fl.operation = 'MULTIPLY_ADD'; fl.inputs[1].default_value = .72; fl.inputs[2].default_value = .28; link(nt, pw.outputs[0], fl.inputs[0]); link(nt, fl.outputs[0], lit.inputs[0])
    p.inputs['Base Color'].default_value = (.45, .33, .22, 1); p.inputs['Roughness'].default_value = .9
    p.inputs['Emission Color'].default_value = (1, .60, .27, 1); link(nt, lit.outputs[0], p.inputs['Emission Strength'])
    for n in ('ground', 'water', 'leaf', 'leaf2', 'palm', 'roof', 'wall1', 'wall2', 'road', 'trunk', 'win'): haze(n)

# ------------------------------------------------------------------ mesh helpers
def obj(name, me, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=False, bev=0, seg=2):
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    if mat: me.materials.append(M[mat])
    if smooth or bev:
        for p in me.polygons: p.use_smooth = True
    if bev:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = radians(40)
        w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = True
    return o

def mesh(verts, faces, name='m'):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update(); return me

def box(cx, cy, z, sx, sy, sz, mat, bev=0, rot=0, seg=2):
    """Box centred on x,y and standing on z."""
    x, y, h = sx / 2, sy / 2, sz
    v = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, -y, h), (x, -y, h), (x, y, h), (-x, y, h)]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return obj('box', mesh(v, f), mat, (cx, cy, z), (0, 0, rot), bev=bev, seg=seg)

def prism(pts, z, h, mat, bev=0, loc=(0, 0, 0), rot=0, seg=2, smooth=False):
    n = len(pts)
    v = [(x, y, 0) for x, y in pts] + [(x, y, h) for x, y in pts]
    f = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return obj('prism', mesh(v, f), mat, (loc[0], loc[1], z + loc[2]), (0, 0, rot), bev=bev, seg=seg, smooth=smooth)

def cyl(cx, cy, z, r, h, mat, bev=0, n=40, r2=None):
    return lathe(cx, cy, z, [(0, 0), (r, 0), (r2 or r, h), (0, h)], mat, n, bev)

def lathe(cx, cy, z, prof, mat, n=40, bev=0, scale=1):
    v, f = [], []
    k = len(prof)
    for i in range(n):
        a = 2 * pi * i / n
        v += [(r * cos(a) * scale, r * sin(a) * scale, h * scale) for r, h in prof]
    for i in range(n):
        j = (i + 1) % n
        for q in range(k - 1): f.append((i * k + q, j * k + q, j * k + q + 1, i * k + q + 1))
    me = mesh(v, f); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = obj('lathe', me, mat, (cx, cy, z), bev=bev, smooth=True)
    if not bev:
        for e in o.modifiers: pass
    return o

def tube(pts, r, mat, closed=False, res=3):
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; c.use_fill_caps = True
    s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = closed
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new('tube', c); bpy.context.collection.objects.link(o); c.materials.append(M[mat]); return o

def soft(cx, cy, z, sx, sy, sz, mat, rot=(0, 0, 0), puff=.0, r=.35):
    """Upholstered block: rounded, slightly swollen, subdivided."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=7, use_grid_fill=True)
    m = min(sx, sy, sz) * r; H = Vector((sx / 2, sy / 2, sz / 2))
    for v in bm.verts:
        p = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        c = Vector([max(-(H[i] - m), min(H[i] - m, p[i])) for i in range(3)]); d = p - c
        if d.length > 1e-6: p = c + d.normalized() * m
        if puff:
            u = [abs(p[i]) / H[i] for i in range(3)]
            thin = min(range(3), key=lambda i: H[i])
            o = [u[i] for i in range(3) if i != thin]
            p[thin] *= 1 + puff * (1 - o[0] ** 2) * (1 - o[1] ** 2) - puff * .6 * max(o) ** 4
        v.co = p
    me = bpy.data.meshes.new('soft'); bm.to_mesh(me); bm.free()
    o = obj('soft', me, mat, (cx, cy, z + sz / 2), rot, smooth=True)
    s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 1
    return o

def arcband(cx, cy, z, r0, r1, a0, a1, h, mat, n=28, bev=.05, seg=4):
    p = [(r1 * cos(a0 + (a1 - a0) * i / n), r1 * sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    p += [(r0 * cos(a1 - (a1 - a0) * i / n), r0 * sin(a1 - (a1 - a0) * i / n)) for i in range(n + 1)]
    return prism(p, z, h, mat, bev, (cx, cy, 0), seg=seg)

def oval(a, b, n=48, p=2.4):
    f = lambda t, q: math.copysign(abs(t) ** (2 / p), t) * q
    return [(f(cos(2 * pi * i / n), a), f(sin(2 * pi * i / n), b)) for i in range(n)]

def curtain(x0, x1, y, z, h, mat='sheer', amp=.055, wave=.17, along='x'):
    n = max(8, int(abs(x1 - x0) / wave * 10)); v = []
    for i in range(n + 1):
        t = x0 + (x1 - x0) * i / n; d = amp * sin(2 * pi * (t - x0) / wave) + .012 * sin(t * 13)
        for zz in (0, h): v.append((t, y + d, z + zz) if along == 'x' else (y + d, t, z + zz))
    return obj('curtain', mesh(v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]), mat, smooth=True)

def light(kind, loc, power, col=(1, .86, .70), size=.3, rot=(0, 0, 0), size_y=None):
    l = bpy.data.lights.new('l', kind); l.energy = power; l.color = col
    if kind == 'AREA':
        l.size = size
        if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
    elif kind != 'SUN': l.shadow_soft_size = size
    o = bpy.data.objects.new('l', l); o.location = loc; o.rotation_euler = rot; bpy.context.collection.objects.link(o); return o

def inst(src, loc, rot=0, s=1):
    o = bpy.data.objects.new(src.name, src.data); o.location = loc; o.rotation_euler = (0, 0, rot); o.scale = (s,) * 3 if not isinstance(s, tuple) else s
    bpy.context.collection.objects.link(o); return o

# ------------------------------------------------------------------ tower
def slab_edge(f, n=180, inset=0):
    """Balcony outline. Depth swells and thins around the plan and up the tower, like a tide line."""
    pts = []
    for i in range(n):
        t = 2 * pi * i / n; c, s = cos(t), sin(t); p = 5
        r = (abs(c / A) ** p + abs(s / B) ** p) ** (-1 / p)
        x, y = r * c, r * s
        nx = math.copysign(abs(x / A) ** (p - 1) / A, x); ny = math.copysign(abs(y / B) ** (p - 1) / B, y)
        l = math.hypot(nx, ny); front = max(0, -ny / l)
        d = 1.35 + front * 1.25 + (.45 + .35 * front) * sin(f * .42 + x * .16) + .25 * cos(f * .21 - y * .2) - inset
        pts.append((x + nx / l * d, y + ny / l * d))
    return pts

def tower():
    for f in range(FLOORS + 1):
        z = POD + f * FH
        prism(slab_edge(f), z - .34, .34, 'slab', .07, seg=3)
        prism(slab_edge(f, inset=.35), z - .40, .06, 'oakx')          # timber soffit
        if f == FLOORS: break
        e = slab_edge(f, inset=.10); n = len(e)
        v = [(x, y, zz) for x, y in e for zz in (z, z + 1.02)]
        obj('rail', mesh(v, [(2 * i, 2 * ((i + 1) % n), 2 * ((i + 1) % n) + 1, 2 * i + 1) for i in range(n)]), 'rail')
        tube([(x, y, z + 1.04) for x, y in e], .024, 'bronze', True, 2)
        if f != HERO: flat_floor(f, z)
    # travertine fins run the full height and hold the wave together
    for x in (-15, -10, -5, 0, 5, 10, 15):
        for y in (-B, B): 
            if y < 0 and x not in (-15, 15): 
                box(x, y - .1, POD, .34, .5, HERO * FH - .4, 'travertine', .03); box(x, y - .1, Z0 + FH, .34, .5, (FLOORS - HERO - 1) * FH, 'travertine', .03)
            else: box(x, y, POD, .5, .6, FLOORS * FH, 'travertine', .03)
    for y in (-4.5, 0, 4.5):
        for x in (-A - .22, A + .22): box(x, y, POD, .5, .34, FLOORS * FH, 'travertine', .03)
    # crown: a bronze screen around the roof garden
    e = slab_edge(FLOORS, inset=2.2)
    for i in range(0, len(e)):
        x, y = e[i]; box(x, y, TOP, .09, .26, 4.6 + .9 * sin(i / 180 * 4 * pi), 'bronze', 0, math.atan2(y, x))
    box(0, 1, TOP, 16, 9, 4.2, 'travertine', .05)
    for i in range(0, 180, 5):
        x, y = slab_edge(FLOORS, inset=1.4)[i]; inst(SHRUB[i % 3], (x, y, TOP), i, .9)

def flat_floor(f, z):
    h = FH - .4
    for s in (-1, 1):                                                 # glass, frames
        box(0, s * B, z, 2 * A, .03, h, 'fglass'); box(s * A, 0, z, .03, 2 * B, h, 'fglass')
        for i in range(13): box(-A + i * 2.5, s * B, z, .06, .09, h, 'bronze')
    for s in (-1, 1): 
        box(0, s * 4.6, z, 2 * A - .6, .12, h, 'homes'); box(s * 10.5, 0, z, .12, 9, h, 'homes')
        for x in (-10, -5, 0, 5, 10): box(x, s * 6.8, z, .12, 4.3, h, 'homes')
    for i in range(12):                                               # drawn curtains
        if random.random() < .6:
            x = -A + .4 + i * 2.45; curtain(x, x + random.choice((.9, 1.4, 2.2)), -B + .3, z + .02, h - .05, wave=.34, amp=.07)
    e = slab_edge(f, inset=.75)
    for i in range(180):                                              # planted balcony edges
        a = noise.noise(Vector((i * .09, f * .8, 3)))
        if a > .22 and i % 2: inst(SHRUB[i % 3], (e[i][0], e[i][1], z), i, .55 + a * .5)
    for x in (-12.4, -7.6, -2.5, 2.6, 7.4, 12.5):
        if random.random() < .5: inst(OUTCHAIR, (x + random.uniform(-.5, .5), -B - 1.2, z), random.uniform(-.6, .6))

def podium():
    """Laterite arcade: red local stone, arched like an old riverside verandah."""
    X, Y = 27, 16; h = POD - 1.4
    def arcade(L, levels, place):
        n = round(2 * L / 4.5); w = 2 * L / n; zb = 0
        for hh in levels:
            for i in range(n):
                cx = -L + w * (i + .5); r = w / 2 - .55; top = hh - .75 - r; k = 14
                out = [(-w / 2, 0), (-r, 0), (-r, top)] + [(-r * cos(pi * j / k), top + r * sin(pi * j / k)) for j in range(1, k)] + [(r, top), (r, 0), (w / 2, 0), (w / 2, hh), (-w / 2, hh)]
                v = [(x, 0, y) for x, y in out] + [(x, .9, y) for x, y in out]; m = len(out)
                f = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(j, m + j, m + (j + 1) % m, (j + 1) % m) for j in range(m)]
                me = mesh(v, f); place(obj('arch', me, 'laterite', bev=.04), cx, zb)
            zb += hh
    lv = (6.6, h - 6.6)
    def fr(o, c, z): o.location = (c, -Y, z)
    def bk(o, c, z): o.location = (c, Y, z); o.rotation_euler.z = pi
    def lf(o, c, z): o.location = (-X, c, z); o.rotation_euler.z = -pi / 2
    def rt(o, c, z): o.location = (X, c, z); o.rotation_euler.z = pi / 2
    arcade(X, lv, fr); arcade(X, lv, bk); arcade(Y - .92, lv, lf); arcade(Y - .92, lv, rt)
    box(0, 0, 0, 2 * X - 7, 2 * Y - 7, h, 'homes'); box(0, 0, 6.35, 2 * X - .2, 2 * Y - .2, .3, 'slab')
    box(0, 0, h, 2 * X + .8, 2 * Y + .8, .55, 'slab', .08); box(0, 0, h + .3, 2 * X - 3, 2 * Y - 3, .4, 'pave')
    box(0, 0, h, 26, 14, 1.2, 'travertine')
    box(20.6, -5, h + .72, 6, 15, .03, 'pool'); box(-20.8, -4, h + .7, 6, 16, .06, 'oakfloor')
    for i in range(46):
        a = i / 46; x = -X + 1 + a * (2 * X - 2)
        inst(SHRUB[i % 3], (x, -Y + .9, h + .55), i, 1.1); inst(SHRUB[(i + 1) % 3], (x, Y - .9, h + .55), i, 1.1)
    for x, y in ((-19, 3), (-22, -9), (-18, -11), (23, 8), (19, 9), (-22, 9), (17, -12.5)): inst(PALM[0], (x, y, h + .6), x, .62)

# ------------------------------------------------------------------ planting and land
SHRUB, PALM, TREE = [], [], []
OUTCHAIR = None

def join(objs, name):
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats = []
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world)
        base = {}
        for i, m in enumerate(me.materials):
            if m not in mats: mats.append(m)
            base[i] = mats.index(m)
        for p in me.polygons: p.material_index = base.get(p.material_index, 0)
        bm.from_mesh(me)
    out = bpy.data.meshes.new(name); bm.to_mesh(out); bm.free()
    for m in mats: out.materials.append(m)
    for o in objs: bpy.data.objects.remove(o)
    r = bpy.data.objects.new(name, out); bpy.context.collection.objects.link(r); r.location = (0, 0, -500); return r

def leaves(n, fn, size, name, mats=('leaf', 'leaf2')):
    v, f = [], []
    for i in range(n):
        p = Vector(fn()); a = Vector([random.gauss(0, 1) for _ in range(3)]).normalized(); b = a.orthogonal().normalized(); c = a.cross(b)
        s = size * random.uniform(.6, 1.3); k = len(v)
        v += [p, p + (b + c * .45) * s, p + b * 2 * s, p + (b - c * .45) * s]; f.append((k, k + 1, k + 2, k + 3))
    me = mesh(v, f); o = obj(name, me, mats[0]); me.materials.append(M[mats[1]])
    for p in me.polygons: p.material_index = random.random() < .5
    return o

def planting():
    def ball(cx, cy, cz, r, sq=1):
        def g():
            d = Vector([random.gauss(0, 1) for _ in range(3)]).normalized() * r * random.random() ** .25
            return (cx + d.x, cy + d.y, cz + d.z * sq)
        return g
    for i in range(3):
        o = leaves(420, ball(0, 0, .5, .48, .8), .075, 'shrub%d' % i); o.location.z = -500; SHRUB.append(o)
    for i in range(3):
        parts = [cyl(0, 0, 0, .28, 4, 'trunk', n=8, r2=.16)]
        for j in range(9):
            a = j * 2.4; r = 1.9 * math.sqrt(j / 9); parts.append(leaves(1300, ball(cos(a) * r, sin(a) * r, 5 + random.uniform(-.8, 1.6), 1.6, .75), .16, 'l'))
        bpy.context.view_layer.update(); TREE.append(join(parts, 'tree%d' % i))
    for i in range(2):                                                # coconut palms
        lean = .9 + i; H = 10 + 2 * i
        tr = [(lean * (t / 12) ** 2, 0, H * t / 12) for t in range(13)]; parts = [tube(tr, .16, 'trunk', res=1)]
        v, f = [], []
        for j in range(19):
            a = j * 2.399; up = 1.15 - j * .085; L = 3.9; prev = None
            for k in range(44):
                t = k / 43; r = L * t * cos(up * (1 - t * .5)); z = L * (sin(up) * t - 1.0 * t * t)
                c = Vector((lean + r * cos(a), r * sin(a), H + z)); sd = Vector((-sin(a), cos(a), 0)); w = 1.05 * math.sin(pi * min(1, t * .93 + .07)) ** .6
                for s in (-1, 1):
                    b = len(v); fw = Vector((cos(a), sin(a), 0)) * .32
                    v += [c, c + Vector((cos(a), sin(a), 0)) * .085, c + sd * s * w + fw + Vector((0, 0, -.42 * w))]; f.append((b, b + 1, b + 2))
        parts.append(obj('fronds', mesh(v, f), 'palm')); bpy.context.view_layer.update(); PALM.append(join(parts, 'palm%d' % i))

def land():
    def ground(x0, x1, y0, y1, nx, ny, fn, mat):
        v = [(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny) for j in range(ny + 1) for i in range(nx + 1)]
        obj('land', mesh([(x, y, fn(x, y)) for x, y in v], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]), mat, smooth=True)
    bank = lambda x: -62 + 7 * sin(x * .011)
    far = lambda x: -330 + 38 * sin(x * .004 + 1)
    def hn(x, y): return noise.noise(Vector((x * .0011, y * .0011, 1))) + .22 * noise.noise(Vector((x * .003, y * .003, 4)))
    def near(x, y):
        d = y - bank(x); hill = 95 * math.tanh(max(0, y - 420) / 1100) * (1 + .7 * hn(x, y))
        return min(0, d * .35) if d < 0 else -.02 + hill
    def farf(x, y):
        d = far(x) - y; return min(1.2, d * .1) if d < 30 else 1.2 + 120 * math.tanh(max(0, d - 420) / 1500) * (1 + .75 * hn(x, y))
    ground(-3500, 3500, -75, 3200, 160, 110, near, 'ground'); ground(-4500, 4500, -4600, -285, 160, 120, farf, 'ground')
    box(0, -200, -3.2, 9000, 500, .9, 'water')
    # river road, forecourt, walls
    box(0, -45, .02, 1800, 11, .06, 'road'); box(0, -36.5, .02, 1800, 4, .16, 'pave'); box(0, -53.5, .02, 1800, 4, .16, 'pave')
    box(0, -56, 0, 1800, .45, 1.0, 'laterite'); box(0, 0, .0, 76, 58, .13, 'pave', .02)
    for i in range(-60, 60): box(i * 7, -45, .085, 2.6, .14, .01, 'ceramic')
    box(0, -23.5, .1, 13, 7, .35, 'laterite', .05); box(0, -23.5, .4, 12.2, 6.2, .08, 'pool')
    for i in range(-13, 14):
        inst(PALM[i % 2], (i * 11 + random.uniform(-2, 2), -58.5 + random.uniform(-1, 1), -.3), i * 2.3, random.uniform(.8, 1.15))
        if abs(i) > 2: inst(TREE[i % 3], (i * 9, -31, 0), i, random.uniform(.8, 1.1))
    # low town: tiled roofs under trees
    def house(s, w):
        a, b, h = 5 * s, 4 * s, 3.4 * random.choice((1, 1, 2)); parts = [box(0, 0, 0, 2 * a, 2 * b, h, w)]
        v = [(-a - .6, -b - .6, h), (a + .6, -b - .6, h), (a + .6, b + .6, h), (-a - .6, b + .6, h), (-a * .45, 0, h + 2.7), (a * .45, 0, h + 2.7)]
        parts.append(obj('r', mesh(v, [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (3, 2, 1, 0)]), 'roof'))
        for x in (-.55, 0, .55):
            for y in (-1, 1): parts.append(box(x * a, y * b, h - 2.5, 1.1, .1, 1.4, 'win'))
        bpy.context.view_layer.update(); return join(parts, 'house')
    H = [house(random.uniform(.8, 1.25), w) for w in ('wall1', 'wall2', 'wall1', 'ceramic')]
    def scatter(n, xr, yr, fn, pt, ok):
        for _ in range(n):
            x, y = random.uniform(*xr), random.uniform(*yr)
            if not ok(x, y): continue
            z = fn(x, y)
            if random.random() < pt: inst(random.choice(TREE + TREE + PALM), (x, y, z - .3), random.random() * 6, random.uniform(.8, 1.7))
            else: inst(random.choice(H), (x, y, z - .2), random.choice((0, pi / 2)) + random.uniform(-.3, .3), random.uniform(.9, 1.3))
    clear = lambda x, y: not (abs(x) < 48 and y < 44) and y > -28
    scatter(4200, (-520, 520), (-28, 560), near, .8, clear); scatter(4200, (-1500, 1500), (300, 1500), near, .85, clear)
    scatter(5600, (-900, 900), (-820, -290), farf, .86, lambda x, y: far(x) - y > 12)
    scatter(5200, (-2200, 2200), (-2400, -800), farf, .93, lambda x, y: True)
    for i in range(170): x = -900 + i * 10.6 + random.uniform(-4, 4); inst(PALM[i % 2], (x, far(x) - random.uniform(8, 18), .4), i, random.uniform(.9, 1.3))

# ------------------------------------------------------------------ the home
def home():
    z = Z0; t = CEIL
    F = lambda *a, **k: box(*a, **k)
    # shell
    box(0, 1.6, z, 29.4, .12, FH - .4, 'homes'); box(0, B, z, 30, .03, FH - .4, 'fglass')
    for s in (-1, 1): box(s * A, 5, z, .03, 8, FH - .4, 'fglass'); box(s * 11, 5.2, z, .12, 7, FH - .4, 'homes')
    box(0, 5.2, z, 22, .12, FH - .4, 'homes')
    box(-7.45, -4, z - .001, 14.9, 10, .012, 'travfloor'); box(7.45, -4, z - .001, 14.9, 10, .012, 'oakfloor'); box(0, -1.35, z + .002, .3, 2, .014, 'travertine', .003)
    box(0, -4, z + t, 30, 10, .05, 'ceiling')
    box(-7.5, 1.1, z, 15, .2, t, 'plaster'); box(-14.9, -4, z, .2, 10, t, 'plaster'); box(14.9, -4, z, .2, 10, t, 'plaster')
    box(7.5, -.3, z, 15, .2, t, 'plaster')                             # corridor, art side
    box(0, -5.7, z, .2, 6.8, t, 'plaster'); box(0, .35, z, .2, 1.4, t, 'plaster'); box(0, -1.35, z + 2.55, .2, 2, t - 2.55, 'plaster')
    box(2.9, -2.3, z, 5.8, .16, t, 'oak'); box(11.6, -2.3, z, 6.6, .16, t, 'plaster'); box(7.05, -2.3, z + 2.55, 2.5, .16, t - 2.55, 'oak')
    box(5.0, -5.7, z, .16, 6.8, t, 'plaster'); box(9.0, -1.3, z, .16, 2, t, 'plaster')
    for x in (-.0,): 
        for y in (-2.32, -.38): box(x, y, z, .3, .07, 2.58, 'oak', .008)
        box(x, -1.35, z + 2.53, .32, 2.0, .09, 'oak', .008)  # hangs just below the wall and a little proud of the jambs, so no two faces share a plane
    for x in (5.82, 8.28): box(x, -2.3, z, .07, .26, 2.58, 'oak', .008)
    # front glazing: fixed panes with two openings, where the camera comes and goes
    opens = ((-7.6, -4.4), (6.0, 8.8))
    x = -A
    while x < A - .01:
        x1 = min(x + 1.6, A)
        mid = (x + x1) / 2
        if not any(a - .3 < mid < b + .3 for a, b in opens): box(mid, -B, z, x1 - x - .04, .02, t, 'glass')
        if not any(a < x < b for a, b in opens): box(x, -B, z, .05, .1, t, 'bronze', .004)
        x = x1
    for a, b in opens:
        for xx in (a, b): box(xx, -B, z, .06, .12, t, 'bronze', .004)
        box(b + .75, -B + .08, z, 1.5, .02, t, 'glass')
    box(0, -B, z, 30, .16, .02, 'bronze'); box(0, -B, z + t - .06, 30, .14, .06, 'bronze')
    # curtains
    for a, b in ((-14.6, -13.2), (-1.9, -.3), (5.2, 5.9), (13.2, 14.6)): curtain(a, b, -B + .3, z + .02, t - .06)
    curtain(.3, 4.8, -B + .3, z + .02, t - .06)
    # cove lights
    def cove(x0, x1, y0, y1):
        box((x0 + x1) / 2, (y0 + y1) / 2, z + t - .16, x1 - x0, y1 - y0, .1, 'ceiling', .01)
        for a in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)): tube([(a[0], a[1], z + t - .06), (a[2], a[3], z + t - .06)], .022, 'led', res=1)
    cove(-13.6, -1.2, -7.6, -.2); cove(6.2, 13.7, -7.8, -3.4)
    living(z, t); kitchen(z, t); corridor(z, t); bedroom(z, t); balcony(z)
    # warm fill so rooms read against the bright river; LAMPS scale with the hour
    for loc, p, s in (((-9, -4.5, z + 2.8), 26, 4), ((-3.5, -2.5, z + 2.8), 20, 3), ((10, -5.6, z + 2.8), 20, 3)):
        LAMPS.append((light('AREA', loc, p, (1, .92, .82), s), p))
    for x in (1.3, 3.3, 5.3, 7.2): 
        cyl(x, -1.35, z + t - .02, .05, .02, 'led', n=16); LAMPS.append((light('AREA', (x, -1.35, z + t - .03), 13, (1, .86, .68), .16), 13))

LAMPS = []

def vase(x, y, z, s=1, mat='ceramic', twigs=0):
    lathe(x, y, z, [(0, 0), (.07, 0), (.105, .06), (.115, .13), (.09, .21), (.04, .27), (.035, .33), (.048, .36), (.036, .355), (.028, .3), (0, .29)], mat, 36, scale=s)
    v, f = [], []
    for i in range(twigs):
        a = i * 2.4; L = random.uniform(.55, .95) * s * 1.1; p = [Vector((x, y, z + .3 * s))]
        for k in range(1, 9):
            u = k / 8; p.append(Vector((x + cos(a) * L * .55 * u ** 1.4 + random.gauss(0, .008), y + sin(a) * L * .55 * u ** 1.4 + random.gauss(0, .008), z + .3 * s + L * u)))
        tube(p, .0035, 'trunk', res=0)
        for q in p[2:]:
            for _ in range(5):
                c = q + Vector([random.gauss(0, .028) for _ in range(3)]); r = random.uniform(.011, .02); k = len(v)
                v += [c + Vector(d) * r for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
                f += [tuple(k + j for j in t) for t in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
    if v: obj('petals', mesh(v, f), 'petal', smooth=True)

def books(x, y, z, rot=0, n=3):
    for i in range(n): box(x + .01 * i, y, z + i * .035, .30 - .02 * i, .22 - .012 * i, .032, ('canvas', 'taupe', 'ceramic', 'terracotta')[i % 4], .003, rot + .14 * i)

def art(cx, y, z, w, h, kind, face=-1, along='x'):
    """Framed abstract: suns over water."""
    parts = [box(0, 0, 0, w + .07, .045, h + .07, 'oakx', .005), box(0, -.018, .035, w, .03, h, 'canvas')]
    def shape(p, mat, d): 
        n = len(p); parts.append(obj('s', mesh([(a, -.034 - d, b + .035) for a, b in p], [tuple(range(n))]), mat))
    arc = lambda px, pz, r, a0=0, a1=2 * pi, n=48: [(px + r * cos(a0 + (a1 - a0) * i / n), pz + r * sin(a0 + (a1 - a0) * i / n)) for i in range(n + (a1 - a0 < 6))]
    if kind == 0:
        shape(arc(w * .06, h * .60, w * .23), 'paint2', .000)
        wv = [(-w / 2 + w * i / 30, h * (.38 + .06 * sin(i * .33))) for i in range(31)]; shape([(-w / 2, 0), (w / 2, 0)] + wv[::-1], 'paint1', .002)
        wv = [(-w / 2 + w * i / 30, h * (.20 + .05 * sin(i * .28 + 2))) for i in range(31)]; shape([(-w / 2, 0), (w / 2, 0)] + wv[::-1], 'taupe', .004)
    else:
        for i, (r, m) in enumerate(((.42, 'paint1'), (.31, 'canvas'), (.25, 'paint2'), (.13, 'canvas'))): shape(arc(0, h * .16, w * r, 0, pi), m, .002 * i)
        shape(arc(w * .2, h * .80, w * .085), 'paint1', 0)
    bpy.context.view_layer.update(); o = join(parts, 'art'); o.location = (cx, y, z); o.rotation_euler.z = face; return o

def chair_dining(x, y, z, rot):
    parts = [soft(0, 0, .42, .50, .48, .10, 'linen'), arcband(0, .02, .50, .235, .285, radians(8), radians(172), .32, 'linen', 20, .022, 3)]
    for a, b in ((-.2, -.18), (.2, -.18), (-.2, .2), (.2, .2)): parts.append(tube([(a * 1.1, b * 1.1, 0), (a, b, .44)], .016, 'oak', res=2))
    bpy.context.view_layer.update(); o = join(parts, 'chair'); o.location = (x, y, z); o.rotation_euler.z = rot; return o

def armchair(x, y, z, rot):
    parts = [cyl(0, 0, .0, .34, .1, 'oak', .01), soft(0, -.03, .10, .82, .80, .34, 'boucle'), arcband(0, 0, .12, .36, .54, radians(-32), radians(212), .62, 'boucle', 30, .08, 5)]
    bpy.context.view_layer.update(); o = join(parts, 'arm'); o.location = (x, y, z); o.rotation_euler.z = rot; return o

def living(z, t):
    cx, cy = -10.6, -4.6
    prism(oval(3.0, 2.35), z + .01, .018, 'rug', .006, (cx + .3, cy, 0))
    # curved sofa hugging the west wall
    ox, oy = cx + 1.1, cy; a0, a1 = radians(112), radians(248)
    arcband(ox, oy, z + .02, 2.25, 3.05, a0, a1, .12, 'oak', 40, .01)
    for i in range(3):
        d = (a1 - a0) / 3; arcband(ox, oy, z + .13, 2.12, 3.0, a0 + d * i + .008, a0 + d * (i + 1) - .008, .32, 'boucle', 16, .07, 5)
        arcband(ox, oy, z + .36, 2.78, 3.12, a0 + d * i + .008, a0 + d * (i + 1) - .008, .44, 'boucle', 16, .09, 5)
    for a, m, s in ((122, 'terracotta', .46), (131, 'taupe', .5), (176, 'linen', .5), (222, 'sage', .48), (232, 'linen', .5)):
        r = radians(a); soft(ox + 2.62 * cos(r), oy + 2.62 * sin(r), z + .44, .15, s, s, m, (0, .28, r + pi), .9, .45)
    # tables
    prism(oval(.78, .55, 48, 2.6), z + .30, .09, 'travertine', .03, (cx + .55, cy + .15, 0), .25, 4)
    for a in (.6, 2.5, 4.4): cyl(cx + .55 + .42 * cos(a), cy + .15 + .3 * sin(a), z + .02, .1, .3, 'travertine', .01)
    cyl(cx + 1.45, cy - .5, z + .02, .33, .40, 'oak', .015); vase(cx + 1.45, cy - .5, z + .42, .75)
    books(cx + .35, cy + .3, z + .39, .4); lathe(cx + .85, cy + .02, z + .39, [(0, 0), (.06, 0), (.16, .07), (.17, .08), (.05, .015), (0, .012)], 'dark')
    armchair(cx + 2.75, cy + 1.15, z + .02, radians(118)); armchair(cx + 2.6, cy - 1.35, z + .02, radians(62))
    # floor lamp and art
    lx, ly = -13.9, -1.3
    cyl(lx, ly, z, .16, .02, 'bronze', .004); tube([(lx, ly, z), (lx, ly, z + 1.55)], .011, 'bronze'); lathe(lx, ly, z + 1.5, [(.24, 0), (.15, .28)], 'lampglow')
    art(-14.78, -4.6, z + 1.12, 2.1, 1.3, 0, pi / 2)
    for a, r, h in ((-9.4, -4.9, 1.9), (-9.95, -4.35, 2.12), (-9.1, -4.2, 2.3)):
        lathe(a, r, z + h, [(0, .07), (.1, .06), (.19, 0), (.1, -.05), (0, -.06)], 'lampglow'); tube([(a, r, z + h + .07), (a, r, z + t)], .003, 'bronze', res=0)

def kitchen(z, t):
    # dining
    dx, dy = -6.6, -2.7
    prism(oval(1.25, .62, 56, 2.2), z + .71, .045, 'oakx', .015, (dx, dy, 0), 0, 3)
    for s in (-.55, .55):
        cyl(dx + s, dy, z, .19, .71, 'oak', 0, 32)
        for i in range(20): a = 2 * pi * i / 20; cyl(dx + s + .19 * cos(a), dy + .19 * sin(a), z, .024, .71, 'oak', 0, 8)
    for x in (-.72, 0, .72): chair_dining(dx + x, dy - .82, z, pi); chair_dining(dx + x, dy + .82, z, 0)
    for x in (-.72, 0, .72):
        for y in (-.38, .38):
            cyl(dx + x, dy + y, z + .755, .135, .012, 'ceramic', .004); cyl(dx + x, dy + y, z + .767, .095, .012, 'dark', .004)
            lathe(dx + x + .2, dy + y * .72, z + .755, [(0, 0), (.032, .003), (.004, .01), (.004, .09), (.034, .13), (.030, .2)], 'glass', 20)
    vase(dx - .1, dy, z + .755, 1.0, twigs=13)
    box(dx, dy, z + 1.85, 1.9, .05, .055, 'bronze', .01); box(dx, dy, z + 1.842, 1.84, .03, .01, 'led')
    for s in (-.7, .7): tube([(dx + s, dy, z + 1.9), (dx + s, dy, z + t)], .004, 'bronze', res=0)
    # island
    ix, iy = -4.1, -1.0; ix = -6.4; iy = -.62
    # back wall run
    box(-7.0, .82, z, 9.6, .36, .1, 'dark'); box(-7.0, .72, z + .1, 9.6, .58, .78, 'oak', .004); box(-7.0, .70, z + .88, 9.6, .64, .04, 'travertine', .006)
    box(-7.0, 1.0, z + .92, 9.6, .02, .72, 'travertine'); box(-7.0, .86, z + 1.62, 9.6, .28, .035, 'oakx', .004); box(-7.0, .99, z + 1.60, 9.5, .015, .015, 'led')
    for i in range(16): box(-11.8 + .6 * (i + .5) + .3, .428, z + .1, .004, .01, .78, 'dark')
    box(-12.9, .68, z, 2.2, .66, t, 'oak', .004); box(-1.35, .68, z, 1.7, .66, t, 'oak', .004)
    for zz in (.75, 1.38): box(-12.4, .345, z + zz, .6, .02, .58, 'dark', .008); box(-12.4, .32, z + zz + .5, .46, .02, .015, 'bronze')
    for i, x in enumerate((-10.9, -10.7, -10.2, -9.0, -8.8, -7.9, -6.4, -6.2, -5.1, -4.0, -3.7)):
        if i % 3 == 0: vase(x, .86, z + 1.655, .5, ('ceramic', 'clay', 'dark')[i % 2])
        elif i % 3 == 1: cyl(x, .86, z + 1.655, .055, .1 + .03 * (i % 2), ('ceramic', 'taupe')[i % 2], .006, 24)
        else: lathe(x, .86, z + 1.655, [(0, 0), (.05, 0), (.1, .06), (.09, .06), (0, .01)], 'clay')
    tube([(-8.6, .84, z + .92), (-8.6, .84, z + 1.22), (-8.6, .80, z + 1.27), (-8.6, .64, z + 1.27), (-8.6, .62, z + 1.23)], .011, 'bronze'); box(-6.4, .68, z + .921, .74, .46, .006, 'dark', .003)
    box(ix, iy, z + .86, 3.1, .72, .06, 'travertine', .008); 
    for s in (-1, 1): box(ix + s * 1.52, iy, z, .06, .72, .86, 'travertine', .006)
    box(ix, iy + .1, z, 2.98, .44, .86, 'oak')
    for i in range(62): box(ix - 1.46 + i * .048, iy - .135, z + .03, .026, .03, .83, 'oak', .004)
    for x in (-1.0, 0, 1.0): stool(ix + x, iy - .52, z)
    lathe(ix - .75, iy, z + .92, [(0, 0), (.07, 0), (.2, .08), (.21, .09), (.06, .015), (0, .012)], 'ceramic'); books(ix + .5, iy, z + .92, .2, 2); vase(ix + 1.15, iy + .02, z + .92, .95, 'clay', 7)
    for i in range(5): lathe(ix - .75 + .07 * cos(i * 1.3), iy + .07 * sin(i * 1.3), z + .95, [(0, 0), (.03, .012), (.036, .035), (.02, .06), (0, .066)], 'paint2', 14)
    for x in (-1, 0, 1):
        lathe(ix + x, iy, z + 1.72, [(.135, 0), (.12, .12), (.06, .23), (.02, .25), (0, .25)], 'bronze'); tube([(ix + x, iy, z + 1.96), (ix + x, iy, z + t)], .003, 'bronze', res=0)
        lathe(ix + x, iy, z + 1.75, [(0, .0), (.05, .02), (0, .08)], 'lampglow', 16); LAMPS.append((light('POINT', (ix + x, iy, z + 1.68), 7, (1, .82, .60), .05), 7))

def stool(x, y, z):
    soft(x, y, z + .62, .42, .40, .09, 'leather'); arcband(x, y + .0, z + .70, .185, .225, radians(200), radians(340), .2, 'leather', 18, .015, 3)
    for a, b in ((-.15, -.14), (.15, -.14), (-.15, .14), (.15, .14)): tube([(x + a * 1.2, y + b * 1.2, z), (x + a, y + b, z + .63)], .010, 'bronze', res=2)
    tube([(x + .18 * cos(i * pi / 12), y + .17 * sin(i * pi / 12), z + .22) for i in range(24)], .007, 'bronze', True, 2)

def corridor(z, t):
    for i in range(112):
        x = .22 + i * .05
        if x < 5.75: box(x, -2.205, z, .028, .035, t, 'oak', .004)
    box(4.4, -1.35, z + t - .012, 8.6, .035, .02, 'led')
    art(2.6, -.42, z + .95, 1.15, 1.5, 1, 0); art(5.3, -.42, z + .95, 1.15, 1.5, 0, 0)
    # end niche
    box(8.88, -1.35, z, .05, 1.9, t, 'travertine'); lathe(0, 0, 0, [(0, 0), (.40, 0), (.40, .02), (0, .02)], 'mirror', 64).matrix_world = Matrix.Translation((8.85, -1.35, z + 1.6)) @ Matrix.Rotation(-pi / 2, 4, 'Y')
    tube([(8.84, -1.35 + .41 * cos(i * pi / 32), z + 1.6 + .41 * sin(i * pi / 32)) for i in range(64)], .012, 'bronze', True)
    box(8.68, -1.35, z + .78, .32, 1.2, .06, 'travertine', .01); vase(8.68, -1.6, z + .84, .8, 'clay', 8); books(8.68, -1.05, z + .84, pi / 2, 2)

def bedroom(z, t):
    x1 = 14.8; by = -5.5
    # headboard wall: oak reeds above linen channels, light between
    for i in range(108): box(x1 - .03, -8.85 + i * .06, z + 1.42, .05, .036, t - 1.42, 'oak', .005)
    box(x1 - .01, by, z, .02, 6.6, t, 'oak'); box(x1 - .07, by, z + 1.38, .14, 4.7, .035, 'oak', .004); box(x1 - .1, by, z + 1.418, .02, 4.5, .012, 'led')
    for i in range(13): soft(x1 - .10, by - 2.1 + i * .35, z + .22, .13, .335, 1.12, 'linen', r=.42)
    # bed
    box(x1 - 1.25, by, z + .06, 2.15, 1.9, .16, 'oakx', .02); soft(x1 - 1.22, by, z + .2, 2.1, 1.86, .28, 'sheet', r=.25)
    # duvet draped over the sides
    nx, ny = 44, 56; v = []
    for i in range(nx + 1):
        for j in range(ny + 1):
            u = -1.28 + i / nx * 1.78; w = (j / ny - .5) * 2.7; s = 1 if w > 0 else -1; aw = abs(w); lim = .95; zz = .52; yy = w; xx = u
            if aw > lim: 
                e = aw - lim; yy = s * (lim + .05 * min(1, e / .06)); zz = .52 - max(0, e - .04) - .02; yy += s * .03 * sin(u * 11 + s) * min(1, e / .2)
            if u < -1.02: e = -1.02 - u; xx = -1.07 + .015 * sin(w * 9); zz = min(zz, .52 - e * 1.35)
            zz += .018 * noise.noise(Vector((u * 2.2, w * 2.2, 1))) + .008 * noise.noise(Vector((u * 7, w * 7, 5)))
            v.append((x1 - 1.22 + xx, by + yy, z + max(.10, zz)))
    d = obj('duvet', mesh(v, [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)]), 'sheet', smooth=True)
    so = d.modifiers.new('s', 'SOLIDIFY'); so.thickness = .035; so.offset = 1; ss = d.modifiers.new('u', 'SUBSURF'); ss.levels = ss.render_levels = 1
    # throw
    v = []; n = 40
    for i in range(9):
        for j in range(n + 1):
            w = (j / n - .5) * 2.62; aw = abs(w); s = 1 if w > 0 else -1; u = -.92 + i / 8 * .62; e = max(0, aw - .97)
            v.append((x1 - 1.22 + u, by + (s * 1.055 if e else w * 1.055 / .97) + s * .02 * sin(u * 14) * bool(e), z + .575 - e + .012 * noise.noise(Vector((u * 3, w * 3, 2)))))
    d = obj('throw', mesh(v, [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(8) for j in range(n)]), 'terracotta', smooth=True); d.modifiers.new('s', 'SOLIDIFY').thickness = .02
    for y in (-.48, .48):
        soft(x1 - .36, by + y, z + .52, .2, .72, .46, 'sheet', (0, -.32, 0), .8, .45); soft(x1 - .56, by + y, z + .52, .17, .6, .42, 'taupe', (0, -.38, 0), .8, .45)
    soft(x1 - .76, by, z + .53, .14, .62, .30, 'terracotta', (0, -.42, 0), .8, .45)
    for s in (-1, 1):
        y = by + s * 1.45; cyl(x1 - .34, y, z, .25, .46, 'oak', .012); cyl(x1 - .34, y, z + .46, .27, .03, 'travertine', .008)
        lathe(x1 - .32, y + s * .04, z + .49, [(0, 0), (.06, 0), (.085, .06), (.05, .14), (.015, .17), (.015, .22)], 'ceramic'); lathe(x1 - .32, y + s * .04, z + .68, [(.135, 0), (.10, .19)], 'lampglow')
        LAMPS.append((light('POINT', (x1 - .32, y + s * .04, z + .78), 9, (1, .80, .56), .07), 9))
    # bench, rug, chair, art
    prism(oval(.26, .78, 48, 3.4), z + .28, .2, 'boucle', .07, (x1 - 2.75, by, 0), 0, 5)
    for s in (-.45, .45): cyl(x1 - 2.75, by + s, z, .12, .28, 'oak', .01)
    prism([(-1.9, -1.75), (1.9, -1.75), (1.9, 1.75), (-1.9, 1.75)], z + .011, .016, 'rug', .005, (x1 - 2.3, by, 0))
    armchair(9.9, -8.0, z, radians(-155)); cyl(10.8, -8.35, z, .2, .45, 'travertine', .01); vase(10.8, -8.35, z + .45, .6, 'clay')
    art(11.9, -2.40, z + 1.05, 1.7, 1.15, 0, 0)
    lathe(x1 - 2.6, by, z + 2.32, [(.36, 0), (.36, .24), (0, .24)], 'lampglow'); tube([(x1 - 2.6, by, z + 2.5), (x1 - 2.6, by, z + t)], .005, 'bronze')

def balcony(z):
    box(0, -10.3, z - .003, 28, 2.4, .012, 'travfloor')
    for x, r in ((-11.6, .5), (-9.7, -.5), (11.0, .45), (12.7, -.4)): inst(OUTCHAIR, (x, -10.4, z), r)
    cyl(-10.6, -10.6, z, .27, .4, 'travertine', .01); cyl(11.9, -10.7, z, .24, .4, 'travertine', .01); vase(-10.6, -10.6, z + .4, .6, 'clay')
    for x in (-14.2, -12.9, -2.2, -.9, .6, 2.1, 3.7, 14.0):
        box(x, -10.9, z, 1.1, .42, .46, 'travertine', .02)
        for i in range(3): inst(SHRUB[i], (x - .36 + .36 * i, -10.9, z + .36), i * 2 + x, .72)

def outchair():
    global OUTCHAIR
    p = [soft(0, 0, .30, .62, .62, .13, 'linen'), soft(0, .30, .38, .60, .13, .42, 'linen', (-.22, 0, 0))]
    for s in (-.34, .34): 
        p += [box(s, -.28, 0, .045, .045, .56, 'oak', .006), box(s, .28, 0, .045, .045, .56, 'oak', .006), box(s, 0, .55, .06, .70, .03, 'oakx', .008)]
    p.append(box(0, 0, .24, .66, .62, .04, 'oakx', .005)); bpy.context.view_layer.update(); OUTCHAIR = join(p, 'outchair')

# ------------------------------------------------------------------ sky, sun, camera
SKY = SUN = CAM = None
def sky():
    """Physical sky plus thin procedural cloud bands near the horizon."""
    global SKY, SUN, CAM
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
    s = nt.nodes.new('ShaderNodeTexSky'); s.sky_type = 'MULTIPLE_SCATTERING'; s.sun_disc = False; s.altitude = 30; s.aerosol_density = 1.6
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, tc.outputs['Generated'], sep.inputs[0])
    # flatten the dome so clouds foreshorten toward the horizon
    ad = nt.nodes.new('ShaderNodeMath'); ad.inputs[1].default_value = .13; link(nt, sep.outputs[2], ad.inputs[0]); mxx = nt.nodes.new('ShaderNodeMath'); mxx.operation = 'MAXIMUM'; mxx.inputs[1].default_value = .05; link(nt, ad.outputs[0], mxx.inputs[0])
    dv = nt.nodes.new('ShaderNodeVectorMath'); dv.operation = 'DIVIDE'; link(nt, tc.outputs['Generated'], dv.inputs[0]); cb = nt.nodes.new('ShaderNodeCombineXYZ')
    for i in range(3): link(nt, mxx.outputs[0], cb.inputs[i])
    link(nt, cb.outputs[0], dv.inputs[1]); mp = nt.nodes.new('ShaderNodeMapping'); link(nt, dv.outputs[0], mp.inputs[0]); mp.inputs['Scale'].default_value = (.55, 1.0, 0); mp.inputs['Location'].default_value = (3.1, 1.7, 0)
    n = tnoise(nt, mp.outputs[0], 1.25, 9, .58, .5); mask = ramp(nt, n, [(.50, (0, 0, 0)), (.74, (.62, .62, .62))])
    col = nt.nodes.new('ShaderNodeRGB'); col.name = 'CLOUD'; mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    link(nt, mask, mix.inputs[0]); link(nt, s.outputs[0], mix.inputs[6]); link(nt, col.outputs[0], mix.inputs[7]); link(nt, mix.outputs[2], bg.inputs[0])
    SKY = (s, col, bg); SUN = light('SUN', (0, 0, 200), 3.0); SUN.data.angle = radians(.7)
    c = bpy.data.cameras.new('cam'); CAM = bpy.data.objects.new('cam', c); bpy.context.collection.objects.link(CAM); bpy.context.scene.camera = CAM
    c.clip_start = .05; c.clip_end = 12000; c.sensor_width = 36

def lerp(a, b, t): return a + (b - a) * t
def hour(k):
    """k=0 golden hour, k=1 lamps-on dusk. Sun sits over the river, to the left of the tower."""
    el = lerp(15, .8, k); az = radians(222 + 6 * k)                    # compass angle, clockwise from +Y
    s, col, bg = SKY; s.sun_elevation = radians(max(el, -2)); s.sun_rotation = az
    d = Vector((sin(az) * cos(radians(el)), cos(az) * cos(radians(el)), sin(radians(el))))
    SUN.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); warm = k ** .6
    SUN.data.color = (1, lerp(.74, .40, warm), lerp(.46, .14, warm)); SUN.data.energy = lerp(6.5, .6, k ** .8)
    bg.inputs[1].default_value = lerp(.17, .22, k)
    c = [lerp(a, b, k) for a, b in zip((7.2, 5.2, 3.7), (2.6, 1.15, .75))]; col.outputs[0].default_value = (*c, 1)
    h = [lerp(a, b, k) for a, b in zip((.86, .66, .47), (.42, .235, .20))]
    for e in HAZE: e.inputs[0].default_value = (*h, 1)
    M['homes'].node_tree.nodes['LIT'].inputs[1].default_value = lerp(.42, 1.7, k ** 1.5)
    for l, p in LAMPS: l.data.energy = p * lerp(1, 16, k ** 5)

def build():
    reset(); materials(); planting(); outchair(); podium(); tower(); home(); land(); sky(); hour(0)
