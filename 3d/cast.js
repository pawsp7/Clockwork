import * as THREE from 'three';
import { GLTFLoader } from '../gallery/lib/GLTFLoader.js';
import { MeshoptDecoder } from './lib/meshopt_decoder.js';

/**
 * The gallery's figurines, loaded for battle. The models in ./models are thinned-out copies of
 * gallery/models (see tools/slim.mjs); their face pictures and timings are the gallery's own files.
 */

const HERE = new URL('.', import.meta.url);
const GALLERY = new URL('../gallery/models/', HERE);

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
// Decode embedded pictures directly: the stock path goes through blob: URLs, which strict hosts refuse.
loader.register((parser) => ({
  name: 'direct-textures',
  async loadTexture(index) {
    const img = parser.json.images[parser.json.textures[index].source];
    const data = await parser.getDependency('bufferView', img.bufferView);
    const tex = new THREE.Texture(await createImageBitmap(new Blob([data], { type: img.mimeType }), { colorSpaceConversion: 'none' }));
    tex.flipY = false;
    tex.needsUpdate = true;
    parser.associations.set(tex, { textures: index });
    return tex;
  },
}));
const pics = new THREE.TextureLoader();

// The iris lies under a clear, wet surface, and red eyes shine: the same shader as gallery/gallery.js.
function deepEyes(material) {
  const glow = (material.userData.glow = { value: 0 });
  material.onBeforeCompile = (s) => {
    s.uniforms.eyeGlow = glow;
    s.fragmentShader = `uniform float eyeGlow;\n${s.fragmentShader}`
      .replace('#include <map_fragment>', `
        float eyeDeep = clamp((1.0 - texture2D(map, vMapUv).a) * 2.0, 0.0, 1.0);
        vec3 eN = normalize(vNormal), eV = normalize(vViewPosition);
        vec3 eA = cross(dFdy(-vViewPosition), eN), eB = cross(eN, dFdx(-vViewPosition));
        vec2 eS = dFdx(vMapUv), eT = dFdy(vMapUv);
        vec3 eU = normalize(eA * eS.x + eB * eT.x + 1e-9), eW = normalize(eA * eS.y + eB * eT.y + 1e-9);
        vec2 eyeUv = vMapUv - vec2(dot(eV, eU), dot(eV, eW)) / max(dot(eV, eN), 0.4) * eyeDeep * 0.0225;
        vec3 eyeSeen = texture2D(map, eyeUv).rgb;
        diffuseColor.rgb *= eyeSeen;`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance += eyeSeen * sqrt(eyeDeep) * smoothstep(0.1, 0.4, eyeSeen.r - eyeSeen.g) * eyeGlow;')
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor = mix(roughnessFactor, 0.08, eyeDeep);');
  };
}

const cache = new Map();

/** Load a figurine once. Only the faces its battle `moves` show are fetched. */
export function loadFigure(id, moves) {
  if (!cache.has(id)) {
    const job = (async () => {
      const [meta, gltf] = await Promise.all([
        fetch(new URL(`${id}.json`, GALLERY)).then((r) => {
          if (!r.ok) throw new Error(`${id}.json: ${r.status}`);
          return r.json();
        }),
        loader.loadAsync(new URL(`models/${id}.glb`, HERE).href),
      ]);
      const names = (moves || Object.keys(meta.moves)).filter((m) => meta.moves[m]);
      const urls = [...new Set(names.flatMap((m) => meta.moves[m].faces.map((f) => f[1])))];
      const faces = {};
      await Promise.all(
        urls.map(async (u) => {
          const t = await pics.loadAsync(new URL(u, GALLERY).href);
          t.flipY = false;
          t.colorSpace = THREE.SRGBColorSpace;
          t.anisotropy = 4;
          faces[u] = t;
        }),
      );
      const materials = new Set();
      let head = null;
      gltf.scene.traverse((o) => {
        if (!o.isMesh) return;
        o.castShadow = !o.material.transparent;
        o.receiveShadow = true;
        o.frustumCulled = false; // the skeleton moves well outside the resting bounds
        materials.add(o.material);
        if (o.material.name === 'face') deepEyes((head = o.material));
        if (o.material.name === 'page') o.material.side = THREE.DoubleSide;
        if (o.material.transparent) {
          o.material.depthWrite = false;
          o.material.opacity = 0.1;
        }
      });
      const mixer = new THREE.AnimationMixer(gltf.scene);
      const clips = Object.fromEntries(gltf.animations.map((c) => [c.name, mixer.clipAction(c)]));
      return { id, meta, faces, head, mixer, clips, scene: gltf.scene, materials: [...materials] };
    })();
    job.catch(() => cache.delete(id));
    cache.set(id, job);
  }
  return cache.get(id);
}
