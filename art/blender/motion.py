"""A looping animation for each of the cast.

Every track is a list of (seconds, value) keys, eased between and wrapped at the end of the loop.
Rotations are (nod down, turn to her left, lean to her left) in degrees; positions are offsets.
Hair and skirts follow by themselves, on springs.
"""
import math
import numpy as np
from cast import FACES, GOLD, SKIN
from kit import mat
from rig import Rig, expressions

FPS = 24
BOTH = (-1, 1)


def ease(keys, t, T):
    keys = [(a, np.atleast_1d(np.array(v, float))) for a, v in keys]
    keys = keys + [(keys[0][0] + T, keys[0][1])]
    if t < keys[0][0]:
        t += T
    for (a, u), (b, v) in zip(keys, keys[1:]):
        if a <= t <= b:
            q = (t - a) / (b - a) if b > a else 1
            return u + (v - u) * q * q * q * (q * (6 * q - 15) + 10)
    return keys[-1][1]


def spring(x, hz, damp):
    """Follows the looping signal x like a weight on a spring."""
    w, dt, y, v, out = 2 * math.pi * hz, 1 / FPS / 8, x[0], 0, []
    for _ in range(4):
        out = []
        for i in range(len(x)):
            out.append(y)
            for q in range(8):
                g = x[i] + (x[(i + 1) % len(x)] - x[i]) * q / 8
                v += (w * w * (g - y) - 2 * damp * w * v) * dt
                y += v * dt
    return np.array(out)


def wave(t, T, n, phase=0):
    return math.sin(2 * math.pi * (n * t / T + phase))


def alice():
    """Curious: checks the watch, which runs away with itself, and jumps."""
    f = FACES['alice']
    return dict(T=4.5, faces={
        'blink': {**f, 'shut': BOTH}, 'gasp': {**f, 'mouth': 'gasp', 'brow': (.04, .02), 'eh': .188}, 'smile': {**f, 'mouth': 'open'}},
        face=[(0, None), (.5, 'blink'), (.62, None), (1.55, 'blink'), (1.67, None), (2.3, 'gasp'), (3.05, 'blink'), (3.17, 'smile'), (3.95, 'blink'), (4.07, None)],
        tracks={
            'head.rot': [(0, (0, 0, 0)), (.45, (0, 0, 0)), (1.0, (9, -20, -7)), (1.6, (11, -22, -3)), (2.2, (12, -22, -5)), (2.42, (-7, -6, 0)), (3.0, (-2, 4, 5)), (3.7, (0, 5, 7)), (4.3, (0, 0, 0))],
            'spine.rot': [(.4, (0, 0, 0)), (1.0, (4, -7, -2)), (2.2, (6, -8, -3)), (2.4, (-5, 0, 0)), (3.0, (0, 2, 2)), (4.3, (0, 0, 0))],
            'master.loc': [(2.2, (0, 0, 0)), (2.45, (0, 0, .17)), (2.68, (0, 0, 0))],
            'hips.loc': [(2.02, (0, 0, 0)), (2.2, (0, 0, -.05)), (2.36, (0, 0, .02)), (2.66, (0, 0, .0)), (2.76, (0, 0, -.055)), (3.0, (0, 0, 0))],
            'hand.R.loc': [(.35, (0, 0, 0)), (1.0, (.10, -.13, .15)), (2.2, (.10, -.13, .15)), (2.42, (-.06, -.04, .2)), (3.0, (0, 0, .03)), (3.6, (0, 0, 0))],
            'hand.L.loc': [(.4, (0, 0, 0)), (1.0, (-.03, -.06, .04)), (2.2, (-.03, -.06, .04)), (2.42, (.14, -.02, .27)), (2.9, (.03, -.02, .06)), (3.6, (0, 0, 0))],
            'item.R.rot': [(.3, (0, 0, 0)), (.65, (0, 0, 12)), (.95, (0, 0, -9)), (1.25, (0, 0, 5)), (1.55, (0, 0, -2)), (2.2, (0, 0, 0)), (2.45, (0, 0, 20)), (2.75, (0, 0, -16)), (3.05, (0, 0, 10)), (3.35, (0, 0, -6)), (3.7, (0, 0, 3)), (4.1, (0, 0, 0))],
        },
        extra=lambda t, T: {'clock.m.rot': (0, 0, 360 * 3 * float(ease([(1.2, 0), (2.9, 1), (T + 1.19, 1)], t, T + 9)[0]) if t >= 1.2 else 0),
                            'clock.h.rot': (0, 0, 360 * float(ease([(1.2, 0), (2.9, 1), (T + 1.19, 1)], t, T + 9)[0]) if t >= 1.2 else 0)})


