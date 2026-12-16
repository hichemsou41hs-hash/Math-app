# Blender: 3D icons of the lesson tools (teacher 2026-12-16). blender -b --factory-startup --python icons3d.py -- OUT_DIR [names] [--test]
import bpy, math, os, sys
from mathutils import Vector, Matrix, Euler
A = sys.argv[sys.argv.index('--') + 1:]
OUT, TEST = A[0], '--test' in A
WHICH = [a for a in A[1:] if not a.startswith('--')] or ['suites', 'primitives', 'proba', 'arith', 'complexes', 'espace']
S = bpy.context.scene


def reset():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def mat(name, col, rough=.3, metal=0.0, alpha=1.0, coat=0.0, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    h = col.lstrip('#')
    c = [pow(int(h[i:i + 2], 16) / 255, 2.2) for i in (0, 2, 4)]
    b.inputs['Base Color'].default_value = (*c, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Alpha'].default_value = alpha
    if 'Coat Weight' in b.inputs:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = .08
    if emit:
        b.inputs['Emission Color'].default_value = (*c, 1)
        b.inputs['Emission Strength'].default_value = emit
    return m


IV = lambda: mat('ivory', '#F7F3E8', .28, coat=.6)
BK = lambda: mat('black', '#0A0C10', .35)
GD = lambda: mat('gold', '#F0B042', .24, .85, emit=.18)
BL = lambda: mat('blue', '#3FA9D6', .25, coat=.5, emit=.12)
DK = lambda: mat('dark', '#1E4468', .4, coat=.3, emit=.1)
WH = lambda: mat('white', '#EAF4F8', .35, emit=.15)


def put(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    for p in getattr(o.data, 'polygons', []):
        p.use_smooth = True
    return o


def box(size, loc, m, bevel=.12, seg=5, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments = bevel, seg
        b.harden_normals = False
    put(o, m)
    if parent:
        o.parent = parent
    return o


def ball(r, loc, m, sc=(1, 1, 1), parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=32, ring_count=18)
    o = bpy.context.object
    o.scale = sc
    put(o, m)
    if parent:
        o.parent = parent
    return o


def rod(a, b, r, m, cone=0):
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    end = b - d.normalized() * cone if cone else b
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(end - a).length, location=(a + end) / 2, vertices=24)
    o = put(bpy.context.object, m)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    if cone:
        bpy.ops.mesh.primitive_cone_add(radius1=r * 2.7, depth=cone * 1.15, location=end + d.normalized() * cone * .5, vertices=32)
        c = put(bpy.context.object, m)
        c.rotation_mode = 'QUATERNION'
        c.rotation_quaternion = d.to_track_quat('Z', 'Y')
    return o


def curve(pts, r, m, cyc=False):
    cu = bpy.data.curves.new('c', 'CURVE')
    cu.dimensions = '3D'
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1)
    sp.use_cyclic_u = cyc
    cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = r, 6, True
    o = bpy.data.objects.new('c', cu)
    S.collection.objects.link(o)
    cu.materials.append(m)
    for e in (pts[0], pts[-1]):
        ball(r, e, m)
    return o


def text(t, loc, size, m, depth=.16):
    cu = bpy.data.curves.new('t', 'FONT')
    cu.body, cu.size, cu.extrude, cu.bevel_depth, cu.bevel_resolution = t, size, depth, .035, 3
    cu.align_x, cu.align_y = 'CENTER', 'CENTER'
    cu.font = bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf', check_existing=True)
    o = bpy.data.objects.new('t', cu)
    o.location = loc
    o.rotation_euler = (math.pi / 2, 0, 0)
    S.collection.objects.link(o)
    cu.materials.append(m)
    return o


PIPS = {0: [], 1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)],
        6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)]}


def light(e=1.0):
    for loc, p, s in (((-5, -7, 9), 900, 4), ((8, -5, 5), 260, 5), ((2, 8, 7), 500, 4)):
        l = bpy.data.lights.new('l', 'AREA')
        l.energy, l.size = p * e, s
        o = bpy.data.objects.new('l', l)
        o.location = loc
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = (-Vector(loc) + Vector((0, 0, 1.5))).to_track_quat('-Z', 'Y')
        S.collection.objects.link(o)
    w = S.world or bpy.data.worlds.new('w')
    S.world = w
    w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    b.inputs[0].default_value = (.55, .68, .85, 1)
    b.inputs[1].default_value = .55


def camera(d, look, scale, res):
    c = bpy.data.cameras.new('cam')
    c.type = 'ORTHO'
    c.ortho_scale = scale
    o = bpy.data.objects.new('cam', c)
    o.location = Vector(look) + Vector(d).normalized() * 40
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = (-Vector(d)).to_track_quat('-Z', 'Y')
    S.collection.objects.link(o)
    S.camera = o
    S.render.resolution_x, S.render.resolution_y = res


