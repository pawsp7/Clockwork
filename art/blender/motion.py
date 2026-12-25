"""Looping animations for the cast: each has an everyday one and several more (see MOVES).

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


def spread(up=0, back=0):
    """Both wings at once: raised by `up` degrees, and swung back (or, below zero, folded forward around her)."""
    return {'wing.L.rot': (0, back, -up), 'wing.R.rot': (0, -back, up)}


def unveiled_stare():
    """Tilts her head a little too far, and does not blink."""
    f = OX_FACE
    dark = [(.7, 0), (1.5, .8), (3.3, .8), (3.9, 0)]
    return dict(T=5, grip=('R',), dim=dark, faces={'blink': {**f, 'shut': BOTH}, 'wide': {**f, 'lid': .04, 'eh': .19, 'brow': (-.03, .02)}, 'grin': {**f, 'lid': .10, 'mouth': 'open'}},
        face=[(0, None), (.55, 'blink'), (.72, 'wide'), (2.5, 'grin'), (3.6, 'blink'), (3.8, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.6, (6, 0, -3)), (1.7, (3, 4, 21)), (2.45, (3, 4, 22)), (2.6, (5, 4, 27)), (3.4, (5, 4, 26)), (4.0, (0, 0, -2)), (4.6, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (1.7, (7, 2, 0)), (3.4, (10, 2, 0)), (4.2, (0, 0, 0))],
                'hips.loc': [(0, (0, 0, 0)), (1.7, (-.07, 0, 0)), (3.4, (-.08, 0, 0)), (4.3, (0, 0, 0))],
                'hand.L.loc': [(0, (0, 0, 0)), (1.6, (.14, -.04, -.10)), (3.4, (.14, -.04, -.10)), (4.3, (0, 0, 0))]},
        extra=lambda t, T: flicker(t, T, 1 - .45 * float(ease(dark, t, T)[0])))


def unveiled_flare():
    """Lifts the candle, and the flame climbs to meet her."""
    f = OX_FACE
    up = [(.9, 0), (1.7, 1), (2.0, .82), (2.3, 1), (3.0, 1), (3.6, 0)]
    dark = [(.9, 0), (1.6, .7), (3.0, .7), (3.7, 0)]
    return dict(T=5, grip=('R',), stretch=.15, dim=dark, faces={'blink': {**f, 'shut': BOTH}, 'look': {**f, 'mouth': 'smirk', 'lid': .32}, 'joy': {**f, 'mouth': 'open', 'lid': .06}},
        face=[(0, None), (.4, 'blink'), (.55, 'look'), (1.6, 'joy'), (3.1, 'look'), (3.9, 'blink'), (4.05, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.8, (10, 14, 4)), (1.7, (-5, 15, 8)), (3.0, (-7, 13, 9)), (3.7, (5, 10, 3)), (4.5, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.8, (3, 4, 0)), (1.7, (-4, 5, 2)), (3.0, (-4, 5, 2)), (4.3, (0, 0, 0))],
                'hips.loc': [(.5, (0, 0, 0)), (.9, (0, 0, -.03)), (1.7, (0, 0, .03)), (3.0, (0, 0, .03)), (4.2, (0, 0, 0))],
                'hand.L.loc': [(0, (0, 0, 0)), (.8, (.05, -.04, -.08)), (1.7, (.24, -.06, .24)), (3.0, (.24, -.06, .25)), (4.3, (0, 0, 0))]},
        extra=lambda t, T: flicker(t, T, 1 + .85 * float(ease(up, t, T)[0])))


def unveiled_toss():
    """Lowers her horns the way an ox does, hooks them up, and remembers her manners."""
    f = OX_FACE
    return dict(T=4.5, grip=('R',), faces={'blink': {**f, 'shut': BOTH}, 'low': {**f, 'lid': .36, 'mouth': 'firm', 'brow': (-.07, .02)}, 'demure': {**f, 'shut': BOTH, 'happy': 1}},
        face=[(0, None), (.45, 'low'), (2.05, 'blink'), (2.2, None), (2.85, 'demure'), (3.8, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.9, (20, -8, -8)), (1.35, (22, -8, -9)), (1.6, (-14, 8, 14)), (1.95, (-9, 6, 10)), (2.2, (3, -4, -4)), (2.8, (5, -4, -7)), (3.6, (5, -4, -7)), (4.2, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.9, (12, -4, -2)), (1.35, (14, -4, -3)), (1.62, (-6, 4, 4)), (2.3, (2, 0, 0)), (3.6, (3, 0, 0)), (4.2, (0, 0, 0))],
                'hips.loc': [(0, (0, 0, 0)), (1.2, (0, 0, -.05)), (1.6, (0, 0, .035)), (2.1, (0, 0, -.02)), (2.6, (0, 0, 0))],
                'hand.L.loc': [(0, (0, 0, 0)), (1.2, (.10, .06, -.06)), (1.65, (.24, -.02, .12)), (2.4, (0, 0, 0)), (2.9, (-.12, -.02, .02)), (3.6, (-.12, -.02, .02)), (4.3, (0, 0, 0))]},
        extra=lambda t, T: flicker(t, T, 1 - .4 * float(ease([(1.4, 0), (1.65, 1), (2.3, 0)], t, T)[0])))


ASC = {**OX_FACE, 'lid': .16, 'mouth': 'open', 'brow': (-.06, .035)}


def ascendant_unfold():
    """Folds the wings around herself, and bursts them open."""
    fold = key1([(.3, 0), (1.3, 1), (2.1, 1), (2.42, -.35), (3.0, -.2), (3.3, -.3), (4.6, 0)])
    burst = key1([(2.05, 0), (2.32, .75), (2.62, -.85), (3.0, .15), (3.4, -.55), (4.6, 0)])      # up, and down hard: that is what lifts her
    return dict(T=5, stretch=.15, faces={'blink': {**ASC, 'shut': BOTH}, 'hush': {**ASC, 'shut': BOTH, 'mouth': 'smile'}, 'joy': {**ASC, 'lid': .02, 'eh': .188}},
        face=[(0, None), (.7, 'hush'), (2.2, 'joy'), (3.4, 'blink'), (3.55, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (1.3, (14, 0, 0)), (2.1, (16, 0, 0)), (2.45, (-10, 0, 0)), (3.2, (-8, 0, 3)), (4.5, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (1.3, (7, 0, 0)), (2.1, (8, 0, 0)), (2.45, (-7, 0, 0)), (3.3, (-5, 0, 0)), (4.5, (0, 0, 0))],
                'master.loc': [(0, (0, 0, .04)), (2.1, (0, 0, .02)), (2.55, (0, 0, .26)), (3.3, (0, 0, .20)), (4.6, (0, 0, .04))],
                'hand.R.loc': [(0, (0, 0, 0)), (1.3, (.44, -.16, -.24)), (2.1, (.44, -.16, -.22)), (2.45, (-.10, .10, .16)), (3.3, (-.08, .08, .12)), (4.5, (0, 0, 0))],
                'hand.L.loc': [(0, (0, 0, 0)), (1.3, (-.44, -.16, -.24)), (2.1, (-.44, -.16, -.22)), (2.45, (.10, .10, .16)), (3.3, (.08, .08, .12)), (4.5, (0, 0, 0))]},
        extra=lambda t, T: {**spread(-14 * max(0, fold(t, T)) + 24 * burst(t, T) + 4 * wave(t, T, 2), -46 * fold(t, T)), **drift_pages(t, T),
                            'halo.rot': (3 * wave(t, T, 1), 30 * float(ease([(1.9, 0), (3.6, 3), (T + 1.89, 3)], max(t, 1.9), T + 9)[0]), 0),
                            'tail.rot': (0, 10 * wave(t, T, 1), 8 * wave(t, T, 2))})


def ascendant_sing():
    """A hymn, with her eyes shut; the loose pages listen."""
    sway = lambda t, T: wave(t, T, 1)
    return dict(T=6, stretch=.15, faces={'soft': {**ASC, 'shut': BOTH, 'mouth': 'o'}, 'full': {**ASC, 'shut': BOTH, 'mouth': 'open', 'brow': (.0, .03)}, 'high': {**ASC, 'shut': BOTH, 'mouth': 'yawn', 'brow': (.03, .03)}, 'smile': {**ASC, 'mouth': 'smile'}},
        face=[(0, 'soft'), (.7, 'full'), (1.5, 'soft'), (2.1, 'full'), (2.9, 'high'), (4.2, 'soft'), (4.7, 'smile'), (5.6, 'soft')],
        tracks={'head.rot': [(0, (4, -6, -8)), (1.5, (0, 6, 8)), (2.6, (4, -3, -4)), (3.2, (-13, 0, 0)), (4.1, (-13, 0, 2)), (5.0, (3, 0, 0))],
                'spine.rot': [(0, (2, -3, -4)), (1.5, (0, 3, 4)), (3.2, (-6, 0, 0)), (4.1, (-6, 0, 0)), (5.2, (2, 0, 0))],
                'master.loc': [(0, (0, 0, .05)), (2.6, (0, 0, .06)), (3.4, (0, 0, .18)), (4.2, (0, 0, .17)), (5.6, (0, 0, .05))],
                'hand.R.loc': [(0, (.34, -.20, -.14)), (1.5, (.28, -.20, -.08)), (2.6, (.34, -.20, -.12)), (3.3, (-.08, .02, .20)), (4.2, (-.08, .02, .20)), (5.3, (.34, -.20, -.14))],
                'hand.L.loc': [(0, (-.34, -.20, -.14)), (1.5, (-.28, -.20, -.08)), (2.6, (-.34, -.20, -.12)), (3.3, (.08, .02, .20)), (4.2, (.08, .02, .20)), (5.3, (-.34, -.20, -.14))]},
        extra=lambda t, T: {**spread(6 * wave(t, T, 2) + 9 * float(ease([(2.6, 0), (3.4, 1), (4.2, 1), (5.2, 0)], t, T)[0])),
                            **{f'page.{i}.{c}': v for i in range(4) for c, v in (('loc', (.16 * wave(t, T, 1, .25 * i), .10 * wave(t, T, 1, .25 * i + .25), .16 * wave(t, T, 2, .25 * i))), ('rot', (0, 360 * t / T, 12 * wave(t, T, 1, .2 * i))))},
                            'halo.rot': (4 * sway(t, T), 60 * t / T, 4 * wave(t, T, 1, .25)), 'tail.rot': (0, 12 * wave(t, T, 1), 0)})


def ascendant_land():
    """Comes down on both hooves, and looks up to see who noticed."""
    beat = key1([(.4, 0), (.8, 1), (1.06, -.8), (1.5, 0), (2.9, 0), (3.2, 1), (3.5, -.6), (3.9, .6), (4.3, 0)])
    return dict(T=4.8, stretch=.15, faces={'blink': {**ASC, 'shut': BOTH}, 'low': {**ASC, 'lid': .36, 'mouth': 'smirk'}, 'peer': {**ASC, 'lid': .22, 'mouth': 'smirk', 'browup': {1: .035}}, 'laugh': {**ASC, 'shut': BOTH, 'happy': 1}},
        face=[(0, None), (.9, 'blink'), (1.15, 'low'), (1.75, 'peer'), (2.8, 'laugh'), (4.0, None)],
        tracks={'master.loc': [(0, (0, 0, .10)), (.75, (0, 0, .34)), (1.05, (0, 0, 0)), (3.05, (0, 0, 0)), (3.6, (0, 0, .16)), (4.4, (0, 0, .10))],
                'hips.loc': [(.9, (0, 0, 0)), (1.12, (0, 0, -.13)), (1.7, (0, 0, -.10)), (2.2, (0, 0, -.02)), (2.8, (0, 0, -.02)), (3.02, (0, 0, -.09)), (3.35, (0, 0, .02)), (3.8, (0, 0, 0))],
                'head.rot': [(0, (0, 0, 0)), (.75, (-9, 0, 0)), (1.14, (19, 0, 0)), (1.65, (15, 0, 0)), (2.2, (4, -6, -13)), (2.8, (4, -6, -13)), (3.3, (-7, 3, 5)), (4.3, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.75, (-5, 0, 0)), (1.14, (15, 0, 0)), (1.65, (12, 0, 0)), (2.2, (3, -3, -2)), (2.8, (3, -3, -2)), (3.4, (-4, 0, 0)), (4.3, (0, 0, 0))],
                'hand.R.loc': [(0, (0, 0, 0)), (.75, (-.06, .04, .14)), (1.14, (-.02, .20, -.34)), (1.65, (-.02, .18, -.32)), (2.3, (.16, .02, -.42)), (2.9, (.16, .02, -.42)), (3.5, (-.04, .04, .10)), (4.3, (0, 0, 0))],
                'hand.L.loc': [(0, (0, 0, 0)), (.75, (.06, .04, .14)), (1.14, (.02, .20, -.34)), (1.65, (.02, .18, -.32)), (2.3, (-.16, .02, -.42)), (2.9, (-.16, .02, -.42)), (3.5, (.04, .04, .10)), (4.3, (0, 0, 0))]},
        extra=lambda t, T: {**spread(17 * beat(t, T), 0), **drift_pages(t, T), 'halo.rot': (4 * wave(t, T, 1), 30 * t / T, 0), 'tail.rot': (0, 9 * wave(t, T, 2), -10 * beat(t, T))})


OX = dict(FACES['hestia'], ex=.285, ez=.02, mouth='none', blusha=0, browcol='#c9c2d6', bz=.27, brow=(-.07, .035))


def ox_extra(up=lambda t, T: 0, back=lambda t, T: 0, bell=lambda t, T: 0, spin=30, tail=2, more=None):
    """Wings, bell, tail, halo and pages of the ox."""
    def f(t, T):
        return {**spread(up(t, T), back(t, T)), **drift_pages(t, T), 'halo.loc': (0, 0, .03 * wave(t, T, 1)), 'halo.rot': (0, spin * t / T, 0),
                'bell.rot': (.3 * bell(t, T), 0, bell(t, T)), 'tail.rot': (0, 16 * wave(t, T, tail), 6 * wave(t, T, tail, .25)), **(more(t, T) if more else {})}
    return f


def ring(at, deg, hz=1.2, fade=.8):
    """A bell struck at each time in `at`, swinging and dying away."""
    return lambda t, T: sum(deg * math.sin(2 * math.pi * hz * (t - a)) * math.exp(-(t - a) / fade) * min(1, max(0, (T - t) / .5)) for a in at if t >= a)


def ox_toll():
    """Rings its own bell, three times."""
    at = (.75, 2.05, 3.35)
    nod = [k for a in at for k in ((a - .45, (-6, 0, 0)), (a, (13, 0, 3 if a == at[1] else -3)))]
    return dict(T=6, faces={}, face=[(0, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), *nod, (4.2, (-3, 0, 0)), (5.4, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), *[(t, (.22 * a, 0, .4 * c)) for t, (a, b, c) in nod], (4.2, (0, 0, 0))]},
        extra=ox_extra(up=lambda t, T: 5 * wave(t, T, 1), bell=ring(at, 24)))


def ox_shelter():
    """Brings the wings down around whoever is standing there."""
    fold = key1([(.5, 0), (2.0, 1), (3.7, 1), (5.2, 0)])
    return dict(T=6, faces={}, face=[(0, None)],
        tracks={'head.rot': [(.3, (0, 0, 0)), (1.9, (15, 0, -4)), (2.8, (17, 0, 2)), (3.7, (15, 0, 4)), (5.2, (0, 0, 0))],
                'spine.rot': [(.3, (0, 0, 0)), (2.0, (3, 0, 0)), (3.7, (3, 0, 0)), (5.2, (0, 0, 0))]},
        extra=ox_extra(up=lambda t, T: 3 * wave(t, T, 1) - 13 * fold(t, T), back=lambda t, T: -64 * fold(t, T), bell=ring((1.9,), 7), tail=1))


def ox_listen():
    """Hears you on one side, then the other. It does not need to look."""
    return dict(T=6, faces={}, face=[(0, None)],
        tracks={'head.rot': [(.2, (0, 0, 0)), (.7, (-7, 20, 9)), (2.0, (-6, 23, 12)), (2.7, (-7, -18, -10)), (4.0, (-6, -21, -13)), (4.7, (6, 0, 0)), (5.5, (0, 0, 0))],
                'spine.rot': [(.2, (0, 0, 0)), (.8, (-1, 3, 1)), (2.0, (-1, 3, 1)), (2.8, (-1, -3, -1)), (4.0, (-1, -3, -1)), (5.2, (0, 0, 0))]},
        extra=ox_extra(up=key1([(.2, 0), (.7, 10), (2.1, 8), (2.7, 12), (4.0, 9), (5.2, 0)]), bell=ring((.6, 2.5, 4.5), 9), tail=1))


def ox_bellow():
    """Gathers itself, and lets Gehenna hear."""
    dark = [(1.0, 0), (1.5, .55), (3.2, .55), (4.2, 0)]
    out = key1([(.2, 0), (1.15, -.6), (1.55, 1), (3.2, .9), (4.4, 0)])
    roar = key1([(1.4, 0), (1.6, 1), (3.0, 1), (3.5, 0)])
    return dict(T=6, dim=dark, faces={'blink': {**OX, 'iris': OX_FACE['iris'], 'shut': BOTH, 'mouth': 'none'}, 'wide': {**OX, 'iris': OX_FACE['iris'], 'lid': .02, 'eh': .2, 'tilt': .04}},
        face=[(0, None), (.9, 'blink'), (1.35, 'wide'), (3.4, 'blink'), (3.55, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (1.15, (20, 0, 0)), (1.55, (-19, 0, 0)), (3.1, (-17, 0, 0)), (3.7, (9, 0, 0)), (4.8, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (1.15, (4, 0, 0)), (1.55, (-6, 0, 0)), (3.1, (-5, 0, 0)), (3.7, (3, 0, 0)), (4.8, (0, 0, 0))],
                'hips.loc': [(0, (0, 0, 0)), (1.15, (0, .06, -.08)), (1.55, (0, -.04, .06)), (3.1, (0, -.04, .05)), (3.7, (0, 0, -.03)), (4.6, (0, 0, 0))]},
        extra=ox_extra(up=lambda t, T: 20 * out(t, T) + 2.2 * roar(t, T) * math.sin(2 * math.pi * 7 * t), back=lambda t, T: 10 * max(0, out(t, T)), bell=ring((1.5, 3.6), 18, 1.6), spin=120, tail=3,
                       more=lambda t, T: {'paw.rot': (-14 * out(t, T), 0, 0)}))


def ox_loom():
    """Brings its face down to yours."""
    dark = [(.4, 0), (1.8, .8), (3.9, .8), (4.8, 0)]
    return dict(T=6, dim=dark, faces={'blink': {**OX, 'iris': OX_FACE['iris'], 'shut': BOTH}, 'slit': {**OX, 'iris': OX_FACE['iris'], 'lid': .38, 'tilt': .05, 'brow': (-.10, .03)}},
        face=[(0, None), (1.2, 'blink'), (1.4, 'slit'), (2.9, 'blink'), (3.15, 'slit'), (4.5, 'blink'), (4.7, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (1.8, (10, 0, 7)), (2.9, (11, 0, 8)), (3.9, (10, 0, -8)), (5.2, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (1.8, (6, 0, 0)), (3.9, (7, 0, 0)), (5.2, (0, 0, 0))],
                'hips.loc': [(0, (0, 0, 0)), (1.8, (0, -.20, -.08)), (3.9, (0, -.22, -.09)), (5.2, (0, 0, 0))]},
        extra=ox_extra(up=key1([(.3, 0), (1.8, 13), (3.9, 15), (5.2, 0)]), back=key1([(.3, 0), (1.8, -16), (3.9, -18), (5.2, 0)]), bell=ring((1.6, 3.4), 6, .9), tail=1))


def ox_paw():
    """Scrapes the ground three times. You have until the third."""
    at = (.6, 1.4, 2.2)
    scrape = key1([k for a in at for k in ((a - .3, -20), (a, -26), (a + .28, 27))] + [(3.0, 0)])
    return dict(T=5, faces={'blink': {**OX, 'iris': OX_FACE['iris'], 'shut': BOTH}, 'fix': {**OX, 'iris': OX_FACE['iris'], 'lid': .30, 'tilt': .05, 'brow': (-.10, .03)}},
        face=[(0, None), (.2, 'fix'), (3.9, 'blink'), (4.05, None)],
        tracks={'head.rot': [(0, (4, 0, 0)), *[k for i, a in enumerate(at) for k in ((a, (12 + 2 * i, 0, -3)), (a + .28, (16 + 2 * i, 0, 3)))], (2.95, (22, 0, 0)), (3.2, (-15, 0, 5)), (3.6, (-8, 0, 3)), (4.6, (4, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.6, (3, 0, 0)), (2.9, (6, 0, 0)), (3.2, (-3, 0, 0)), (4.4, (0, 0, 0))],
                'hips.loc': [(0, (0, 0, 0)), *[k for a in at for k in ((a, (0, .04, -.03)), (a + .28, (0, -.04, -.06)))], (2.95, (0, .10, -.09)), (3.2, (0, -.16, .03)), (3.6, (0, -.10, 0)), (4.6, (0, 0, 0))]},
        extra=ox_extra(up=key1([(0, 0), (.6, 6), (2.9, -6), (3.2, 22), (3.7, 14), (4.7, 0)]), bell=ring((.9, 1.7, 2.5, 3.2), 13, 1.6, .5), tail=3, more=lambda t, T: {'paw.rot': (scrape(t, T), 0, 0)}))


# Alice further on. Each starts from how she holds herself now, which is also how her stills are posed.
SHORT, PATCH = ((-4, -9, 5), (-2, -7, 2)), ((7, 8, -5), (3, 7, -2))


def alice_short_idle():
    """Looks down at what she cut off, closes her fist on it, and is done looking."""
    f, (head, spine) = FACES['alice_short'], SHORT
    return dict(T=5, faces={'blink': {**f, 'shut': BOTH}, 'down': {**f, 'lid': .36, 'brow': (.0, .02)}, 'hard': {**f, 'lid': .24, 'brow': (-.055, .015)}},
        face=[(0, None), (.55, 'blink'), (.7, 'down'), (2.45, 'blink'), (2.65, 'hard'), (4.0, 'blink'), (4.12, None)],
        tracks={'head.rot': [(0, head), (.4, head), (1.2, (18, 21, 5)), (2.35, (20, 22, 7)), (2.85, (-7, -7, 2)), (3.7, (-7, -8, 3)), (4.6, head)],
                'spine.rot': [(0, spine), (.4, spine), (1.2, (4, 4, 0)), (2.35, (5, 4, 0)), (2.85, (-4, -5, 1)), (3.8, spine)],
                'hips.loc': [(2.3, (0, 0, 0)), (2.55, (0, 0, -.025)), (2.9, (0, 0, .015)), (3.6, (0, 0, 0))],
                'hand.L.loc': [(.4, (0, 0, 0)), (1.2, (.02, -.03, .12)), (2.3, (.02, -.03, .13)), (2.6, (.04, .02, .06)), (3.0, (.05, .02, .02)), (4.4, (0, 0, 0))],
                'item.L.rot': [(1.1, (0, 0, 0)), (1.5, (0, 0, 7)), (2.0, (0, 0, -5)), (2.62, (0, 0, 15)), (3.0, (0, 0, -9)), (3.4, (0, 0, 5)), (3.9, (0, 0, 0))],
                'item.R.rot': [(2.5, (0, 0, 0)), (2.8, (0, 0, 10)), (3.1, (0, 0, -7)), (3.5, (0, 0, 3)), (3.9, (0, 0, 0))]})


def alice_short_startle():
    """A sound behind her. She used to jump; now the watch goes up."""
    f, (head, spine) = FACES['alice_short'], SHORT
    return dict(T=4.5, stretch=.15, faces={'blink': {**f, 'shut': BOTH}, 'alert': {**f, 'lid': .0, 'eh': .186, 'brow': (-.02, .02)}, 'fix': {**f, 'lid': .30, 'brow': (-.06, .02)}, 'out': {**f, 'shut': BOTH, 'mouth': 'o'}},
        face=[(0, None), (.42, 'alert'), (1.1, 'fix'), (2.75, 'out'), (3.45, None)],
        tracks={'head.rot': [(0, head), (.4, head), (.62, (-2, -34, -2)), (1.2, (4, -36, -3)), (2.1, (4, -25, -2)), (2.6, (3, -27, -2)), (3.2, (7, -10, 3)), (4.1, head)],
                'spine.rot': [(0, spine), (.4, spine), (.64, (4, -18, -2)), (2.6, (5, -17, -2)), (3.2, (2, -8, 1)), (4.0, spine)],
                'hips.loc': [(.38, (0, 0, 0)), (.62, (0, .02, -.055)), (2.6, (0, .02, -.05)), (3.0, (0, 0, .012)), (3.6, (0, 0, 0))],
                'hand.R.loc': [(.38, (0, 0, 0)), (.66, (-.06, -.13, .20)), (2.6, (-.05, -.12, .18)), (3.5, (0, 0, 0))],
                'hand.L.loc': [(.38, (0, 0, 0)), (.66, (-.08, .06, .06)), (2.6, (-.08, .06, .05)), (3.5, (0, 0, 0))],
                'item.R.rot': [(.5, (0, 0, 0)), (.75, (0, 0, -15)), (1.05, (0, 0, 9)), (1.35, (0, 0, -4)), (1.7, (0, 0, 0))],
                'item.L.rot': [(.5, (0, 0, 0)), (.75, (0, 0, 14)), (1.05, (0, 0, -8)), (1.4, (0, 0, 0))]})


def alice_patch_idle():
    """Turns until her good eye has you, and waits."""
    f, (head, spine) = FACES['alice_patch'], PATCH
    return dict(T=6, stretch=.15, faces={'blink': {**f, 'shut': (-1,)}, 'fix': {**f, 'lid': .40, 'brow': (-.065, .02)}},
        face=[(0, None), (1.0, 'blink'), (1.14, 'fix'), (3.9, 'blink'), (4.15, None)],
        tracks={'head.rot': [(0, head), (.6, head), (1.6, (6, 21, -3)), (3.6, (7, 22, -4)), (5.2, head)],
                'spine.rot': [(0, spine), (1.7, (4, 11, -2)), (3.6, (4, 11, -2)), (5.2, spine)],
                'hand.R.loc': [(.8, (0, 0, 0)), (2.0, (.02, -.09, .07)), (3.6, (.02, -.09, .07)), (5.0, (0, 0, 0))],
                'item.R.rot': [(0, (0, 0, 2)), (1.5, (0, 0, -3)), (3.0, (0, 0, 3)), (4.5, (0, 0, -2))]})


def alice_patch_stand():
    """Plants her feet and puts the watch between you and everyone behind her."""
    f, (head, spine) = FACES['alice_patch'], PATCH
    return dict(T=4.8, stretch=.2, faces={'blink': {**f, 'shut': (-1,)}, 'fierce': {**f, 'lid': .20, 'brow': (-.075, .015), 'mouth': 'open'}, 'fix': {**f, 'lid': .32, 'brow': (-.07, .02)}},
        face=[(0, None), (.6, 'blink'), (.95, 'fierce'), (1.5, 'fix'), (3.5, 'blink'), (3.7, None)],
        tracks={'head.rot': [(0, head), (.7, (12, 0, -4)), (1.0, (3, 14, 2)), (3.0, (4, 15, 2)), (4.0, head)],
                'spine.rot': [(0, spine), (.7, (-3, -14, 2)), (1.0, (8, 19, -3)), (3.0, (7, 18, -3)), (4.0, spine)],
                'hips.loc': [(.2, (0, 0, 0)), (.7, (0, .05, -.03)), (1.0, (0, -.07, -.06)), (3.0, (0, -.06, -.055)), (4.0, (0, 0, 0))],
                'hand.R.loc': [(.2, (0, 0, 0)), (.7, (-.12, .20, -.08)), (1.0, (.06, -.24, .18)), (1.2, (.05, -.20, .16)), (3.0, (.05, -.20, .15)), (4.1, (0, 0, 0))],
                'hand.L.loc': [(.2, (0, 0, 0)), (.7, (.02, -.08, .08)), (1.0, (.14, .16, .12)), (3.0, (.14, .15, .10)), (4.1, (0, 0, 0))],
                'item.R.rot': [(.8, (0, 0, 0)), (1.05, (-24, 0, 0)), (1.35, (13, 0, 0)), (1.7, (-6, 0, 0)), (2.1, (0, 0, 0))]})


# ---------------------------------------------------------------- and five more

def beats(at, step, n, *vals):
    """n keys, `step` apart, running through vals over and over."""
    return [(at + step * i, vals[i % len(vals)]) for i in range(n)]


def key1(keys):
    """A single eased number as a function of (t, T)."""
    return lambda t, T: float(ease(keys, t, T)[0])


def alice_skip():
    """Side to side, in time with the watch."""
    f = FACES['alice']
    land = [.45, .95, 1.45, 1.95, 2.45, 2.95]
    x = [0, .12, -.12, .12, -.12, 0]
    hop = [(land[0], (0, 0, 0))]
    for i in range(1, 6):
        hop += [(land[i] - .25, ((x[i] + x[i - 1]) / 2, 0, .15)), (land[i], (x[i], 0, 0))]
    return dict(T=3.5, stretch=.15, faces={'blink': {**f, 'shut': BOTH}, 'smile': {**f, 'mouth': 'open', 'brow': (.02, .01)}, 'glee': {**f, 'shut': BOTH, 'happy': 1, 'mouth': 'open'}},
        face=[(0, None), (.3, 'smile'), (1.2, 'glee'), (2.2, 'smile'), (3.0, 'blink'), (3.12, None)],
        tracks={'master.loc': hop,
                'hips.loc': [(.2, (0, 0, 0)), *[k for t in land for k in ((t - .02, (0, 0, 0)), (t + .05, (0, 0, -.05)), (t + .16, (0, 0, 0)))]],
                'head.rot': [(.3, (0, 0, 0)), *[(t + .05, (3, 6 * s, 10 * s)) for t, s in zip(land[1:5], (1, -1, 1, -1))], (3.1, (0, 0, 0))],
                'spine.rot': [(.3, (0, 0, 0)), *[(t + .02, (2, 5 * s, -6 * s)) for t, s in zip(land[1:5], (1, -1, 1, -1))], (3.1, (0, 0, 0))],
                'hand.L.loc': [(.3, (0, 0, 0)), *[(t - .05, v) for t, v in zip(land[1:5], ((.22, .02, .34), (.10, -.10, .12)) * 2)], (3.2, (0, 0, 0))],
                'hand.R.loc': [(.3, (0, 0, 0)), *[(t - .05, v) for t, v in zip(land[1:5], ((-.02, -.08, .0), (-.16, 0, .16)) * 2)], (3.2, (0, 0, 0))],
                'item.R.rot': [(.4, (0, 0, 0)), *[(t, (0, 0, 20 * s)) for t, s in zip(land[1:5], (-1, 1, -1, 1))], (3.1, (0, 0, 5)), (3.4, (0, 0, 0))]})


def alice_curtsy():
    """Very proper, until her balance goes."""
    f = FACES['alice']
    return dict(T=5, stretch=.15, faces={'blink': {**f, 'shut': BOTH}, 'prim': {**f, 'shut': BOTH, 'mouth': 'smile'}, 'gasp': {**f, 'mouth': 'gasp', 'brow': (.04, .02), 'eh': .188}, 'oops': {**f, 'shut': (1,), 'happy': 1, 'mouth': 'tongue', 'brow': (.03, .0), 'blusha': 200}},
        face=[(0, None), (.45, 'prim'), (2.02, 'gasp'), (3.0, 'oops'), (4.2, 'blink'), (4.32, None)],
        tracks={'head.rot': [(.2, (0, 0, 0)), (.6, (-4, 0, 0)), (1.35, (16, 0, 0)), (1.9, (17, 0, 1)), (2.2, (-4, 0, -12)), (2.5, (0, 0, 13)), (2.8, (0, 0, -5)), (3.15, (3, 6, 11)), (4.0, (2, 6, 11)), (4.6, (0, 0, 0))],
                'spine.rot': [(.2, (0, 0, 0)), (.6, (-3, 0, 0)), (1.35, (13, 0, 0)), (1.9, (14, 0, 2)), (2.2, (2, 0, 13)), (2.5, (-2, 0, -12)), (2.8, (0, 0, 5)), (3.15, (0, 2, -3)), (4.6, (0, 0, 0))],
                'hips.loc': [(.6, (0, 0, .015)), (1.35, (0, .04, -.12)), (1.9, (0, .04, -.12)), (2.2, (.05, 0, -.02)), (2.5, (-.05, 0, .0)), (2.8, (.02, 0, 0)), (3.2, (0, 0, 0))],
                'master.rot': [(1.9, (0, 0, 0)), (2.2, (0, 0, 7)), (2.5, (0, 0, -6)), (2.8, (0, 0, 2)), (3.05, (0, 0, 0))],
                'hand.L.loc': [(.2, (0, 0, 0)), (.7, (.20, .02, .10)), (1.35, (.24, .06, -.02)), (1.9, (.24, .06, -.02)), (2.2, (.34, .02, .44)), (2.5, (.36, .02, .28)), (2.85, (.20, .0, .20)), (3.2, (-.10, -.22, .42)), (4.0, (-.10, -.22, .42)), (4.7, (0, 0, 0))],
                'hand.R.loc': [(.2, (0, 0, 0)), (.7, (-.14, .04, .06)), (1.35, (-.18, .10, .02)), (1.9, (-.18, .10, .02)), (2.2, (-.22, .02, .22)), (2.5, (-.22, .02, .40)), (2.9, (-.10, .0, .10)), (4.0, (0, 0, 0))],
                'item.R.rot': [(.6, (0, 0, 0)), (1.35, (0, 0, 7)), (2.0, (0, 0, 0)), (2.25, (0, 0, -24)), (2.55, (0, 0, 26)), (2.9, (0, 0, -14)), (3.3, (0, 0, 7)), (3.8, (0, 0, 0))]})


def alice_swing():
    """Round and round on its chain. Then so is everything else."""
    f = FACES['alice']
    turns = [(.75, 0), (2.7, 1)]
    def spin(t, T):
        q = 0 if t <= .75 else float(ease([*turns, (T + 9, 1)], t, T + 9)[0])
        return {'item.R.rot': (0, 0, 360 * 5 * q + float(ease([(.3, 0), (.6, -26), (.75, 0), (2.7, 0), (2.95, 20), (3.25, -13), (3.6, 6), (4.0, 0)], t, T)[0]))}
    return dict(T=5, stretch=.3, faces={'blink': {**f, 'shut': BOTH}, 'keen': {**f, 'mouth': 'smirk', 'lid': .12, 'brow': (-.03, .02)}, 'glee': {**f, 'mouth': 'open', 'brow': (.03, .02), 'eh': .185}, 'dizzy': {**f, 'shut': BOTH, 'mouth': 'gasp', 'brow': (.04, -.02)}, 'laugh': {**f, 'shut': BOTH, 'happy': 1, 'mouth': 'open'}},
        face=[(0, None), (.3, 'keen'), (1.3, 'glee'), (2.75, 'dizzy'), (3.85, 'laugh'), (4.5, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.7, (2, -16, -5)), (1.6, (0, -14, 2)), (2.6, (0, -8, 4)), (2.95, (8, 5, 9)), (3.2, (-3, 6, 0)), (3.45, (-2, -5, -10)), (3.7, (8, -5, 0)), (3.95, (2, 2, 6)), (4.6, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.7, (2, -6, 2)), (1.6, (-2, -4, 3)), (2.6, (-1, -3, 2)), (2.95, (3, 2, 6)), (3.45, (-2, 0, -6)), (3.95, (0, 0, 2)), (4.6, (0, 0, 0))],
                'hips.loc': [(.6, (0, 0, 0)), *beats(.95, .2, 9, (0, 0, .012), (0, 0, -.012)), (2.9, (.05, 0, -.01)), (3.4, (-.05, 0, -.01)), (3.9, (0, 0, 0))],
                'hand.R.loc': [(.2, (0, 0, 0)), (.65, (-.28, -.22, .10)), (.95, (-.30, -.24, .18)), *beats(1.25, .2, 7, (-.31, -.24, .15), (-.29, -.24, .19)), (2.75, (-.26, -.18, .08)), (3.6, (0, 0, 0))],
                'hand.L.loc': [(.2, (0, 0, 0)), (.9, (.14, .06, .10)), (2.6, (.14, .06, .12)), (2.95, (.22, -.04, .30)), (3.45, (.10, -.04, .24)), (4.3, (0, 0, 0))]},
        extra=spin)


def alice_peek():
    """What's over there? And over there? Oh. You."""
    f = FACES['alice']
    return dict(T=5, stretch=.15, faces={'blink': {**f, 'shut': BOTH}, 'look': {**f, 'mouth': 'o', 'brow': (.03, .03), 'eh': .185}, 'gasp': {**f, 'mouth': 'gasp', 'brow': (.045, .02), 'eh': .19}, 'shy': {**f, 'shut': BOTH, 'happy': 1, 'blusha': 210, 'mouth': 'smile'}},
        face=[(0, None), (.35, 'look'), (1.55, 'blink'), (1.67, 'look'), (2.95, 'blink'), (3.07, 'gasp'), (3.6, 'shy'), (4.5, None)],
        tracks={'head.rot': [(.2, (0, 0, 0)), (.75, (4, 26, 15)), (1.45, (2, 34, 18)), (2.0, (4, -26, -15)), (2.8, (2, -34, -18)), (3.12, (-7, 0, 0)), (3.7, (8, -4, -9)), (4.3, (7, -4, -9)), (4.8, (0, 0, 0))],
                'spine.rot': [(.2, (0, 0, 0)), (.75, (4, 9, 15)), (1.45, (5, 11, 18)), (2.0, (4, -9, -15)), (2.8, (5, -11, -18)), (3.12, (-5, 0, 0)), (3.7, (3, -2, -3)), (4.8, (0, 0, 0))],
                'hips.loc': [(.2, (0, 0, 0)), (.75, (.05, 0, .03)), (1.45, (.07, 0, .045)), (1.72, (0, 0, -.03)), (2.0, (-.05, 0, .03)), (2.8, (-.07, 0, .045)), (3.0, (0, 0, -.03)), (3.14, (0, 0, .03)), (3.6, (0, 0, -.015)), (4.8, (0, 0, 0))],
                'master.loc': [(2.98, (0, 0, 0)), (3.12, (0, 0, .08)), (3.28, (0, 0, 0))],
                'hand.L.loc': [(.2, (0, 0, 0)), (.8, (-.05, -.10, .14)), (1.45, (-.05, -.10, .14)), (2.0, (.16, .0, .12)), (2.9, (.16, .0, .14)), (3.12, (.20, -.10, .50)), (3.7, (-.16, -.36, .52)), (4.3, (-.16, -.36, .52)), (4.9, (0, 0, 0))],
                'hand.R.loc': [(.2, (0, 0, 0)), (.8, (-.10, .04, .08)), (2.0, (.06, -.08, .06)), (2.9, (.06, -.08, .06)), (3.12, (-.08, -.04, .20)), (3.7, (0, 0, .02)), (4.7, (0, 0, 0))],
                'item.R.rot': [(.3, (0, 0, 0)), (.8, (0, 0, -13)), (1.4, (0, 0, -9)), (2.0, (0, 0, 14)), (2.8, (0, 0, 10)), (3.15, (0, 0, -14)), (3.5, (0, 0, 8)), (4.0, (0, 0, 0))]})


