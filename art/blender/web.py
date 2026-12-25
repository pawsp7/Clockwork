"""Exports a figurine for the 3D viewer in gallery/: one .glb with every animation, plus her faces.

    python art/blender/web.py alice gallery/models

The rig is baked: each joint is written in world space, once a frame, so IK, springs and props need
nothing special from whatever plays it back. Faces are pictures swapped on the head's material, listed
with their times in <name>.json.
"""
import io
import json
import math
import os
import struct
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image
from cast import CAST, LATER, SKIN
from face import deep_path
from forms import FORMS
import kit
from kit import _mats, lin
from motion import FPS, MOVES, PROPS, animate, ferry_pole, love, red_rose, wineglass
from rig import weights

kit.GROOVES = .25
ALL = {**CAST, **LATER, **FORMS}
# parts that only appear in one animation: joint -> (move, joint it copies)
GUEST = {'coin': ('idle', 'coin'), 'glass': ('wine', 'item.L'), 'rose': ('rose', 'item.L'), 'heart': ('kiss', 'heart'), 'pole': ('ferry', 'item.R')}
# and what builds them, where the everyday animation (which the mesh comes from) goes without
BRINGS = {'mitzi': {'heart': love}, 'victoria': {'glass': wineglass, 'rose': red_rose}, 'charon': {'pole': ferry_pole}}
UP = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]])        # Blender's Z up to glTF's Y up


class Glb:
    def __init__(self):
        self.bin, self.views, self.acc = bytearray(), [], []

    def view(self, data, target=None):
        while len(self.bin) % 4:
            self.bin.append(0)
        self.views.append({'buffer': 0, 'byteOffset': len(self.bin), 'byteLength': len(data), **({'target': target} if target else {})})
        self.bin += data
        return len(self.views) - 1

    def add(self, a, kind, target=None, norm=False, bounds=False):
        a = np.ascontiguousarray(a)
        ct = {'float32': 5126, 'uint32': 5125, 'uint16': 5123, 'int16': 5122, 'uint8': 5121, 'int8': 5120}[a.dtype.name]
        d = {'bufferView': self.view(a.tobytes(), target), 'componentType': ct, 'count': len(a), 'type': kind}
        if norm:
            d['normalized'] = True
        if bounds:
            m = a.reshape(len(a), -1)
            d['min'], d['max'] = m.min(0).tolist(), m.max(0).tolist()
        self.acc.append(d)
        return len(self.acc) - 1

    def save(self, path, doc):
        while len(self.bin) % 4:
            self.bin.append(0)
        doc.update(asset={'version': '2.0', 'generator': 'Clockwork'}, buffers=[{'byteLength': len(self.bin)}], bufferViews=self.views, accessors=self.acc)
        j = json.dumps(doc, separators=(',', ':')).encode()
        j += b' ' * (-len(j) % 4)
        with open(path, 'wb') as f:
            f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(self.bin)))
            f.write(struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(self.bin), 0x004E4942) + self.bin)


def build(who, tmp, move):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    k = ALL[who](tmp)
    F, dim = animate(k, tmp, move)
    return k, F, dim, next(o for o in bpy.data.objects if o.type == 'ARMATURE')


def geometry(ob):
    """Corner-split triangles of a part at rest, lightened for the web."""
    n = len(ob.data.vertices)
    for m in ob.modifiers:
        if m.type == 'ARMATURE' or (m.type == 'SUBSURF' and (n > 100 or 'tuft' in ob.name)):
            m.show_viewport = False
        if m.type == 'BEVEL':
            m.segments = 1
        if m.type == 'REMESH':
            m.voxel_size = .055
    bpy.context.view_layer.update()
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = e.to_mesh()
    me.calc_loop_triangles()
    L = len(me.loops)
    get = lambda col, attr, w, t=np.float32: (lambda b: (col.foreach_get(attr, b), b.reshape(-1, w) if w > 1 else b)[1])(np.empty(len(col) * w, t))
    co, li = get(me.vertices, 'co', 3), get(me.loops, 'vertex_index', 1, np.int32)
    no = get(me.corner_normals, 'vector', 3)
    uv = get(me.uv_layers[0].data, 'uv', 2) if me.uv_layers else np.zeros((L, 2), np.float32)
    col = get(me.color_attributes['Col'].data, 'color', 4)[li] if 'Col' in me.color_attributes else np.ones((L, 4), np.float32)
    tri = get(me.loop_triangles, 'loops', 3, np.int32)
    M = ob.matrix_basis
    if M != Matrix():
        co = co @ np.array(M.to_3x3()).T + np.array(M.translation)
    rows = np.c_[co[li], no, uv, col[:, :3]].astype(np.float32)
    key, idx = np.unique(np.round(rows, 4), axis=0, return_inverse=True)
    e.to_mesh_clear()
    return key, idx.reshape(-1)[tri]