def mitzi():
    """Sloth: yawns, stretches, dozes off on her hammer, and pretends she didn't."""
    f = FACES['mitzi']
    return dict(T=6, grip=('R',), faces={
        'half': {**f, 'lid': .42, 'mouth': 'smile'}, 'yawn': {**f, 'shut': BOTH, 'mouth': 'yawn', 'brow': (.03, .0)}, 'doze': {**f, 'shut': BOTH, 'mouth': 'o'},
        'wide': {**f, 'mouth': 'gasp', 'brow': (.03, .02), 'eh': .186}, 'laugh': {**f, 'shut': BOTH, 'happy': 1}},
        face=[(0, None), (.35, 'half'), (.8, 'yawn'), (1.75, 'half'), (2.45, 'doze'), (2.65, 'half'), (2.85, 'doze'), (4.08, 'wide'), (4.75, 'laugh'), (5.5, None)],
        tracks={
            'head.rot': [(0, (0, 0, 3)), (.4, (3, 0, 2)), (1.2, (-11, 3, 5)), (1.8, (0, 0, 0)), (2.7, (7, -4, -7)), (3.3, (13, -7, -12)), (3.65, (10, -7, -10)), (4.0, (15, -8, -14)), (4.3, (-8, 6, 4)), (4.72, (0, 4, 8)), (4.93, (2, 4, 5)), (5.1, (-1, 4, 9)), (5.6, (0, 0, 3))],
            'spine.rot': [(0, (0, 0, 0)), (.4, (3, 0, 0)), (1.2, (-5, 2, 4)), (1.8, (0, 0, 0)), (2.7, (3, -2, -5)), (4.0, (7, -4, -9)), (4.3, (-3, 2, 2)), (4.72, (0, 1, 2)), (5.6, (0, 0, 0))],
            'hips.loc': [(.4, (0, 0, -.015)), (1.2, (0, 0, .025)), (1.8, (0, 0, 0)), (4.0, (-.04, 0, -.05)), (4.3, (0, 0, .02)), (4.72, (0, 0, 0))],
            'hand.L.loc': [(.3, (0, 0, 0)), (1.0, (.36, .10, .46)), (1.45, (.38, .12, .50)), (2.1, (.12, .12, -.06)), (4.0, (.13, .12, -.09)), (4.32, (.24, .02, .22)), (4.72, (.1, -.02, .16)), (4.9, (.17, -.02, .22)), (5.08, (.08, -.02, .16)), (5.26, (.16, -.02, .21)), (5.75, (0, 0, 0))],
            'prop.rot': [(2.1, (0, 0, 0)), (4.0, (0, 0, -3)), (4.3, (0, 0, 2)), (4.65, (0, 0, 0))],
        })