def alice_shiver():
    """Gehenna gets into your bones. She shakes it out again."""
    f = FACES['alice']
    on = key1([(.45, 0), (.9, 1), (2.3, 1), (2.6, 0)])
    return dict(T=4.5, stretch=.2, faces={'blink': {**f, 'shut': BOTH}, 'cold': {**f, 'mouth': 'o', 'brow': (.06, -.05), 'tilt': -.03, 'eh': .18, 'blusha': 60}, 'brr': {**f, 'shut': BOTH, 'mouth': 'gasp', 'brow': (.05, -.03), 'blusha': 60}, 'set': {**f, 'mouth': 'smirk', 'brow': (-.035, .02)}},
        face=[(0, None), (.35, 'cold'), (1.1, 'brr'), (1.75, 'cold'), (2.4, 'blink'), (3.1, 'set'), (4.0, 'blink'), (4.12, None)],
        tracks={'head.rot': [(.2, (0, 0, 0)), (.8, (10, -5, -4)), (1.4, (13, 0, 2)), (2.3, (12, 4, 3)), (2.5, (6, 16, 4)), (2.65, (6, -16, -4)), (2.8, (4, 13, 3)), (2.95, (2, -9, -2)), (3.2, (-5, 0, 0)), (3.8, (-4, 0, 3)), (4.3, (0, 0, 0))],
                'spine.rot': [(.2, (0, 0, 0)), (.9, (9, 0, 0)), (2.3, (10, 0, 0)), (2.8, (3, 0, 0)), (3.2, (-4, 0, 0)), (4.2, (0, 0, 0))],
                'hips.loc': [(.2, (0, 0, 0)), (.9, (0, 0, -.06)), (2.3, (0, 0, -.065)), (3.15, (0, 0, .02)), (3.6, (0, 0, 0))],
                'hand.L.loc': [(.2, (0, 0, 0)), (.85, (-.24, -.24, .33)), (2.3, (-.24, -.24, .34)), (2.8, (.08, -.04, .12)), (3.2, (.10, .03, .10)), (4.2, (0, 0, 0))],
                'hand.R.loc': [(.2, (0, 0, 0)), (.85, (.22, -.12, .10)), (2.3, (.22, -.12, .11)), (2.8, (-.04, .0, .04)), (4.0, (0, 0, 0))]},
        extra=lambda t, T: {'master.loc': (.012 * on(t, T) * math.sin(2 * math.pi * 5.2 * t), 0, 0), 'item.R.rot': (0, 0, 7 * on(t, T) * math.sin(2 * math.pi * 5.2 * t + 1))})