def material(m, tmp):
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs
    v = lambda n: b[n].default_value
    c = [round(x, 4) for x in v('Base Color')]
    d = {'pbrMetallicRoughness': {'baseColorFactor': c, 'roughnessFactor': round(v('Roughness'), 3), 'metallicFactor': round(v('Metallic'), 3)}, 'extensions': {}}
    if v('Emission Strength') > 0 and v('Emission Color')[0] + v('Emission Color')[1] > 0 and any(n.is_linked is False for n in [b['Emission Color']]):
        s = v('Emission Strength')
        d['emissiveFactor'] = [round(x, 4) for x in list(v('Emission Color'))[:3]]
        d['extensions']['KHR_materials_emissive_strength'] = {'emissiveStrength': round(min(s, 4), 3)}
    if v('Coat Weight') and not b['Coat Weight'].is_linked:
        d['extensions']['KHR_materials_clearcoat'] = {'clearcoatFactor': round(v('Coat Weight'), 2), 'clearcoatRoughnessFactor': .2}
    if v('Sheen Weight'):
        s = v('Sheen Weight') * .35
        d['extensions']['KHR_materials_sheen'] = {'sheenColorFactor': [round(s, 3)] * 3, 'sheenRoughnessFactor': .5}
    if v('Specular IOR Level') < .5:
        d['extensions']['KHR_materials_specular'] = {'specularFactor': round(v('Specular IOR Level') * 2, 2)}
    if v('Transmission Weight'):
        d['alphaMode'] = 'BLEND'
        d['pbrMetallicRoughness']['baseColorFactor'] = [.9, .95, 1, .2]
    img = [n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and not n.image.name.split('.png')[0].endswith(('_deep', '_glow'))]
    vc = any(n.type == 'ATTRIBUTE' for n in m.node_tree.nodes)
    if vc or img:
        d['pbrMetallicRoughness']['baseColorFactor'] = [1, 1, 1, 1]
    if not d['extensions']:
        del d['extensions']
    return d, (img[0] if img else None), vc