def victoria():
    """On watch: sweeps the dark on both sides, then grounds her spear."""
    f = FACES['victoria']
    return dict(T=5, grip=('R',), faces={
        'blink': {**f, 'shut': BOTH}, 'glare': {**f, 'lid': .3, 'brow': (-.055, .02)}, },
        face=[(0, None), (.35, 'blink'), (.45, 'glare'), (1.5, 'blink'), (1.62, 'glare'), (3.35, 'blink'), (3.55, None), (4.3, 'blink'), (4.42, None)],
        tracks={
            'head.rot': [(.3, (0, 0, 0)), (.55, (3, -30, -2)), (1.35, (4, -33, -2)), (1.75, (3, 30, 2)), (2.5, (4, 34, 2)), (2.9, (0, 0, 0)), (3.2, (-3, 0, 0)), (3.4, (5, 0, 0)), (3.8, (0, 0, 0))],
            'spine.rot': [(.35, (0, 0, 0)), (.65, (3, -11, 0)), (1.4, (3, -12, 0)), (1.85, (3, 9, 0)), (2.5, (3, 10, 0)), (2.95, (0, 0, 0)), (3.2, (-2, -3, 1)), (3.38, (4, 0, 0)), (3.8, (0, 0, 0))],
            'hips.loc': [(.3, (0, 0, 0)), (.65, (0, 0, -.035)), (2.5, (0, 0, -.035)), (3.2, (0, 0, .02)), (3.38, (0, 0, -.03)), (3.75, (0, 0, 0))],
            'prop.loc': [(2.75, (0, 0, 0)), (3.2, (0, 0, .17)), (3.34, (0, 0, 0))],
            'prop.rot': [(.35, (0, 0, 0)), (.65, (7, 0, -4)), (1.4, (7, 0, -4)), (1.85, (6, 0, 5)), (2.5, (6, 0, 5)), (2.95, (0, 0, 0))],
            'hand.L.loc': [(.35, (0, 0, 0)), (.65, (.14, .02, .10)), (2.5, (.16, .0, .12)), (3.0, (0, 0, 0))],
        })


def hestia():
    """Serene, until for a moment the ox looks out."""
    f = FACES['hestia']
    ox = {**f, 'iris': ('#6a0008', '#e01020', '#ff6a50'), 'brow': (-.05, .02), 'lid': .3, 'browcol': '#8f8aad'}
    dark = [(2.55, 0), (2.85, 1), (3.55, 1), (4.0, 0)]
    return dict(T=6, grip=('R',), faces={'blink': {**f, 'shut': BOTH}, 'ox': ox},
        face=[(0, None), (.9, 'blink'), (2.8, 'ox'), (3.65, 'blink'), (3.85, None), (5.0, 'blink'), (5.12, None)],
        dim=dark,
        tracks={
            'head.rot': [(0, (0, 0, 2)), (1.2, (10, 0, 0)), (2.45, (12, 0, 0)), (2.85, (7, 3, 14)), (3.5, (7, 3, 16)), (4.1, (0, 0, 3)), (5.0, (-1, -3, -3))],
            'spine.rot': [(0, (0, 0, 0)), (1.3, (4, 0, 0)), (2.45, (4, 0, 0)), (2.85, (6, 2, 0)), (3.5, (6, 2, 0)), (4.2, (0, 0, 0)), (5.0, (0, -2, -1))],
            'hand.L.loc': [(0, (0, 0, 0)), (1.3, (-.10, -.04, .02)), (2.45, (-.10, -.04, .02)), (3.0, (.11, -.17, -.03)), (3.5, (.11, -.17, -.03)), (4.3, (0, 0, 0)), (5.0, (.02, 0, .02))],
        },
        extra=lambda t, T: {'flame.scale': (lambda d: (1 + .10 * wave(t, T, 17) + .5 * d, 1 + .10 * wave(t, T, 17) + .5 * d, 1 + .13 * wave(t, T, 23, .2) + .08 * wave(t, T, 31) + .7 * d))(float(ease(dark, t, T)[0])),
                            'flame.rot': (5 * wave(t, T, 9), 0, 7 * wave(t, T, 13, .3))})


