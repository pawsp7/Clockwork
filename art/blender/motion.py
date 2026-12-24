"""Looping animations for the cast: each has an everyday one and three more (see MOVES).

Every track is a list of (seconds, value) keys, eased between and wrapped at the end of the loop.
Rotations are (nod down, turn to her left, lean to her left) in degrees; positions are offsets.
Hair and skirts follow by themselves, on springs.
"""
import math
import numpy as np
from cast import FACES, GOLD, OX_FACE, SKIN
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


def spring(x, hz, damp, drift=0):
    """Follows the looping signal x like a weight on a spring. drift: how much x gains per loop."""
    w, dt, y, v, out = 2 * math.pi * hz, 1 / FPS / 8, x[0], 0, []
    for _ in range(4):
        out = []
        for i in range(len(x)):
            out.append(y)
            for q in range(8):
                g = x[i] + (x[(i + 1) % len(x)] + (drift if i + 1 == len(x) else 0) - x[i]) * q / 8
                v += (w * w * (g - y) - 2 * damp * w * v) * dt
                y += v * dt
        y -= drift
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


# ---------------------------------------------------------------- three more each

def about_hand(tr, h, T):
    """Spear or staff turning in the hand: the rotation track, plus the shift that keeps the grip still."""
    def f(t, T_):
        x, z, y = np.radians(ease(tr, t, T))
        R = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]]) @ np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]])
        p = np.array([0, 0, h])
        return tuple(np.degrees([x, z, y])), p - R @ p
    return f


def alice_wave():
    f = FACES['alice']
    W = [(1.0 + .22 * i, (.30 + (.10 if i % 2 else -.03), -.08, .60)) for i in range(8)]
    return dict(T=3.5, faces={'blink': {**f, 'shut': BOTH}, 'smile': {**f, 'mouth': 'open', 'brow': (.02, .01)}, 'glee': {**f, 'shut': BOTH, 'happy': 1, 'mouth': 'open'}},
        face=[(0, None), (.4, 'blink'), (.5, 'smile'), (1.5, 'glee'), (2.4, 'smile'), (3.0, 'blink'), (3.12, None)],
        tracks={'head.rot': [(.2, (0, 0, 0)), (.8, (-2, 4, 10)), (1.6, (0, 4, 13)), (2.4, (-2, 4, 9)), (3.2, (0, 0, 0))],
                'spine.rot': [(.2, (0, 0, 0)), (.8, (-2, 3, -4)), (2.6, (-2, 3, -4)), (3.2, (0, 0, 0))],
                'master.loc': [(.62, (0, 0, 0)), (.82, (0, 0, .09)), (1.02, (0, 0, 0)), (1.5, (0, 0, 0)), (1.7, (0, 0, .07)), (1.9, (0, 0, 0))],
                'hips.loc': [(.3, (0, 0, 0)), (.6, (0, 0, -.045)), (.8, (0, 0, .01)), (1.08, (0, 0, -.04)), (1.3, (0, 0, 0)), (1.5, (0, 0, -.03)), (1.7, (0, 0, 0)), (1.96, (0, 0, -.035)), (2.25, (0, 0, 0))],
                'hand.L.loc': [(.3, (0, 0, 0)), *W, (3.25, (0, 0, 0))]})


def alice_twirl():
    f = FACES['alice']
    return dict(T=4, spin=360, stretch=.15, faces={'blink': {**f, 'shut': BOTH}, 'smile': {**f, 'mouth': 'open'}, 'glee': {**f, 'shut': BOTH, 'happy': 1, 'mouth': 'open'}},
        face=[(0, None), (.4, 'blink'), (.52, 'smile'), (1.0, 'glee'), (2.6, 'smile'), (3.4, 'blink'), (3.52, None)],
        tracks={'head.rot': [(.3, (0, 0, 0)), (.75, (3, 16, 4)), (1.3, (-5, -8, 5)), (2.2, (-3, -4, 4)), (2.65, (3, 6, -6)), (3.0, (-1, 0, 8)), (3.6, (0, 0, 0))],
                'spine.rot': [(.3, (0, 0, 0)), (.75, (4, 14, 0)), (1.3, (-3, -5, 3)), (2.3, (0, 0, -3)), (2.7, (3, 0, 3)), (3.5, (0, 0, 0))],
                'hips.loc': [(.3, (0, 0, 0)), (.75, (0, 0, -.06)), (1.1, (0, 0, .03)), (2.1, (0, 0, .03)), (2.45, (0, 0, -.05)), (2.9, (0, 0, 0))],
                'master.loc': [(.85, (0, 0, 0)), (1.35, (0, 0, .06)), (2.0, (0, 0, .05)), (2.35, (0, 0, 0))],
                'hand.R.loc': [(.3, (0, 0, 0)), (.75, (.10, -.05, -.05)), (1.25, (-.16, .10, .14)), (2.2, (-.14, .10, .12)), (2.9, (0, 0, 0))],
                'hand.L.loc': [(.3, (0, 0, 0)), (.75, (-.16, -.16, .10)), (1.25, (.22, .02, .46)), (2.2, (.22, .02, .44)), (3.0, (0, 0, 0))]},
        extra=lambda t, T: {'master.rot': (0, 360 * float(ease([(.72, 0), (2.4, 1), (T + 9, 1)], max(t, .72), T + 9)[0]), 0),
                            'item.R.rot': (0, 0, -38 * float(ease([(.8, 0), (1.3, 1), (2.0, 1), (2.45, -.45), (2.8, .25), (3.2, -.1), (3.6, 0)], t, T)[0]))})


