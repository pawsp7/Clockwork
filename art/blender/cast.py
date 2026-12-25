"""The five members of the cast, modelled from the sprites and portraits in references/Art."""
import math
import os
import random
import numpy as np
import face
from kit import HC, HR, Kit, lin, mat, mix, outward, rot, spline, surf

SKIN = '#ffdfcb'
GOLD = '#f2c25c'

FACES = {
    'alice': dict(iris=('#0e5a70', '#27a3b8', '#9af0ee'), lash='#3a1c26', browcol='#d47f92', lip='#d2606c', mouth='o', brow=(.012, -.005)),
    'mitzi': dict(iris=('#363f6e', '#7485bb', '#d3e0f8'), lash='#241430', browcol='#7a4a98', lip='#c65a6e', mouth='open', brow=(0, .002), blusha=170),
    'victoria': dict(iris=('#363f6e', '#7485bb', '#d3e0f8'), lash='#1a080c', browcol='#6d1826', lip='#c01c28', mouth='lips', brow=(-.03, .012), lid=.13, tilt=.03, mole=True, blusha=80),
    'hestia': dict(iris=('#3c2c36', '#85505c', '#d8a4a6'), lash='#1c1a26', browcol='#b9b4cc', lip='#e0904e', mouth='smile', brow=(.014, -.012), lid=.24, tilt=.005, blusha=70),
    'charon': dict(iris=('#0f4a26', '#2f9448', '#a8ec90'), lash='#2a1810', browcol='#6d4322', lip='#b3543e', mouth='smile', brow=(.004, .012), freckles=True),
}

# after the Caldera, and after the ruins
FACES['alice_short'] = {**FACES['alice'], 'mouth': 'firm', 'lid': .14, 'brow': (-.034, .012), 'soot': True, 'blusha': 90}
FACES['alice_patch'] = {**FACES['alice'], 'mouth': 'firm', 'lid': .30, 'tilt': .03, 'brow': (-.052, .020), 'patch': (1,), 'blusha': 45, 'lip': '#b8586a'}


def body(k, fc, tmp):
    skin = mat(SKIN, .48, sss=.25)
    path = os.path.join(tmp, k.name + '_face.png')
    face.paint(fc, path)

    def shape(p):
        x, y, z = p
        if z < 0:
            t = min(1, -z / .7)
            z *= 1 - .11 * t ** 1.5                     # a short face, widest at the cheeks, with a small soft chin
            x *= 1 + .085 * math.sin(math.pi * min(1, t / .92)) - .05 * t ** 4
            y *= 1 - .10 * t ** 2
            y -= .035 * t ** 2
            if y < 0:
                y -= .02 * math.exp(-((abs(x) - .36) / .17) ** 2 - ((t - .52) / .24) ** 2)
                z -= .018 * math.exp(-(x / .13) ** 2) * t ** 6
        if y < 0:                                     # flatter face, soft cheeks, a button nose
            y *= .97
            y -= .045 * math.exp(-((x / .045) ** 2 + ((z + .285) / .045) ** 2))
        return np.array([x, y, z])

    head = k.ball(HC, (.735, .70, .70), mat(SKIN, .48, sss=.25, image=path), fn=shape, seg=96, name='head')
    me = head.data
    uv = me.uv_layers.new(name='UV')
    for lp in me.loops:
        q = me.vertices[lp.vertex_index].co
        uv.data[lp.index].uv = ((q.x - HC[0]) / 1.6 + .5, (q.z - HC[2]) / 1.6 + .5)
    for s in (-1, 1):
        k.ball(HC + np.array([s * .71, .04, -.13]), (.06, .1, .13), skin, name='ear')
    k.lathe([(1.25, .16, .14), (1.4, .115, .11), (1.62, .12, .12)], skin, 24, name='neck')
    k.lathe([(.75, .27, .21), (.95, .225, .175), (1.15, .255, .19), (1.28, .27, .18), (1.36, .2, .15), (1.41, .1, .1)], skin, 32, name='torso')
    return skin


def legs(k, skin, shoe, sock=None, sock_top=.3):
    for s in (-1, 1):
        x = s * .145
        k.sweep([(x, .02, .8), (x * 1.02, 0, .45), (x * 1.05, .02, .1)], lambda t: .118 - .035 * t, skin, name='leg', ring=16)
        if sock:
            k.lathe([(.06, .094, .094), (.2, .093, .093), (sock_top, .108, .106), (sock_top + .02, .1, .1)], sock, 24, c=(x * 1.04, .01), name='sock')
        k.ball((x * 1.08, -.05, .075), (.112, .17, .085), shoe, name='shoe')
        k.lathe([(.05, .1, .1), (.13, .103, .103), (.15, .09, .09)], shoe, 24, c=(x * 1.05, .02), name='cuff')


def arm(k, s, elbow, hand, skin, sleeve=None, cover=1, w0=.085, flare=1.0, curl=0):
    sh = np.array([s * .27, 0, 1.27])
    e, h = np.array(elbow, float), np.array(hand, float)
    k.arms[s] = (sh, e, h)
    k.bone = ('arm', s)
    P = spline([sh, e, h], 24)
    k.sweep(P, lambda t: .078 - .022 * t, skin, name='arm', ring=14)
    d = (P[-1] - P[-4])
    d /= np.linalg.norm(d)
    k.ball(h + d * .035, (.078, .078, .078), skin, name='hand')
    k.ball(h + d * .02 + np.array([-s * .055, -.045, .03]), (.03, .03, .045), skin, name='thumb')
    if sleeve:
        n = max(4, int(24 * cover))
        k.sweep(P[:n], lambda t: w0 + .02 + (flare - 1) * .09 * t ** 1.5, sleeve, name='sleeve', ring=20)
        k.ball(sh, .107, sleeve, name='shoulder')
    k.bone = None
    return P[n - 1] if sleeve else P[-1], d


# ---------------------------------------------------------------- hair