def mitzi_cat():
    """She already has the ears."""
    f = FACES['mitzi']
    return dict(T=4, stretch=.2, faces={'blink': {**f, 'shut': BOTH}, 'nya': {**f, 'shut': BOTH, 'happy': 1, 'mouth': 'open'}, 'coy': {**f, 'lid': .28, 'mouth': 'tongue'}, 'one': {**f, 'shut': (1,), 'happy': 1, 'mouth': 'open'}},
        face=[(0, None), (.4, 'blink'), (.55, 'coy'), (1.0, 'nya'), (1.9, 'one'), (2.6, 'nya'), (3.2, None)],
        tracks={'head.rot': [(.2, (0, 0, 0)), (.65, (6, 0, -5)), (1.0, (0, 4, 13)), (1.7, (1, 4, 12)), (2.05, (0, -4, -12)), (2.8, (1, -4, -11)), (3.5, (0, 0, 0))],
                'spine.rot': [(.2, (0, 0, 0)), (.65, (4, 0, 0)), (1.0, (2, 4, -6)), (1.7, (2, 4, -6)), (2.05, (2, -4, 6)), (2.8, (2, -4, 6)), (3.5, (0, 0, 0))],
                'hips.loc': [(.2, (0, 0, 0)), (.65, (0, 0, -.05)), (1.0, (.05, 0, .01)), (1.35, (.05, 0, -.02)), (1.7, (.05, 0, .01)), (2.05, (-.05, 0, .01)), (2.4, (-.05, 0, -.02)), (2.8, (-.05, 0, .01)), (3.5, (0, 0, 0))],
                'hand.L.loc': [(.2, (0, 0, 0)), (.7, (.06, -.16, .34)), (1.0, (.10, -.24, .56)), (1.2, (.10, -.30, .42)), (1.4, (.10, -.24, .56)), (1.6, (.10, -.30, .44)), (2.05, (.06, -.22, .30)), (2.8, (.06, -.22, .30)), (3.5, (0, 0, 0))],
                'hand.R.loc': [(.2, (0, 0, 0)), (.7, (.20, -.14, .34)), (1.0, (.24, -.20, .30)), (1.8, (.24, -.20, .30)), (2.05, (.18, -.22, .56)), (2.25, (.18, -.28, .42)), (2.45, (.18, -.22, .56)), (2.65, (.18, -.28, .44)), (2.9, (.18, -.18, .40)), (3.55, (0, 0, 0))]})


