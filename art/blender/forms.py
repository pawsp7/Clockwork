"""What Hestia is underneath: her other forms, up to the White Ox itself.

unveiled -> ascendant -> white_ox (eyes shut: it does not need them for you) -> white_ox_open
After js/art/creatures.js (the ox sprite) and the Manor scene in js/story/script.js.
"""
import math
import os
import random
import numpy as np
from PIL import Image, ImageDraw
import face
from cast import FACES, GOLD, OX_FACE, Hair, arm, bell, body, collar, cross, ears, great_horns, hestia, horn
from kit import HC, Kit, lin, mat, rot, spline, surf
from rig import smooth


def hymn(path, seed):
    """A page of music, gone brown at the edges."""
    r = random.Random(seed)
    W, H = 256, 1024
    im = Image.new('RGBA', (W, H), (250, 245, 234, 255))
    d = ImageDraw.Draw(im)
    ink = (92, 78, 84, 255)
    for y0 in range(50, H - 60, 98):
        for i in range(5):
            d.line((22, y0 + i * 9, W - 22, y0 + i * 9), fill=(150, 136, 134, 255), width=2)
        x = 40
        while x < W - 40:
            y = y0 + r.randrange(0, 9) * 4.5
            d.ellipse((x - 7, y - 5, x + 7, y + 5), fill=ink)
            up = y > y0 + 18
            d.line((x + (6 if up else -6), y, x + (6 if up else -6), y + (-30 if up else 30)), fill=ink, width=3)
            x += r.choice((22, 30, 44))
        d.line((22, y0, 22, y0 + 36), fill=ink, width=4)
    for i in range(16):
        c = 250 - (16 - i) * 4
        d.rectangle((i, i, W - 1 - i, H - 1 - i), outline=(c, c - 10, c - 30, 255))
    im.save(path)
    return path


def wings(k, tmp, root, span, lift=0, n=9, fold=1.0, seed=2):
    """Fans of hymn sheets. root: (x, y, z) of the left shoulder; lift raises them, in degrees."""
    r = random.Random(seed)
    pages = [mat('#faf5ea', .75, sss=.1, image=hymn(os.path.join(tmp, f'hymn{i}.png'), i)) for i in range(4)]
    was = k.bone
    for q in (-1, 1):
        k.bone = 'wing.L' if q > 0 else 'wing.R'
        k.pivots[k.bone] = ((q * root[0], root[1], root[2]), 'spine')
        for row, (cnt, ln, w, y) in enumerate(((n, 1, .19, .05), (n - 1, .66, .17, -.03), (n - 3, .38, .15, -.10))):
            for i in range(cnt):
                u = i / (cnt - 1)
                a = math.radians(50 + lift - (88 * fold) * u + r.uniform(-2, 2))       # top feather to bottom
                L = span * ln * (.80 + .32 * math.sin(math.pi * (.25 + .6 * u))) * r.uniform(.95, 1.04) * (1 - .36 * u)
                base = np.array([root[0] + .10 * span * (1 - u) * .5, root[1] + (y + .012 * i) * span * .5, root[2] - .10 * span * u])
                dx = np.array([math.cos(a), 0, math.sin(a)])
                sd = np.array([-dx[2], 0, dx[0]])
                v, f, uv = [], [], []
                R, C = 14, 4
                tear = [r.uniform(-.05, .02) for _ in range(C + 1)]
                for g in range(R + 1):
                    t = g / R
                    hw = w * span * .62 * (.45 + .75 * t ** .7) * (1 - .35 * max(0, t - .7) / .3)
                    for c in range(C + 1):
                        e = c / C * 2 - 1
                        l = L * (t + (tear[c] - .10 * abs(e)) * t ** 6)
                        droop = -.10 * L * t * t
                        p = base + dx * l + sd * hw * e + np.array([0, .16 * L * t * t + .05 * span * e * e * t - .03 * math.sin(7 * t + i), droop])
                        v.append(p * np.array([q, 1, 1]))
                        uv.append((c / C if q > 0 else 1 - c / C, 1 - t))
                for g in range(R):
                    for c in range(C):
                        b = g * (C + 1) + c
                        f.append((b, b + 1, b + C + 2, b + C + 1))
                ob = k.mesh(v, f, pages[r.randrange(4)], 'page', 1, solid=.006)
                me = ob.data
                lay = me.uv_layers.new(name='UV')
                for lp in me.loops:
                    lay.data[lp.index].uv = np.clip(uv[lp.vertex_index], .004, .996)
    k.bone = was