def alice_ponder():
    f = FACES['alice']
    return dict(T=4.5, stretch=.15, faces={'hmm': {**f, 'mouth': 'smirk', 'brow': (-.02, .02), 'lid': .15}, 'shut': {**f, 'shut': BOTH, 'mouth': 'smirk'}, 'aha': {**f, 'mouth': 'gasp', 'brow': (.04, .03), 'eh': .19}, 'smile': {**f, 'mouth': 'open'}, 'blink': {**f, 'shut': BOTH}},
        face=[(0, None), (.4, 'blink'), (.52, 'hmm'), (1.35, 'shut'), (2.3, 'aha'), (2.75, 'smile'), (3.7, 'blink'), (3.82, None)],
        tracks={'head.rot': [(.3, (0, 0, 0)), (.9, (-4, -10, -12)), (1.4, (-4, -9, -12)), (1.95, (4, 6, 12)), (2.2, (6, 6, 11)), (2.42, (-7, 0, 0)), (2.9, (-1, 3, 5)), (3.6, (0, 3, 5)), (4.2, (0, 0, 0))],
                'spine.rot': [(.3, (0, 0, 0)), (.9, (0, -4, -3)), (1.95, (2, 2, 3)), (2.2, (4, 2, 2)), (2.42, (-4, 0, 0)), (3.0, (0, 0, 0))],
                'hips.loc': [(2.0, (0, 0, 0)), (2.2, (0, 0, -.04)), (2.42, (0, 0, .03)), (2.8, (0, 0, 0))],
                'master.loc': [(2.22, (0, 0, 0)), (2.42, (0, 0, .08)), (2.62, (0, 0, 0))],
                'hand.L.loc': [(.3, (0, 0, 0)), (.9, (-.22, -.44, .60)), (2.2, (-.22, -.44, .58)), (2.45, (.20, -.18, .72)), (3.4, (.20, -.18, .69)), (4.1, (0, 0, 0))]})


def mitzi_wink():
    f = FACES['mitzi']
    return dict(T=3.5, grip=('R',), faces={'half': {**f, 'lid': .25, 'mouth': 'smile'}, 'wink': {**f, 'shut': (1,), 'happy': 1, 'mouth': 'tongue', 'brow': (.01, .02)}, 'blink': {**f, 'shut': BOTH}},
        face=[(0, None), (.35, 'blink'), (.47, 'half'), (1.05, 'wink'), (2.35, None), (2.9, 'blink'), (3.02, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.6, (5, -8, -7)), (.95, (6, -8, -8)), (1.2, (-3, 8, 15)), (1.45, (-1, 7, 12)), (2.2, (-1, 7, 13)), (2.8, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.6, (3, -4, -3)), (1.2, (4, 4, 6)), (2.2, (4, 4, 6)), (2.8, (0, 0, 0))],
                'hips.loc': [(0, (0, 0, 0)), (.6, (.03, 0, -.03)), (.95, (.03, 0, -.035)), (1.2, (-.06, 0, .015)), (2.2, (-.055, 0, 0)), (2.8, (0, 0, 0))],
                'hand.L.loc': [(.3, (0, 0, 0)), (.75, (.12, 0, .05)), (1.2, (.40, -.12, .56)), (1.45, (.36, -.12, .52)), (2.2, (.37, -.12, .53)), (2.9, (0, 0, 0))]})


def mitzi_giggle():
    f = FACES['mitzi']
    sh = [(.9 + .17 * i, (3 if i % 2 else -2, 0, 5 if i % 4 < 2 else 1)) for i in range(11)]
    return dict(T=3.5, grip=('R',), stretch=.15, faces={'laugh': {**f, 'shut': BOTH, 'happy': 1}, 'big': {**f, 'shut': BOTH, 'happy': 1, 'mouth': 'yawn', 'brow': (.02, .01)}, 'peek': {**f, 'shut': (-1,), 'happy': 1}, 'blink': {**f, 'shut': BOTH}},
        face=[(0, None), (.5, 'laugh'), (1.05, 'big'), (1.9, 'laugh'), (2.6, 'peek'), (2.95, None)],
        tracks={'head.rot': [(.3, (0, 0, 0)), (.6, (7, -3, -4)), *[(t, (a, b, c + 2)) for t, (a, b, c) in sh], (3.1, (0, 0, 0))],
                'spine.rot': [(.3, (0, 0, 0)), (.7, (6, -3, 2)), (1.4, (2, -3, 2)), (2.0, (7, -3, 3)), (3.0, (0, 0, 0))],
                'hips.loc': [(.6, (0, 0, 0)), *[(.9 + .17 * i, (0, 0, .018 if i % 2 else -.02)) for i in range(11)], (3.0, (0, 0, 0))],
                'hand.L.loc': [(.3, (0, 0, 0)), (.8, (-.16, -.30, .50)), (2.5, (-.16, -.30, .50)), (3.1, (0, 0, 0))]})