class Hair:
    def __init__(self, k, base, dark, light, tip=None, seed=1):
        self.k, self.c = k, (base, dark, light, tip or light)
        self.m = mat(base, .60, vcol=True)
        self.r = random.Random(seed)
        self.cap_m = mat(mix(base, dark, .6), .5)

    def cols(self, shade=0):
        b, d, l, tip = (np.array(lin(c)) for c in self.c)
        b = b * (1 - max(0, -shade)) + d * max(0, -shade)
        b = b * (1 - max(0, shade)) + l * max(0, shade)

        thread = [self.r.uniform(.80, 1.08) for _ in range(20)]
        at, turn = self.r.uniform(-4, 4), self.r.uniform(.30, .42)

        def f(t, j=0, p=None):
            v = d * (1 - min(1, t / .18)) + b * min(1, t / .18) if t < .18 else b
            u = max(0, (t - .5) / .5) ** 1.4
            v = v * (1 - u) + tip * u
            # a painted band of light around the crown, and one on whatever hangs clear of the head
            o = p - HC if p is not None else np.array([0, 0, -1.])
            r = np.linalg.norm(o)
            glint = .85 * math.exp(-((math.degrees(math.acos(o[2] / r)) - 41 - at - 3 * (j % 2)) / 6.5) ** 2) if o[2] > 0 and r < 1.1 else 0
            glint = max(glint, .42 * math.exp(-((t - turn - .02 * (j % 2)) / .06) ** 2) if o[2] < .1 or r >= 1.1 else 0)
            hi = l + (1 - l) * .22
            return np.clip((v * (1 - glint) + hi * glint) * thread[j % 20], 0, 1)
        return f

    def lock(self, pts, w=.13, th=.045, blunt=.35, root=.35, shade=None, normal=outward, n=30, ring=16):
        """blunt: 1 keeps the end wide, 0 tapers to a point from halfway."""
        w, th = w * 1.14, th * 1.65
        s = self.r.uniform(-.45, .45) if shade is None else shade
        start = .45 + .47 * blunt

        def width(t):
            a = root + (1 - root) * min(1, t / .3) ** .8
            if t > start:
                u = (t - start) / (1 - start)
                a *= max(.04, (1 - u ** 1.7))
            return w * a
        self.k.sweep(pts, width, self.m, th=lambda t: max(.006, th * min(1, width(t) / w * 1.2)), normal=normal, n=n, ring=ring,
                     cols=self.cols(s), name='hair', groove=.11)

    def cap(self, front=62, side=66, low=120):
        v, f, idx = [], [], {}
        S, R = 72, 36
        for i in range(R + 1):
            for j in range(S):
                th, ph = 180 * i / R, 360 * j / S - 180
                idx[i, j] = len(v)
                v.append(surf(ph, max(th, .01), -.025))
        for i in range(R):
            for j in range(S):
                th, ph = 180 * (i + .5) / R, abs(360 * (j + .5) / S - 180)
                if th > low or (ph < side and th > front):
                    continue
                f.append((idx[i, j], idx[i + 1, j], idx[i + 1, (j + 1) % S], idx[i, (j + 1) % S]))
        self.k.mesh(v, f, self.cap_m, 'cap', 1)

    def fringe(self, n=11, span=62, end=80, arch=5, w=.12, blunt=.75, jitter=2.5, part=0):
        for i in range(n):
            u = -1 + 2 * i / (n - 1)
            ph = u * span
            e = end + arch * u * u + self.r.uniform(-jitter, jitter)
            off = .012 + .018 * (i % 2)
            self.lock([surf(ph * .9 + part, 10, off), surf(ph * .95, 35, off + .012), surf(ph, 60, off + .012), surf(ph * 1.0, e, off - .035)],
                      w=w, blunt=blunt, th=.04)

    def shell(self, a, b, n, z_end, w=.15, flare=.1, wave=0, blunt=.4, th=.05, waves=2.5, tuck=0, start=10, under=1, lift=0, shade=None):
        """Locks from the crown over the head, then hanging to z_end. Angles around the head."""
        if under and n > 5:                               # a second, darker layer beneath gives the hair its body
            self.shell(a + 3, b - 3, n - 3, (lambda ph: (z_end(ph) if callable(z_end) else z_end) + .07), w * 1.1, flare - .10, wave, blunt, th, waves, tuck, 40, under=0, lift=-.055, shade=-.5)
        for i in range(n):
            ph = a + (b - a) * (i / (n - 1) if n > 1 else 0) + self.r.uniform(-1.5, 1.5)
            off = lift + .03 * (i % 2)
            pts = [surf(ph, t, off + .01) for t in ((start, 35, 62, 88) if start < 35 else (start, 62, 88))]
            base = surf(ph, 92, off + .01)
            d = np.array([math.sin(math.radians(ph)), -math.cos(math.radians(ph)), 0])
            side = np.array([d[1], -d[0], 0])
            z1 = z_end(ph) if callable(z_end) else z_end
            z1 += self.r.uniform(-.05, .05)
            phase = self.r.uniform(0, 1.2) + i * .3
            m = 9 if wave else 4
            for q in range(1, m + 1):
                t = q / m
                z = base[2] + (z1 - base[2]) * t
                o = flare * t - tuck * math.sin(min(1, t * 1.6) * math.pi / 2) + .035 * math.sin(math.pi * t)
                sw = wave * math.sin(t * waves * 2 * math.pi + phase) * min(1, t * 3)
                p = base + d * (o + sw * .5) + side * sw
                p[2] = z
                pts.append(p)
            self.lock(pts, w=w, blunt=blunt, th=th, n=44 if wave else 30, shade=shade)

    def tail(self, path, n=8, r=.13, w=.11, wave=.05, waves=3, th=.06):
        """A full, wavy tail: locks bundled around a centre path."""
        C = spline(path, 14)
        for i in range(n + 1):
            a = 2 * math.pi * i / n
            rr = 0 if i == n else r
            ph = self.r.uniform(0, .9)
            pts = []
            for q, p in enumerate(C):
                t = q / 13
                puff = (.35 + .9 * math.sin(math.pi * min(1, t * .9 + .08)) ** .7)
                s = wave * math.sin(t * waves * 2 * math.pi + ph)
                pts.append(p + np.array([math.cos(a) * rr * puff + s, math.sin(a) * rr * puff * .8, 0]))
            end = pts[-1] + np.array([math.cos(a) * .06, math.sin(a) * .04, -.08 - .07 * self.r.random()])
            nrm = np.array([math.cos(a), math.sin(a) if i < n else -1, 0])
            self.lock(pts + [end], w=w, th=th, blunt=.25, n=48, normal=lambda p, t, v=nrm: v)

    def ringlet(self, path, turns=5, r=.065, w=.085):
        C = spline(path, 90)
        pts = [p + (.35 + .65 * min(1, 4 * t)) * r * np.array([math.cos(turns * 2 * math.pi * t), math.sin(turns * 2 * math.pi * t), 0])
               for t, p in ((i / 89, p) for i, p in enumerate(C))]
        self.k.sweep(pts, lambda t: w * (min(1, .5 + 3 * t) if t < .75 else max(.05, 1 - ((t - .75) / .25) ** 1.8 * .95)), self.m, n=110, ring=16, groove=.06,
                     cols=self.cols(.1), name='ringlet')


# ---------------------------------------------------------------- trimmings

def band_pt(a, tilt=-12, off=.05):
    p = np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]) * (HR[0] + off)
    return HC + rot(x=-tilt) @ p + np.array([0, 0, 0])


def headband(k, m, ruffle=None, span=78, tilt=12, h=.15, waves=17, off=.105):
    pts = [band_pt(a, tilt, off) for a in np.linspace(-span, span, 25)]
    k.sweep(pts, .055, m, th=.022, normal=outward, n=50, name='band')
    if ruffle:
        v, f, n, rows = [], [], 240, 5
        for i in range(n + 1):
            a = -span + 2 * span * i / n
            fade = min(1, (span - abs(a)) / 14) ** .5
            for j in range(rows):
                t = j / (rows - 1)
                scal = 1 + .22 * abs(math.sin(math.pi * waves * i / n)) if t > .9 else 1
                p = np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]) * (HR[0] + off + .01 + h * t * scal * fade)
                p[1] = .038 * t * math.sin(2 * math.pi * waves * i / n) - .03 * t
                v.append(HC + rot(x=-tilt) @ p)
        for i in range(n):
            for j in range(rows - 1):
                a = i * rows + j
                f.append((a, a + rows, a + rows + 1, a + 1))
        k.mesh(v, f, ruffle, 'ruffle', 1, solid=.012)


