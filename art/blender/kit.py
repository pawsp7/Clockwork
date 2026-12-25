"""Modelling helpers: everything is generated from numbers, front faces -Y, Z is up."""
import math
import os
import bpy
import numpy as np
from mathutils import Matrix, Vector

HC = np.array([0, .02, 2.2])     # head centre
HR = np.array([.865, .865, .85])   # hair surface radii


def lin(h):
    h = h.lstrip('#')
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]


def mix(a, b, t):
    return '#' + ''.join('%02x' % round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (1, 3, 5))


_mats = {}


def mat(col, rough=.5, metal=0, sss=0, coat=0, emit=0, alpha=1, sheen=0, bump=0, vcol=False, image=None, trans=0):
    """Cloth, skin, hair and leather are kept soft: only metal, glass and gems (rough under .2) may shine."""
    matte = metal < .3 and rough >= .2 and not trans
    if matte:
        coat, rough = coat * .2, max(rough, .42) ** .8
    key = (col, rough, metal, sss, coat, emit, alpha, sheen, bump, vcol, image, trans)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(col)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    s = b.inputs
    s['Base Color'].default_value = (*lin(col), 1)
    s['Roughness'].default_value = rough
    s['Metallic'].default_value = metal
    s['Subsurface Weight'].default_value = sss
    s['Subsurface Radius'].default_value = (1, .45, .3)
    s['Subsurface Scale'].default_value = .06
    s['Coat Weight'].default_value = coat
    s['Coat Roughness'].default_value = .2
    s['Sheen Weight'].default_value = sheen
    s['Transmission Weight'].default_value = trans
    s['Specular IOR Level'].default_value = .3 if matte else .5
    if emit:
        s['Emission Color'].default_value = (*lin(col), 1)
        s['Emission Strength'].default_value = emit
    if vcol:
        a = nt.nodes.new('ShaderNodeAttribute')
        a.attribute_name = 'Col'
        nt.links.new(a.outputs['Color'], s['Base Color'])
    if image:
        t, deep, glow = picture(nt, image)
        if glow:
            nt.links.new(glow, s['Emission Color'])
            s['Emission Strength'].default_value = GLOW
        if deep:                                          # wet, and bulging a little, where the eyes are
            nt.links.new(deep, s['Coat Weight'])
            s['Coat Roughness'].default_value, s['Coat IOR'].default_value = .12, 1.35
            sk = nt.nodes.new('ShaderNodeMath')
            sk.operation = 'MULTIPLY_ADD'
            nt.links.new(deep, sk.inputs[0])
            sk.inputs[1].default_value, sk.inputs[2].default_value = -sss, sss
            nt.links.new(sk.outputs[0], s['Subsurface Weight'])
        mx = nt.nodes.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        ins = [i for i in mx.inputs if i.type == 'RGBA']
        ins[0].default_value = (*lin(col), 1)
        nt.links.new(t.outputs['Alpha'], mx.inputs[0])
        nt.links.new(t.outputs['Color'], ins[1])
        nt.links.new(next(o for o in mx.outputs if o.type == 'RGBA'), s['Base Color'])
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = 90
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        bp.inputs['Distance'].default_value = .01
        nt.links.new(n.outputs[0], bp.inputs['Height'])
        nt.links.new(bp.outputs[0], s['Normal'])
    _mats[key] = m
    return m


GROOVES = 1         # web.py lowers this: its meshes are not subdivided, so furrows look sharper
GLOW = 3.2          # how brightly red eyes shine
DEPTH = .036        # how far the iris lies under the surface of the eye


def picture(nt, path):
    """An image on the 'UV' map. If a `_deep.png` lies beside it, the picture is seen through that much clear
    eye, so an iris slides under its lids as the head turns. Returns the texture node, and
    the sockets of the depth and of the light it gives off (`_glow.png`), if any."""
    def tex(p):
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(p)
        t.image.pack()
        t.extension = 'CLIP'
        return t

    def vec(op, a, b, out=0):
        n = nt.nodes.new('ShaderNodeVectorMath')
        n.operation = op
        nt.links.new(a, n.inputs[0])
        nt.links.new(b, n.inputs[3] if op == 'SCALE' else n.inputs[1])
        return n.outputs[out]
    t = tex(path)
    if not os.path.exists(path[:-4] + '_deep.png'):
        return t, None, None
    slide = nt.nodes.get('slide')
    if not slide:                                         # which way, and how far, a deeper layer moves
        geo, tan = nt.nodes.new('ShaderNodeNewGeometry'), nt.nodes.new('ShaderNodeTangent')
        tan.direction_type, tan.uv_map = 'UV_MAP', 'UV'
        up = vec('CROSS_PRODUCT', geo.outputs['Normal'], tan.outputs[0])
        lim = nt.nodes.new('ShaderNodeMath')
        lim.operation = 'MAXIMUM'
        lim.inputs[1].default_value = .4
        nt.links.new(vec('DOT_PRODUCT', geo.outputs['Incoming'], geo.outputs['Normal'], 1), lim.inputs[0])
        k = nt.nodes.new('ShaderNodeMath')
        k.operation = 'DIVIDE'
        k.inputs[0].default_value = -DEPTH / 1.6
        nt.links.new(lim.outputs[0], k.inputs[1])
        xy = nt.nodes.new('ShaderNodeCombineXYZ')
        nt.links.new(vec('DOT_PRODUCT', geo.outputs['Incoming'], tan.outputs[0], 1), xy.inputs[0])
        nt.links.new(vec('DOT_PRODUCT', geo.outputs['Incoming'], up, 1), xy.inputs[1])
        slide = vec('SCALE', xy.outputs[0], k.outputs[0]).node
        slide.name = 'slide'
    uv = nt.nodes.new('ShaderNodeUVMap')
    uv.uv_map = 'UV'
    d = tex(path[:-4] + '_deep.png')
    d.image.colorspace_settings.name = 'Non-Color'
    nt.links.new(uv.outputs[0], d.inputs[0])
    seen = vec('ADD', uv.outputs[0], vec('SCALE', slide.outputs[0], d.outputs[0]))
    nt.links.new(seen, t.inputs[0])
    if not os.path.exists(path[:-4] + '_glow.png'):
        return t, d.outputs[0], None
    g = tex(path[:-4] + '_glow.png')
    nt.links.new(seen, g.inputs[0])
    return t, d.outputs[0], g.outputs[0]