def halo(k, c, R, tilt=0, emit=5, col='#ffe7a6'):
    """A broken ring of light, marked like a clock."""
    k.bone = 'halo'
    k.pivots['halo'] = (c, 'head')
    Q = rot(x=90 + tilt)
    k.torus(c, R * .93, R * .018, mat(GOLD, .2, 1), Q, seg=72, name='halo')
    lit = mat(col, emit=emit)
    for i in range(36):
        if i % 3 == 2:
            continue
        a = rot(y=10 * i)
        k.box(np.array(c) + Q @ a @ np.array([0, 0, R]), (R * .13, R * .05, R * .06), lit, Q @ a, R * .015, 'halo')
    k.bone = None


def loose_pages(k, tmp, spots, s):
    r = random.Random(7)
    m = mat('#faf5ea', .75, image=hymn(os.path.join(tmp, 'loose.png'), 9))
    for n, (x, y, z) in enumerate(spots):
        k.bone = f'page.{n}'
        k.pivots[k.bone] = ((x, y, z), None)
        Q = rot(r.uniform(-50, 50), r.uniform(-60, 60), r.uniform(-40, 40))
        v, uv = [], []
        for i in range(5):
            for j in range(4):
                a, b = i / 4 - .5, j / 3 - .5
                v.append(Q @ np.array([b * .7 * s, .12 * s * math.sin(a * 5), a * s]) + np.array([x, y, z]))
                uv.append((j / 3 * .98 + .01, .3 + i / 4 * .4))
        ob = k.mesh(v, [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(4) for j in range(3)], m, 'page', 1, solid=.005)
        lay = ob.data.uv_layers.new(name='UV')
        for lp in ob.data.loops:
            lay.data[lp.index].uv = uv[lp.vertex_index]
    k.bone = None


def hoof(k, c, r, m, a=0):
    """Cloven."""
    for q in (-1, 1):
        k.sweep([np.array(c) + rot(z=a) @ np.array(p) * r for p in ((q * .42, .15, 1.15), (q * .46, -.05, .6), (q * .52, -.28, .06))], lambda t: r * (.50 + .16 * t), m, name='hoof', ring=16, n=8)


def unveiled(tmp):
    return hestia(tmp, unveiled=True)