def mitzi_lift():
    """One hand, no effort: up in an arc over her head and onto her shoulder, where she yawns under it."""
    f = FACES['mitzi']
    foot, grip = np.array([*PROPS['mitzi'], 0]), np.array([-.66, -.36, .98])
    via = np.polyfit((0, .37, .74, 1), (grip, (-.62, -.64, 1.20), (-.80, -.52, 1.46), (-.50, -.50, 1.14)), 3)      # her hand
    swing = [(.70, 0), (1.36, 1.03), (1.56, 1), (2.0, 1), (2.18, .92), (2.36, 1.02), (2.5, 1), (3.62, 1), (4.28, 0)]

    def carry(t, T):
        q = float(ease(swing, t, T)[0])
        rot = (-225 * q, 39 * q * q, -34 * math.sin(math.pi * min(1, max(0, q)) ** 2))
        c, s = np.cos(np.radians(rot)), np.sin(np.radians(rot))
        R = np.array([[c[1], -s[1], 0], [s[1], c[1], 0], [0, 0, 1]]) @ np.array([[c[2], 0, s[2]], [0, 1, 0], [-s[2], 0, c[2]]]) @ np.array([[1, 0, 0], [0, c[0], -s[0]], [0, s[0], c[0]]])
        return {'prop.rot': rot, 'prop.loc': tuple(via.T @ [q ** 3, q * q, q, 1] - foot - R @ (grip - foot))}
    return dict(T=5, grip=('R',), stretch=.3, faces={'smug': {**f, 'lid': .30, 'mouth': 'smirk', 'browup': {1: .03}}, 'grin': {**f, 'shut': BOTH, 'happy': 1}, 'yawn': {**f, 'shut': BOTH, 'mouth': 'yawn', 'brow': (.03, .0)}, 'wink': {**f, 'shut': (1,), 'happy': 1, 'mouth': 'tongue'}, 'blink': {**f, 'shut': BOTH}},
        face=[(0, None), (.3, 'blink'), (.42, 'smug'), (1.42, 'grin'), (2.05, 'smug'), (2.62, 'yawn'), (3.38, 'smug'), (4.32, 'wink'), (4.88, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.55, (5, -14, -4)), (.98, (-7, -6, 4)), (1.42, (2, 4, 9)), (2.1, (0, 5, 7)), (2.55, (0, 3, 5)), (3.0, (-10, 4, 7)), (3.5, (1, 0, 3)), (3.9, (2, -10, -2)), (4.34, (4, 4, 11)), (4.75, (0, 2, 7))],
                'spine.rot': [(0, (0, 0, 0)), (.6, (4, -10, -4)), (1.0, (-3, 6, 3)), (1.42, (2, 2, -4)), (1.7, (0, 2, -2)), (2.6, (0, 2, -2)), (3.0, (-5, 2, 0)), (3.55, (0, 0, -2)), (4.28, (4, -4, -2)), (4.7, (0, 0, 0))],
                'hips.loc': [(.3, (0, 0, 0)), (.65, (0, 0, -.03)), (1.0, (.02, 0, .03)), (1.42, (.02, 0, -.045)), (1.7, (.02, 0, 0)), (2.18, (.02, 0, .012)), (2.36, (.02, 0, -.018)), (2.55, (.02, 0, 0)), (4.28, (0, 0, -.02)), (4.6, (0, 0, 0))],
                'hand.L.loc': [(.3, (0, 0, 0)), (1.0, (.20, .04, .10)), (1.5, (.26, -.06, .34)), (2.1, (.24, -.06, .30)), (2.65, (-.16, -.30, .50)), (3.3, (-.16, -.30, .50)), (4.0, (.06, 0, .04)), (4.6, (0, 0, 0))]},
        push=[(1.12, 0), (1.42, 1), (3.64, 1), (3.95, 0)], extra=carry)      # and it shoves her curls aside


GLASS = (.33, -.23, .93)


def wineglass(k):
    x, y, z = GLASS
    y -= .055
    s = 1.35                                               # a generous pour
    k.bone = 'item.L'
    g = mat('#f4f6fa', .03, trans=1)
    k.lathe([(z - .13 * s, .001 * s, .001 * s), (z - .13 * s, .075 * s, .075 * s), (z - .118 * s, .06 * s, .06 * s), (z - .10 * s, .014 * s, .014 * s), (z + .07 * s, .012 * s, .012 * s), (z + .095 * s, .045 * s, .045 * s), (z + .16 * s, .092 * s, .092 * s), (z + .25 * s, .098 * s, .098 * s), (z + .33 * s, .078 * s, .078 * s)], g, 40, c=(x, y), name='glass', solid=.005)
    k.lathe([(z + .088 * s, .001 * s, .001 * s), (z + .10 * s, .042 * s, .042 * s), (z + .16 * s, .084 * s, .084 * s), (z + .215 * s, .090 * s, .090 * s), (z + .216 * s, .001 * s, .001 * s)], mat('#7a0a1e', .08, coat=1, emit=.12), 40, c=(x, y), name='wine')
    k.bone = None