def flat_face(path, skin, size=1536):
    """The face on its skin. Alpha carries the depth of the eyes: 255 on the surface, 128 at the bottom."""
    im = Image.open(path).convert('RGBA')
    bg = Image.new('RGBA', im.size, skin)
    bg.alpha_composite(im)
    bg = bg.resize((size, size), Image.LANCZOS)
    bg.putalpha(Image.open(deep_path(path)).resize((size, size), Image.LANCZOS).point(lambda d: 255 - d // 2))
    return bg


def main(who, out):
    os.makedirs(os.path.join(out, 'faces'), exist_ok=True)
    skin = '#f3eff0' if who.startswith('white_ox') else SKIN
    g, meta, clips, rests = Glb(), {'fps': FPS, 'moves': {}}, {}, {}
    seen = {}
    with tempfile.TemporaryDirectory() as tmp:
        def keep_face(name, path, base):
            """Saves a face once, however many moves use it."""
            im = flat_face(path, skin)
            h = hash(im.tobytes())
            if h not in seen:
                seen[h] = f'faces/{who}_{len(seen)}.webp'
                if os.path.exists(path[:-4] + '_glow.png'):
                    meta.setdefault('glow', []).append(seen[h])
                im.save(os.path.join(out, seen[h]), quality=88, method=6)
            return seen[h]
        moves = list(MOVES[who])
        order = moves[1:] + moves[:1]                      # the everyday one last: its scene gives the meshes
        for mv in order:
            k, F, dim, rig = build(who, tmp, mv)
            a = MOVES[who][mv]()
            names = [b.name for b in rig.data.bones if not b.name.startswith('hand.')]
            pose = {n: np.empty((F + 1, 4, 4)) for n in names}
            for i in range(F + 1):
                bpy.context.scene.frame_set(i % F + 1)
                for n in names:
                    pose[n][i] = np.array(rig.pose.bones[n].matrix)
            rest = {n: np.array(rig.data.bones[n].matrix_local) for n in names}
            clips[mv] = (F, pose)
            for n in names:
                rests.setdefault(n, rest[n])
                # the same joint can rest differently from move to move; keep the motion, not the rest
                pose[n] = pose[n] @ np.linalg.inv(rest[n]) @ rests[n]
            base = keep_face('', os.path.join(tmp, k.name + '_face.png'), True)
            faces = {e: keep_face(e, os.path.join(tmp, f'{k.name}_{e}.png'), False) for e in a['faces']}
            meta['moves'][mv] = {'seconds': F / FPS, 'faces': [[t, faces.get(e, base)] for t, e in a['face']], **({'dim': [round(x, 2) for x in dim[::2]]} if any(dim) else {})}
            meta['face'] = base
        for j, make in BRINGS.get(who, {}).items():
            n = len(k.parts)
            make(k)
            k.parts[n:] = [(o, name, j) for o, name, _ in k.parts[n:]]
        used, groups = set(), {}
        for ob, name, spec in k.parts:
            v, t = geometry(ob)
            W = weights(k, name, spec, v[:, :3])
            m = ob.data.materials[0]
            groups.setdefault(m.name, (m, []))[1].append((v, t, W))
            used |= set(W)
        joints = sorted(used)
        for j in joints:
            if j in GUEST:
                mv, src = GUEST[j]
                rests[j] = rests[src]
                for m2, (F, pose) in clips.items():
                    pose[j] = pose[src] if m2 == mv else rests[j][None] * np.array([1e-4, 1e-4, 1e-4, 1]) + 0 * np.zeros((F + 1, 1, 1))
                    if m2 != mv:
                        pose[j] = np.repeat(rests[j][None] @ np.diag([1e-4, 1e-4, 1e-4, 1]), F + 1, 0)
        T4 = np.eye(4)
        T4[:3, :3] = UP
        mats, prims, texs, images = [], [], [], []
        tris = 0
        for m, parts in groups.values():
            d, img, vc = material(m, tmp)
            V = np.concatenate([p[0] for p in parts])
            off = np.cumsum([0] + [len(p[0]) for p in parts])
            I = np.concatenate([p[1] + o for p, o in zip(parts, off)]).reshape(-1)
            J = np.zeros((len(V), len(joints)), np.float32)
            for p, o in zip(parts, off):
                for n, w in p[2].items():
                    J[o:o + len(w), joints.index(n)] = w
            top = np.argsort(-J, axis=1)[:, :4]
            if top.shape[1] < 4:
                top = np.pad(top, ((0, 0), (0, 4 - top.shape[1])))
            w = np.take_along_axis(J, top, 1)
            w[:, 1:][np.diff(top, axis=1) == 0] = 0
            q = np.round(w / w.sum(1, keepdims=True) * 255).astype(int)
            q[:, 0] += 255 - q.sum(1)
            top[q == 0] = 0
            nrm = V[:, 3:6] @ UP.T
            nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
            at = {'POSITION': g.add((V[:, :3] @ UP.T).astype(np.float32), 'VEC3', 34962, bounds=True),
                  'NORMAL': g.add(np.c_[np.round(nrm * 127), np.zeros(len(V))].astype(np.int8)[:, :4].copy(), 'VEC3', 34962, norm=True),
                  'JOINTS_0': g.add(top.astype(np.uint8), 'VEC4', 34962), 'WEIGHTS_0': g.add(q.astype(np.uint8), 'VEC4', 34962, norm=True)}
            g.views[g.acc[at['NORMAL']]['bufferView']]['byteStride'] = 4
            if vc:
                at['COLOR_0'] = g.add(np.c_[np.round(np.clip(V[:, 8:11], 0, 1) * 65535), np.full(len(V), 65535)].astype(np.uint16), 'VEC4', 34962, norm=True)
            if img:
                at['TEXCOORD_0'] = g.add(np.c_[V[:, 6], 1 - V[:, 7]].astype(np.float32), 'VEC2', 34962)
                b = io.BytesIO()
                isface = '_face' in img.name
                if isface:
                    flat_face(os.path.join(tmp, k.name + '_face.png'), skin, 256).convert('RGB').save(b, 'JPEG', quality=85)
                else:
                    Image.open(os.path.join(tmp, img.name.split('.png')[0] + '.png')).convert('RGB').resize((192, 768), Image.LANCZOS).save(b, 'JPEG', quality=85)
                images.append({'bufferView': g.view(b.getvalue()), 'mimeType': 'image/jpeg', 'name': img.name})
                texs.append({'source': len(images) - 1, 'sampler': 0})
                d['pbrMetallicRoughness']['baseColorTexture'] = {'index': len(texs) - 1}
                d['name'] = 'face' if isface else 'page'
            prims.append({'attributes': at, 'indices': g.add(I.astype(np.uint16 if len(V) < 65536 else np.uint32), 'SCALAR', 34963), 'material': len(mats)})
            mats.append(d)
            tris += len(I) // 3
        def trs(M):
            M = T4 @ M @ np.eye(4)
            loc, qu, sc = Matrix(M.tolist()).decompose()
            return list(loc), [qu.x, qu.y, qu.z, qu.w], list(sc)
        nodes = [{'name': who, 'mesh': 0, 'skin': 0}] + [{'name': j, **dict(zip(('translation', 'rotation', 'scale'), trs(rests[j])))} for j in joints]
        inv = np.array([np.linalg.inv(T4 @ rests[j]) @ np.eye(4) for j in joints])
        ib = g.add(np.transpose(inv, (0, 2, 1)).reshape(-1, 16).astype(np.float32), 'MAT4')
        anims, times = [], {}
        for mv in moves:
            F, pose = clips[mv]
            if F not in times:
                times[F] = g.add((np.arange(F + 1) / FPS).astype(np.float32), 'SCALAR', bounds=True)
            an = {'name': mv, 'samplers': [], 'channels': []}
            for n, j in enumerate(joints):
                L, Q, S = (np.array(x, np.float32) for x in zip(*[trs(M) for M in pose[j]]))
                for i in range(1, len(Q)):
                    if (Q[i] * Q[i - 1]).sum() < 0:
                        Q[i] = -Q[i]
                for path, arr, kind, tol in (('translation', L, 'VEC3', 2e-5), ('rotation', np.round(Q * 32767).astype(np.int16), 'VEC4', 1), ('scale', S, 'VEC3', 1e-3)):
                    still = np.ptp(arr, axis=0).max() <= tol
                    ref = np.array(nodes[n + 1][path], np.float32)
                    if path == 'scale' and still and abs(arr[0] - ref).max() < 1e-3 and j not in GUEST:
                        continue
                    t = times[F]
                    if still:                              # two keys are enough
                        arr = arr[[0, -1]]
                        t = times.setdefault((F, 's'), None) or times.__setitem__((F, 's'), g.add(np.array([0, F / FPS], np.float32), 'SCALAR', bounds=True)) or times[(F, 's')]
                    an['samplers'].append({'input': t, 'output': g.add(arr, kind, norm=path == 'rotation')})
                    an['channels'].append({'sampler': len(an['samplers']) - 1, 'target': {'node': n + 1, 'path': path}})
            anims.append(an)
        ext = sorted({e for m in mats for e in m.get('extensions', {})})
        doc = {'scene': 0, 'scenes': [{'nodes': list(range(len(nodes)))}], 'nodes': nodes, 'meshes': [{'name': who, 'primitives': prims}],
               'skins': [{'joints': list(range(1, len(nodes))), 'inverseBindMatrices': ib}], 'materials': mats, 'animations': anims, 'extensionsUsed': ext}
        if images:
            doc.update(images=images, textures=texs, samplers=[{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}])
        g.save(os.path.join(out, who + '.glb'), doc)
    meta['triangles'] = tris
    with open(os.path.join(out, who + '.json'), 'w') as f:
        json.dump(meta, f, separators=(',', ':'))
    print('EXPORTED', who, f'{tris} triangles, {len(joints)} joints, {os.path.getsize(os.path.join(out, who + ".glb")) / 1e6:.1f} MB')


if __name__ == '__main__':
    main(sys.argv[1], os.path.abspath(sys.argv[2]))