def charon():
    """Eccentric: flips the ferryman's coin, catches it, winks, and rattles her patient."""
    f = FACES['charon']
    up, land, top = .75, 1.85, 1.15

    def coin(t, T):
        q = min(1, max(0, (t - up) / (land - up)))
        h = 4 * q * (1 - q)
        out = {'coin.loc': (-.42 * min(1, h * 1.3), -.50 * min(1, h * 1.6), top * h), 'coin.rot': (360 * 7 * q, 0, 0), 'coin.scale': (1 + .7 * h,) * 3}
        r = 3.0 <= t < 4.1
        e = math.sin(math.pi * (t - 3.0) / 1.1) if r else 0
        out['item.L.rot'] = (0, 0, 15 * e * math.sin(2 * math.pi * 5.45 * (t - 3.0)))
        out['passenger.loc'] = (.018 * e * math.sin(2 * math.pi * 5.45 * (t - 3.0) + 2), 0, .008 * wave(t, T, 4) + .055 * e * abs(math.sin(2 * math.pi * 5.45 * (t - 3.0))))
        out['passenger.rot'] = (0, 0, 9 * wave(t, T, 2) + 34 * e * math.sin(2 * math.pi * 2.7 * (t - 3.0)))
        return out
    return dict(T=5, coin=True, faces={
        'up': {**f, 'mouth': 'open', 'brow': (.03, .035)}, 'wink': {**f, 'shut': (1,), 'mouth': 'open', 'happy': 1}, 'blink': {**f, 'shut': BOTH}, 'glee': {**f, 'shut': BOTH, 'happy': 1, 'mouth': 'open'}},
        face=[(0, None), (.4, 'blink'), (.52, None), (.75, 'up'), (1.9, 'wink'), (2.65, None), (3.05, 'up'), (3.35, 'glee'), (4.1, None), (4.6, 'blink'), (4.72, None)],
        tracks={
            'head.rot': [(0, (0, 0, 0)), (.6, (7, -14, -4)), (.85, (2, -14, -4)), (1.3, (-13, -13, -3)), (1.85, (6, -13, -4)), (2.15, (-2, 6, 12)), (2.6, (-2, 6, 12)), (3.0, (4, 20, 6)), (4.1, (5, 22, 8)), (4.6, (0, 0, 0))],
            'spine.rot': [(0, (0, 0, 0)), (.6, (4, -4, 0)), (.85, (-3, -4, 0)), (1.85, (3, -4, 0)), (2.15, (-2, 3, 3)), (2.6, (-2, 3, 3)), (3.05, (2, 7, 2)), (4.1, (2, 7, 2)), (4.6, (0, 0, 0))],
            'hips.loc': [(.3, (0, 0, 0)), (.62, (0, 0, -.045)), (.82, (0, 0, .03)), (1.3, (0, 0, 0)), (1.85, (0, 0, 0)), (1.97, (0, 0, -.04)), (2.3, (0, 0, 0))],
            'hand.R.loc': [(0, (-.10, -.12, .05)), (.6, (-.10, -.14, -.04)), (.8, (-.10, -.18, .20)), (1.2, (-.10, -.16, .08)), (1.8, (-.10, -.16, .10)), (1.97, (-.10, -.15, -.02)), (2.3, (-.14, -.12, .10)), (4.2, (-.12, -.12, .06))],
            'hand.L.loc': [(0, (0, 0, 0)), (2.6, (0, 0, 0)), (3.0, (.0, -.06, .13)), (4.1, (.0, -.06, .13)), (4.6, (0, 0, 0))],
        }, extra=coin)


MOVES = {'alice': alice, 'mitzi': mitzi, 'victoria': victoria, 'hestia': hestia, 'charon': charon}
PROPS = {'mitzi': (-.70, -.42), 'victoria': (-.93, -.40), 'hestia': (-.93, -.40)}


