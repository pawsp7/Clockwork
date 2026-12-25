"""Gives a character a skeleton: every part is weighted by what it is and where it sits.

Arms are two-bone IK chains that reach for the hand.L / hand.R bones, so a hand stays on its
staff or hammer whatever the body does. L is the character's left (+X), R the right.
"""
import math
import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

SIDE = {-1: 'R', 1: 'L'}
HAIR = {'hair', 'ringlet', 'cap'}
FEET = {'leg', 'sock', 'shoe', 'cuff'}
CHEST = {'capelet', 'shawl', 'collar', 'choker', 'heart', 'lapel', 'tie', 'bodice'}


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def weights(k, name, bone, P):
    """{bone: weight per vertex} for points P."""
    if hasattr(k, 'weigh') and not bone:
        return k.weigh(name, P)
    x, z, one = P[:, 0], P[:, 2], np.ones(len(P))
    if isinstance(bone, str):
        return {bone: one}
    if bone and bone[0] == 'span':                       # stretched between two bones, along x
        _, a, b, x0, x1 = bone
        w = np.clip((x - x0) / (x1 - x0), 0, 1)
        return {a: 1 - w, b: w}
    if bone and bone[0] == 'arm':
        s = bone[1]
        sh, e, h = k.arms[s]
        u, v = (e - sh) / np.linalg.norm(e - sh), (h - e) / np.linalg.norm(h - e)
        n = (u + v) / np.linalg.norm(u + v)
        f = smooth(-.08, .08, (P - e) @ n)
        return {'arm.' + SIDE[s]: 1 - f, 'fore.' + SIDE[s]: f}
    if name in HAIR:
        w2 = smooth(1.65, 1.0, z)
        w1 = smooth(2.25, 1.65, z) * (1 - w2)
        r, l = smooth(-.25, -.65, x), smooth(.25, .65, x)
        out = {'head': 1 - w1 - w2}
        for q, g in (('R', r), ('L', l), ('B', 1 - r - l)):
            out['hair.' + q], out['hair2.' + q] = w1 * g, w2 * g
        return out
    if name in FEET:
        w = smooth(.35, .75, z)
        return {'master': 1 - w, 'hips': w}
    if name == 'neck':
        w = smooth(1.42, 1.56, z)
        return {'head': w, 'spine': 1 - w}
    if z.mean() > 1.62:
        return {'head': one}
    if name in CHEST:
        return {'spine': one}
    if name == 'habit' or (name == 'trim' and z.mean() < .3):
        up, low = smooth(.75, 1.1, z), smooth(.75, .1, z)
        return {'spine': up, 'master': low, 'hips': np.clip(1 - up - low, 0, 1)}
    if name == 'trim' and z.mean() > .9:
        return {'spine': one}
    up, sk = smooth(.92, 1.06, z), smooth(.95, .5, z)
    return {'spine': up, 'skirt': sk, 'hips': np.clip(1 - up - sk, 0, 1)}