def floor(size=60):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0))
    bpy.context.object.is_shadow_catcher = True


def setup():
    S.render.engine = 'CYCLES'
    S.cycles.samples = 24 if TEST else 96
    S.cycles.use_denoising = True
    S.render.film_transparent = True
    S.render.image_settings.file_format = 'PNG'
    S.render.image_settings.color_mode = 'RGBA'
    S.view_settings.view_transform = 'Standard'
    try:
        p = bpy.context.preferences.addons['cycles'].preferences
        for t in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
            try:
                p.compute_device_type = t
                p.get_devices()
                if any(d.type == t for d in p.devices):
                    for d in p.devices:
                        d.use = True
                    S.cycles.device = 'GPU'
                    break
            except Exception:
                pass
    except Exception:
        pass


def shot(name):
    S.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- dominoes
T_, W_, H_, DP, ND = .95, 2.55, 5.1, 2.35, 5


def lean(phi):
    g, f = DP, math.radians(phi)

    def hit(t):
        X, Y = H_ * math.sin(t) - g, H_ * math.cos(t)
        if X * math.sin(f) + Y * math.cos(f) <= H_:
            return X * math.cos(f) - Y * math.sin(f) > -T_
        return (g - T_ * math.cos(f) + H_ * math.sin(f)) * math.cos(t) - (T_ * math.sin(f) + H_ * math.cos(f)) * math.sin(t) < 0
    lo, hi = 0.0, math.pi / 2
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if hit(m) else (m, hi)
    return math.degrees(lo)


def fall():
    rows, first = [[0.0] * ND], lean(0)
    for k in range(ND):
        last = k == ND - 1
        n = 3 if k else 5
        n = 8 if last else n
        for j in range(1, n + 1):
            a = [0.0] * ND
            a[k] = (90.0 if last else first) * (j / n) ** (1.7 if k == 0 or last else 1)
            for i in range(k - 1, -1, -1):
                a[i] = lean(a[i + 1])
            rows.append(a)
    return rows


def suites():
    reset(), light(), floor()
    D = []
    for k in range(ND):
        e = bpy.data.objects.new('p', None)
        S.collection.objects.link(e)
        x = (k - (ND - 1) / 2) * DP - .9
        e.location = (x + T_ / 2, 0, 0)
        box((T_, W_, H_), (-T_ / 2, 0, H_ / 2), IV(), .16, 6, e)
        box((.06, W_ * .78, .1), (-T_ - .005, 0, H_ / 2), BK(), .02, 2, e)
        for half, n in ((1, k + 1), (-1, min(6, k + 2))):
            for a, b in PIPS[n]:
                ball(.27, (-T_ - .0, -a * .68, H_ / 2 + half * H_ * .25 + b * .68), BK(), (.22, 1, 1), e)
        D.append(e)
    camera((-1.0, -1.25, .62), (1.45, 0, 1.75), 15.4, (360, 228))
    rows = fall()
    n = 0
    if TEST:
        rows = [rows[0], rows[9], rows[14], rows[-1]]
    for a in rows:
        for e, t in zip(D, a):
            e.rotation_euler = (0, math.radians(t), 0)
        shot(f'suites_{n:02d}')
        n += 1


# ---------------------------------------------------------------- others
def die(loc, rot, faces, s=2.5):
    e = bpy.data.objects.new('d', None)
    S.collection.objects.link(e)
    box((s, s, s), (0, 0, 0), IV(), .34, 8, e)
    h, q = s / 2, s * .27
    for (ax, sg), n in faces.items():
        for a, b in PIPS[n]:
            p = [a * q, b * q]
            p.insert(ax, sg * h)
            sc = [1, 1, 1]
            sc[ax] = .25
            ball(s * .095 if n > 1 else s * .135, p, BK() if n > 1 else mat('red', '#D93A3A', .3), sc, e)
    e.location, e.rotation_euler = loc, rot


def proba():
    reset(), light(), floor()
    f = {(0, -1): 3, (1, -1): 5, (2, 1): 1, (0, 1): 4, (1, 1): 2, (2, -1): 6}
    g = {(0, -1): 6, (1, -1): 4, (2, 1): 2, (0, 1): 1, (1, 1): 3, (2, -1): 5}
    die((-1.45, -.5, 1.25), (0, 0, math.radians(8)), f)
    die((1.75, .9, 1.25), (0, 0, math.radians(-24)), g)
    camera((-.75, -1.2, .95), (.16, .2, 1.25), 7.5, (256, 256))
    shot('proba')