def victoria_wine():
    """Off duty for four seconds."""
    f = FACES['victoria']
    return dict(T=5, grip=('R',), stretch=.3, setup=wineglass, faces={
        'half': {**f, 'lid': .32, 'brow': (-.005, .0)}, 'sip': {**f, 'shut': BOTH, 'mouth': 'none', 'blusha': 150}, 'sigh': {**f, 'shut': BOTH, 'mouth': 'smile', 'blusha': 200, 'brow': (.015, -.005)}, 'warm': {**f, 'lid': .3, 'mouth': 'smile', 'blusha': 190, 'brow': (.01, .0)}, 'blink': {**f, 'shut': BOTH}},
        face=[(0, None), (.3, 'half'), (1.2, 'sip'), (2.75, 'sigh'), (3.5, 'warm'), (4.35, 'blink'), (4.5, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.6, (6, 12, 2)), (1.0, (6, 11, 2)), (1.45, (9, 6, 0)), (2.0, (-7, 5, 0)), (2.35, (-8, 5, 0)), (2.8, (3, 2, -4)), (3.6, (0, 5, 8)), (4.1, (0, 5, 8)), (4.7, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (1.0, (2, -7, 0)), (1.45, (3, -14, 0)), (2.0, (-5, -14, 0)), (2.35, (-6, -14, 0)), (2.9, (2, -2, -1)), (3.6, (0, 0, 3)), (4.7, (0, 0, 0))],
                'hips.loc': [(1.0, (0, 0, 0)), (2.1, (0, 0, .02)), (2.85, (0, 0, -.03)), (3.6, (.02, 0, 0)), (4.7, (0, 0, 0))],
                'hand.L.loc': [(0, (.12, -.10, .18)), (.6, (.10, -.14, .28)), (1.0, (.08, -.20, .30)), (1.45, (-.06, -.60, .38)), (2.0, (-.07, -.62, .50)), (2.35, (-.07, -.62, .51)), (2.8, (.05, -.32, .32)), (3.6, (.16, -.12, .24)), (4.7, (.12, -.10, .18))],
                'item.L.rot': [(0, (0, 0, 0)), (.45, (0, 0, 9)), (.7, (0, 0, -8)), (.95, (0, 0, 4)), (1.45, (-12, 0, 0)), (2.0, (-52, 0, 0)), (2.35, (-56, 0, 0)), (2.8, (0, 0, 0)), (3.6, (0, 0, 9)), (4.7, (0, 0, 0))]})


def victoria_hair_toss():
    f = FACES['victoria']
    return dict(T=4, grip=('R',), stretch=.2, faces={'shut': {**f, 'shut': BOTH, 'mouth': 'smile', 'brow': (-.01, .015)}, 'haughty': {**f, 'lid': .36, 'mouth': 'smirk', 'browup': {1: .035}}, 'blink': {**f, 'shut': BOTH}},
        face=[(0, None), (.4, 'shut'), (1.55, 'haughty'), (3.3, 'blink'), (3.45, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.7, (9, 14, 12)), (1.05, (9, 15, 13)), (1.4, (-9, -20, -9)), (1.75, (-6, -10, -4)), (2.9, (-6, -9, -3)), (3.6, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.7, (3, 5, 3)), (1.05, (3, 5, 3)), (1.4, (-4, -9, -2)), (2.9, (-3, -5, -2)), (3.6, (0, 0, 0))],
                'hips.loc': [(.3, (0, 0, 0)), (1.0, (0, 0, -.03)), (1.4, (.04, 0, .02)), (2.9, (.04, 0, .0)), (3.6, (0, 0, 0))],
                'hand.L.loc': [(.2, (0, 0, 0)), (.85, (.42, -.02, .62)), (1.1, (.44, -.02, .60)), (1.4, (.62, .10, .52)), (1.8, (.50, .12, .30)), (2.3, (.18, .02, .10)), (3.0, (.16, .0, .10)), (3.6, (0, 0, 0))]})


def victoria_challenge():
    f = FACES['victoria']
    T = 4
    turn = about_hand([(.45, (0, 0, 0)), (.95, (-14, 0, -8)), (1.2, (-14, 0, -8)), (1.42, (66, 0, 9)), (2.6, (64, 0, 9)), (3.3, (0, 0, 0))], 1.12, T)
    push = [(.45, (0, 0, 0)), (.95, (0, .16, .10)), (1.2, (0, .17, .10)), (1.42, (.05, -.14, .10)), (2.6, (.05, -.12, .10)), (3.3, (0, 0, 0))]
    return dict(T=T, grip=('R',), stretch=.2, faces={'glare': {**f, 'lid': .24, 'brow': (-.055, .025)}, 'shout': {**f, 'lid': .1, 'brow': (-.06, .03), 'mouth': 'open'}, 'blink': {**f, 'shut': BOTH}},
        face=[(0, None), (.4, 'blink'), (.52, 'glare'), (1.33, 'shout'), (1.95, 'glare'), (3.05, 'blink'), (3.2, None)],
        tracks={'head.rot': [(.3, (0, 0, 0)), (.95, (5, 8, 0)), (1.2, (5, 8, 0)), (1.42, (5, 4, 3)), (2.6, (5, 4, 3)), (3.4, (0, 0, 0))],
                'spine.rot': [(.3, (0, 0, 0)), (.95, (-3, -16, 0)), (1.2, (-3, -17, 0)), (1.42, (8, 13, 0)), (2.6, (7, 11, 0)), (3.4, (0, 0, 0))],
                'hips.loc': [(.3, (0, 0, 0)), (.95, (0, .04, -.05)), (1.42, (0, -.05, -.07)), (2.6, (0, -.045, -.065)), (3.4, (0, 0, 0))],
                'hand.L.loc': [(.3, (0, 0, 0)), (.95, (.10, -.12, .12)), (1.42, (.34, .18, .14)), (2.6, (.32, .18, .13)), (3.4, (0, 0, 0))]},
        extra=lambda t, T_: (lambda q: {'prop.rot': q[0], 'prop.loc': tuple(q[1] + ease(push, t, T))})(turn(t, T)))