def ascendant(tmp):
    """Half out of the husk."""
    k = Kit('hestia_ascendant')
    skin = body(k, {**OX_FACE, 'lid': .16, 'mouth': 'open', 'brow': (-.06, .035)}, tmp)
    black, lining = mat('#17151c', .65, sheen=.35, bump=.12), mat('#8c1420', .6, sheen=.4)
    hide, gold, dark = mat('#f1edf2', .75, sheen=.6), mat(GOLD, .2, 1), mat('#26212a', .3, coat=.5)
    k.bone = 'master'
    for s in (-1, 1):                                                   # ox legs
        x = s * .17
        k.sweep([(x, .02, .85), (x * 1.15, -.07, .56), (x * 1.2, .09, .32), (x * 1.2, .02, .13)], lambda t: .15 * (1 - t) + .072, hide, name='leg', ring=18, n=20)
        for i in range(9):
            a = math.radians(40 * i)
            p = np.array([x * 1.2, .03, .24])
            o = np.array([math.sin(a), -math.cos(a), 0])
            k.sweep([p + o * .055, p + o * .10 + np.array([0, 0, -.06]), p + o * .125 + np.array([0, 0, -.15])], lambda t: .035 * (1 - t) + .004, hide, n=6, ring=8, name='tuft')
        hoof(k, (x * 1.2, .0, .0), .115, dark, s * 8)
    k.bone = None
    k.lathe([(1.40, .125, .12), (1.34, .24, .175), (1.2, .275, .205), (1.0, .235, .19), (.82, .30, .245), (.64, .37, .31), (.52, .40, .335)], hide, 96,
            lambda p, t: (1 + .05 * t * math.cos(9 * p), -.05 * t ** 3 * (1 + math.cos(9 * p))), name='hide', solid=.02)
    # the habit, split down the front and curling back like a seed husk
    r = random.Random(5)
    for i in range(9):
        a0 = 34 + 292 * i / 9
        a = math.radians(a0 + 16)
        o, t2 = np.array([math.sin(a), -math.cos(a), 0]), np.array([math.cos(a), math.sin(a), 0])
        fl = r.uniform(.9, 1.15)
        pts = [o * .22 + [0, 0, 1.06], o * .33 + [0, 0, .84], o * .55 * fl + [0, 0, .55], o * .86 * fl + [0, 0, .40], o * 1.02 * fl + [0, 0, .60 * fl]]
        w = lambda t: .155 + .09 * math.sin(math.pi * min(1, t * 1.15)) if t < .72 else max(.008, .235 * (1 - (t - .72) / .28) ** .8)
        nm = lambda p, t, o=o: o * (1 - t) + np.array([0, 0, 1.]) * (.2 - t)
        k.sweep(pts, w, black, th=.013, normal=nm, n=30, name='husk')
        k.sweep([p + np.array([0, 0, .016]) - o * .016 for p in pts], lambda t, w=w: w(t) * .93, lining, th=.008, normal=nm, n=30, name='husk')
    k.lathe([(1.37, .235, .172), (1.2, .296, .222), (1.02, .258, .205), (.98, .262, .21)], black, 64, a0=30, a1=330, name='bodice', solid=.014)
    k.lathe([(1.05, .268, .215), (.985, .272, .22)], gold, 64, name='cord', solid=.012)
    for s in (-1, 1):
        arm(k, s, (s * .60, -.05, 1.18), (s * .84, -.26, 1.42), skin, black, .62, flare=1.7)
    collar(k, mat('#f6f3f2', .7, sheen=.3), .33, z=1.44, drop=.16, gap=24)
    k.lathe([(1.505, .125, .123), (1.455, .13, .127)], mat('#7a5528', .5), 40, name='choker', solid=.014)
    bell(k, (0, -.20, 1.44), .125, gold)
    wings(k, tmp, (.18, .30, 1.35), 1.65, lift=16, n=9)
    halo(k, (0, .10, 3.52), .52, tilt=-14)
    h = Hair(k, '#e4e0ee', '#8f8aad', '#ffffff', '#cfcae2', 21)
    h.cap(front=48)
    h.shell(70, 290, 23, .95, w=.15, flare=.62, wave=.10, waves=1.3, blunt=.15)
    for i in range(10):
        u = i / 9
        a, b = 30 - 12 * u, 24 - 92 * u
        off = .014 + .016 * (i % 2)
        h.lock([surf(a, 12, off), surf(a + (b - a) * .3, 36, off + .012), surf(a + (b - a) * .72, 60, off + .014), surf(b, 62 + 32 * u ** .8, off)], w=.125, blunt=.25, th=.04)
    for q in range(4):
        h.lock([surf(32, 13, .02), surf(42 + 7 * q, 36, .03), surf(50 + 6 * q, 62, .03), surf(62 + 3 * q, 92 + 4 * q, .02)], w=.11, blunt=.3)
    great_horns(k, 1.0)
    ears(k, s=1.1)
    cross(k, surf(60, 74, .085), .17, gold, rot(z=52))
    k.bone = 'tail'
    k.pivots['tail'] = ((0, .2, .95), 'hips')
    tail(k, h, [(0, .2, .95), (.25, .55, .75), (.55, .62, .85), (.80, .5, 1.05)], .035, hide, .30)
    k.bone = None
    loose_pages(k, tmp, [(-1.25, -.3, .75), (1.32, -.2, .62), (-1.05, .2, 2.95), (1.18, .1, 3.05)], .26)
    return k