class Kit:
    """Collects a character's objects under one empty so it can be moved as a whole."""

    def __init__(self, name):
        self.root = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.name = name
        self.bone = None         # what the next parts are fixed to; None lets rig.py decide
        self.parts, self.arms, self.pivots = [], {}, {}

    def mesh(self, verts, faces, m, name='part', sub=1, solid=0, smooth=True, cols=None, parent=True):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(map(float, v)) for v in verts], [], faces)
        me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons))
        me.materials.append(m)
        if cols is not None:
            at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
            at.data.foreach_set('color', np.c_[np.array(cols), np.ones(len(cols))].ravel())
        ob = bpy.data.objects.new(f'{self.name}.{name}', me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = self.root
        self.parts.append((ob, name, self.bone))
        if solid:
            s = ob.modifiers.new('solid', 'SOLIDIFY')
            s.thickness = solid
        if sub:
            s = ob.modifiers.new('sub', 'SUBSURF')
            s.levels = s.render_levels = sub
        me.update()
        return ob

    def fuse(self, obs, voxel, smooth):
        """Melts overlapping closed meshes into one smooth body."""
        first = obs[0]
        v, f = [], []
        for o in obs:
            b = len(v)
            v += [tuple(p.co) for p in o.data.vertices]
            f += [tuple(b + i for i in p.vertices) for p in o.data.polygons]
        m = first.data.materials[0]
        self.parts = [p for p in self.parts if p[0] not in obs]
        for o in obs:
            bpy.data.objects.remove(o)
        ob = self.mesh(v, f, m, 'body', 0)
        r = ob.modifiers.new('fuse', 'REMESH')
        r.mode, r.voxel_size, r.use_smooth_shade = 'VOXEL', voxel, True
        s = ob.modifiers.new('smooth', 'SMOOTH')
        s.factor, s.iterations = .5, smooth
        return ob

    def lathe(self, prof, m, seg=64, mod=None, a0=0, a1=360, c=(0, 0), name='lathe', solid=0, sub=1, power=2):
        """prof: rows of (z, rx, ry). mod(phi, t) -> (radius factor, dz). phi 0 is the front."""
        full = a1 - a0 >= 360
        n = seg if full else seg + 1
        v, f = [], []
        for i, (z, rx, ry) in enumerate(prof):
            t = i / (len(prof) - 1)
            for j in range(n):
                p = math.radians(a0 + (a1 - a0) * j / seg)
                k, dz = mod(p, t) if mod else (1, 0)
                v.append((c[0] + rx * k * math.sin(p), c[1] - ry * k * math.cos(p), z + dz))
        for i in range(len(prof) - 1):
            for j in range(seg):
                a, b = i * n + j, i * n + (j + 1) % n
                f.append((a, b, b + n, a + n))
        return self.mesh(v, f, m, name, sub, solid)

    def ball(self, c, r, m, rot=None, name='ball', seg=24, fn=None, sub=1):
        r = np.array([r] * 3 if np.isscalar(r) else r, float)
        R = np.array(rot) if rot is not None else np.eye(3)
        v, f = [(0, 0, 1)], []
        rings = seg // 2
        for i in range(1, rings):
            th = math.pi * i / rings
            v += [(math.sin(th) * math.sin(2 * math.pi * j / seg), -math.sin(th) * math.cos(2 * math.pi * j / seg), math.cos(th)) for j in range(seg)]
        v.append((0, 0, -1))
        for j in range(seg):
            k = (j + 1) % seg
            f.append((0, 1 + j, 1 + k))
            for i in range(rings - 2):
                a = 1 + i * seg
                f.append((a + j, a + seg + j, a + seg + k, a + k))
            a = 1 + (rings - 2) * seg
            f.append((a + j, len(v) - 1, a + k))
        v = np.array(v) * r
        if fn:
            v = np.array([fn(p) for p in v])
        return self.mesh(v @ R.T + np.array(c), f, m, name, sub)

    def sweep(self, pts, w, m, th=None, normal=None, n=24, ring=10, cols=None, groove=0, name='sweep', sub=1, tip=False, flat=1):
        """Sweeps an ellipse along a smooth path. w/th: numbers or functions of t (half sizes).

        cols: colour from (t, corner, point). groove: how deep the furrows between corners are."""
        P = spline(pts, n)
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        v, f, cc = [], [], []
        prev = None
        for i in range(n):
            t = i / (n - 1)
            if normal is None:
                ref = prev if prev is not None else (np.array([0, -1, 0.]) if abs(T[i][1]) < .9 else np.array([1., 0, 0]))
            else:
                ref = normal(P[i], t)
            N = ref - T[i] * ref.dot(T[i])
            N /= np.linalg.norm(N) + 1e-9
            prev = N
            S = np.cross(T[i], N)
            a = w(t) if callable(w) else w
            b = a if th is None else (th(t) if callable(th) else th)
            for j in range(ring):
                q = 2 * math.pi * j / ring
                g = 1 - groove * GROOVES * (j % 2)
                v.append(P[i] + S * a * g * math.cos(q) + N * b * g * math.sin(q))
                if cols:
                    cc.append(cols(t, j, P[i]))
        for i in range(n - 1):
            for j in range(ring):
                a, b = i * ring + j, i * ring + (j + 1) % ring
                f.append((a, b, b + ring, a + ring))
        f.append(tuple(range(ring))[::-1])
        f.append(tuple(range((n - 1) * ring, n * ring)))
        return self.mesh(v, f, m, name, sub, cols=cc if cols else None)

    def torus(self, c, R, r, m, rot=None, seg=40, name='torus', ring=10):
        rot = np.array(rot) if rot is not None else np.eye(3)
        v, f = [], []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            for j in range(ring):
                b = 2 * math.pi * j / ring
                v.append(rot @ np.array([(R + r * math.cos(b)) * math.sin(a), r * math.sin(b), (R + r * math.cos(b)) * math.cos(a)]) + np.array(c))
        for i in range(seg):
            for j in range(ring):
                a, b = i * ring, (i + 1) % seg * ring
                k = (j + 1) % ring
                f.append((a + j, a + k, b + k, b + j))
        return self.mesh(v, f, m, name, 1)

    def box(self, c, s, m, rot=None, bevel=.02, name='box'):
        rot = np.array(rot) if rot is not None else np.eye(3)
        v = [rot @ (np.array([x, y, z]) * np.array(s) / 2) + np.array(c) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        ob = self.mesh(v, f, m, name, 0, smooth=False)
        b = ob.modifiers.new('bevel', 'BEVEL')
        b.width, b.segments = bevel, 3
        return ob

    def rod(self, a, b, r, m, name='rod', ring=16):
        return self.sweep([a, b], r, m, n=4, ring=ring, name=name, sub=0)

    def disc(self, c, r, d, m, rot=None, seg=48, name='disc', bevel=.01):
        """A cylinder facing -Y (d is its depth)."""
        rot = np.array(rot) if rot is not None else np.eye(3)
        v = [rot @ np.array([r * math.sin(2 * math.pi * j / seg), y, r * math.cos(2 * math.pi * j / seg)]) + np.array(c) for y in (-d / 2, d / 2) for j in range(seg)]
        f = [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))] + [(j, (j + 1) % seg, seg + (j + 1) % seg, seg + j) for j in range(seg)]
        ob = self.mesh(v, f, m, name, 0, smooth=False)
        b = ob.modifiers.new('bevel', 'BEVEL')
        b.width, b.segments = bevel, 3
        return ob