def flicker(t, T, s=1):
    return {'flame.scale': (s * (1 + .10 * wave(t, T, 13)), s * (1 + .10 * wave(t, T, 13)), s * (1 + .14 * wave(t, T, 17, .2) + .07 * wave(t, T, 23))), 'flame.rot': (5 * wave(t, T, 7), 0, 7 * wave(t, T, 9, .3))}


def hestia_bless():
    f = FACES['hestia']
    return dict(T=5, grip=('R',), faces={'pray': {**f, 'shut': BOTH}, 'kind': {**f, 'shut': BOTH, 'happy': 1}, 'blink': {**f, 'shut': BOTH}},
        face=[(0, None), (.5, 'pray'), (2.2, None), (2.7, 'kind'), (3.9, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (1.0, (12, 6, 0)), (1.6, (12, 6, 0)), (2.3, (-3, 0, 0)), (3.0, (2, -5, -9)), (3.7, (2, -5, -9)), (4.6, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (1.0, (5, 3, 0)), (2.3, (-3, 0, 0)), (3.7, (1, -2, -2)), (4.6, (0, 0, 0))],
                'hips.loc': [(0, (0, 0, 0)), (1.0, (0, 0, -.03)), (2.3, (0, 0, .02)), (4.6, (0, 0, 0))],
                'hand.L.loc': [(0, (0, 0, 0)), (1.0, (-.12, -.06, .0)), (1.6, (-.12, -.06, .0)), (2.4, (.22, -.12, .26)), (2.9, (.30, -.08, .20)), (3.4, (.14, -.12, .20)), (3.9, (.22, -.10, .24)), (4.7, (0, 0, 0))]},
        extra=lambda t, T: flicker(t, T, 1 + .45 * float(ease([(1.7, 0), (2.4, 1), (3.8, 1), (4.5, 0)], t, T)[0])))


def hestia_laugh():
    """Quietly, at first."""
    f = FACES['hestia']
    ox = {**f, 'iris': ('#6a0008', '#e01020', '#ff6a50'), 'brow': (-.045, .02), 'lid': .34, 'mouth': 'open'}
    sh = [(1.5 + .16 * i, (-9 if i % 2 else -5, 0, 4)) for i in range(11)]
    dark = [(1.1, 0), (1.6, .75), (3.2, .75), (3.8, 0)]
    return dict(T=4.5, grip=('R',), stretch=.2, dim=dark, faces={'shut': {**f, 'shut': BOTH, 'happy': 1}, 'laugh': {**f, 'shut': BOTH, 'happy': 1, 'mouth': 'open'}, 'ox': ox, 'blink': {**f, 'shut': BOTH}},
        face=[(0, None), (.4, 'shut'), (1.4, 'laugh'), (2.5, 'ox'), (3.45, 'blink'), (3.7, None)],
        tracks={'head.rot': [(.2, (0, 0, 0)), (.8, (11, 0, 0)), (1.2, (12, 0, 0)), *sh, (3.35, (5, 0, 5)), (4.0, (0, 0, 0))],
                'spine.rot': [(.2, (0, 0, 0)), (.8, (5, 0, 0)), (1.5, (-5, 0, 1)), (3.1, (-4, 0, 1)), (4.0, (0, 0, 0))],
                'hips.loc': [(1.3, (0, 0, 0)), *[(1.5 + .16 * i, (0, 0, .014 if i % 2 else -.012)) for i in range(11)], (3.4, (0, 0, 0))],
                'hand.L.loc': [(.3, (0, 0, 0)), (1.5, (.16, .02, .05)), (3.1, (.16, .02, .05)), (4.0, (0, 0, 0))]},
        extra=lambda t, T: flicker(t, T, 1 + .8 * float(ease(dark, t, T)[0])))


def hestia_snuff():
    """Blows out her candle. It doesn't get as dark as it should."""
    f = FACES['hestia']
    ox = {**f, 'iris': ('#a00010', '#ff1828', '#ff9a78'), 'brow': (-.045, .02), 'lid': .3}
    dark = [(1.42, 0), (1.62, 1), (3.35, 1), (3.6, 0)]
    out = [(1.40, 1), (1.52, .02), (3.3, .02), (3.42, 1.7), (3.8, 1)]
    return dict(T=5, grip=('R',), stretch=.2, dim=dark, faces={'blow': {**f, 'shut': BOTH, 'mouth': 'o', 'blusha': 90}, 'shut': {**f, 'shut': BOTH}, 'ox': ox, 'blink': {**f, 'shut': BOTH}},
        face=[(0, None), (.8, 'blow'), (1.65, 'shut'), (2.15, 'ox'), (3.3, 'shut'), (3.75, None), (4.4, 'blink'), (4.52, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.7, (2, 15, 4)), (1.1, (-4, 16, 4)), (1.4, (10, 19, 5)), (1.7, (8, 16, 4)), (2.3, (4, 0, 10)), (3.2, (4, 0, 12)), (3.8, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.7, (1, 5, 0)), (1.1, (-3, 5, 0)), (1.4, (6, 6, 0)), (2.3, (3, 0, 0)), (3.2, (4, 0, 0)), (3.9, (0, 0, 0))],
                'hand.L.loc': [(0, (0, 0, 0)), (1.0, (.0, -.22, .10)), (1.6, (.0, -.22, .10)), (2.4, (.06, -.10, .02)), (3.2, (.06, -.10, .02)), (4.0, (0, 0, 0))]},
        extra=lambda t, T: flicker(t, T, float(ease(out, t, T)[0])))