LIPS = (0, -.86, 1.66)


def love(k):
    from cast import heart
    k.pivots['heart'] = (LIPS, 'master')
    k.bone = 'heart'
    pink = mat('#ff7fa6', .5, emit=.55)
    heart(k, LIPS, .125, pink)
    k.ball((LIPS[0], LIPS[1], LIPS[2] + .012), (.05, .040, .058), pink, name='heart')      # hides the seam
    k.bone = None


def mitzi_kiss():
    """Catch."""
    f = FACES['mitzi']
    go, size = key1([(1.55, 0), (3.3, 1), (3.4, 1), (3.5, 0)]), key1([(1.42, .001), (1.7, 1), (3.0, 1.7), (3.3, .001), (3.6, .001)])
    return dict(T=4, grip=('R',), stretch=.3, setup=love, faces={'blink': {**f, 'shut': BOTH}, 'half': {**f, 'lid': .3, 'mouth': 'smile'}, 'mwah': {**f, 'shut': BOTH, 'mouth': 'o', 'blusha': 210}, 'wink': {**f, 'shut': (1,), 'happy': 1, 'mouth': 'open', 'blusha': 200}},
        face=[(0, None), (.4, 'half'), (.85, 'mwah'), (1.62, 'wink'), (2.8, 'half'), (3.5, 'blink'), (3.62, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.8, (9, 3, -5)), (1.25, (11, 3, -5)), (1.6, (-4, 6, 9)), (2.7, (-3, 7, 12)), (3.5, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.8, (0, 0, -2)), (1.25, (-2, 0, -2)), (1.6, (7, 5, 3)), (2.7, (5, 5, 4)), (3.5, (0, 0, 0))],
                'hips.loc': [(0, (0, 0, 0)), (1.25, (0, 0, -.02)), (1.6, (-.04, 0, .015)), (2.7, (-.05, 0, 0)), (3.5, (0, 0, 0))],
                'hand.L.loc': [(.2, (0, 0, 0)), (.85, (-.17, -.36, .52)), (1.3, (-.17, -.36, .53)), (1.65, (.06, -.42, .40)), (2.7, (.10, -.36, .36)), (3.5, (0, 0, 0))]},
        extra=lambda t, T: (lambda q, s: {'heart.loc': (-.10 * q + .05 * math.sin(9 * q), -1.5 * q, -.62 * q + .10 * math.sin(math.pi * q)), 'heart.rot': (0, 0, 14 * math.sin(11 * q)), 'heart.scale': (s, s, s)})(go(t, T), size(t, T)))