def bow(k, c, s, m, R=None, tails=True, knot=None):
    R = np.eye(3) if R is None else R
    c = np.array(c)
    T = lambda *p: c + R @ (np.array(p) * s)
    nrm = lambda p, t: R @ np.array([0, 0, 1.])
    for q in (-1, 1):
        loop = [T(0, 0, 0), T(q * .45, -.12, .34), T(q * .95, -.05, .38), T(q * 1.05, 0, 0), T(q * .95, .05, -.36), T(q * .45, .06, -.3), T(0, 0, 0)]
        # a puffy, pinched loop
        v = lambda p, sx=q: p
        k.ball(T(q * .56, 0, 0), np.array([.56, .2, .40]) * s, m, rot=R, name='bow', fn=lambda p, sx=q, s=s: np.array(
            [p[0], p[1], p[2] * (.42 + .62 * (sx * p[0] / (.56 * s) + 1) / 2 * 1.35)]))
        if tails:
            k.sweep([T(q * .05, 0, -.05), T(q * .32, -.06, -.7), T(q * .42, .04, -1.4)], lambda t: s * (.1 + .13 * t), m, th=.012,
                    normal=lambda p, t: R @ np.array([0, -1., 0]), name='ribbon')
    k.ball(T(0, -.08, 0), np.array([.17, .19, .2]) * s, knot or m, rot=R, name='knot')


def rose(k, c, s, m, R=None):
    R = np.eye(3) if R is None else R
    c = np.array(c)
    k.ball(c + R @ np.array([0, -.35 * s, 0]), .3 * s, m, name='rose')
    for n, r, tilt, y in ((3, .22, 14, -.36), (5, .42, 38, -.2), (6, .62, 60, -.03)):
        for i in range(n):
            a = 360 * i / n + n * 17
            Q = R @ rot(y=a) @ rot(x=tilt)
            k.ball(c + R @ rot(y=a) @ np.array([0, y * s, r * s]), np.array([.40, .09, .40]) * s, m, rot=Q, name='petal',
                   fn=lambda p, s=s: p + np.array([0, -1.1 * (p[0] ** 2) / s, 0]), seg=16)


def heart(k, c, s, m):
    for q in (-1, 1):
        k.sweep([(c[0] + q * .42 * s, c[1], c[2] + .28 * s), (c[0] + q * .3 * s, c[1], c[2] - .15 * s), (c[0], c[1], c[2] - .7 * s)],
                lambda t: s * (.46 - .4 * t), m, th=.3 * s, name='heart', n=12)
        k.ball((c[0] + q * .4 * s, c[1], c[2] + .3 * s), (.45 * s, .3 * s, .42 * s), m, name='heart')


def cross(k, c, s, m, R=None, d=.16):
    R = np.eye(3) if R is None else R
    c = np.array(c)
    k.box(c, (.2 * s, d * s, 1.5 * s), m, R, .03 * s, 'cross')
    k.box(c + R @ np.array([0, 0, .28 * s]), (.95 * s, d * s, .2 * s), m, R, .03 * s, 'cross')


def star(k, c, s, m):
    for a in (0, 90):
        k.ball(c, (s, s * .3, s * .28), m, rot=rot(y=a), name='star', seg=16)


def button(k, x, y, z, m, r=.034):
    k.ball((x, y, z), (r, .017, r), m, name='button', seg=16)


def fur(k, ringpts, m, r=.075, n=260, seed=3):
    """Tufts scattered around a closed path."""
    rnd = random.Random(seed)
    P = spline(ringpts + [ringpts[0]], 80)
    k.sweep(P, r * .8, m, n=80, name='furcore')
    for _ in range(n):
        p = P[rnd.randrange(79)]
        d = np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)])
        d /= np.linalg.norm(d)
        a = p + d * r * .45
        k.sweep([a, a + d * r * .5 + np.array([0, 0, -.008]), a + d * r * .85 + np.array([0, 0, -.03])], lambda t: .019 * (1 - t) + .003, m, n=5, ring=6, name='tuft', sub=1)


def pleats(n, depth, rag=0, seed=0):
    def f(p, t):
        w = math.cos(n * p + .4)
        return 1 + depth * t * w, (rag * w * t if t > .95 else 0)
    return f


def skirt(k, m, z0=.98, z1=.5, r0=.235, r1=.47, n=18, depth=.055, rag=.02):
    rows = 9
    prof = [(z0 + (z1 - z0) * i / (rows - 1), r0 + (r1 - r0) * math.sin(i / (rows - 1) * math.pi / 2) ** .8 + .01, (r0 + (r1 - r0) * math.sin(i / (rows - 1) * math.pi / 2) ** .8) * .88) for i in range(rows)]
    k.lathe(prof, m, 144, pleats(n, depth, rag), name='skirt', solid=.014)


def capelet(k, m, z1=.98, r1=.50, waves=11, depth=.05, trim=None):
    prof = [(1.43, .13, .125), (1.39, .23, .185), (1.30, .355, .245), (1.17, .43, .29), (1.06, r1 - .03, .335), (z1, r1, .355)]
    f = lambda p, t: (1 + depth * max(0, t - .3) * math.cos(waves * p), 0)
    k.lathe(prof, m, 128, f, name='capelet', solid=.018)
    if trim:
        k.lathe([(z1 + .035, r1 + .004, .363), (z1 + .012, r1 + .012, .371)], trim, 128, lambda p, t: (1 + depth * .68 * math.cos(waves * p), 0), name='trim', solid=.01)


def collar(k, m, r=.27, z=1.42, drop=.11, gap=16, seg=48):
    k.lathe([(z + .035, .125, .12), (z + .01, .16, .15), (z - .04, r * .84, r * .70), (z - drop, r, r * .86)], m, seg, a0=gap, a1=360 - gap, name='collar', solid=.02)