class Rig:
    def __init__(self, k, grip=(), stretch=.08):
        """grip: hands (as 'R', 'L') that hold on to the prop rather than follow the body."""
        self.k = k
        data = bpy.data.armatures.new(k.name + '_rig')
        self.ob = ob = bpy.data.objects.new(k.name + '_rig', data)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT')
        up = np.array([0, 0, .2])

        def bone(name, at, parent=None, tail=None):
            b = data.edit_bones.new(name)
            b.head = Vector(at)
            b.tail = Vector(tail if tail is not None else np.array(at) + up)
            if parent:
                b.parent = data.edit_bones[parent]
        bone('master', (0, 0, 0))
        bone('hips', (0, 0, .82), 'master')
        bone('spine', (0, 0, .97), 'hips')
        bone('skirt', (0, 0, .95), 'hips')
        bone('head', getattr(k, 'neck', (0, .02, 1.52)), 'spine')
        bone('prop', (*k.prop, .0), 'master') if getattr(k, 'prop', None) else None
        for q, x, y in (('R', -.8, .08), ('L', .8, .08), ('B', 0, .72)):
            bone('hair.' + q, (x, y, 2.2), 'head')
            bone('hair2.' + q, (x, y, 1.5), 'hair.' + q)
        for s, (sh, e, h) in k.arms.items():
            q = SIDE[s]
            bone('arm.' + q, sh, 'spine', e)
            bone('fore.' + q, e, 'arm.' + q, h)
            bone('hand.' + q, h, 'prop' if q in grip else 'spine')
            bone('item.' + q, h, 'hand.' + q)
        for n, (at, parent) in k.pivots.items():
            bone(n, at, parent)
        deform = {'hand.R', 'hand.L'}
        for b in data.edit_bones:
            b.use_deform = b.name not in deform
        bpy.ops.object.mode_set(mode='POSE')
        for s in k.arms:
            pb = ob.pose.bones['fore.' + SIDE[s]]
            c = pb.constraints.new('IK')
            c.target, c.subtarget, c.chain_count = ob, 'hand.' + SIDE[s], 2
            for n in ('arm.', 'fore.'):
                ob.pose.bones[n + SIDE[s]].ik_stretch = stretch
        bpy.ops.object.mode_set(mode='OBJECT')
        ob.parent = k.root
        ob.hide_render = True
        ob.show_in_front = True
        self.rest = {b.name: b.matrix_local.to_3x3() for b in data.bones}
        for part, name, spec in k.parts:
            me = part.data
            P = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get('co', P)
            for b, w in weights(k, name, spec, P.reshape(-1, 3)).items():
                g = None
                for lv in np.unique(np.round(w, 3)):
                    if lv > 0:
                        g = g or part.vertex_groups.new(name=b)
                        g.add(np.flatnonzero(np.round(w, 3) == lv).tolist(), float(lv), 'REPLACE')
            m = part.modifiers.new('rig', 'ARMATURE')
            m.object = ob
            part.modifiers.move(len(part.modifiers) - 1, 0)

    def key(self, frame, name, rot=(0, 0, 0), loc=(0, 0, 0), scale=(1, 1, 1)):
        """rot: degrees of (nod down, turn to her left, lean to her left); loc in world axes."""
        pb, M = self.ob.pose.bones[name], self.rest[name]
        R = Matrix.Rotation(math.radians(rot[1]), 3, 'Z') @ Matrix.Rotation(math.radians(rot[2]), 3, 'Y') @ Matrix.Rotation(math.radians(rot[0]), 3, 'X')
        q = (M.inverted() @ R @ M).to_quaternion()
        if pb.get('last') is not None and Quaternion(pb['last']).dot(q) < 0:
            q.negate()
        pb['last'] = list(q)
        pb.rotation_quaternion = q
        pb.location = M.inverted() @ Vector(loc)
        pb.scale = (scale[0], scale[2], scale[1])         # bones point up: their y is our z
        for ch in ('rotation_quaternion', 'location', 'scale'):
            pb.keyframe_insert(ch, frame=frame, group=name)


def expressions(k, faces, tmp, skin):
    """Adds alternative faces to the head material; returns {name: value socket} to switch them on."""
    import os
    import face
    from kit import GLOW, lin, picture
    head = next(o for o, n, _ in k.parts if n == 'head')
    nt = head.data.materials[0].node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    out = {}
    depth = bsdf.inputs['Coat Weight'].links[0].from_socket
    readers = [ln.to_socket for ln in depth.links]
    fire = bsdf.inputs['Emission Color']
    glow = fire.links[0].from_socket if fire.is_linked else None

    def mix(fac, a, b):
        n = nt.nodes.new('ShaderNodeMix')
        n.data_type = 'RGBA'
        i = [s for s in n.inputs if s.type == 'RGBA']
        nt.links.new(fac, n.inputs[0])
        for sock, v in ((i[0], a), (i[1], b)):
            if isinstance(v, tuple):
                sock.default_value = v
            else:
                nt.links.new(v, sock)
        return next(o for o in n.outputs if o.type == 'RGBA')
    for name, c in faces.items():
        path = os.path.join(tmp, f'{k.name}_{name}.png')
        face.paint(c, path)
        t, deep, lit = picture(nt, path)
        v = nt.nodes.new('ShaderNodeValue')
        v.label = v.name = 'face: ' + name
        v.outputs[0].default_value = 0
        prev = bsdf.inputs['Base Color'].links[0].from_socket
        nt.links.new(mix(v.outputs[0], prev, mix(t.outputs['Alpha'], (*lin(skin), 1), t.outputs['Color'])), bsdf.inputs['Base Color'])
        n = nt.nodes.new('ShaderNodeMix')                  # and the depth of its eyes
        nt.links.new(v.outputs[0], n.inputs[0])
        nt.links.new(depth, n.inputs[2])
        nt.links.new(deep, n.inputs[3])
        depth = n.outputs[0]
        if glow or lit:
            glow = mix(v.outputs[0], glow or (0, 0, 0, 1), lit or (0, 0, 0, 1))
        out[name] = v.outputs[0]
    for sock in readers:
        nt.links.new(depth, sock)
    if glow:
        nt.links.new(glow, fire)
        bsdf.inputs['Emission Strength'].default_value = GLOW
    return out