def mitzi_spin():
    """The least effort anyone has ever put into a hammer."""
    f = FACES['mitzi']
    def top(t, T):
        q = 0 if t <= .8 else float(ease([(.8, 0), (3.2, 1), (T + 9, 1)], t, T + 9)[0])
        w = 3.5 * math.sin(math.pi * q) ** 2
        return {'prop.rot': (w * math.sin(2 * math.pi * 1.7 * t), 360 * 5 * q, w * math.cos(2 * math.pi * 1.7 * t))}
    return dict(T=4.5, stretch=.2, faces={'half': {**f, 'lid': .36, 'mouth': 'smile'}, 'smug': {**f, 'lid': .3, 'mouth': 'smirk', 'browup': {1: .03}}, 'yawn': {**f, 'shut': BOTH, 'mouth': 'yawn', 'brow': (.03, 0)}, 'grin': {**f, 'shut': BOTH, 'happy': 1}},
        face=[(0, None), (.35, 'half'), (.95, 'smug'), (1.75, 'yawn'), (2.55, 'half'), (3.2, 'grin'), (4.0, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.7, (8, -20, -5)), (1.2, (6, -18, -3)), (1.6, (0, 8, 5)), (2.1, (-9, 8, 7)), (2.6, (0, 6, 5)), (3.2, (2, 4, 10)), (3.8, (0, 3, 8)), (4.3, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.6, (3, -9, 0)), (.85, (2, 8, 0)), (1.3, (0, 2, 2)), (2.1, (-4, 2, 3)), (2.8, (0, 0, 0)), (3.18, (2, -8, 0)), (4.0, (0, 0, 0))],
                'hips.loc': [(.5, (0, 0, 0)), (.85, (0, 0, -.02)), (1.3, (.04, 0, 0)), (2.7, (.04, 0, 0)), (3.2, (0, 0, -.02)), (3.6, (0, 0, 0))],
                'hand.R.loc': [(.3, (0, 0, 0)), (.62, (-.08, -.10, .10)), (.84, (.20, -.08, .10)), (1.3, (.18, .14, .08)), (2.8, (.18, .14, .08)), (3.05, (.10, -.04, .16)), (3.2, (0, 0, .02)), (3.6, (0, 0, 0))],
                'hand.L.loc': [(.4, (0, 0, 0)), (1.2, (.12, .12, .02)), (1.5, (.10, .04, .10)), (1.95, (-.16, -.30, .50)), (2.45, (-.16, -.30, .50)), (3.0, (.10, .08, .04)), (4.2, (0, 0, 0))]},
        extra=top)


def mitzi_pout():
    """Not speaking to you. Is it working?"""
    f = FACES['mitzi']
    huff = {**f, 'mouth': 'firm', 'blusha': 240, 'brow': (-.045, .02)}
    return dict(T=5, grip=('R',), stretch=.15, faces={'blink': {**f, 'shut': BOTH}, 'cross': {**huff, 'lid': .16}, 'hmph': {**huff, 'shut': BOTH}, 'peek': {**huff, 'shut': (1,)}, 'laugh': {**f, 'shut': BOTH, 'happy': 1, 'mouth': 'open'}},
        face=[(0, None), (.3, 'cross'), (.95, 'hmph'), (2.2, 'peek'), (2.95, 'hmph'), (3.7, 'laugh'), (4.55, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.45, (10, 0, 0)), (.8, (10, 0, 0)), (1.1, (-9, 30, 5)), (2.05, (-9, 31, 5)), (2.35, (-3, 20, 3)), (2.8, (-3, 19, 3)), (3.05, (-10, 33, 6)), (3.5, (-9, 32, 5)), (3.9, (2, 2, -10)), (4.7, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.45, (3, 0, 0)), (1.1, (-4, 10, 2)), (3.4, (-4, 10, 2)), (3.9, (3, 0, -2)), (4.7, (0, 0, 0))],
                'master.loc': [(.36, (0, 0, 0)), (.5, (0, 0, .06)), (.62, (0, 0, 0)), (.76, (0, 0, .06)), (.88, (0, 0, 0))],
                'hips.loc': [(.3, (0, 0, 0)), (.62, (0, 0, -.03)), (.76, (0, 0, .0)), (.92, (0, 0, -.03)), (1.15, (0, 0, .015)), (3.5, (0, 0, .01)), (3.9, (0, 0, -.02)), (4.3, (0, 0, 0))],
                'hand.L.loc': [(.2, (0, 0, 0)), (.5, (.10, .04, .16)), (.64, (.12, .04, -.04)), (.77, (.12, .04, .12)), (.92, (.13, .06, -.06)), (1.25, (.09, .13, .06)), (3.5, (.09, .13, .06)), (3.95, (-.10, -.20, .36)), (4.6, (0, 0, 0))]})


def mitzi_dance():
    """A party trick: the party."""
    f = FACES['mitzi']
    s = lambda t, T, p=0: wave(t, T, 2, p)
    return dict(T=4, grip=('R',), stretch=.2, faces={'half': {**f, 'lid': .3, 'mouth': 'smile'}, 'glee': {**f, 'shut': BOTH, 'happy': 1, 'mouth': 'open'}, 'hum': {**f, 'shut': BOTH, 'happy': 1}},
        face=[(0, 'hum'), (.9, 'glee'), (1.9, 'half'), (2.5, 'hum'), (3.2, 'glee'), (3.7, 'hum')],
        tracks={},
        extra=lambda t, T: {'hips.loc': (.075 * s(t, T), 0, .022 * wave(t, T, 4, .25) - .01), 'spine.rot': (2 + 2 * wave(t, T, 4), 6 * s(t, T, .1), -8 * s(t, T)),
                            'head.rot': (3 * wave(t, T, 4, .3), 5 * s(t, T, -.1), 11 * s(t, T, -.06)), 'prop.rot': (0, 0, 3.5 * s(t, T, -.05)),
                            'hand.L.loc': (.20 + .13 * s(t, T, -.08), -.16, .42 + .10 * wave(t, T, 4, .2))})


def victoria_salute():
    """Spear down, fist to her heart."""
    f = FACES['victoria']
    return dict(T=4.5, grip=('R',), stretch=.15, faces={'blink': {**f, 'shut': BOTH}, 'proud': {**f, 'lid': .2, 'brow': (-.045, .02)}, 'vow': {**f, 'shut': BOTH, 'brow': (-.02, .01)}},
        face=[(0, None), (.4, 'proud'), (1.65, 'vow'), (2.75, 'proud'), (3.7, 'blink'), (3.85, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.75, (-5, 0, 0)), (1.02, (3, 0, 0)), (1.3, (-4, 0, 0)), (1.9, (14, 0, 0)), (2.5, (15, 0, 0)), (3.0, (-4, 0, 0)), (3.5, (-3, 0, 0)), (4.1, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.75, (-4, 0, 0)), (1.02, (2, 0, 0)), (1.3, (-3, 0, 0)), (1.9, (7, 0, 0)), (2.5, (8, 0, 0)), (3.0, (-3, 0, 0)), (4.1, (0, 0, 0))],
                'hips.loc': [(.3, (0, 0, 0)), (.8, (0, 0, .025)), (1.02, (0, 0, -.03)), (1.3, (0, 0, .012)), (2.2, (0, 0, -.015)), (3.0, (0, 0, .012)), (4.0, (0, 0, 0))],
                'prop.loc': [(.35, (0, 0, 0)), (.82, (0, 0, .20)), (.98, (0, 0, 0))],
                'hand.L.loc': [(.3, (0, 0, 0)), (.72, (.20, -.16, .26)), (.98, (-.22, -.15, .29)), (1.12, (-.20, -.18, .29)), (3.1, (-.22, -.16, .29)), (3.4, (.10, -.12, .14)), (4.0, (0, 0, 0))]})