def watch(k, c, r, R=None):
    R = np.eye(3) if R is None else R
    c = np.array(c)
    g, w, d = mat(GOLD, .22, 1), mat('#fff6df', .35, coat=.6), mat('#2b1d22', .4)
    k.disc(c, r, r * .34, g, R, name='case', bevel=.12 * r)
    k.torus(c + R @ np.array([0, -r * .17, 0]), r * .92, r * .1, g, R)
    k.disc(c + R @ np.array([0, -r * .17, 0]), r * .84, r * .06, w, R, name='dial', bevel=.002)
    y = -r * .215
    for i in range(12):
        big = i % 3 == 0
        k.box(c + R @ rot(y=30 * i) @ np.array([0, y, r * .68]), (r * (.09 if big else .05), r * .03, r * (.2 if big else .12)), d, R @ rot(y=30 * i), .001, 'tick')
    item = k.bone
    for a, l, w2 in ((-52, .42, .1), (62, .58, .07)):
        k.bone = 'clock.h' if l < .5 else 'clock.m'
        k.pivots[k.bone] = (c, item)
        k.box(c + R @ rot(y=a) @ np.array([0, y - .02 * r, r * l / 2]), (r * w2, r * .03, r * l), d, R @ rot(y=a), .001, 'hand')
    k.bone = item
    k.ball(c + R @ np.array([0, y - .03 * r, 0]), r * .07, g, name='pin')
    k.rod(c + R @ np.array([0, 0, r * .95]), c + R @ np.array([0, 0, r * 1.22]), r * .13, g)
    k.torus(c + R @ np.array([0, 0, r * 1.42]), r * .2, r * .05, g, R)


def chain(k, pts, m, step=.035, r=.013):
    P = np.array(pts)
    L = np.linalg.norm(np.diff(spline(pts, 60), axis=0), axis=1).sum()
    Q = spline(pts, max(3, int(L / step)))
    for i in range(len(Q)):
        d = Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]
        a = math.degrees(math.atan2(d[0], d[2]))
        k.torus(Q[i], r, r * .3, m, rot(y=a) @ np.diag([.75, 1, 1.35]) @ rot(z=90 * (i % 2) * .7), seg=10, ring=5, name='link')


# ---------------------------------------------------------------- the cast

def eyepatch(k, m, thread):
    """Black cloth over her left eye, on two straps that run up under the hair. It follows the face beneath."""
    from mathutils.bvhtree import BVHTree
    me = next(o for o, n, _ in k.parts if n == 'head').data
    tree = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices for p in me.polygons])

    def on(x, z, off):
        hit = tree.ray_cast((x + HC[0], -3, z + HC[2]), (0, 1, 0))[0]
        return np.array(hit) + np.array([.25 * off * x, -off, 0]) if hit else None
    cx, cz, v, f, R, S = .285, -.135, [], [], 9, 48

    def rim(r, a):
        x, z = math.cos(a), math.sin(a)
        return cx + r * .205 * x * (1 - .16 * max(0, -z)), cz + r * (.165 if z > 0 else .215) * (abs(z) ** .82) * (1 if z > 0 else -1)
    for i in range(R + 1):
        r = i / R
        for j in range(S):
            v.append(on(*rim(r, 2 * math.pi * j / S), .016 + .040 * math.sqrt(max(0, 1 - r * r))))
    for i in range(R):
        for j in range(S):
            a, b = i * S + j, i * S + (j + 1) % S
            f.append((a, a + S, b + S, b))
    k.mesh(v, f, m, 'patch', 1, solid=.012)
    k.sweep([on(*rim(.97, 2 * math.pi * j / S), .020) for j in range(S + 1)], .009, m, n=96, ring=8, name='patch')
    for j in range(26):                                                 # Mitzi's stitches
        a = 2 * math.pi * j / 26
        k.sweep([on(*rim(.84, a), .044), on(*rim(.84, a + .11), .044)], .0042, thread, n=4, ring=6, name='patch')
    for path in (((.13, -.02), (-.10, .10), (-.34, .235), (-.56, .36)), ((.46, -.03), (.56, .02), (.66, .10))):
        P = [p for p in (on(x, z, .010) for x, z in path) if p is not None]
        k.sweep(P, .021, m, th=.007, normal=lambda p, t: p - HC, n=24, name='patch')


def alice_short(tmp):
    return alice(tmp, 1)


def alice_patch(tmp):
    return alice(tmp, 2)


def alice(tmp, later=0):
    """later: 1 once she has cut her singed hair off with a knife, 2 once the ruins have taken her left eye."""
    k = Kit(('alice', 'alice_short', 'alice_patch')[later])
    skin = body(k, FACES[k.name], tmp)
    white = mat(('#f8f3f1', '#e9dfda', '#cfc5c8')[later], .7, sheen=.3)
    pink = mat(('#f2a9b8', '#e39dad', '#b97a8c')[later], .7, sheen=.3, bump=.1)
    gold = mat(GOLD, .22, 1)
    legs(k, skin, mat('#f6f0ee', .3, coat=.5), white, .27)
    skirt(k, pink)
    skirt(k, white, z0=.9, z1=.465, r0=.20, r1=.425, n=18, depth=.05, rag=.01)
    k.lathe([(1.02, .238, .188), (.965, .256, .205)], mat('#e08ea2', .5), 48, name='belt', solid=.012)
    # she used to dangle the watch and wonder at it; in the end she holds it out like a weapon
    o = np.array(((0, 0, 0), (-.02, .02, -.10), (.10, -.12, .05))[later])
    arm(k, -1, (-.45, -.08, 1.02) + o * .4, (-.52, -.36, 1.17) + o, skin, white, .55, flare=1.5)
    left = ((.53, -.10, .79), (.36, -.40, 1.10), (.40, -.17, .93))[later]
    arm(k, 1, ((.44, .02, 1.0), (.46, -.08, .98), (.52, .06, 1.04))[later], left, skin, white, .5, flare=1.5)
    capelet(k, white, trim=mat(('#f2b9c4', '#d99aa6', '#7c4a5c')[later], .6))
    collar(k, white, .25, z=1.45)
    for z, y in ((1.24, -.292), (1.12, -.345))[:2 if later < 2 else 1]:         # one button lost to the needles
        button(k, 0, y, z, gold)
    bow(k, (0, -.2, 1.40), .10, mat(('#e08ea2', '#c97a8e', '#4a2a38')[later], .5), rot(x=-15), knot=gold)
    # the pocket watch, held up on its chain
    k.bone = 'item.R'
    watch(k, o + (-.55, -.47, .93), .135, rot(z=-6))
    chain(k, [o + p for p in ((-.55, -.47, 1.12), (-.55, -.45, 1.20), (-.48, -.42, 1.24))], gold)
    k.bone = ('span', 'item.R', 'spine', -.49 + o[0], -.22)
    chain(k, [o + (-.49, -.42, 1.12), o * .5 + (-.36, -.44, .92), (-.22, -.30, .97)], gold)
    k.bone = None
    if later:
        h = Hair(k, '#f59db0' if later == 1 else '#e78fa6', '#c8607c' if later == 1 else '#a94a68', '#ffc6cf', '#8d4a55' if later == 1 else '#f3b2bf', 4)
        h.cap()
        # sawn off at the jaw: blunt, and never quite even
        saw = random.Random(9)
        ends = lambda ph: 1.60 + .07 * math.sin(math.radians(ph * 5)) + saw.uniform(-.06, .06) - (.10 if ph > 180 else 0)
        h.shell(64, 296, 21, ends, w=.165, flare=.07, blunt=.85)
        h.fringe(13, 60, 80, 8, w=.105, blunt=.7, jitter=5 if later == 1 else 4)
        for s in (-1, 1):
            h.shell(min(s * 60, s * 72), max(s * 60, s * 72), 2, 1.66 + .05 * s, w=.10, flare=.01, blunt=.75)
        if later == 1:                                                  # what she cut off is still in her hand
            k.bone = 'item.L'
            for i in range(5):
                a = 2 * math.pi * i / 5
                d = np.array([math.cos(a), math.sin(a), 0]) * .035
                h.lock([left + d * .4 + (0, -.02, .13), left + d * .5 + (0, -.02, 0), left + d * 1.6 + (.03, -.03, -.17), left + d * 1.2 + (.05 + .02 * i, -.02, -.36 - .03 * i)], w=.050, th=.026, blunt=.2, normal=lambda p, t, d=d: d + (0, -.01, 0))
            k.bone = None
            headband(k, white, mat('#e6dcda', .75, sheen=.3), tilt=17)
            bow(k, surf(-82, 66, .13), .17, white, rot(z=-28, y=-12))  # the other one burned
        else:
            eyepatch(k, mat('#17141a', .75, sheen=.4, bump=.2), mat('#6d5a86', .7))
        return k
    h = Hair(k, '#f59db0', '#c8607c', '#ffc6cf', '#ffe3e2', 4)
    h.cap()
    h.shell(75, 285, 17, 1.0, w=.17, flare=-.12, blunt=.5)
    h.fringe(15, 60, 80, 6, w=.095, blunt=.95, jitter=2)
    h.shell(66, 80, 2, 1.45, w=.09, flare=-.02, blunt=.2)
    h.shell(-80, -66, 2, 1.45, w=.09, flare=-.02, blunt=.2)
    for s in (-1, 1):
        h.tail([(s * .78, .12, 2.40), (s * 1.06, .12, 2.28), (s * 1.12, .10, 1.85), (s * 1.02, .08, 1.45), (s * 1.10, .08, 1.0), (s * 1.16, .06, .68)], n=10, r=.215, w=.155, wave=.055)
        bow(k, surf(s * 82, 66, .13), .17, white, rot(z=s * 28, y=s * 12))
    headband(k, white, mat('#ffffff', .75, sheen=.3))
    return k