def spline(pts, n):
    """Catmull-Rom through pts, resampled at n even steps."""
    P = np.array(pts, float)
    if len(P) == 2:
        return P[0] + (P[1] - P[0]) * np.linspace(0, 1, n)[:, None]
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        for t in np.linspace(0, 1, 16, endpoint=False):
            a, b, c, d = Q[i - 1:i + 3]
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out = np.array(out + [P[-1]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))]
    u = np.linspace(0, s[-1], n)
    return np.c_[[np.interp(u, s, out[:, k]) for k in range(3)]].T


def rot(x=0, y=0, z=0):
    return np.array(Matrix.Rotation(math.radians(z), 3, 'Z') @ Matrix.Rotation(math.radians(y), 3, 'Y') @ Matrix.Rotation(math.radians(x), 3, 'X'))


def surf(phi, th, off=0):
    """Point on the hair surface: phi around from the front, th down from the crown (degrees)."""
    p, t = math.radians(phi), math.radians(th)
    return HC + (HR + off) * np.array([math.sin(t) * math.sin(p), -math.sin(t) * math.cos(p), math.cos(t)])


def outward(p, t):
    d = p - HC
    if d[2] < 0:
        d = d * np.array([1, 1, max(0, 1 + d[2] * 2.2)])
    return d / (np.linalg.norm(d) + 1e-9)