def victoria_guard():
    """Whatever it is, it goes through her first."""
    f = FACES['victoria']
    T = 5
    turn = about_hand([(.35, (0, 0, 0)), (.85, (20, 0, 7)), (3.6, (18, 0, 7)), (4.3, (0, 0, 0))], 1.12, T)
    return dict(T=T, grip=('R',), stretch=.2, faces={'glare': {**f, 'lid': .24, 'brow': (-.06, .025)}, 'soft': {**f, 'lid': .16, 'brow': (.02, -.008), 'mouth': 'smile'}, 'blink': {**f, 'shut': BOTH}, 'shout': {**f, 'lid': .1, 'brow': (-.06, .03), 'mouth': 'open'}},
        face=[(0, None), (.45, 'shout'), (1.05, 'glare'), (1.7, 'blink'), (1.85, 'soft'), (2.75, 'blink'), (2.9, 'glare'), (4.0, 'blink'), (4.15, None)],
        tracks={'head.rot': [(.2, (0, 0, 0)), (.75, (6, -8, 0)), (1.55, (6, -9, 0)), (1.95, (4, 36, 7)), (2.65, (5, 37, 8)), (3.0, (7, -4, -2)), (3.7, (7, -5, -2)), (4.4, (0, 0, 0))],
                'spine.rot': [(.2, (0, 0, 0)), (.8, (7, -10, -4)), (1.7, (7, -10, -4)), (2.1, (4, -4, -3)), (2.7, (4, -4, -3)), (3.0, (8, -10, -4)), (3.7, (7, -9, -4)), (4.4, (0, 0, 0))],
                'master.loc': [(.3, (0, 0, 0)), (.55, (.08, -.05, .07)), (.8, (.15, -.09, 0)), (3.8, (.15, -.09, 0)), (4.1, (.07, -.05, .035)), (4.4, (0, 0, 0))],
                'hips.loc': [(.3, (0, 0, 0)), (.8, (0, 0, -.08)), (1.1, (0, 0, -.055)), (3.7, (0, 0, -.06)), (4.4, (0, 0, 0))],
                'hand.L.loc': [(.3, (0, 0, 0)), (.55, (.10, -.20, .34)), (.85, (.50, -.28, .40)), (1.05, (.46, -.29, .35)), (3.7, (.46, -.29, .35)), (4.4, (0, 0, 0))]},
        extra=lambda t, T_: (lambda q: {'prop.rot': q[0], 'prop.loc': tuple(q[1])})(turn(t, T)))


def victoria_soften():
    """It got out. It will not happen again."""
    f = FACES['victoria']
    return dict(T=5.5, grip=('R',), stretch=.15, faces={'blink': {**f, 'shut': BOTH}, 'soft': {**f, 'lid': .2, 'brow': (.02, -.01), 'mouth': 'smile', 'blusha': 150}, 'warm': {**f, 'shut': BOTH, 'happy': 1, 'brow': (.025, -.01), 'mouth': 'smile', 'blusha': 230}, 'caught': {**f, 'lid': 0, 'eh': .188, 'brow': (.04, .02), 'mouth': 'gasp', 'blusha': 240}, 'glare': {**f, 'lid': .28, 'brow': (-.055, .02), 'blusha': 220}},
        face=[(0, None), (.6, 'blink'), (.75, 'soft'), (1.7, 'warm'), (3.0, 'caught'), (3.55, 'glare'), (4.8, 'blink'), (4.95, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (1.0, (3, 8, 6)), (1.8, (5, 10, 13)), (2.8, (5, 10, 14)), (3.08, (-7, 0, 0)), (3.5, (-3, 0, 0)), (3.75, (4, -14, -2)), (4.4, (3, -15, -2)), (5.1, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (1.0, (1, 3, 2)), (1.8, (2, 4, 4)), (2.8, (2, 4, 4)), (3.08, (-5, 0, 0)), (3.6, (-2, 0, 0)), (4.4, (-2, -4, 0)), (5.1, (0, 0, 0))],
                'hips.loc': [(.6, (0, 0, 0)), (1.8, (-.04, 0, -.01)), (2.8, (-.04, 0, -.01)), (3.08, (0, 0, .03)), (3.4, (0, 0, -.012)), (3.7, (0, 0, 0))],
                'prop.loc': [(3.3, (0, 0, 0)), (3.55, (0, 0, .10)), (3.68, (0, 0, 0))],
                'prop.rot': [(.6, (0, 0, 0)), (1.8, (0, 0, 3)), (2.8, (0, 0, 3)), (3.1, (0, 0, 0))],
                'hand.L.loc': [(.5, (0, 0, 0)), (1.5, (-.10, -.22, .36)), (2.8, (-.10, -.22, .37)), (3.08, (.12, -.14, .30)), (3.6, (.05, .06, .02)), (4.4, (.05, .06, .02)), (5.1, (0, 0, 0))]})


def red_rose(k):
    from cast import rose
    from kit import rot
    x, y, z = GLASS
    y -= .055
    green = mat('#2f5a34', .6)
    k.bone = 'item.L'
    k.rod((x, y + .01, z - .16), (x, y, z + .27), .012, green)
    for q, h in ((1, .13), (-1, .05)):
        k.ball((x + q * .055, y, z + h), (.055, .008, .024), green, rot=rot(y=-q * 28), name='leaf', seg=12)
    rose(k, (x, y - .01, z + .32), .125, mat('#b3122a', .55), rot(x=-38))
    k.bone = None


def victoria_rose():
    """She would like it known that she was checking it for thorns."""
    f = FACES['victoria']
    hold = (.12, -.10, .16)
    return dict(T=5.5, grip=('R',), stretch=.3, setup=red_rose, faces={'blink': {**f, 'shut': BOTH}, 'look': {**f, 'lid': .3, 'brow': (.0, .0)}, 'smell': {**f, 'shut': BOTH, 'mouth': 'smile', 'brow': (.02, -.008), 'blusha': 190}, 'cool': {**f, 'lid': .34, 'mouth': 'smirk', 'browup': {1: .03}, 'blusha': 150}},
        face=[(0, None), (.4, 'look'), (1.35, 'smell'), (3.0, 'cool'), (4.6, 'blink'), (4.75, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.7, (8, 13, 3)), (1.2, (8, 12, 3)), (1.8, (13, 7, 4)), (2.2, (4, 7, 5)), (2.7, (9, 6, 4)), (3.3, (-3, -6, 7)), (4.3, (-3, -7, 8)), (5.1, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (1.2, (2, -2, 0)), (1.8, (3, -5, 0)), (2.2, (-3, -5, 0)), (2.7, (1, -5, 0)), (3.3, (-2, 3, 2)), (4.3, (-2, 3, 2)), (5.1, (0, 0, 0))],
                'hips.loc': [(1.2, (0, 0, 0)), (1.8, (0, 0, -.015)), (2.2, (0, 0, .02)), (2.8, (0, 0, -.012)), (3.3, (.03, 0, 0)), (5.1, (0, 0, 0))],
                'hand.L.loc': [(0, hold), (.7, (.08, -.16, .26)), (1.2, (.04, -.24, .32)), (1.8, (-.14, -.52, .47)), (2.7, (-.14, -.52, .47)), (3.3, (.16, -.30, .36)), (4.3, (.17, -.28, .35)), (5.2, hold)],
                'item.L.rot': [(0, (0, 0, 8)), (.7, (0, 14, -6)), (1.2, (0, -14, 4)), (1.8, (-10, 0, -6)), (2.7, (-10, 0, -6)), (3.3, (8, 0, 14)), (4.3, (8, 0, 12)), (5.2, (0, 0, 8))]})


def victoria_laugh():
    """The laugh of a much worse person. Mitzi asked her to do it once."""
    f = FACES['victoria']
    n = 9
    return dict(T=4.5, grip=('R',), stretch=.25, faces={'blink': {**f, 'shut': BOTH}, 'sly': {**f, 'lid': .36, 'mouth': 'smirk', 'browup': {1: .04}}, 'ho': {**f, 'shut': BOTH, 'happy': 1, 'mouth': 'open', 'brow': (-.02, .03)}, 'flat': {**f, 'lid': .32, 'mouth': 'firm', 'brow': (-.005, .005)}},
        face=[(0, None), (.4, 'sly'), (1.05, 'ho'), (2.95, 'flat'), (4.0, 'blink'), (4.12, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.7, (5, -8, 6)), (1.05, (-6, -10, 6)), *[(1.2 + .19 * i, (-14 if i % 2 else -9, -11, 7)) for i in range(n)], (3.0, (3, 0, 0)), (3.6, (3, 0, 0)), (4.2, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.7, (2, -3, 1)), (1.2, (-7, -6, 2)), (2.75, (-8, -6, 2)), (3.0, (2, 0, 0)), (4.2, (0, 0, 0))],
                'hips.loc': [(.7, (0, 0, -.012)), *[(1.2 + .19 * i, (.03, 0, .016 if i % 2 else -.010)) for i in range(n)], (3.0, (0, 0, -.01)), (3.4, (0, 0, 0))],
                'hand.L.loc': [(.2, (0, 0, 0)), (.75, (-.04, -.28, .46)), (1.15, (.0, -.36, .56)), (2.75, (.0, -.36, .55)), (3.15, (.06, -.02, .10)), (4.0, (0, 0, 0))]})


def hestia_hush():
    """Finger to her lips. It is listening."""
    f = FACES['hestia']
    ox = {**f, 'iris': ('#6a0008', '#e01020', '#ff6a50'), 'brow': (-.045, .02), 'lid': .3}
    dark = [(1.9, 0), (2.1, .9), (2.6, .9), (2.8, 0)]
    return dict(T=4.5, stretch=.35, dim=dark, faces={'blink': {**f, 'shut': BOTH}, 'sly': {**f, 'lid': .34, 'mouth': 'o'}, 'ox': ox, 'kind': {**f, 'shut': BOTH, 'happy': 1}},
        face=[(0, None), (.4, 'blink'), (.55, 'sly'), (1.95, 'ox'), (2.75, 'blink'), (2.9, 'kind'), (3.8, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.55, (3, -20, -3)), (.95, (6, 0, 4)), (1.8, (7, 0, 5)), (2.15, (9, 0, 12)), (2.6, (9, 0, 13)), (3.1, (3, -3, -8)), (3.7, (3, -3, -8)), (4.3, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.55, (1, -6, 0)), (1.0, (6, 6, 0)), (2.6, (8, 6, 0)), (3.2, (1, 0, -1)), (4.2, (0, 0, 0))],
                'hand.R.loc': [(.2, (0, 0, 0)), (.55, (.30, -.24, .16)), (1.0, (.81, -.50, .56)), (2.7, (.81, -.50, .56)), (3.2, (.36, -.26, .18)), (3.8, (0, 0, 0))],
                'hand.L.loc': [(.3, (0, 0, 0)), (1.1, (.10, .02, -.02)), (2.7, (.10, .02, -.02)), (3.8, (0, 0, 0))]},
        extra=lambda t, T: flicker(t, T, 1 + .6 * float(ease(dark, t, T)[0])))