def passenger(t, T, n=2):
    return {'passenger.loc': (0, 0, .008 * wave(t, T, n * 2)), 'passenger.rot': (0, 0, 9 * wave(t, T, n))}


def charon_smirk():
    f = FACES['charon']
    return dict(T=4, faces={'blink': {**f, 'shut': BOTH}, 'smirk': {**f, 'mouth': 'smirk', 'lid': .3, 'browup': {1: .05, -1: -.015}, 'freckles': True}, 'look': {**f, 'mouth': 'smile', 'lid': .12}},
        face=[(0, None), (.45, 'blink'), (.6, 'look'), (1.15, 'smirk'), (3.1, 'blink'), (3.25, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.55, (6, -9, 0)), (1.0, (7, -9, 0)), (1.5, (4, 9, 9)), (2.7, (3, 11, 12)), (3.5, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.9, (3, -4, 0)), (1.5, (-3, 5, 4)), (2.7, (-3, 6, 5)), (3.5, (0, 0, 0))],
                'hips.loc': [(.9, (0, 0, -.02)), (1.5, (-.05, 0, .01)), (2.7, (-.05, 0, .0)), (3.5, (0, 0, 0)), (3.9, (0, 0, 0))],
                'hand.R.loc': [(0, (0, 0, 0)), (1.0, (-.02, 0, -.03)), (1.6, (-.06, .20, .0)), (2.7, (-.06, .20, .0)), (3.5, (0, 0, 0))],
                'hand.L.loc': [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.6, (.08, -.05, .16)), (2.0, (.08, -.05, .13)), (2.7, (.08, -.05, .14)), (3.5, (0, 0, 0))],
                'item.L.rot': [(1.0, (0, 0, 0)), (1.6, (0, 0, 14)), (1.95, (0, 0, -9)), (2.25, (0, 0, 7)), (2.6, (0, 0, 0))]}, extra=passenger)


def charon_shrug():
    f = FACES['charon']
    return dict(T=4, stretch=.15, faces={'blink': {**f, 'shut': BOTH}, 'well': {**f, 'mouth': 'smirk', 'brow': (.05, .03), 'lid': .12}, 'shut': {**f, 'shut': BOTH, 'mouth': 'smirk', 'brow': (.05, .03)}, 'talk': {**f, 'mouth': 'open'}},
        face=[(0, None), (.4, 'talk'), (.6, None), (.75, 'talk'), (.95, 'blink'), (1.05, 'well'), (1.6, 'shut'), (2.4, 'well'), (2.8, 'talk'), (3.2, 'blink'), (3.32, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.5, (2, 8, 0)), (.85, (2, -8, 0)), (1.25, (1, 4, 14)), (2.1, (1, 4, 15)), (2.6, (0, -3, -6)), (3.4, (0, 0, 0))],
                'spine.rot': [(.6, (0, 0, 0)), (1.25, (-4, 0, 3)), (2.1, (-4, 0, 3)), (2.8, (0, 0, 0))],
                'hips.loc': [(.7, (0, 0, 0)), (.95, (0, 0, -.04)), (1.25, (0, 0, .025)), (2.1, (0, 0, .015)), (2.45, (0, 0, -.03)), (2.9, (0, 0, 0))],
                'hand.R.loc': [(.6, (0, 0, 0)), (1.25, (-.44, -.08, .32)), (1.5, (-.42, -.08, .28)), (2.1, (-.42, -.08, .29)), (2.8, (0, 0, 0))],
                'hand.L.loc': [(.6, (0, 0, 0)), (1.25, (.26, .06, .20)), (1.5, (.25, .06, .16)), (2.1, (.25, .06, .17)), (2.8, (0, 0, 0))],
                'item.L.rot': [(.7, (0, 0, 0)), (1.25, (0, 0, 16)), (2.1, (0, 0, 13)), (2.5, (0, 0, -8)), (2.8, (0, 0, 4)), (3.1, (0, 0, 0))]}, extra=passenger)


def charon_bow():
    f = FACES['charon']
    return dict(T=4.5, stretch=.15, faces={'blink': {**f, 'shut': BOTH}, 'grand': {**f, 'shut': BOTH, 'happy': 1, 'mouth': 'open'}, 'up': {**f, 'mouth': 'smirk', 'browup': {1: .04}, 'lid': .15}, 'talk': {**f, 'mouth': 'open', 'brow': (.03, .03)}},
        face=[(0, None), (.3, 'talk'), (1.0, 'grand'), (2.45, 'up'), (3.6, 'blink'), (3.72, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.75, (-6, 4, 5)), (1.5, (15, -4, -6)), (2.2, (14, -4, -6)), (2.55, (-6, -4, -8)), (3.0, (-7, -4, -8)), (3.8, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.75, (-7, 4, 2)), (1.5, (24, -8, -3)), (2.2, (24, -8, -3)), (2.6, (16, -6, -2)), (3.0, (14, -6, -2)), (3.8, (0, 0, 0))],
                'hips.loc': [(0, (0, 0, 0)), (.75, (0, 0, .025)), (1.5, (0, .07, -.07)), (2.2, (0, .07, -.07)), (3.0, (0, .05, -.05)), (3.8, (0, 0, 0))],
                'hand.R.loc': [(0, (0, 0, 0)), (.75, (-.46, -.06, .50)), (1.05, (-.36, -.28, .42)), (1.5, (.20, -.16, .22)), (2.3, (.20, -.16, .22)), (2.7, (.12, -.16, .20)), (3.8, (0, 0, 0))],
                'hand.L.loc': [(0, (0, 0, 0)), (.75, (.10, .08, .12)), (1.5, (.32, .30, .34)), (2.3, (.32, .30, .34)), (3.0, (.25, .22, .26)), (3.8, (0, 0, 0))],
                'item.L.rot': [(.75, (0, 0, 0)), (1.5, (-16, 0, 8)), (2.2, (-16, 0, 6)), (3.0, (-10, 0, 0)), (3.8, (0, 0, 0))]}, extra=passenger)