def tail(k, h, path, r, m, tuft):
    k.sweep(path, lambda t: r * (1.3 - .6 * t), m, name='tail', n=30)
    P = spline(path, 20)
    d = (P[-1] - P[-3]) / np.linalg.norm(P[-1] - P[-3])
    for i in range(7):
        a = 2 * math.pi * i / 6
        o = np.array([0, math.cos(a), math.sin(a)]) * (0 if i == 6 else 1)
        h.lock([P[-1] - d * .04, P[-1] + d * tuft * .45 + o * tuft * .22, P[-1] + d * tuft + o * tuft * .06 + np.array([0, 0, -.05])], w=tuft * .2, th=tuft * .12, blunt=.1, normal=lambda p, t, o=o: o + np.array([.1, -.2, .1]))


def ox_weights(name, P):
    """An ox is all neck and shoulders: the head turns, the trunk breathes, the feet stay put."""
    y, z = P[:, 1], P[:, 2]
    low = smooth(1.15, .45, z)
    head = smooth(-.80, -1.30, y) * smooth(1.25, 1.75, z) * (1 - low)
    return {'head': head, 'spine': 1 - low - head, 'master': low}


def pawing_weights(name, P):
    """The same, with its raised right foot free."""
    w = ox_weights(name, P)
    paw = smooth(-.22, -.36, P[:, 0]) * smooth(-.72, -1.0, P[:, 1]) * smooth(1.30, 1.0, P[:, 2])
    return {**{n: v * (1 - paw) for n, v in w.items()}, 'paw': paw}


