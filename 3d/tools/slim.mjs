/**
 * Makes the battle copies of the figurines: gallery/models/*.glb → 3d/models/*.glb.
 *
 * A gallery figurine is 100–220k triangles and fills the screen. In battle up to five stand a hand
 * high, so these keep about a quarter of the triangles and pack the rest (EXT_meshopt_compression).
 * Skeletons and animations are untouched. Run it again whenever the gallery's models change:
 *
 *   npm install --no-save @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer
 *   node 3d/tools/slim.mjs
 */
import { readdirSync, statSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { weld, simplifyPrimitive, meshopt, dedup, prune, resample } from '@gltf-transform/functions';
import { MeshoptSimplifier, MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';

const SRC = fileURLToPath(new URL('../../gallery/models/', import.meta.url));
const OUT = fileURLToPath(new URL('../models/', import.meta.url));
/** Only the figurines that fight. */
const CAST = ['alice', 'alice_short', 'alice_patch', 'mitzi', 'victoria', 'hestia', 'white_ox'];

await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });

const prims = (doc) => doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives());
const triangles = (doc) => prims(doc).reduce((n, p) => n + p.getIndices().getCount() / 3, 0);

/** The face keeps every vertex, because its painted eyes slide under the surface. Everything else thins out. */
const lighten = () => (doc) => {
  for (const p of prims(doc)) {
    if (p.getMaterial()?.getName() === 'face') continue;
    const dense = p.getIndices().getCount() / 3 > 40000;
    simplifyPrimitive(p, { simplifier: MeshoptSimplifier, ratio: dense ? 0.12 : 0.22, error: dense ? 0.006 : 0.003 });
  }
};

for (const file of readdirSync(SRC).filter((f) => CAST.includes(f.replace('.glb', '')) && f.endsWith('.glb'))) {
  const doc = await io.read(SRC + file);
  const before = triangles(doc);
  await doc.transform(dedup(), weld(), lighten(), resample(), prune(), meshopt({ encoder: MeshoptEncoder, level: 'medium' }));
  await io.write(OUT + file, doc);
  console.log(`${file}: ${before} → ${triangles(doc)} triangles, ${Math.round(statSync(OUT + file).size / 1024)} KB`);
}