def wingbeat(t, T, n, deg, phase=0):
    b = wave(t, T, n, phase)
    return {'wing.L.rot': (0, 4 * b, -deg * b), 'wing.R.rot': (0, -4 * b, deg * b)}


def drift_pages(t, T, count=4):
    return {f'page.{i}.{c}': v for i in range(count) for c, v in (('loc', (.05 * wave(t, T, 1, .3 * i), 0, .09 * wave(t, T, 1, .27 * i + .1))), ('rot', (0, 14 * wave(t, T, 1, .4 * i), 10 * wave(t, T, 1, .2 * i))))}


def hestia_unveiled():
    """The same prayer, without the mask."""
    f = OX_FACE
    a = hestia()
    a.update(faces={'blink': {**f, 'shut': BOTH}, 'ox': {**f, 'mouth': 'open', 'lid': .12}})
    return a


def hestia_ascendant():
    """Lifts off the ground, arms open."""
    f = {**OX_FACE, 'lid': .16, 'mouth': 'open', 'brow': (-.06, .035)}
    return dict(T=6, stretch=.15, faces={'blink': {**f, 'shut': BOTH}, 'laugh': {**f, 'shut': BOTH, 'happy': 1}},
        face=[(0, None), (1.4, 'blink'), (1.52, None), (3.3, 'laugh'), (4.5, None)],
        tracks={'head.rot': [(0, (2, -6, -3)), (1.6, (4, 8, 5)), (3.2, (-4, 0, 0)), (4.4, (-7, 0, 3))],
                'spine.rot': [(0, (1, -3, 0)), (1.6, (1, 4, 0)), (3.2, (-3, 0, 0)), (4.4, (-5, 0, 0))],
                'master.loc': [(0, (0, 0, .03)), (1.5, (0, 0, .12)), (3.0, (0, 0, .05)), (4.5, (0, 0, .16))],
                'hand.R.loc': [(0, (0, 0, 0)), (2.0, (-.04, -.06, -.12)), (4.3, (-.06, .06, .12))],
                'hand.L.loc': [(0, (0, 0, 0)), (2.0, (.04, -.06, -.12)), (4.3, (.06, .06, .12))]},
        extra=lambda t, T: {**wingbeat(t, T, 2, 8), **drift_pages(t, T), 'halo.rot': (3 * wave(t, T, 1), 30 * t / T, 3 * wave(t, T, 1, .25))})


def ox_idle(awake):
    def f():
        x = dict(FACES['hestia'], ex=.285, ez=.02, mouth='none', blusha=0, browcol='#c9c2d6', bz=.27, brow=(-.07, .035))
        head = [(0, (0, 0, 0)), (1.4, (4, -7, -2)), (3.0, (-3, 3, 2)), (4.6, (5, 8, 3))] if not awake else [(0, (0, 0, 0)), (1.0, (12, -8, -5)), (1.5, (-9, 4, 4)), (2.4, (-6, 8, 5)), (3.4, (10, -4, -3)), (4.6, (3, 2, 0))]
        return dict(T=6, faces={'blink': {**x, 'shut': BOTH}} if awake else {}, face=[(0, None), (2.9, 'blink'), (3.03, None)] if awake else [(0, None)],
            tracks={'head.rot': head, 'spine.rot': [(0, (0, 0, 0)), (3.0, (-1, 0, .6))]},
            extra=lambda t, T: {**wingbeat(t, T, 1 if not awake else 3, 7 if not awake else 9), **drift_pages(t, T),
                                'halo.loc': (0, 0, .03 * wave(t, T, 1)), 'halo.rot': (0, 30 * t / T, 0)})
    return f


def alice_later(patch):
    """The same girl, further down: no more marvelling. Chin up after the fire; after the ruins, very still."""
    def f():
        c = FACES['alice_patch' if patch else 'alice_short']
        head, spine = ((7, 8, -5), (3, 7, -2)) if patch else ((-4, -9, 5), (-2, -7, 2))
        return dict(T=4.8, faces={'blink': {**c, 'shut': (-1,) if patch else BOTH}}, face=[(0, None), (3.0, 'blink'), (3.12, None)],
                    tracks={'head.rot': [(0, head)], 'spine.rot': [(0, spine)]})
    return f