def hestia_knock():
    """Three knocks. Something below knocks back."""
    f = FACES['hestia']
    hits, dark = (.9, 1.8, 2.7), [(3.0, 0), (3.35, .8), (3.9, .8), (4.4, 0)]
    jump = key1([k for t in hits for k in ((t, 1), (t + .1, 1.9), (t + .5, 1))] + [(3.55, 1), (3.65, 2.1), (4.3, 1)])
    return dict(T=5.5, grip=('R',), stretch=.15, dim=dark, faces={'blink': {**f, 'shut': BOTH}, 'grave': {**f, 'lid': .36, 'brow': (-.01, .0), 'mouth': 'firm'}, 'calm': {**f, 'shut': BOTH}, 'hear': {**f, 'lid': .06, 'brow': (.03, .01)}, 'pleased': {**f, 'shut': BOTH, 'happy': 1}},
        face=[(0, None), (.3, 'grave'), (1.0, 'calm'), (2.85, 'grave'), (3.55, 'hear'), (4.35, 'pleased'), (5.1, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), *[k for i, t in enumerate(hits) for k in ((t - .25, (-3, 0, 0)), (t + .06, (6 + 2 * i, 0, 0)))], (3.3, (8, -8, -9)), (3.6, (12, -8, -11)), (4.1, (11, -8, -11)), (4.6, (0, 3, 5)), (5.2, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), *[k for t in hits for k in ((t - .25, (-3, -2, 0)), (t + .04, (4, 0, 0)))], (3.4, (6, -3, -2)), (4.1, (6, -3, -2)), (4.8, (0, 0, 0))],
                'hips.loc': [(.3, (0, 0, 0)), *[k for t in hits for k in ((t - .2, (0, 0, .02)), (t + .04, (0, 0, -.03)))], (3.2, (0, 0, 0)), (3.55, (0, 0, 0)), (3.62, (0, 0, .03)), (3.8, (0, 0, 0))],
                'prop.loc': [(.3, (0, 0, 0)), *[k for i, t in enumerate(hits) for k in ((t - .18, (0, 0, .16 + .03 * i)), (t, (0, 0, 0)), (t + .2, (0, 0, 0)))], (3.55, (0, 0, 0)), (3.62, (0, 0, .05)), (3.74, (0, 0, 0))]},
        extra=lambda t, T: flicker(t, T, jump(t, T)))


def hestia_offer():
    """Take it. Everyone does."""
    f = FACES['hestia']
    grow = key1([(.8, 1), (1.5, 1.75), (3.3, 1.75), (4.0, 1)])
    return dict(T=5, grip=('R',), stretch=.2, faces={'blink': {**f, 'shut': BOTH}, 'kind': {**f, 'lid': .3, 'brow': (.02, -.012)}, 'talk': {**f, 'mouth': 'open', 'lid': .28}, 'warm': {**f, 'shut': BOTH, 'happy': 1}},
        face=[(0, None), (.6, 'blink'), (.75, 'kind'), (1.45, 'talk'), (1.95, 'kind'), (2.5, 'warm'), (3.4, 'kind'), (4.2, 'blink'), (4.35, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.8, (6, 6, 0)), (1.5, (3, 2, 9)), (2.5, (4, 2, 11)), (3.3, (4, 2, 11)), (4.3, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.8, (-1, 6, 0)), (1.5, (9, -7, 0)), (3.3, (9, -7, 0)), (4.3, (0, 0, 0))],
                'hips.loc': [(0, (0, 0, 0)), (1.5, (0, -.04, -.02)), (3.3, (0, -.04, -.02)), (4.3, (0, 0, 0))],
                'hand.L.loc': [(0, (0, 0, 0)), (.75, (-.10, .04, .02)), (1.5, (-.05, -.30, .14)), (2.4, (-.05, -.32, .16)), (3.3, (-.05, -.31, .15)), (4.4, (0, 0, 0))]},
        extra=lambda t, T: flicker(t, T, grow(t, T)))


def hestia_hymn():
    """All the verses, by heart."""
    f = FACES['hestia']
    sing, hold = {**f, 'shut': BOTH, 'mouth': 'open', 'brow': (.03, -.01)}, {**f, 'shut': BOTH, 'mouth': 'gasp', 'brow': (.035, -.01)}
    return dict(T=6, grip=('R',), stretch=.15, faces={'rest': {**f, 'shut': BOTH, 'brow': (.02, -.01)}, 'sing': sing, 'hold': hold},
        face=[(0, 'rest'), (.25, 'sing'), (.95, 'hold'), (1.4, 'rest'), (1.65, 'sing'), (2.5, 'hold'), (3.0, 'rest'), (3.2, 'sing'), (3.8, 'hold'), (5.2, 'rest')],
        tracks={'head.rot': [(0, (3, -4, -5)), (1.0, (-3, 3, 5)), (2.0, (2, -4, -6)), (3.1, (3, 2, 4)), (4.2, (-9, 0, 0)), (5.0, (-9, 0, 0))],
                'spine.rot': [(0, (1, -2, -3)), (1.0, (-2, 2, 3)), (2.0, (1, -2, -3)), (3.1, (2, 0, 2)), (4.2, (-5, 0, 0)), (5.0, (-5, 0, 0))],
                'hips.loc': [(0, (-.03, 0, 0)), (1.0, (.03, 0, .01)), (2.0, (-.03, 0, 0)), (3.1, (.02, 0, -.015)), (4.2, (0, 0, .025)), (5.0, (0, 0, .025))],
                'hand.L.loc': [(0, (0, 0, 0)), (1.0, (.04, -.04, .06)), (2.0, (0, 0, .02)), (3.1, (-.02, -.02, .04)), (4.2, (.12, -.08, .24)), (5.0, (.12, -.08, .24))]},
        extra=lambda t, T: flicker(t, T, key1([(3.2, 1), (4.2, 1.5), (5.0, 1.5), (5.8, 1)])(t, T)))


def hestia_tilt():
    """Necks do not do that."""
    f = FACES['hestia']
    ox = {**f, 'iris': ('#6a0008', '#e01020', '#ff6a50'), 'brow': (.0, .0), 'lid': .12}
    dark = [(1.9, 0), (2.25, 1), (3.1, 1), (3.22, 0)]
    return dict(T=5, grip=('R',), stretch=.15, dim=dark, faces={'blink': {**f, 'shut': BOTH}, 'stare': {**f, 'lid': .06}, 'ox': ox, 'kind': {**f, 'shut': BOTH, 'happy': 1}},
        face=[(0, None), (.4, 'blink'), (.55, 'stare'), (2.05, 'ox'), (3.12, 'blink'), (3.4, 'kind'), (4.4, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.7, (2, 0, 0)), (.86, (3, 0, 10)), (1.3, (3, 0, 11)), (1.44, (4, 0, 22)), (1.95, (4, 0, 23)), (2.12, (6, 0, 36)), (3.1, (7, 0, 38)), (3.26, (-2, 0, -3)), (3.6, (3, 0, 2)), (4.2, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (1.9, (0, 0, 0)), (2.12, (3, 0, -4)), (3.1, (4, 0, -4)), (3.26, (-2, 0, 0)), (3.7, (0, 0, 0))],
                'hips.loc': [(3.1, (0, 0, 0)), (3.26, (0, 0, .02)), (3.5, (0, 0, -.01)), (3.8, (0, 0, 0))]},
        extra=lambda t, T: flicker(t, T, 1 + .5 * float(ease(dark, t, T)[0])))


def charon_examine():
    """Very close. Neither of them blinks."""
    f = FACES['charon']
    scare = key1([(1.2, 0), (1.5, 1), (2.6, 1), (3.1, 0)])
    def shy(t, T):
        q = scare(t, T)
        p = passenger(t, T)
        return {'passenger.loc': (.028 * q * math.sin(2 * math.pi * 5 * t), .03 * q, p['passenger.loc'][2] - .012 * q), 'passenger.rot': (0, (1 - q) * p['passenger.rot'][2] + 150 * key1([(1.35, 0), (1.7, 1), (2.7, 1), (3.0, 0)])(t, T), 0)}
    return dict(T=5, stretch=.3, faces={'blink': {**f, 'shut': BOTH}, 'peer': {**f, 'shut': (-1,), 'eh': .19, 'mouth': 'o', 'brow': (-.02, .03)}, 'hm': {**f, 'mouth': 'smirk', 'lid': .3, 'brow': (-.03, .02)}, 'glee': {**f, 'shut': BOTH, 'happy': 1, 'mouth': 'open'}},
        face=[(0, None), (.5, 'hm'), (1.2, 'peer'), (2.75, 'hm'), (3.3, 'glee'), (4.3, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.7, (6, 14, 4)), (1.3, (6, 10, 9)), (1.9, (8, 14, 13)), (2.6, (6, 8, 7)), (3.1, (0, 14, 4)), (3.4, (6, 14, 4)), (3.7, (0, 14, 4)), (4.6, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.7, (2, 4, 0)), (1.3, (6, 4, 2)), (2.6, (6, 4, 2)), (3.1, (-2, 4, 0)), (4.6, (0, 0, 0))],
                'hips.loc': [(0, (0, 0, 0)), (1.3, (0, 0, -.03)), (2.6, (0, 0, -.03)), (3.1, (0, 0, .015)), (4.0, (0, 0, 0))],
                'hand.L.loc': [(0, (0, 0, 0)), (.7, (.02, -.12, .24)), (1.3, (.04, -.42, .42)), (2.6, (.04, -.42, .42)), (3.1, (.06, -.16, .24)), (4.6, (0, 0, 0))],
                'hand.R.loc': [(0, (0, 0, 0)), (1.2, (-.06, .16, .02)), (2.6, (-.06, .16, .02)), (3.2, (-.10, -.18, .32)), (3.9, (-.10, -.18, .30)), (4.7, (0, 0, 0))],
                'item.L.rot': [(1.3, (0, 0, 0)), (1.65, (0, 0, 14)), (2.0, (0, 0, -10)), (2.4, (0, 0, 6)), (2.8, (0, 0, 0))]}, extra=shy)


def charon_juggle():
    """Doctors say you shouldn't. She checked: she's the doctor."""
    f = FACES['charon']
    up, land = .85, 1.95
    def jar(t, T):
        q = min(1, max(0, (t - up) / (land - up)))
        h = 4 * q * (1 - q)
        e = 1 if up < t < land else max(0, 1 - (t - land) / .9) if t >= land else 0
        return {'item.L.loc': (.42 * min(1, 1.3 * h), -.34 * min(1, 1.5 * h), 1.0 * h), 'item.L.rot': (360 * q, 0, 10 * math.sin(2 * math.pi * q) + (8 * math.sin(2 * math.pi * 3 * (t - land)) * e if t > land else 0)),
                'passenger.loc': (.03 * e * math.sin(2 * math.pi * 4.3 * t), 0, .008 * wave(t, T, 4) + .035 * e * abs(math.sin(2 * math.pi * 3.1 * t))), 'passenger.rot': (0, 0, 9 * wave(t, T, 2) + 40 * e * math.sin(2 * math.pi * 2.2 * (t - up)))}
    return dict(T=4.5, stretch=.25, faces={'blink': {**f, 'shut': BOTH}, 'sly': {**f, 'mouth': 'smirk', 'lid': .25, 'browup': {1: .04}}, 'up': {**f, 'mouth': 'open', 'brow': (.04, .035), 'eh': .185}, 'phew': {**f, 'shut': BOTH, 'mouth': 'gasp', 'brow': (.04, -.01)}, 'glee': {**f, 'shut': BOTH, 'happy': 1, 'mouth': 'open'}},
        face=[(0, None), (.3, 'sly'), (.85, 'up'), (2.0, 'phew'), (2.6, 'glee'), (3.7, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.6, (7, 14, 4)), (.9, (0, 15, 4)), (1.4, (-12, 18, 5)), (1.95, (8, 16, 4)), (2.2, (4, 12, 2)), (2.7, (-3, -5, -9)), (3.5, (-2, -5, -9)), (4.2, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.65, (5, 5, 0)), (.9, (-4, 5, 0)), (1.6, (-3, 6, 0)), (1.98, (7, 6, 2)), (2.7, (-2, -2, -2)), (4.2, (0, 0, 0))],
                'hips.loc': [(.3, (0, 0, 0)), (.66, (0, 0, -.055)), (.88, (0, 0, .035)), (1.4, (0, 0, 0)), (1.9, (.02, 0, 0)), (2.05, (.02, 0, -.075)), (2.5, (0, 0, 0))],
                'hand.L.loc': [(.2, (0, 0, 0)), (.64, (.06, -.04, -.10)), (.86, (.06, -.08, .20)), (1.4, (.06, -.08, .10)), (1.92, (.04, -.08, .12)), (2.06, (.04, -.06, -.10)), (2.6, (.04, -.04, .10)), (3.6, (.02, -.02, .06)), (4.3, (0, 0, 0))],
                'hand.R.loc': [(.3, (0, 0, 0)), (.9, (-.20, -.08, .18)), (1.6, (-.22, -.10, .24)), (2.05, (.10, -.20, .14)), (2.6, (-.02, -.20, .34)), (3.3, (-.02, -.20, .34)), (4.2, (0, 0, 0))]}, extra=jar)