def mitzi(tmp):
    k = Kit('mitzi')
    skin = body(k, FACES['mitzi'], tmp)
    grey, lav, fw = mat('#9795a8', .85, sheen=.6, bump=.35), mat('#a795cc', .7, sheen=.3, bump=.1), mat('#f7f3f4', .9, sheen=.8)
    black, purple, gold = mat('#1d1a22', .55, sheen=.2), mat('#7a35b8', .12, coat=1), mat(GOLD, .22, 1)
    legs(k, skin, mat('#f1edf0', .3, coat=.5), mat('#2a2532', .7), .36)
    skirt(k, lav)
    k.lathe([(1.42, .15, .14), (1.37, .25, .18), (1.24, .31, .225), (1.05, .30, .235), (.92, .355, .295), (.86, .40, .345)], grey, 64, name='coat', solid=.02)
    fur(k, [(.40 * math.sin(a), -.345 * math.cos(a), .865) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], fw, .046, 520)
    e1, _ = arm(k, -1, (-.47, -.10, 1.05), (-.66, -.36, .98), skin, grey, .76, flare=1.35)
    e2, _ = arm(k, 1, (.46, .0, 1.02), (.33, -.33, .98), skin, grey, .76, flare=1.35)
    for e, s in ((e1, 5), (e2, 6)):
        k.bone = ('arm', -1 if s == 5 else 1)
        fur(k, [e + .085 * np.array([math.cos(a) * .55, math.cos(a) * .55, math.sin(a)]) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)], fw, .042, 170, s)
    k.bone = None
    fur(k, [(.245 * math.sin(a), -.19 * math.cos(a), 1.385 - .05 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], fw, .085, 800)
    for z, y in ((1.13, -.243), (1.0, -.258)):
        button(k, 0, y, z, gold)
    k.lathe([(1.50, .124, .122), (1.465, .127, .124)], black, 40, name='choker', solid=.012)
    heart(k, (0, -.225, 1.445), .05, purple)
    bow(k, (0, -.30, 1.29), .085, black, rot(x=-10))
    # the hammer, parked on the ground so she can lean on it
    steel, wood = mat('#b9b9c6', .42, .85), mat('#6a4326', .55, bump=.2)
    hx, hy = -.70, -.42
    k.bone = 'prop'
    k.rod((hx, hy, .2), (hx, hy, 1.10), .035, wood)
    k.ball((hx, hy, 1.12), .055, steel)
    k.box((hx, hy, .21), (.56, .32, .32), steel, bevel=.035)
    for q in (-1, 1):
        k.box((hx + q * .17, hy, .21), (.055, .335, .335), mat('#7a35b8', .35, .4), bevel=.012)
    k.bone = None
    h = Hair(k, '#8d55b8', '#4c2470', '#c08ae0', '#d9aaf0', 8)
    h.cap()
    h.shell(78, 282, 17, 1.62, w=.17, flare=-.16, blunt=.6)
    h.fringe(14, 60, 79, 7, w=.10, blunt=.5, jitter=5)
    for s in (-1, 1):
        c = HC + np.array([s * .75, .16, .60])
        k.ball(c, .22, h.cap_m, name='bun')
        for i in range(5):
            a0 = i * 72
            pts = [c + rot(z=s * 20, y=s * 35) @ (.255 * np.array([math.cos(math.radians(a0 + 26 * j)) * math.sin(math.radians(20 + 23 * j)),
                                        math.sin(math.radians(a0 + 26 * j)) * math.sin(math.radians(20 + 23 * j)), math.cos(math.radians(20 + 23 * j))])) for j in range(7)]
            h.lock(pts, w=.125, th=.045, blunt=.9, root=.6, normal=lambda p, t, c=c: (p - c) / np.linalg.norm(p - c))
        h.ringlet([(s * .80, -.05, 2.36), (s * .93, -.08, 2.1), (s * .94, -.10, 1.7), (s * .87, -.12, 1.3), (s * .91, -.12, 1.0)], r=.085, w=.12)
        h.ringlet([(s * .80, .16, 2.3), (s * 1.02, .20, 2.0), (s * 1.06, .20, 1.6), (s * 1.02, .18, 1.12)], turns=6, r=.085, w=.12)
    headband(k, black, black, h=.10, waves=15)
    for s in (-1, 1):                                                   # cat ears
        b = band_pt(s * 27, 12, .03)
        for r, col, y in ((1, '#1d1a22', 0), (.62, '#8d5a9e', -.052)):
            R = rot(y=s * 24)
            k.sweep([b + np.array([0, y, 0]), b + np.array([0, y, 0]) + R @ np.array([0, 0, .19 * r + .01]), b + np.array([0, y, 0]) + R @ np.array([s * .015, 0, .38 * r + .02])],
                    lambda t, r=r: r * (.18 * (1 - t) + .008), mat(col, .7, sheen=.5), th=lambda t, r=r: .05 * (1 - t) + .006, normal=lambda p, t: np.array([0, -1., 0]), name='catear')
    bow(k, surf(64, 68, .12), .2, black, rot(z=38, y=8))
    return k


def victoria(tmp):
    k = Kit('victoria')
    skin = body(k, FACES['victoria'], tmp)
    black, soft, red = mat('#1f1b20', .6, sheen=.3, bump=.15), mat('#37303a', .65, sheen=.4), mat('#b3101c', .45, sheen=.3)
    gem, silver = mat('#d01020', .08, coat=1), mat('#dfe2ea', .25, .6)
    legs(k, skin, mat('#17141a', .22, coat=.7), mat('#2a242c', .7), .40)
    skirt(k, black, z1=.47, r1=.49, n=16, depth=.07, rag=.03)
    skirt(k, mat('#7c1420', .6, sheen=.3), z0=.9, z1=.435, r0=.20, r1=.43, n=16, depth=.06, rag=.02)
    k.lathe([(.93, .262, .21), (.99, .242, .192), (1.15, .27, .205), (1.25, .292, .205), (1.285, .285, .195)], soft, 48, name='bodice', solid=.014)
    k.lathe([(1.02, .252, .2), (.955, .268, .215)], mat('#7c1420', .4), 48, name='sash', solid=.012)
    for z in (1.17, 1.08):
        button(k, 0, -.216, z, silver, .026)
    arm(k, -1, (-.56, -.14, 1.06), (-.88, -.36, 1.12), skin)
    arm(k, 1, (.46, .03, 1.0), (.33, -.23, .93), skin)
    prof = [(1.345, .272, .19), (1.30, .345, .235), (1.19, .425, .285), (1.08, .46, .325)]
    k.lathe(prof, black, 128, lambda p, t: (1 + .06 * t * math.cos(13 * p), .018 * t * math.cos(13 * p)), name='shawl', solid=.016)
    k.lathe([(1.36, .262, .18), (1.335, .29, .205)], soft, 128, lambda p, t: (1 + .035 * math.cos(26 * p), 0), name='trim', solid=.014)
    rose(k, (.17, -.29, 1.245), .095, red, rot(z=22, x=-12))
    k.lathe([(1.505, .124, .122), (1.465, .127, .124)], black, 40, name='choker', solid=.012)
    k.ball((0, -.142, 1.435), (.032, .022, .04), gem)
    # the spear, never lowered
    sx, sy = -.93, -.40
    k.bone = 'prop'
    k.rod((sx, sy, .02), (sx, sy, 3.05), .026, mat('#241a1c', .4, coat=.4))
    k.rod((sx, sy, 3.0), (sx, sy, 3.1), .045, mat(GOLD, .25, 1))
    k.mesh([(sx, sy, 3.60), (sx - .115, sy, 3.24), (sx, sy - .05, 3.24), (sx + .115, sy, 3.24), (sx, sy + .038, 3.24), (sx, sy, 3.08)],
           [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)], silver, 'blade', 0, smooth=False)
    for q, l in ((.02, .5), (-.03, .38)):
        k.sweep([(sx + q, sy - .04, 3.03), (sx + q * 3 - .06, sy - .05, 3.03 - l * .5), (sx + q * 3 + .02, sy - .03, 3.03 - l)], lambda t: .022 + .02 * t, red, th=.006, normal=lambda p, t: np.array([0, -1., 0]), name='ribbon')
    k.bone = None
    h = Hair(k, '#86172b', '#430611', '#b8384c', '#96202f', 12)
    h.cap()
    h.shell(74, 286, 21, .82, w=.17, flare=.02, wave=.018, waves=1.5, blunt=.5)
    h.fringe(17, 61, 81, 4, w=.085, blunt=1, jitter=1)
    for s in (-1, 1):
        h.shell(min(s * 62, s * 76), max(s * 62, s * 76), 3, 1.12, w=.085, flare=-.03, blunt=.35)
    headband(k, black, black, h=.12, waves=15)
    for a in (-44, -16, 14, 42):
        star(k, band_pt(a, 12, .10) + np.array([0, -.06, 0]), .055, mat('#fff0b8', .3, .3, emit=.35))
    rose(k, surf(-50, 60, .12), .15, red, rot(z=-55, x=-10))
    for i in range(9):
        k.ball(surf(-56, 72, .15) + np.array([0, -.02, -.045 * i]), .014, silver, seg=12)
    bow(k, surf(68, 58, .11), .15, black, rot(z=50, y=8))
    return k