def white_ox(tmp, awake=False):
    k = Kit('white_ox_open' if awake else 'white_ox')
    k.weigh, k.neck = pawing_weights if awake else ox_weights, (0, -.85, 2.0)
    if awake:
        k.pivots['paw'] = ((-.62, -.85, 1.18), 'master')
    hide, gold = mat('#f3eff0', .62, sss=.08, sheen=.5), mat(GOLD, .2, 1)
    black, dark, pink = mat('#17151c', .65, sheen=.35, bump=.12), mat('#2a242c', .3, coat=.5), mat('#ecc8c4', .5, sss=.2)
    # the body: overlapping masses, fused by a voxel remesh
    n0 = len(k.parts)
    for c, r in (((0, -.45, 1.58), (.92, .82, .90)), ((0, -.18, 2.22), (.66, .84, .60)), ((0, .45, 1.55), (.76, 1.0, .72)), ((0, 1.15, 1.56), (.62, .56, .60)), ((0, -.98, 1.45), (.17, .30, .42))):
        k.ball(c, r, hide)
    k.sweep([(0, -.3, 1.95), (0, -.9, 2.0), (0, -1.35, 2.1)], lambda t: .74 - .22 * t, hide, ring=20)
    for s in (-1, 1):
        k.ball((s * .62, -.50, 1.50), (.40, .50, .66), hide)
        k.ball((s * .40, 1.12, 1.30), (.33, .48, .58), hide)
        if awake and s < 0:                                             # pawing the ground
            front = [(s * .60, -.55, 1.2), (s * .62, -1.12, 1.02), (s * .60, -1.16, .54)]
        else:
            front = [(s * .60, -.55, 1.15), (s * .60, -.60, .66), (s * .60, -.56, .20)]
        k.sweep(front, lambda t: .29 - .13 * min(1, t * 1.25) + .03 * max(0, t - .85) / .15, hide, ring=18)
        k.ball(front[1], .195, hide)
        k.sweep([(s * .44, 1.15, 1.15), (s * .46, 1.02, .80), (s * .46, 1.34, .52), (s * .46, 1.24, .20)], lambda t: .27 - .15 * min(1, t * 1.3) + .03 * max(0, t - .85) / .15, hide, ring=18)
    masses = [p[0] for p in k.parts[n0:]]
    k.fuse(masses, .035, 14)
    for s in (-1, 1):
        for i, c in enumerate(((s * .60, -.60, .0) if not (awake and s < 0) else (s * .60, -1.20, .34), (s * .46, 1.20, .0))):
            hoof(k, c, .20, dark)
            for j in range(20):                                         # feathered fetlocks
                a = 2 * math.pi * j / 20
                o = np.array([math.sin(a), -math.cos(a), 0])
                p = np.array(c) + [0, .04, .34]
                k.sweep([p + o * .10 + [0, 0, .06], p + o * .19 + [0, 0, -.07], p + o * .20 + [0, 0, -.20 - .05 * (j % 2)]], lambda t: .058 * (1 - t) ** .6 + .005, hide, n=6, ring=8, name='tuft')
    # the head: a bull's, with her way of shutting her eyes
    C = np.array([0, -1.42, 2.22])
    f = dict(FACES['hestia'], ex=.285, ez=.02, mouth='none', blusha=0, browcol='#c9c2d6', bz=.27)
    f = {**f, 'iris': OX_FACE['iris'], 'brow': (-.07, .035), 'lid': .20, 'tilt': .04} if awake else {**f, 'shut': (-1, 1)}
    path = os.path.join(tmp, k.name + '_face.png')
    face.paint(f, path)
    D = np.array([0, -.72, -.62])

    def shape(p):
        u = p / np.array([.56, .56, .60])
        g = math.exp(-((u - D) ** 2 * np.array([1.1, 1, 1])).sum() / .42)
        p = p + np.array([0, -.40, -.26]) * g
        p[0] *= 1 - .10 * g
        return p
    ob = k.ball(C, (.56, .56, .60), mat('#f3eff0', .55, sss=.08, image=path), fn=shape, seg=72, name='head')
    uv = ob.data.uv_layers.new(name='UV')
    for lp in ob.data.loops:
        q = ob.data.vertices[lp.vertex_index].co
        uv.data[lp.index].uv = ((q.x - C[0]) / 1.6 + .5, (q.z - C[2]) / 1.6 + .5)
    M = C + np.array([0, -.80, -.56])                                   # muzzle
    k.ball(M, (.325, .20, .225), pink, name='muzzle', fn=lambda p: p * np.array([1 + .25 * (p[2] < 0) * -p[2], 1, 1]))
    for s in (-1, 1):
        k.ball(M + np.array([s * .135, -.165, .055]), (.055, .04, .038), mat('#7a4a4c', .5), rot(y=s * 28), name='nostril')
    k.sweep([M + np.array(p) for p in ((-.17, -.165, -.075), (-.07, -.198, -.11), (0, -.203, -.095), (.07, -.198, -.11), (.17, -.165, -.075))], .010, mat('#9a5f60', .5), name='smile')
    k.torus(M + np.array([0, -.205, -.045]), .095, .020, gold, rot(x=-12), name='ring')
    for s in (-1, 1):
        b = C + np.array([s * .36, .10, .42])
        horn(k, [b, b + np.array([s * .46, .0, .06]), b + np.array([s * .92, -.10, .34]), b + np.array([s * 1.02, -.26, .84]), b + np.array([s * .80, -.38, 1.26])], .185)
    ears(k, (.47, C[1] + .10, C[2] + .17), 1.35)
    # collar and bell
    k.torus((0, -1.02, 1.74), .70, .06, mat('#7a5528', .5), rot(x=62), seg=64, name='collar')
    k.bone = 'bell'
    k.pivots['bell'] = ((0, -1.58, 1.40), 'spine')
    bell(k, (0, -1.60, 1.36), .30, gold)
    k.bone = None
    # mane: Hestia's own hair, and her fringe
    h = Hair(k, '#e4e0ee', '#8f8aad', '#ffffff', '#cfcae2', 21)
    rnd = random.Random(4)
    for s in (-1, 1):
        for j in range(3):
            for i in range(10):
                u = i / 9
                y, z = -1.42 + 1.55 * u, 2.80 - .16 * u - .10 * j
                ln = (1.22 - .22 * j) * (1 - .25 * u) + rnd.uniform(-.08, .08)
                wv = rnd.uniform(-.05, .05)
                x1 = .58 + .20 * math.sin(math.pi * u) + .05 * (2 - j)
                pts = [(s * .04, y + .05, z), (s * .34, y, z - .06), (s * x1, y - .03, z - .38), (s * (x1 + .09), y - .10 + wv, z - .38 - ln * .45), (s * (x1 + .05), y - .12 - wv, z - .38 - ln)]
                h.lock(pts, w=.125, th=.045, blunt=.2, normal=lambda p, t, s=s: np.array([s * min(1, .3 + 2 * t), -.15, 1 - min(1, 1.6 * t)]))
    for i in range(9):                                                  # swept from her left, as ever
        u = i / 8
        x0, x1 = .16 - .10 * u, .20 - .66 * u
        zz = .30 - .24 * u
        dep = lambda x, z: -.58 * math.sqrt(max(.02, 1 - (x / .60) ** 2 - (z / .66) ** 2))
        pts = [C + np.array(p) for p in ((x0, .05, .66), (x0 + (x1 - x0) * .3, dep(x0, .5) - .03, .53), (x0 + (x1 - x0) * .7, dep(x0 + (x1 - x0) * .7, .40) - .05, .42 - .06 * u), (x1, dep(x1, zz) - .045, zz))]
        h.lock(pts, w=.10, th=.036, blunt=.25, normal=lambda p, t: (p - C) / np.linalg.norm(p - C))
    pin = mat('#111016', .3, coat=.6)
    for a, b in (((-.20, -.40, .585), (.10, -.36, .665)), ((-.10, -.34, .68), (.02, -.44, .575))):
        k.sweep([C + np.array(a), C + (np.array(a) + b) / 2 + [0, -.03, .02], C + np.array(b)], .016, pin, name='pin')
    cross(k, (.90, -1.50, 2.06), .32, gold, rot(z=48))
    # what is left of the habit, worn like a pall
    v, fc, S, R = [], [], 48, 16
    rag = [rnd.uniform(-.14, .06) for _ in range(S + 1)]
    for i in range(R + 1):
        y = -.02 + 1.14 * i / R
        for j in range(S + 1):
            a = -1 + 2 * j / S
            t = abs(a)
            th = min(t / .55, 1) * math.pi / 2
            x, z = (.86 - .04 * i / R) * math.sin(th), 1.60 + (1.0 - .24 * min(1, 1.5 * i / R))  * math.cos(th)
            if t > .55:
                q = (t - .55) / .45
                x += .07 * q + .035 * q * math.cos(y * 17)
                z -= q * (.66 + .12 * math.cos(y * 17) + (rag[int(i * 2.7) % S] if q > .9 else 0))
            v.append((math.copysign(x, a), y, z))
    n = S + 1
    for i in range(R):
        for j in range(S):
            fc.append((i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j))
    k.mesh(v, fc, black, 'pall', 1, solid=.02)
    for y in (0, 1.10):
        i = 0 if y == 0 else R
        k.sweep([np.array(v[i * n + j]) * [1.012, 1, 1.004] for j in range(0, S + 1, 2)], .026, gold, name='trim', n=90, ring=8)
    for s in (-1, 1):
        cross(k, (s * .955, .55, 1.28), .30, gold, rot(z=s * 90))
    k.bone = 'tail'
    k.pivots['tail'] = ((0, 1.62, 1.85), 'spine')
    tail(k, h, [(0, 1.62, 1.85), (.10, 1.95, 1.75), (.42, 2.05, 1.35), (.78, 1.95, 1.25)], .055, hide, .55)
    k.bone = None
    wings(k, tmp, (.48, .20, 2.2), 2.75 if not awake else 2.95, lift=4 if not awake else 22, n=11, fold=.95)
    halo(k, (0, -1.22, 3.72), .66, tilt=-10, emit=5, col='#ffe7a6' if not awake else '#ff5a3c')
    loose_pages(k, tmp, [(-1.75, -1.0, .55), (1.85, -.9, .8), (-2.45, -.2, 3.95), (.55, .6, 4.45)], .34)
    return k


def white_ox_open(tmp):
    return white_ox(tmp, awake=True)


FORMS = {'hestia_unveiled': unveiled, 'hestia_ascendant': ascendant, 'white_ox': white_ox, 'white_ox_open': white_ox_open}