def animate(k, tmp):
    """Rigs a character and keys its loop. Returns (frames, dimming per frame)."""
    a = MOVES[k.name]()
    T, tr = a['T'], a['tracks']
    F = round(T * FPS)
    if k.name in PROPS:
        k.prop = PROPS[k.name]
    if a.get('coin'):
        h = k.arms[-1][2]
        c = h + np.array([-.01, -.05, .085])
        k.bone = 'coin'
        k.pivots['coin'] = (c, 'hand.R')
        gold = mat(GOLD, .3, .8, emit=.35)
        k.disc(c, .062, .02, gold, np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]]), name='flip', bevel=.006)
        k.bone = None
    rig = Rig(k, a.get('grip', ()))
    socks = expressions(k, a['faces'], tmp, SKIN)
    ts = [i / FPS for i in range(F)]
    get = lambda n, t: ease(tr[n], t, T) if n in tr else np.zeros(3)
    pose = {n: np.array([get(n, t) for t in ts]) for n in
            ('head.rot', 'spine.rot', 'hips.loc', 'master.loc', 'prop.loc', 'prop.rot', 'hand.R.loc', 'hand.L.loc', 'item.R.rot', 'item.L.rot')}
    pose = {n: v for n, v in pose.items() if n.rsplit('.', 1)[0] in rig.rest}
    breath = np.array([wave(t, T, round(T / 2.4)) for t in ts])
    pose['hips.loc'][:, 2] += .006 * breath
    pose['head.rot'][:, 0] += .8 * breath

    # springs: hair and skirt lag behind the head, the body and any jump
    nod, turn, lean = (pose['head.rot'] + pose['spine.rot']).T
    rise = pose['master.loc'][:, 2] + pose['hips.loc'][:, 2]
    lag = lambda x, hz, d: spring(x, hz, d) - x
    for lvl, hz, d, g in (('hair.', 1.7, .28, 1), ('hair2.', 1.25, .24, .8)):
        n, u, l, r = lag(nod, hz, d), lag(turn, hz, d), lag(lean, hz, d), lag(rise, hz, d)
        up = .42 if lvl == 'hair.' else .22                # hang towards the ground
        for q, s in (('R', -1), ('L', 1), ('B', 0)):
            rot = np.zeros((F, 3))
            rot[:, 0] = g * (.55 * n + .30 * s * u) - up * nod + (18 * r if s == 0 else 0)
            rot[:, 2] = g * (.55 * l + (.25 * u if s == 0 else 0)) - up * lean - 75 * g * s * r
            if s:                                          # never swing into the cheeks
                rot[:, 2] = s * np.minimum(s * rot[:, 2], 7)
            else:
                rot[:, 0] = np.minimum(rot[:, 0], 14)
            pose[lvl + q + '.rot'] = np.clip(rot, -32, 32)
    body, tilt = pose['spine.rot'][:, 1], pose['spine.rot'][:, 2]
    pose['skirt.rot'] = np.stack([0 * body, 1.2 * lag(body, 1.8, .25), .8 * lag(tilt, 1.8, .25)], 1)
    puff = lag(rise, 2.2, .25)
    pose['skirt.scale'] = np.stack([1 + 1.1 * puff, 1 + 1.1 * puff, 1 + .4 * puff], 1)
    pose['spine.scale'] = np.stack([1 + .007 * breath, 1 + .012 * breath, 1 + 0 * breath], 1)
    if 'extra' in a:
        rows = [a['extra'](t, T) for t in ts]
        for n in rows[0]:
            pose[n] = np.array([r[n] for r in rows], float)

    bones = {n.rsplit('.', 1)[0] for n in pose}
    for i in range(F + 1):                                 # the last key repeats the first
        for b in sorted(bones):
            rig.key(i + 1, b, *(pose[f'{b}.{c}'][i % F] if f'{b}.{c}' in pose else dflt for c, dflt in (('rot', (0, 0, 0)), ('loc', (0, 0, 0)), ('scale', (1, 1, 1)))))
        now = [e for t, e in a['face'] if t <= (i % F) / FPS + 1e-6][-1]
        for e, s in socks.items():
            s.default_value = float(e == now)
            s.keyframe_insert('default_value', frame=i + 1)
    return F, [float(ease(a['dim'], t, T)[0]) if 'dim' in a else 0 for t in ts]