OX_FACE = dict(iris=('#5a0006', '#e8101c', '#ff7a58'), lash='#1c1a26', browcol='#a9a3c0', lip='#c8603a', mouth='smile', brow=(-.05, .02), lid=.26, tilt=.02, blusha=0)
IVORY = '#efe0bd'


def bell(k, c, s, m):
    """A cow bell; c is where it hangs from."""
    k.lathe([(c[2], .02 * s, .02 * s), (c[2] - .05 * s, .42 * s, .36 * s), (c[2] - .35 * s, .56 * s, .46 * s), (c[2] - 1.15 * s, .80 * s, .66 * s), (c[2] - 1.35 * s, .98 * s, .82 * s), (c[2] - 1.36 * s, .84 * s, .70 * s)],
            m, 40, c=(c[0], c[1]), name='bell', solid=.04 * s)
    k.torus((c[0], c[1], c[2] + .1 * s), .2 * s, .06 * s, m, name='bell')
    k.ball((c[0], c[1], c[2] - 1.40 * s), .2 * s, mat('#6a4a22', .4, .6), name='bell')


def horn(k, path, r, tip='#1c1820', bands=2):
    """Ivory going dark at the tip, ringed at the base."""
    a, b = np.array(lin(IVORY)), np.array(lin(tip))
    k.sweep(path, lambda t: r * (1 - t) ** .7 + .006, mat(IVORY, .3, coat=.5, vcol=True), name='horn', ring=20, n=44,
            cols=lambda t, *_: a + (b - a) * min(1, max(0, (t - .45) / .45)))
    Q = spline(path, 44)
    for j in range(4, 4 + 5 * 3, 3):
        d = Q[j + 1] - Q[j]
        d /= np.linalg.norm(d)
        gold = j < 4 + 3 * bands
        k.sweep([Q[j] - d * r * .13, Q[j] + d * r * .13], r * (1 - j / 43) ** .7 + r * .1, mat(GOLD, .22, 1) if gold else mat('#d9c598', .4), name='ridge', n=4, ring=24)


def great_horns(k, s=1):
    for q in (-1, 1):
        b = surf(q * 90, 44, -.05)
        horn(k, [b, b + s * np.array([q * .36, -.02, .08]), b + s * np.array([q * .62, -.06, .38]), b + s * np.array([q * .50, -.12, .86])], .125 * (.55 + .45 * s))