def primitives():
    reset(), light(), floor()
    f = lambda x: 2.2 + 1.25 * math.sin(1.55 * x + .25) + .34 * x
    xs = [-1.0 + 3.6 * i / 60 for i in range(61)]
    v, fc, d = [], [], .55
    for x in xs:
        v += [(x, -d, 0), (x, -d, f(x)), (x, d, 0), (x, d, f(x))]
    n = len(xs)
    for i in range(n - 1):
        a, b = 4 * i, 4 * i + 4
        fc += [(a, b, b + 1, a + 1), (a + 3, b + 3, b + 2, a + 2), (a + 1, b + 1, b + 3, a + 3), (a, a + 2, b + 2, b)]
    fc += [(0, 1, 3, 2), (4 * n - 4, 4 * n - 2, 4 * n - 1, 4 * n - 3)]
    me = bpy.data.meshes.new('a')
    me.from_pydata(v, [], fc)
    o = bpy.data.objects.new('a', me)
    S.collection.objects.link(o)
    me.materials.append(BL())
    ext = [-1.45 + 4.5 * i / 70 for i in range(71)]
    curve([(x, -d - .05, f(x)) for x in ext], .11, WH())
    rod((-1.9, -d - .05, .06), (3.6, -d - .05, .06), .075, WH(), .38)
    P = [(.95, 4.62), (.78, 5.0), (.38, 5.1), (.05, 4.8), (-.08, 4.1), (-.16, 2.6), (-.24, 1.1), (-.37, .42), (-.7, .12), (-1.1, .24), (-1.25, .6)]

    def cr(p, t):
        i = min(int(t), len(p) - 2)
        u = t - i
        a, b, c, e = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        return [.5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * u ** 3) for j in (0, 1)]
    q = [cr(P, t * (len(P) - 1) / 90) for t in range(91)]
    curve([(x - 2.75, -.6, z + .02) for x, z in q], .25, GD())
    camera((-.42, -1.3, .42), (-.12, 0, 2.3), 8.2, (256, 256))
    shot('primitives')


def arith():
    reset(), light(), floor()
    text('17', (-1.6, 0, 3.95), 2.9, IV())
    text('5', (1.5, 0, 3.95), 2.9, BL())
    text('3', (1.5, 0, 1.15), 2.9, BL())
    text('2', (-1.25, 0, 1.15), 2.9, GD())
    box((.24, .42, 5.2), (.22, 0, 2.6), WH(), .1)
    box((2.75, .42, .24), (1.5, 0, 2.55), WH(), .1)
    camera((-.5, -1.3, .42), (-.05, 0, 2.55), 7.1, (256, 256))
    shot('arith')


def complexes():
    reset(), light(), floor()
    box((6.0, 6.0, .3), (0, 0, .15), DK(), .12)
    for i in range(-2, 3):
        rod((-2.8, i * 1.1 - .3, .31), (2.8, i * 1.1 - .3, .31), .018, BL())
        rod((i * 1.1 - .3, -2.8, .31), (i * 1.1 - .3, 2.8, .31), .018, BL())
    O = (-1.4, -1.4, .42)
    rod((-2.8, -1.4, .42), (2.95, -1.4, .42), .075, WH(), .42)
    rod((-1.4, -2.8, .42), (-1.4, 2.95, .42), .075, WH(), .42)
    M = (1.5, 1.35, .5)
    rod((O[0], O[1], .5), M, .13, GD())
    ball(.36, M, GD())
    ball(.2, (O[0], O[1], .46), WH())
    a = math.atan2(M[1] - O[1], M[0] - O[0])
    curve([(O[0] + 1.35 * math.cos(a * t / 30), O[1] + 1.35 * math.sin(a * t / 30), .46) for t in range(31)], .075, mat('cy', '#8FE3F5', .3, emit=.4))
    for p, q in ((M, (M[0], O[1], .5)), (M, (O[0], M[1], .5))):
        for k in range(6):
            s, e = Vector(p).lerp(Vector(q), k / 6 + .03), Vector(p).lerp(Vector(q), k / 6 + .105)
            rod(s, e, .05, WH())
    camera((-.35, -1.0, 1.15), (.02, .05, .2), 7.6, (256, 256))
    shot('complexes')


def espace():
    reset(), light(), floor()
    box((6.2, 5.2, .22), (0, 0, .11), DK(), .1)
    z = .25
    B = [(-2.0, -.9, z), (1.5, -1.75, z), (1.75, 1.3, z), (-1.1, 1.75, z)]
    top = (0, 0, 4.9)
    me = bpy.data.meshes.new('p')
    me.from_pydata(B + [top], [], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)])
    o = bpy.data.objects.new('p', me)
    S.collection.objects.link(o)
    me.materials.append(mat('glass', '#5CC8E6', .1, alpha=.26, coat=1))
    for i in range(4):
        rod(B[i], B[(i + 1) % 4], .07, WH())
        rod(B[i], top, .07, WH())
        ball(.13, B[i], WH())
    rod((0, 0, z), top, .085, GD())
    ball(.3, top, GD())
    ball(.16, (0, 0, z), GD())
    camera((-.55, -1.25, .6), (0, 0, 2.15), 7.4, (256, 256))
    shot('espace')


setup()
for w in WHICH:
    globals()[w]()