MOVES = {
    'alice_short': dict(idle=alice_later(False)),
    'alice_patch': dict(idle=alice_later(True)),
    'alice': dict(idle=alice, wave=alice_wave, twirl=alice_twirl, ponder=alice_ponder),
    'mitzi': dict(idle=mitzi, wink=mitzi_wink, giggle=mitzi_giggle, lift=mitzi_lift),
    'victoria': dict(idle=victoria, wine=victoria_wine, hair_toss=victoria_hair_toss, challenge=victoria_challenge),
    'hestia': dict(idle=hestia, bless=hestia_bless, laugh=hestia_laugh, snuff=hestia_snuff),
    'charon': dict(idle=charon, smirk=charon_smirk, shrug=charon_shrug, bow=charon_bow),
    'hestia_unveiled': dict(idle=hestia_unveiled),
    'hestia_ascendant': dict(idle=hestia_ascendant),
    'white_ox': dict(idle=ox_idle(False)),
    'white_ox_open': dict(idle=ox_idle(True)),
}
PROPS = {'mitzi': (-.70, -.42), 'victoria': (-.93, -.40), 'hestia': (-.93, -.40), 'hestia_unveiled': (-.93, -.40)}


def animate(k, tmp, move=None):
    """Rigs a character and keys its loop. Returns (frames, dimming per frame)."""
    a = MOVES[k.name][move or 'idle']()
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
    if 'setup' in a:
        a['setup'](k)
    rig = Rig(k, a.get('grip', ()), a.get('stretch', .08))
    socks = expressions(k, a['faces'], tmp, SKIN)
    ts = [i / FPS for i in range(F)]
    get = lambda n, t: ease(tr[n], t, T) if n in tr else np.zeros(3)
    pose = {n: np.array([get(n, t) for t in ts]) for n in
            ('head.rot', 'spine.rot', 'hips.loc', 'master.loc', 'master.rot', 'prop.loc', 'prop.rot', 'hand.R.loc', 'hand.L.loc', 'item.R.rot', 'item.L.rot')}
    pose = {n: v for n, v in pose.items() if n.rsplit('.', 1)[0] in rig.rest}
    breath = np.array([wave(t, T, round(T / 2.4)) for t in ts])
    pose['hips.loc'][:, 2] += .006 * breath
    pose['head.rot'][:, 0] += .8 * breath

    if 'extra' in a:
        rows = [a['extra'](t, T) for t in ts]
        for n in rows[0]:
            pose[n] = np.array([r[n] for r in rows], float)

    # springs: hair and skirt lag behind the head, the body and any jump
    nod, turn, lean = (pose['head.rot'] + pose['spine.rot']).T
    rise = pose['master.loc'][:, 2] + pose['hips.loc'][:, 2]
    drift = a.get('spin', 0)                               # degrees turned on the spot by the end of the loop
    turn = turn + pose['master.rot'][:, 1]
    whirl = np.abs(np.diff(np.r_[turn, turn[0] + drift]))
    whirl = np.convolve(np.r_[whirl[-3:], whirl, whirl[:3]], np.ones(7) / 7, 'valid') if drift else whirl * 0
    lag = lambda x, hz, d: spring(x, hz, d, drift if x is turn else 0) - x
    for lvl, hz, d, g in (('hair.', 1.7, .28, 1), ('hair2.', 1.25, .24, .8)):
        n, u, l, r = lag(nod, hz, d), lag(turn, hz, d), lag(lean, hz, d), lag(rise, hz, d)
        up = .42 if lvl == 'hair.' else .22                # hang towards the ground
        for q, s in (('R', -1), ('L', 1), ('B', 0)):
            rot = np.zeros((F, 3))
            rot[:, 0] = g * (.55 * n + .30 * s * u) - up * nod + (18 * r if s == 0 else 0)
            rot[:, 2] = g * (.55 * l + (.25 * u if s == 0 else 0)) - up * lean - 75 * g * s * r
            rot[:, 2] -= s * np.minimum(24, 1.7 * whirl)   # flung outwards by a twirl
            if s:                                          # never swing into the cheeks
                rot[:, 2] = s * np.minimum(s * rot[:, 2], 7)
            else:
                rot[:, 0] = np.minimum(rot[:, 0], 14)
            if q == 'R' and 'push' in a:
                rot[:, 0] += (24 if lvl == 'hair.' else 6) * np.array([ease(a['push'], t, T)[0] for t in ts])
            pose[lvl + q + '.rot'] = np.clip(rot, -32, 32)
    body, tilt = pose['spine.rot'][:, 1], pose['spine.rot'][:, 2]
    pose['skirt.rot'] = np.stack([0 * body, 1.2 * lag(body, 1.8, .25), .8 * lag(tilt, 1.8, .25)], 1)
    puff = lag(rise, 2.2, .25) + np.minimum(.25, .016 * whirl)
    pose['skirt.scale'] = np.stack([1 + 1.1 * puff, 1 + 1.1 * puff, 1 + .4 * puff], 1)
    pose['spine.scale'] = np.stack([1 + .007 * breath, 1 + .012 * breath, 1 + 0 * breath], 1)
    bones = {n.rsplit('.', 1)[0] for n in pose}
    for i in range(F + 1):                                 # the last key repeats the first
        for b in sorted(bones):
            rig.key(i + 1, b, *(pose[f'{b}.{c}'][i % F] if f'{b}.{c}' in pose else dflt for c, dflt in (('rot', (0, 0, 0)), ('loc', (0, 0, 0)), ('scale', (1, 1, 1)))))
        now = [e for t, e in a['face'] if t <= (i % F) / FPS + 1e-6][-1]
        for e, s in socks.items():
            s.default_value = float(e == now)
            s.keyframe_insert('default_value', frame=i + 1)
    return F, [float(ease(a['dim'], t, T)[0]) if 'dim' in a else 0 for t in ts]