def ears(k, at=None, s=1, white='#f1edf2'):
    """Ox ears, held out and a little down."""
    for q in (-1, 1):
        b = surf(q * 88, 76, -.02) if at is None else np.array([q * at[0], at[1], at[2]])
        for w, y, m, l in ((.115, 0, mat(white, .6, sheen=.5), 1), (.07, -.035, mat('#e9b7b4', .6), .86)):
            o = np.array([0, y * s, 0])
            k.sweep([b + o, b + o + s * l * np.array([q * .20, -.05, .03]), b + o + s * l * np.array([q * .42, -.06, -.09])],
                    lambda t, w=w: s * w * (.42 + 2.3 * t * (1 - t)) * (1 if t < .97 else .3), m, th=.035 * s, normal=lambda p, t: np.array([0, -1., .25]), name='ear', n=20)


def hestia(tmp, unveiled=False):
    """unveiled: the first of her other forms (see forms.py); the mask slips but the body is still hers."""
    k = Kit('hestia_unveiled' if unveiled else 'hestia')
    skin = body(k, OX_FACE if unveiled else FACES['hestia'], tmp)
    black, white, gold = mat('#17151c', .65, sheen=.35, bump=.12), mat('#f6f3f2', .7, sheen=.3), mat(GOLD, .2, 1)
    for s in (-1, 1):
        k.ball((s * .15, -.18, .07), (.105, .17, .08), mat('#17141a', .22, coat=.7), name='shoe')
    prof = [(1.42, .14, .13), (1.36, .24, .175), (1.2, .285, .21), (1.0, .255, .20), (.8, .32, .26), (.5, .42, .355), (.2, .49, .425), (.05, .52, .455)]
    f = lambda p, t: (1 + .06 * max(0, t - .45) * 1.8 * math.cos(11 * p + .3), 0)
    k.lathe(prof, black, 128, f, name='habit', solid=.016)
    k.lathe([(.12, .514, .449), (.075, .528, .463)], gold, 128, lambda p, t: (1 + .054 * math.cos(11 * p + .3), 0), name='trim', solid=.008)
    k.lathe([(1.03, .264, .209), (.985, .266, .211)], gold, 64, name='cord', solid=.012)
    e1, _ = arm(k, -1, (-.55, -.14, 1.04), (-.88, -.36, 1.14), skin, black, .84, flare=1.9)
    e2, _ = arm(k, 1, (.46, -.06, 1.0), (.42, -.40, 1.08), skin, black, .84, flare=1.9)
    collar(k, white, .355, z=1.44, drop=.19, gap=9)
    chain(k, [(-.13, -.15, 1.45), (-.09, -.29, 1.31), (0, -.345, 1.24)], gold, .025, .009)
    chain(k, [(.13, -.15, 1.45), (.09, -.29, 1.31), (0, -.345, 1.24)], gold, .025, .009)
    if unveiled:
        bell(k, (0, -.37, 1.20), .085, gold)
    else:
        cross(k, (0, -.355, 1.155), .115, gold)
    # the cross she carries, and a candle
    x, y = -.93, -.40
    k.bone = 'prop'
    k.rod((x, y, .02), (x, y, 2.85), .027, mat('#2a2026', .35, coat=.4))
    cross(k, (x, y, 3.08), .40, gold, d=.14)
    k.torus((x, y, 3.19), .125, .017, gold)
    k.ball((x, y, 2.78), .05, gold)
    c = np.array([.42, -.45, 1.12])
    k.bone = 'item.L'
    k.pivots['flame'] = ((.42, -.45, 1.41), 'item.L')
    k.lathe([(1.145, .02, .02), (1.15, .115, .115), (1.18, .125, .125)], gold, 32, c=(c[0], c[1]), name='dish', solid=.01)
    k.lathe([(1.155, .05, .05), (1.40, .048, .048), (1.415, .035, .035), (1.405, .0, .0)], mat('#fff4de', .5, sss=.4), 24, c=(c[0], c[1]), name='candle')
    k.bone = 'flame'
    k.lathe([(1.41, .004, .004), (1.44, .024, .024), (1.47, .026, .026), (1.52, .012, .012), (1.565, .001, .001)], mat('#ff2a1c' if unveiled else '#ffb347', emit=14), 16, c=(c[0], c[1]), name='flame')
    if unveiled:
        k.parts[-1][0].scale = (1.35, 1.35, 1)
        k.parts[-1][0].location = (-.35 * c[0], -.35 * c[1], 0)
        k.lathe([(1.41, .004, .004), (1.47, .036, .036), (1.55, .040, .040), (1.68, .018, .018), (1.80, .001, .001)], mat('#ff2a1c', emit=14), 16, c=(c[0], c[1]), name='flame')
    k.bone = None
    h = Hair(k, '#e4e0ee', '#8f8aad', '#ffffff', '#cfcae2', 21)
    h.cap(front=48)
    if unveiled:                                                        # her hair lifts, as if under water
        h.shell(72, 288, 21, .78, w=.16, flare=.42, wave=.07, waves=1.2, blunt=.2)
    else:
        h.shell(74, 286, 21, .72, w=.17, flare=.0, blunt=.45)
    for i in range(10):                                                 # a fringe swept from her left parting
        u = i / 9
        a, b = 30 - 12 * u, 24 - 92 * u
        off = .014 + .016 * (i % 2)
        h.lock([surf(a, 12, off), surf(a + (b - a) * .3, 36, off + .012), surf(a + (b - a) * .72, 60, off + .014), surf(b, 62 + 32 * u ** .8, off)], w=.125, blunt=.4, th=.04)
    for q in range(4):
        h.lock([surf(32, 13, .02), surf(42 + 7 * q, 36, .03), surf(50 + 6 * q, 62, .03), surf(62 + 3 * q, 92 + 4 * q, .02)], w=.11, blunt=.3)
    for s in (-1, 1):
        h.shell(min(s * 62, s * 76), max(s * 62, s * 76), 3, .98, w=.085, flare=.22 if unveiled else -.05, wave=.04 if unveiled else 0, waves=1.3, blunt=.3)
    if unveiled:
        great_horns(k, .72)
        ears(k)
        cross(k, surf(60, 74, .085), .17, gold, rot(z=52))
        return k
    horn = mat('#1c1820', .3, coat=.5)
    for s in (-1, 1):
        base = surf(s * 90, 42, -.05)
        P = [base, base + np.array([s * .22, -.02, .07]), base + np.array([s * .36, -.05, .26]), base + np.array([s * .30, -.08, .52])]
        k.sweep(P, lambda t: .098 * (1 - t) ** .75 + .004, horn, name='horn', ring=18, n=30)
        Q = spline(P, 30)
        for j in (4, 7, 10):
            d = Q[j + 1] - Q[j]
            k.sweep([Q[j] - d * .3, Q[j] + d * .3], .098 * (1 - j / 29) ** .75 + .012, gold if j == 4 else horn, name='ridge', n=4, ring=24)
    pin = mat('#111016', .3, coat=.6)
    k.sweep([surf(p, t, .07) for p, t in ((-62, 50), (-42, 36), (-8, 28), (22, 30))], .016, pin, name='pin')
    k.sweep([surf(p, t, .078) for p, t in ((-14, 40), (0, 28), (20, 17))], .016, pin, name='pin')
    cross(k, surf(60, 74, .085), .17, gold, rot(z=52))
    return k


