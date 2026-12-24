"""Builds Clockwork's cast in Blender and renders them with Cycles.

    pip install bpy pillow
    python art/blender/render.py alice --out art/renders          # one character
    python art/blender/render.py cast --out art/renders           # all five together
Animate with --animate [move]: a looping .mp4 and .gif of one character (moves: see motion.py). --step 2 renders every other frame.
Options: --transparent, --save (also writes a .blend), --scale 0.5, --samples 32, --view back|side|face
Besides the five and Hestia's forms: alice_short and alice_patch (Alice later on), forms and alice_change (all stages in a row).
"""
import argparse
import math
import os
import sys
import subprocess
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
from cast import CAST, GOLD, LATER
from forms import FORMS
from kit import Kit, lin, mat, rot
from motion import FPS, MOVES, animate

# backdrop, rim light, glow
MOOD = {
    'alice': ('#6b5566', '#ffc4d6', '#ff9fb8'), 'mitzi': ('#4d4462', '#d2b8ff', '#b07cf0'),
    'victoria': ('#57343a', '#ff9a90', '#f0483c'), 'hestia': ('#44465c', '#b8c4ff', '#ffd8a0'),
    'charon': ('#55483a', '#ffc070', '#ffcf80'), 'cast': ('#4a4258', '#dcc8ff', '#ffb870'),
}
MOOD.update({
    'hestia_unveiled': ('#4a3040', '#ff8a80', '#ff6a50'), 'hestia_ascendant': ('#40304c', '#ffd0d8', '#ffb070'),
    'white_ox': ('#4a4658', '#e8e4ff', '#ffdf9a'), 'white_ox_open': ('#4c2028', '#ff7a6a', '#ff5030'), 'forms': ('#40384e', '#e0d4ff', '#ffb870'),
})
MOOD.update({'alice_short': ('#6a4440', '#ffb48a', '#ff7a4a'), 'alice_patch': ('#39364a', '#aeb8e8', '#c98aa0'), 'alice_change': ('#4c3f52', '#ffd0dc', '#ff9a80')})
EVERYONE = {**CAST, **LATER, **FORMS}
# the transformation, left to right: who, x, y, turn
CHANGE = [('hestia', -5.05, -.4, 8), ('hestia_unveiled', -3.0, -.3, 5), ('hestia_ascendant', -.55, 0, 0), ('white_ox', 3.6, .6, -20)]
CHANGES = {'forms': CHANGE, 'alice_change': [('alice', -2.35, -.1, 6), ('alice_short', 0, -.1, 0), ('alice_patch', 2.2, -.1, -6)]}
ORDER = ['charon', 'mitzi', 'alice', 'victoria', 'hestia']


def light(name, loc, target, size, power, col):
    d = bpy.data.lights.new(name, 'AREA')
    d.size, d.energy, d.color = size, power, lin(col)
    o = bpy.data.objects.new(name, d)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o)