def ferry_pole(k):
    x, y, _ = k.arms[-1][2]
    wood = mat('#b98a55', .7, bump=.2)
    k.bone = 'item.R'
    k.sweep([(x, y - .05, .0), (x + .006, y - .05, .9), (x - .006, y - .05, 1.9), (x, y - .05, 2.75)], lambda t: .042 - .008 * t, wood, name='pole', n=12)
    k.rod((x, y - .05, .0), (x, y - .05, .12), .050, mat('#8b8f98', .4, .8))
    k.bone = None


def charon_ferry():
    """There was a river here once."""
    f = FACES['charon']
    at = np.array([-.56, -.15, .02])
    push = lambda *p: tuple(at + np.array(p))
    stroke, lean, body, head = [], [], [], []
    for s in (0, 2.75):
        stroke += [(s, push(0, 0, .02)), (s + .7, push(.03, -.10, .32)), (s + 1.15, push(.0, -.12, .0)), (s + 2.1, push(-.02, .10, .0))]
        lean += [(s, (0, 0, 0)), (s + .7, (6, 0, 2)), (s + 1.15, (-7, 0, 1)), (s + 2.1, (9, 0, -2))]
        body += [(s, (0, 0, 0)), (s + .7, (-6, -9, 0)), (s + 1.15, (2, -11, 0)), (s + 2.1, (11, 5, 0))]
        head += [(s, (0, 0, 0)), (s + .7, (-4, 4, 3)), (s + 1.15, (3, 6, 2)), (s + 2.1, (-6, -4, -3))]
    return dict(T=5.5, stretch=.3, setup=ferry_pole, faces={'blink': {**f, 'shut': BOTH}, 'far': {**f, 'lid': .2, 'brow': (.02, .0)}, 'hum': {**f, 'shut': BOTH, 'brow': (.02, .0)}, 'talk': {**f, 'mouth': 'open'}},
        face=[(0, 'far'), (.9, 'hum'), (2.4, 'far'), (3.3, 'talk'), (3.8, 'hum'), (5.0, 'far')],
        tracks={'hand.R.loc': stroke, 'item.R.rot': lean, 'spine.rot': body, 'head.rot': head,
                'hips.loc': [k for s in (0, 2.75) for k in ((s, (0, 0, 0)), (s + .7, (0, .02, .03)), (s + 1.15, (0, .03, -.02)), (s + 2.1, (0, -.04, -.05)))],
                'hand.L.loc': [k for s in (0, 2.75) for k in ((s, (.02, .02, .0)), (s + .9, (.06, .0, .08)), (s + 2.1, (.04, .06, .02)))]},
        extra=lambda t, T: {**passenger(t, T), 'master.rot': (1.2 * wave(t, T, 2, .1), 0, 2.6 * wave(t, T, 2)), 'master.loc': (0, 0, .018 + .018 * wave(t, T, 4)), 'item.L.rot': (0, 0, -5 * wave(t, T, 2, -.08))})


def charon_cackle():
    """Bedside manner."""
    f = FACES['charon']
    n = 11
    shake = key1([(.9, 0), (1.2, 1), (2.7, 1), (3.0, 0)])
    def rattle(t, T):
        e, p = shake(t, T), passenger(t, T)
        return {'passenger.loc': (.02 * e * math.sin(2 * math.pi * 4.6 * t), 0, p['passenger.loc'][2] + .03 * e * abs(math.sin(2 * math.pi * 2.9 * t))), 'passenger.rot': (0, 0, p['passenger.rot'][2] + 24 * e * math.sin(2 * math.pi * 2.9 * t)),
                'item.L.rot': (0, 0, 9 * e * math.sin(2 * math.pi * 2.9 * t))}
    return dict(T=4.5, stretch=.2, faces={'blink': {**f, 'shut': BOTH}, 'heh': {**f, 'mouth': 'smirk', 'lid': .32, 'brow': (-.04, .02)}, 'ha': {**f, 'shut': BOTH, 'happy': 1, 'mouth': 'yawn', 'brow': (-.02, .03)}, 'ahem': {**f, 'mouth': 'o', 'brow': (.035, .01)}},
        face=[(0, None), (.25, 'heh'), (1.0, 'ha'), (2.85, 'blink'), (3.0, 'ahem'), (3.75, 'blink'), (3.88, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.65, (13, -6, -4)), (.8, (13, -6, -4)), *[(1.15 + .15 * i, (-13 if i % 2 else -7, 0, 3 if i % 4 < 2 else -3)) for i in range(n)], (3.0, (4, 0, 0)), (3.3, (4, -16, 0)), (3.65, (4, 15, 0)), (4.1, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.75, (9, -3, 0)), (1.2, (-9, 0, 0)), (2.7, (-9, 0, 0)), (3.05, (2, 0, 0)), (4.1, (0, 0, 0))],
                'hips.loc': [(0, (0, 0, 0)), (.75, (0, 0, -.05)), *[(1.15 + .15 * i, (0, 0, .02 if i % 2 else -.012)) for i in range(n)], (3.0, (0, 0, -.015)), (3.5, (0, 0, 0))],
                'hand.R.loc': [(0, (0, 0, 0)), (.75, (.12, -.20, .20)), (1.2, (-.36, -.10, .44)), (2.7, (-.36, -.10, .42)), (3.1, (.10, -.36, .48)), (3.6, (.10, -.36, .48)), (4.2, (0, 0, 0))],
                'hand.L.loc': [(0, (0, 0, 0)), (.75, (-.06, .02, .02)), (1.2, (.26, .02, .32)), (2.7, (.26, .02, .30)), (3.1, (0, 0, 0))]}, extra=rattle)


def charon_pronounce():
    """She has bad news. She is thrilled."""
    f = FACES['charon']
    return dict(T=5.5, stretch=.3, faces={'blink': {**f, 'shut': BOTH}, 'study': {**f, 'mouth': 'firm', 'lid': .26, 'brow': (-.03, .02)}, 'aha': {**f, 'mouth': 'gasp', 'brow': (.04, .03), 'eh': .185}, 'talk': {**f, 'mouth': 'open', 'lid': .1, 'browup': {1: .04}}, 'glee': {**f, 'shut': BOTH, 'happy': 1, 'mouth': 'open'}},
        face=[(0, None), (.4, 'study'), (1.4, 'blink'), (1.52, 'study'), (2.3, 'aha'), (2.75, 'talk'), (3.4, 'glee'), (4.7, None)],
        tracks={'head.rot': [(0, (0, 0, 0)), (.8, (3, -12, -9)), (1.3, (3, -12, -10)), (1.7, (3, 11, 9)), (2.15, (4, 11, 10)), (2.4, (-6, 0, 0)), (2.75, (4, 0, 0)), (3.0, (-2, 0, 3)), (3.3, (9, 0, 5)), (3.6, (-1, 0, 7)), (3.9, (8, 0, 7)), (4.2, (-1, 0, 6)), (5.0, (0, 0, 0))],
                'spine.rot': [(0, (0, 0, 0)), (.8, (11, -5, -4)), (1.3, (11, -5, -4)), (1.7, (11, 5, 4)), (2.15, (11, 5, 4)), (2.4, (-6, 0, 0)), (2.8, (6, 7, 0)), (3.4, (4, 6, 0)), (5.0, (0, 0, 0))],
                'hips.loc': [(0, (0, 0, 0)), (.8, (-.04, 0, -.03)), (1.7, (.04, 0, -.03)), (2.15, (.04, 0, -.03)), (2.4, (0, 0, .03)), (2.8, (0, 0, -.02)), (3.5, (0, 0, 0))],
                'hand.R.loc': [(0, (0, 0, 0)), (.8, (.20, -.40, .48)), (2.2, (.20, -.40, .48)), (2.45, (.0, -.14, .54)), (2.8, (.10, -.44, .30)), (3.4, (.10, -.42, .30)), (3.9, (-.24, -.10, .26)), (4.4, (-.24, -.10, .24)), (5.2, (0, 0, 0))],
                'hand.L.loc': [(0, (0, 0, 0)), (.8, (.06, .10, -.02)), (2.2, (.06, .10, -.02)), (2.8, (.04, .06, .04)), (3.9, (.16, .04, .14)), (4.4, (.16, .04, .12)), (5.2, (0, 0, 0))]}, extra=passenger)


MOVES = {
    'alice_short': dict(idle=alice_short_idle, startle=alice_short_startle),
    'alice_patch': dict(idle=alice_patch_idle, stand=alice_patch_stand),
    'alice': dict(idle=alice, wave=alice_wave, twirl=alice_twirl, ponder=alice_ponder,
                  skip=alice_skip, curtsy=alice_curtsy, swing=alice_swing, peek=alice_peek, shiver=alice_shiver),
    'mitzi': dict(idle=mitzi, wink=mitzi_wink, giggle=mitzi_giggle, lift=mitzi_lift,
                  cat=mitzi_cat, kiss=mitzi_kiss, spin=mitzi_spin, pout=mitzi_pout, dance=mitzi_dance),
    'victoria': dict(idle=victoria, wine=victoria_wine, hair_toss=victoria_hair_toss, challenge=victoria_challenge,
                     salute=victoria_salute, guard=victoria_guard, soften=victoria_soften, rose=victoria_rose, laugh=victoria_laugh),
    'hestia': dict(idle=hestia, bless=hestia_bless, laugh=hestia_laugh, snuff=hestia_snuff,
                   hush=hestia_hush, knock=hestia_knock, offer=hestia_offer, hymn=hestia_hymn, tilt=hestia_tilt),
    'charon': dict(idle=charon, smirk=charon_smirk, shrug=charon_shrug, bow=charon_bow,
                   examine=charon_examine, juggle=charon_juggle, ferry=charon_ferry, cackle=charon_cackle, pronounce=charon_pronounce),
    'hestia_unveiled': dict(idle=hestia_unveiled, stare=unveiled_stare, flare=unveiled_flare, toss=unveiled_toss),
    'hestia_ascendant': dict(idle=hestia_ascendant, unfold=ascendant_unfold, sing=ascendant_sing, land=ascendant_land),
    'white_ox': dict(idle=ox_idle(False), toll=ox_toll, shelter=ox_shelter, listen=ox_listen),
    'white_ox_open': dict(idle=ox_idle(True), bellow=ox_bellow, loom=ox_loom, paw=ox_paw),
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