def charon(tmp):
    k = Kit('charon')
    skin = body(k, FACES['charon'], tmp)
    coat, dark, shirt = mat('#6b4a2e', .8, sheen=.4, bump=.3), mat('#47301d', .8, sheen=.3), mat('#efe6d2', .75, sheen=.2)
    tie, gold, steel = mat('#2f5c3a', .6, sheen=.3), mat(GOLD, .22, 1), mat('#dbe8f0', .15, .5, coat=1)
    legs(k, skin, mat('#3a2416', .3, coat=.5), mat('#3b3a35', .8), .5)
    skirt(k, mat('#4b4a42', .8, bump=.2), z1=.6, r1=.36, n=14, depth=.04, rag=0)
    k.lathe([(1.44, .125, .12), (1.38, .23, .17), (1.24, .285, .205), (1.05, .25, .20), (.92, .275, .22)], shirt, 48, name='shirt', solid=.01)
    prof = [(1.42, .165, .15), (1.375, .265, .195), (1.24, .325, .24), (1.05, .31, .25), (.8, .385, .32), (.55, .45, .385), (.36, .485, .42)]
    k.lathe(prof, coat, 96, lambda p, t: (1 + .035 * t * math.cos(7 * p), 0), a0=24, a1=336, name='coat', solid=.03)
    for s in (-1, 1):                                                   # lapels and pockets
        k.sweep([(s * .115, -.155, 1.45), (s * .155, -.24, 1.32), (s * .13, -.262, 1.18), (s * .125, -.258, 1.06)], lambda t: .075 * (1 - t) + .012, dark, th=.018, normal=lambda p, t, s=s: np.array([s * .35, -1., .1]), name='lapel')
        k.box((s * .275, -.262, .74), (.17, .03, .15), dark, rot(z=s * 38, x=-14), .012, 'pocket')
    collar(k, shirt, .19, z=1.455, drop=.07, gap=14)
    k.ball((0, -.165, 1.405), (.04, .03, .035), tie)
    k.sweep([(0, -.18, 1.39), (0, -.225, 1.26), (0, -.222, 1.08), (0, -.24, .98)], lambda t: .026 + .036 * t if t < .88 else max(.004, .058 * (1 - t) / .12), tie, th=.012, normal=lambda p, t: np.array([0, -1., 0]), name='tie')
    arm(k, -1, (-.48, .0, 1.02), (-.35, -.27, .92), skin, coat, .86, flare=1.3)
    arm(k, 1, (.47, -.08, 1.02), (.46, -.40, 1.10), skin, coat, .84, flare=1.3)
    # a specimen jar, with a passenger
    x, y = .47, -.47
    k.bone = 'item.L'
    k.pivots['passenger'] = ((x, y, 1.27), 'item.L')
    k.lathe([(1.16, .001, .001), (1.16, .10, .10), (1.18, .115, .115), (1.40, .115, .115), (1.43, .095, .095)], mat('#eaf6f4', .03, trans=1), 40, c=(x, y), name='jar', solid=.006)
    k.lathe([(1.172, .001, .001), (1.172, .095, .095), (1.19, .104, .104), (1.30, .104, .104), (1.301, .001, .001)], mat('#f2c23e', .15, emit=.35), 40, c=(x, y), name='brine')
    k.lathe([(1.43, .102, .102), (1.475, .102, .102), (1.48, .001, .001)], gold, 32, c=(x, y), name='lid')
    k.bone = 'passenger'
    k.ball((x, y - .035, 1.31), (.066, .066, .06), mat('#fff7ea', .5, emit=.25), name='passenger')
    for s in (-1, 1):
        k.ball((x + s * .024, y - .10, 1.32), (.009, .008, .012), mat('#1c1412', .3), seg=12)
    k.bone = None
    # her coin
    chain(k, [(.17, -.25, 1.20), (.17, -.32, 1.08), (.24, -.35, 1.0)], gold, .028, .010)
    k.disc((.245, -.37, .94), .06, .02, gold, rot(z=18), bevel=.006)
    k.torus((.245, -.378, .94), .042, .005, gold, rot(z=18), name='coin')
    h = Hair(k, '#8a5630', '#4c2a14', '#b98350', '#a06c40', 33)
    h.cap()
    h.shell(70, 290, 19, 1.60, w=.17, flare=.05, blunt=.75)
    # a lopsided fringe: parted high over her right brow, sweeping down until it nearly meets her left eye
    P = -30
    for i in range(9):
        u = i / 8
        a, b, e = P + 12 * u, P + 9 + 82 * u ** .9, 64 + 29 * u ** .85 + 2.5 * (i % 2)
        off = .016 + .018 * (i % 2)
        h.lock([surf(a, 10, off), surf(a + (b - a) * (.22 + .22 * u), 32, off + .014), surf(a + (b - a) * (.62 + .12 * u), 32 + (e - 32) * .55, off + .018), surf(b, e, off)], w=.135, blunt=.4, th=.045)
    for p in (24, 40, 54):                                              # filled in beneath, so no scalp shows behind the sweep
        h.lock([surf(p * .6, 10, -.01), surf(p * .85, 32, .0), surf(p, 58, .0), surf(p + 6, 82, -.01)], w=.14, blunt=.5, th=.04, shade=-.35)
    for i in range(3):                                                  # and the short side, brushed back the other way
        b, off = P - 9 - 12 * i, .014 + .016 * (i % 2)
        h.lock([surf(P - 2 * i, 10, off), surf(P - 4 - 5 * i, 34, off + .012), surf(b + 3, 54 + 4 * i, off + .012), surf(b, 68 + 9 * i, off)], w=.11, blunt=.35, th=.04)
    h.shell(-74, -61, 3, 1.66, w=.095, flare=-.05, blunt=.5)
    h.shell(58, 74, 4, 1.50, w=.105, flare=-.03, blunt=.45)
    k.sweep([HC + rot(x=8, y=-7) @ np.array([.815 * math.sin(a), -.815 * math.cos(a), .555]) for a in np.linspace(-math.pi, math.pi, 40)], .034, dark, th=.014, normal=outward, n=80, name='strap')
    c, R = surf(-36, 54, .175), rot(z=-30, x=-30)
    k.disc(c, .20, .035, steel, R, name='mirror', bevel=.012)
    k.torus(c + R @ np.array([0, -.02, 0]), .19, .016, mat('#8b8f98', .25, 1), R)
    k.disc(c + R @ np.array([0, -.022, 0]), .035, .02, mat('#22202a', .4), R, name='hole', bevel=.004)
    return k


CAST = {'alice': alice, 'mitzi': mitzi, 'victoria': victoria, 'hestia': hestia, 'charon': charon}
# Alice further down the road: see alice()
LATER = {'alice_short': alice_short, 'alice_patch': alice_patch}