def stage(who, wide, ox=False):
    """A clock-dial plinth, and a great clock on the wall behind."""
    k = Kit('stage')
    wall, _, glow = MOOD[who]
    r = 6.4 if who == 'forms' else 5.2 if wide else 2.2 if ox else 1.25
    brass, dark = mat('#d9a858', .35, .7), mat('#3a3142', .5)
    k.lathe([(-.20, .01, .01), (-.20, r * 1.04, r * 1.04), (-.05, r * 1.04, r * 1.04), (-.015, r * 1.03, r * 1.03), (0, r, r), (0, r * .99, r * .99), (0, .01, .01)], dark, 128, name='plinth', sub=0)
    k.lathe([(-.17, r * 1.045, r * 1.045), (-.09, r * 1.045, r * 1.045)], brass, 128, name='rim', solid=.02, sub=0)
    for i in range(60 if not wide else 120):
        a = math.radians(i * (6 if not wide else 3))
        big = i % 5 == 0
        L = .12 if big else .05
        k.box(((r * .92) * math.sin(a), -(r * .92) * math.cos(a), .004), (.026 if big else .012, L, .012), brass, rot(z=math.degrees(a)), .001, 'tick')
    m, W = mat(wall, .9), 8 if ox else 4.5
    k.mesh([(-30, W, -.2), (30, W, -.2), (30, W, 20), (-30, W, 20)], [(0, 1, 2, 3)], m, 'wall', 0)
    k.mesh([(-30, -20, -.2), (30, -20, -.2), (30, W, -.2), (-30, W, -.2)], [(0, 1, 2, 3)], m, 'floor', 0)
    R, cz = (3.9, 2.7) if who == 'forms' else (3.3, 2.1) if wide else (3.15, 2.75) if ox else (1.85, 1.95)
    ring, y = mat('#8a6a48', .4, .8), 5.0 if ox else 4.1 if wide else 3.3
    k.torus((0, y, cz), R, .06, ring, seg=128)
    k.torus((0, y, cz), R * .8, .025, ring, seg=128)
    lit = mat(glow, emit=1.5)
    for i in range(12):
        Q = rot(y=30 * i)
        k.box(np.array([0, y, cz]) + Q @ np.array([0, 0, R * .9]), (.09 if i % 3 else .16, .05, R * .13), lit, Q, .01, 'hour')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('who', choices=[*EVERYONE, 'cast', *CHANGES])
    ap.add_argument('--out', default='.')
    ap.add_argument('--scale', type=float, default=1)
    ap.add_argument('--samples', type=int, default=160)
    ap.add_argument('--view', default='front', choices=['front', 'back', 'side', 'face'])
    ap.add_argument('--transparent', action='store_true')
    ap.add_argument('--save', action='store_true')
    ap.add_argument('--animate', nargs='?', const='idle', metavar='MOVE', help='idle (default) or one of the moves in motion.py')
    ap.add_argument('--step', type=int, default=1)
    ap.add_argument('--only', default='', help='comma-separated frames: write just those stills')
    ap.add_argument('--threads', type=int, default=0)
    a = ap.parse_args()
    if a.animate and a.who not in MOVES:
        ap.error('--animate takes one of ' + ', '.join(MOVES))
    if a.animate and a.animate not in MOVES[a.who]:
        ap.error(f'{a.who} can: ' + ', '.join(MOVES[a.who]))
    a.out = os.path.abspath(a.out)
    os.makedirs(a.out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    wide = a.who == 'cast' or a.who in CHANGES
    ox = a.who.startswith('white_ox')
    with tempfile.TemporaryDirectory() as tmp:
        for i, n in enumerate(ORDER if a.who == 'cast' else [c[0] for c in CHANGES[a.who]] if wide else [a.who]):
            k = EVERYONE[n](tmp)
            if a.animate:
                frames, dim = animate(k, tmp, a.animate)
            elif n in LATER:                                   # their bearing is half of who they are now
                animate(k, tmp)
                sc.frame_set(1)
            if a.who in CHANGES:
                _, x, y, turn = CHANGES[a.who][i]
                k.root.location = (x, y, 0)
                k.root.scale = [1.25 if n == 'white_ox' else 1] * 3
                k.root.rotation_euler[2] = math.radians(turn)
            elif wide:
                x = (i - 2) * 2.15
                k.root.location = (x, .3 * abs(i - 2) - .6, 0)
                k.root.rotation_euler[2] = -math.radians((i - 2) * 6)
            else:
                k.root.rotation_euler[2] = math.radians({'front': -20 if ox else -9, 'back': 162, 'side': -65, 'face': 0}[a.view])
    if not a.transparent:
        stage(a.who, wide, ox)
    _, rim, glow = MOOD[a.who]
    s = 2.3 if wide else 1.75 if ox else 1
    light('key', (-2.4 * s, -5.0 * s, 3.6 * s), (0, 0, 1.7), 2.0 * s, 330 * s * s, '#fff0e2')
    light('fill', (2.4 * s, -5.6 * s, 1.5 * s), (0, 0, 1.6), 3.5 * s, 210 * s * s, '#d8dcff')
    light('rimL', (-2.8 * s, 2.3 * s, 3.4 * s), (0, 0, 1.8), 1.3 * s, 170 * s * s, rim)
    light('rimR', (2.8 * s, 2.3 * s, 3.0 * s), (0, 0, 1.6), 1.3 * s, 170 * s * s, glow)
    w = bpy.data.worlds.new('world')
    sc.world = w
    w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == 'BACKGROUND'), None)
    bg.inputs[0].default_value = (*lin('#8a86a8'), 1)
    bg.inputs[1].default_value = .7

    cam = bpy.data.cameras.new('cam')
    co = bpy.data.objects.new('cam', cam)
    sc.collection.objects.link(co)
    sc.camera = co
    cam.lens = 70
    tall = a.who in ('victoria', 'hestia') or a.who in FORMS
    if a.who == 'forms':
        res, loc, tgt = (2560, 1200), (.35, -28.5, 3.8), (.35, 0, 2.05)
    elif a.who == 'alice_change':
        res, loc, tgt = (2400, 1200), (0, -17.6, 2.7), (0, 0, 1.60)
    elif ox:
        res, loc, tgt = (1600, 1600), (0, -13.2, 2.7), (0, 0, 2.05)
        if a.view == 'face':
            loc, tgt = (0, -9, 2.6), (0, 0, 2.45)
    elif wide:
        res, loc, tgt = (2560, 1200), (0, -23.5, 3.2), (0, 0, 1.6)
    else:
        res, loc, tgt = (1200, 1600), (0, -9.3 if tall else -8.6, 2.3), (0, 0, 1.72 if tall else 1.5)
        if a.view == 'face':
            loc, tgt = (0, -5.2, 2.25), (0, 0, 2.05)
    co.location = loc
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

    sc.render.engine = 'CYCLES'
    sc.cycles.samples = a.samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8
    sc.render.film_transparent = a.transparent
    sc.render.resolution_x, sc.render.resolution_y = (int(v * a.scale) for v in res)
    sc.view_settings.view_transform = 'Khronos PBR Neutral'
    if a.threads:
        sc.render.threads_mode, sc.render.threads = 'FIXED', a.threads
    name = a.who + ('_' + a.animate if a.animate and a.animate != 'idle' else '') + ('' if a.view == 'front' else '_' + a.view) + ('_transparent' if a.transparent else '')
    if a.animate:
        sc.frame_start, sc.frame_end, sc.frame_step = 1, frames, a.step
        sc.render.fps = FPS
        sc.render.use_persistent_data = True
        if any(dim):                                       # the room darkens with the mood
            for n, low in (('key', .22), ('fill', .25), ('rimR', .5)):
                L = bpy.data.lights[n]
                full = L.energy
                for i in range(frames + 1):
                    L.energy = full * (1 - (1 - low) * dim[i % frames])
                    L.keyframe_insert('energy', frame=i + 1)
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.out, name + '.blend'), compress=True)
    if a.animate:                                          # many frames: spend samples only where it's noisy
        sc.cycles.max_bounces, sc.cycles.adaptive_threshold = 5, .06
    if not a.animate:
        sc.render.filepath = os.path.join(a.out, name + '.png')
        bpy.ops.render.render(write_still=True)
        return
    with tempfile.TemporaryDirectory() as tmp:
        only = [int(f) for f in a.only.split(',') if f]
        for n, f in enumerate(only or range(1, frames + 1, a.step)):
            sc.frame_set(f)
            sc.render.filepath = os.path.join(a.out, f'{name}_{f:03}.png') if only else os.path.join(tmp, f'{n:04}.png')
            bpy.ops.render.render(write_still=True)
        if only:
            return
        src = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS / a.step), '-i', os.path.join(tmp, '%04d.png')]
        dst = os.path.join(a.out, name)
        subprocess.run([*src, '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', dst + '.mp4'], check=True)
        subprocess.run([*src, '-vf', 'scale=360:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4', dst + '.gif'], check=True)


main()
