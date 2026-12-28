import * as THREE from 'three';
import { GLTFLoader } from './lib/GLTFLoader.js';
import { OrbitControls } from './lib/OrbitControls.js';
import { RoomEnvironment } from './lib/RoomEnvironment.js';
import { Sound } from './sound.js';

/* ---------------------------------------------------------------- who and what */

const CAST = [
  { id: 'alice', name: 'Alice', tint: '#ffa8c4', wall: '#6b5066', line: 'Fell through a pocket watch. Sees one move ahead.',
    moves: { idle: 'Check the watch', wave: 'Wave', twirl: 'Twirl', ponder: 'Have an idea', skip: 'Skip', curtsy: 'Curtsy', swing: 'Swing the watch', peek: 'Peek', shiver: 'Shiver' } },
  { id: 'mitzi', name: 'Mitzi', tint: '#c3a2ff', wall: '#4d4168', line: 'Hosts gatherings. Avoids effort. Notices more than she lets on.',
    moves: { idle: 'Doze off', wink: 'Wink', giggle: 'Giggle', lift: 'Shoulder the hammer', cat: 'Be a cat', kiss: 'Blow a kiss', spin: 'Spin the hammer', pout: 'Pout', dance: 'Dance' } },
  { id: 'victoria', name: 'Victoria', tint: '#ff8a86', wall: '#5e3038', line: 'Steps in front of her sister. Always.',
    moves: { idle: 'Keep watch', wine: 'Sip wine', hair_toss: 'Toss her hair', challenge: 'Challenge', salute: 'Salute', guard: 'Shield her sister', soften: 'Soften', rose: 'Smell a rose', laugh: 'Laugh' } },
  { id: 'hestia', name: 'Hestia', tint: '#e8dcff', wall: '#44465f', line: 'Keeper of the White Ox gospel. Her strength is her own business.',
    moves: { idle: 'Pray', bless: 'Bless', laugh: 'Laugh', snuff: 'Snuff the candle', hush: 'Hush', knock: 'Knock three times', offer: 'Offer a light', hymn: 'Sing a hymn', tilt: 'Tilt her head' } },
  { id: 'charon', name: 'Charon', tint: '#ffc878', wall: '#5c4a36', line: 'Runs the clinic. Says everyone here is dead. Nobody believes her.',
    moves: { idle: 'Flip the coin', smirk: 'Smirk', shrug: 'Shrug', bow: 'Bow', examine: 'Examine her patient', juggle: 'Juggle the jar', ferry: 'Row the ferry', cackle: 'Cackle', pronounce: 'Pronounce you dead' } },
];
// who else each of them is, in the order it happens; the first entry is the character herself
const FORMS = {
  alice: [
    { id: 'alice', label: 'Alice' },
    { id: 'alice_short', label: 'Hair cut', name: 'Alice', tint: '#ffb08c', wall: '#6a4440', line: 'After the Caldera. She cut it off herself, and she has stopped jumping.',
      moves: { idle: 'Look at what’s left', startle: 'Hear something' } },
    { id: 'alice_patch', label: 'Eyepatch', name: 'Alice', tint: '#aeb8e8', wall: '#39364a', line: 'After the ruins. One eye, one button, and nothing left to wonder at.',
      moves: { idle: 'Size you up', stand: 'Stand her ground' } },
  ],
  hestia: [
    { id: 'hestia', label: 'Hestia' },
    { id: 'hestia_unveiled', label: 'Unveiled', name: 'Unveiled', tint: '#ff9a88', wall: '#553440', line: 'The mask slips. Red eyes, ivory horns, and a bell where the cross used to hang.',
      moves: { idle: 'Pray', stare: 'Stare', flare: 'Feed the flame', toss: 'Toss her horns' } },
    { id: 'hestia_ascendant', label: 'Ascendant', name: 'Ascendant', tint: '#ffc4b0', wall: '#4a3656', line: 'The habit splits like a seed husk, and the first hymn-sheet wings come through.',
      moves: { idle: 'Rise', unfold: 'Unfold', sing: 'Sing', land: 'Touch down' } },
    { id: 'white_ox', label: 'White Ox', name: 'White Ox', tint: '#ffe0a0', wall: '#4c4a60', line: 'Its eyes stay shut. It does not need them for you.',
      moves: { idle: 'Breathe', toll: 'Toll the bell', shelter: 'Shelter', listen: 'Listen' }, big: true },
    { id: 'white_ox_open', label: 'Eyes open', name: 'White Ox', tint: '#ff8a70', wall: '#5a262e', line: 'For the first time, the White Ox opens its eyes.',
      moves: { idle: 'Wake', bellow: 'Bellow', loom: 'Look closer', paw: 'Paw the ground' }, big: true },
  ],
};
const OTHERS = Object.values(FORMS).flatMap((f) => f.slice(1));
const BY = Object.fromEntries([...CAST, ...OTHERS].map((c) => [c.id, c]));
/** The character a form belongs to. */
const baseOf = (id) => Object.keys(FORMS).find((k) => FORMS[k].some((f) => f.id === id)) || id;
const slug = (id, move) => (move === 'idle' ? id : `${id}-${move}`).replaceAll('_', '-');
const ROUTES = Object.fromEntries(Object.values(BY).flatMap((c) => Object.keys(c.moves).map((m) => [slug(c.id, m), [c.id, m]])));

const $ = (id) => document.getElementById(id);
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };

/* ---------------------------------------------------------------- the stage */

const canvas = $('view');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;

const scene = new THREE.Scene();
const pm = new THREE.PMREMGenerator(renderer);
scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
const camera = new THREE.PerspectiveCamera(27, 1, 0.1, 80);
const orbit = new OrbitControls(camera, canvas);
Object.assign(orbit, { enablePan: false, enableZoom: false, enableDamping: !calm, minPolarAngle: 0.7, maxPolarAngle: 1.62, autoRotateSpeed: 3 });
canvas.style.touchAction = 'pan-y';                       // a vertical swipe still scrolls the page

const key = new THREE.DirectionalLight('#fff0e2', 2.3);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.radius = 5;
key.shadow.bias = -0.0006;
key.shadow.normalBias = 0.02;
const fill = new THREE.DirectionalLight('#d8dcff', 0.7);
const rimL = new THREE.DirectionalLight('#fff', 2.2);
const rimR = new THREE.DirectionalLight('#fff', 1.6);
scene.add(key, key.target, fill, rimL, rimR);

const set = new THREE.Group();
scene.add(set);
const std = (color, roughness, metalness = 0) => new THREE.MeshStandardMaterial({ color, roughness, metalness });
const wallM = std('#444', 1);
const plinthM = std('#372d40', 0.55);
const brassM = std('#d9a858', 0.35, 0.8);
const ringM = std('#8a6a48', 0.4, 0.8);
wallM.envMapIntensity = 0.35;
let hours = [];

/** A clock-dial plinth, and a clock on the wall whose hours light up as the animation goes round. */
function build(big) {
  set.traverse((o) => o.geometry?.dispose());
  set.clear();
  hours = [];
  const r = big ? 2.5 : 1.25, R = big ? 3.15 : 1.85, cy = big ? 2.5 : 1.95, back = big ? -5 : -3.3;
  const add = (geo, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.receiveShadow = true; set.add(o); return o; };
  add(new THREE.LatheGeometry([[0, -0.2], [1.04, -0.2], [1.04, -0.05], [1.03, -0.015], [1, 0], [0, 0]].map(([a, b]) => new THREE.Vector2(Math.max(a * r, 1e-4), b)), 96), plinthM);
  add(new THREE.CylinderGeometry(r * 1.052, r * 1.052, 0.07, 96, 1, true), brassM, 0, -0.13);
  for (let i = 0; i < 60; i++) {
    const a = (i / 60) * Math.PI * 2, five = i % 5 === 0;
    const t = add(new THREE.BoxGeometry(five ? 0.028 : 0.012, 0.01, five ? 0.12 : 0.05), brassM, Math.sin(a) * r * 0.92, 0.003, Math.cos(a) * r * 0.92);
    t.rotation.y = a;
  }
  // floor and wall in one sweep
  const n = 24, pts = [[30, -0.2]], z0 = back - 1.4;
  for (let i = 0; i <= n; i++) { const a = (i / n) * Math.PI / 2; pts.push([z0 + 1.6 - Math.sin(a) * 1.6, -0.2 + 1.6 - Math.cos(a) * 1.6]); }
  pts.push([z0, 24]);
  const pos = [], ix = [];
  pts.forEach(([z, y], i) => { pos.push(-40, y, z, 40, y, z); if (i) ix.push(2 * i - 2, 2 * i - 1, 2 * i, 2 * i - 1, 2 * i + 1, 2 * i); });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(ix);
  g.computeVertexNormals();
  add(g, wallM);
  for (const [q, w] of [[1, 0.06], [0.8, 0.025]]) add(new THREE.TorusGeometry(R * q, w, 12, 128), ringM, 0, cy, back).castShadow = true;
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    const h = add(new THREE.BoxGeometry(i % 3 ? 0.09 : 0.16, R * 0.13, 0.05), new THREE.MeshStandardMaterial({ color: '#241a20' }), Math.sin(a) * R * 0.9, cy + Math.cos(a) * R * 0.9, back);
    h.rotation.z = -a;
    hours.push(h.material);
  }
  const s = big ? 1.8 : 1;
  key.position.set(-2.4 * s, 4.6 * s, 5 * s);
  key.target.position.set(0, 1.3 * s, 0);
  const c = key.shadow.camera;
  Object.assign(c, { left: -2.3 * s, right: 2.3 * s, top: 2.5 * s, bottom: -2.5 * s, near: 0.5, far: 18 * s });
  c.updateProjectionMatrix();
  fill.position.set(3, 1.6, 5);
  rimL.position.set(-3, 3.4, -2.6);
  rimR.position.set(3, 3, -2.6);
}

/* ---------------------------------------------------------------- loading */

const cache = new Map();
const loader = new GLTFLoader();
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

// The iris lies under a clear, wet surface: face textures carry its depth in alpha (255 none, 128 full),
// and the picture slides by that much as the view turns. The same trick as picture() in art/blender/kit.py.
// Eyes that have turned red also shine by themselves, as strongly as eyeGlow says.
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

async function bytes(url, tell) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${url}: ${res.status}`);
  if (!res.body) return res.arrayBuffer();
  const parts = [], rd = res.body.getReader();
  let n = 0;
  for (;;) {
    const { done, value } = await rd.read();
    if (done) break;
    parts.push(value);
    tell?.((n += value.length));
  }
  return new Blob(parts).arrayBuffer();
}

function load(id, tell) {
  if (!cache.has(id)) {
    const job = (async () => {
      const [meta, buf] = await Promise.all([fetch(`models/${id}.json`).then((r) => r.json()), bytes(`models/${id}.glb`, tell)]);
      const urls = [...new Set(Object.values(meta.moves).flatMap((m) => m.faces.map((f) => f[1])))];
      const [gltf, ...tex] = await Promise.all([loader.parseAsync(buf, ''), ...urls.map((u) => pics.loadAsync(`models/${u}`))]);
      const faces = {};
      tex.forEach((t, i) => { t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; faces[urls[i]] = t; });
      let head = null;
      gltf.scene.traverse((o) => {
        if (!o.isMesh) return;
        o.castShadow = !o.material.transparent;
        o.receiveShadow = true;
        o.frustumCulled = false;                          // the skeleton moves well outside the resting bounds
        if (o.material.name === 'face') deepEyes(head = o.material);
        if (o.material.name === 'page') o.material.side = THREE.DoubleSide;
        if (o.material.transparent) { o.material.depthWrite = false; o.material.opacity = 0.1; }
      });
      Object.values(faces).forEach((t) => renderer.initTexture(t));
      const mixer = new THREE.AnimationMixer(gltf.scene);
      const clips = Object.fromEntries(gltf.animations.map((c) => [c.name, mixer.clipAction(c)]));
      const group = new THREE.Group();
      group.add(gltf.scene);
      group.rotation.y = BY[id].big ? -0.35 : -0.14;
      return { meta, faces, head, mixer, clips, group };
    })();
    job.catch(() => cache.delete(id));
    cache.set(id, job);
  }
  return cache.get(id);
}

/* ---------------------------------------------------------------- choosing */

let cur = null, act = null, who = '', move = '', paused = calm, speed = 1, ticket = 0, close = false, big = null;
const swing = { on: false, from: new THREE.Vector3(), to: new THREE.Vector3(), tf: new THREE.Vector3(), tt: new THREE.Vector3(), t: 0 };

function frameView(instant) {
  const w = canvas.clientWidth, h = canvas.clientHeight;
  if (!w || !h) return;
  const wide = matchMedia('(min-width: 821px)').matches;
  const c = BY[who] || CAST[0];
  const tall = ['victoria', 'hestia', 'hestia_unveiled', 'hestia_ascendant'].includes(who);
  // what has to fit: width, height, and where its middle is
  let W = c.big ? 6.6 : 3.1, H = c.big ? 5.1 : tall ? 4.2 : 3.75, y = c.big ? 1.95 : tall ? 1.66 : 1.42;
  if (close) [W, H, y] = c.big ? [3.6, 3, 2.35] : [2.2, 1.95, 2.12];
  const padL = wide ? Math.min(w * 0.34, 380) : 0, padB = wide ? 178 : 0, padT = wide ? 0 : 56;
  const tan = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
  const aw = w - padL * (w > 1300 ? 0.6 : 1), ah = h - padB - padT;
  const d = Math.max((H / 2 / tan) * (h / ah), (W / 2 / tan) * (h / aw));
  camera.aspect = w / h;
  camera.setViewOffset(w, h, -(w - aw) / 2, (padB - padT) / 2, w, h);
  swing.tt.set(0, y, 0);
  const dir = instant === 'keep' ? camera.position.clone().sub(orbit.target).normalize() : new THREE.Vector3(0, 0.09, 1).normalize();
  swing.to.copy(swing.tt).addScaledVector(dir, d);
  swing.from.copy(camera.position);
  swing.tf.copy(orbit.target);
  swing.t = 0;
  swing.on = true;
  if (instant || calm) { camera.position.copy(swing.to); orbit.target.copy(swing.tt); swing.on = false; orbit.update(); }
}

function press(box, id) { for (const b of box.children) b.setAttribute(box.id === 'cast' ? 'aria-current' : 'aria-pressed', String(b.dataset.id === id)); }

function paintUi() {
  const c = BY[who], base = baseOf(who);
  document.documentElement.style.setProperty('--tint', c.tint);
  $('name').textContent = c.name;
  $('line').textContent = c.line;
  press($('cast'), base);
  $('forms').replaceChildren(...(FORMS[base] ? FORMS[base].map((f) => { const b = el('button', { textContent: f.label, onclick: () => go(f.id, 'idle') }); b.dataset.id = f.id; return b; }) : []));
  press($('forms'), who);
  const list = Object.entries(c.moves);
  $('moves').replaceChildren(...(list.length > 1 ? list.map(([m, label]) => { const b = el('button', { textContent: label, onclick: () => go(who, m) }); b.dataset.id = m; return b; }) : []));
  press($('moves'), move);
  document.title = `${c.name}${c.label && c.name === BY[base].name ? `, ${c.label.toLowerCase()}` : ''} – Clockwork figurines`;
  strip(base);
}

async function go(id, m, quiet) {
  const same = id === who;
  if (same && m === move && act) { act.time = 0; heard = 0; if (paused) toggle(false); return; }
  who = id; move = m;
  const mine = ++ticket;
  paintUi();
  if (!quiet && location.hash.slice(1) !== slug(id, m)) history.replaceState(null, '', '#' + slug(id, m));
  let next;
  try {
    if (!same || !cur) {
      const slow = setTimeout(() => { if (mine === ticket) $('wait').hidden = false; }, 150);
      next = await load(id, (n) => { if (mine === ticket) $('wait').textContent = `Winding the clock… ${(n / 1e6).toFixed(1)} MB`; }).finally(() => clearTimeout(slow));
    } else next = cur;
  } catch (e) {
    if (mine === ticket) { $('wait').hidden = false; $('wait').textContent = `Couldn’t load ${BY[id].name}. Choose her again to retry.`; who = ''; }
    return;
  }
  if (mine !== ticket) return;
  $('wait').hidden = true;
  if (next !== cur) {
    if (cur) { scene.remove(cur.group); cur.mixer.stopAllAction(); }
    act = null;
    cur = next;
    scene.add(cur.group);
    const c = BY[id];
    if (big !== !!c.big) build((big = !!c.big));
    wallM.color.set(c.wall);
    scene.background = new THREE.Color(c.wall);              // past the ends of the wall, seen from the side
    rimL.color.set(c.tint);
    rimR.color.set(c.tint);
    frameView(true);
  }
  const a = cur.clips[m];
  a.reset().play();
  if (act && act !== a && !calm) { a.crossFadeFrom(act, 0.18, false); } else if (act && act !== a) act.stop();
  act = a;
  heard = 0;
  round = 0;
  ahead();
}

/** Fetches the rest of the cast while nobody is waiting. */
let fetching = false;
async function ahead() {
  if (fetching || navigator.connection?.saveData) return;
  fetching = true;
  const order = [...(FORMS[baseOf(who)] || []), ...CAST].map((c) => c.id);
  for (const id of order) if (!cache.has(id)) await load(id).catch(() => {});
  fetching = false;
}

/* ---------------------------------------------------------------- renders */

let shots = {};
function strip(base) {
  const list = shots[base] || [];
  $('rline').textContent = list.length ? `${BY[base].name}, by path-traced light.` : '';
  $('strip').replaceChildren(...list.map((s) => {
    const img = el('img', { src: `img/${s.file}`, alt: `${BY[base].name}: ${s.label}`, loading: 'lazy', width: s.w, height: s.h });
    return el('button', { onclick: () => { $('frame').replaceChildren(el('img', { src: `img/${s.file}`, alt: s.label })); $('cap').textContent = s.label; $('big').showModal(); } }, img, el('span', { textContent: s.label }));
  }));
  $('strip').scrollLeft = 0;
}
$('shut').onclick = () => $('big').close();
$('big').onclick = (e) => { if (e.target === $('big')) $('big').close(); };

/* ---------------------------------------------------------------- controls */

const ICON = { pause: '<svg viewBox="0 0 18 18"><path d="M3 2h4v14H3zM11 2h4v14h-4z"/></svg>', play: '<svg viewBox="0 0 18 18"><path d="M4 1l12 8-12 8z"/></svg>' };
function toggle(to = !paused) { paused = to; $('toggle').innerHTML = paused ? ICON.play : ICON.pause; $('toggle').setAttribute('aria-label', paused ? 'Play' : 'Pause'); }
toggle(paused);
$('toggle').onclick = () => toggle();
$('scrub').oninput = (e) => { if (act) { toggle(true); act.time = e.target.value * act.getClip().duration; } };
$('speed').onclick = () => { speed = { 1: 0.5, 0.5: 0.25, 0.25: 1 }[speed]; $('speed').textContent = { 1: '1×', 0.5: '½×', 0.25: '¼×' }[speed]; };
$('spin').onclick = () => { orbit.autoRotate = !orbit.autoRotate; $('spin').setAttribute('aria-pressed', orbit.autoRotate); };
$('closer').onclick = () => { close = !close; $('closer').setAttribute('aria-pressed', close); frameView(); };
$('reset').onclick = () => { close = false; orbit.autoRotate = false; $('closer').setAttribute('aria-pressed', false); $('spin').setAttribute('aria-pressed', false); frameView(); };
orbit.addEventListener('start', () => { swing.on = false; });

$('cast').append(...CAST.map((c) => { const b = el('button', { onclick: () => go(c.id, 'idle') }, el('img', { src: `img/${c.id}_portrait.png`, alt: '' }), el('span', { textContent: c.name })); b.dataset.id = c.id; b.style.setProperty('--c', c.tint); return b; }));

addEventListener('keydown', (e) => {
  if (e.ctrlKey || e.metaKey || e.altKey || $('big').open || e.target.matches('input')) return;
  const c = BY[who] || CAST[0];
  const m = Object.keys(c.moves)[e.key - 1];
  if (m) return go(who, m);
  if (e.key === 'm') return hush(!loud);
  if (e.key === ' ' && !e.target.matches('button, a')) { e.preventDefault(); return toggle(); }
  const step = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
  if (step && !e.target.closest?.('#strip')) {
    e.preventDefault();
    const i = CAST.findIndex((x) => x.id === baseOf(who));
    go(CAST[(i + step + CAST.length) % CAST.length].id, 'idle');
  }
});
addEventListener('hashchange', () => { const r = ROUTES[location.hash.slice(1)]; if (r) go(...r, true); });

/* ---------------------------------------------------------------- sound */

let sound = null, heard = -1, round = 0, loud = true;
try { loud = localStorage.getItem('clockwork.gallery.sound') !== 'off'; } catch { /* storage may be blocked */ }

/** Browsers only allow sound after a click or a key, so the first one starts it. */
function wake() {
  if (!loud) return;
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) return;
  if (!sound) { sound = new Sound(new AC()); heard = act ? act.time : -1; }
  if (sound.ctx.state !== 'running') sound.ctx.resume().catch(() => {});
}
function hush(on) {
  loud = on;
  $('sound').setAttribute('aria-pressed', loud);
  wake();
  sound?.level.gain.setTargetAtTime(loud ? 1 : 0, sound.ctx.currentTime, 0.03);
  try { localStorage.setItem('clockwork.gallery.sound', loud ? 'on' : 'off'); } catch { /* fine */ }
}
$('sound').setAttribute('aria-pressed', loud);
$('sound').onclick = () => hush(!loud);
for (const e of ['pointerup', 'keydown']) addEventListener(e, (ev) => { if (!ev.target.closest?.('#sound')) wake(); });
document.addEventListener('visibilitychange', () => { if (sound) document.hidden ? sound.ctx.suspend() : loud && sound.ctx.resume(); });

/** Plays what the animation has just moved past. */
function listen(t, T) {
  if (!sound || !loud || paused || sound.ctx.state !== 'running') { heard = t; return; }
  const now = sound.ctx.currentTime + 0.01;
  if (t < heard) { sound.span(who, move, T, heard, T, now, round, speed); round++; heard = 0; }
  sound.span(who, move, T, Math.max(0, heard), t, now, round, speed);
  heard = t;
}

/* ---------------------------------------------------------------- the loop */

const sizer = new ResizeObserver(() => {
  renderer.setSize(canvas.clientWidth, canvas.clientHeight, false);
  frameView('keep');
});
sizer.observe(canvas);

let seen = true;
const eye = new IntersectionObserver((es) => { seen = es[0].isIntersecting; });
eye.observe(canvas);

const unlit = new THREE.Color('#1c1418');
let last = performance.now();
renderer.setAnimationLoop((now) => {
  const dt = Math.min(0.1, (now - last) / 1000);
  last = now;
  if (!seen || !cur || !act) return;
  cur.mixer.update(paused ? 0 : dt * speed);
  const info = cur.meta.moves[move], T = act.getClip().duration, t = act.time % T;
  listen(t, T);
  if (info) {
    let f = info.faces[0][1];
    for (const [at, file] of info.faces) if (at <= t + 1e-3) f = file;
    if (cur.head && cur.head.map !== cur.faces[f]) cur.head.map = cur.faces[f];
    if (cur.head) { const g = cur.head.userData.glow; g.value = cur.meta.glow?.includes(f) ? 1.7 + (calm ? 0 : 0.35 * Math.sin(t * 5)) : 0; }
    const dim = info.dim ? info.dim[Math.min(info.dim.length - 1, Math.floor(t * 12))] : 0;
    key.intensity = 2.3 * (1 - 0.8 * dim);
    fill.intensity = 1.05 * (1 - 0.8 * dim);
    scene.environmentIntensity = 0.5 * (1 - 0.72 * dim);
  }
  const tint = rimL.color;
  hours.forEach((m, i) => { const lit = Math.max(0, Math.min(1, (t / T) * 12 - i + 1)); m.emissive.lerpColors(unlit, tint, 0.12 + 0.88 * lit); m.emissiveIntensity = 0.9; });
  if (document.activeElement !== $('scrub') || !paused) $('scrub').value = t / T;
  if (swing.on) {
    swing.t = Math.min(1, swing.t + dt / 0.6);
    const q = 1 - (1 - swing.t) ** 3;
    camera.position.lerpVectors(swing.from, swing.to, q);
    orbit.target.lerpVectors(swing.tf, swing.tt, q);
    if (swing.t === 1) swing.on = false;
  }
  orbit.update(dt);
  renderer.render(scene, camera);
});

fetch('img/renders.json').then((r) => r.json()).then((j) => { shots = j; if (who) strip(baseOf(who)); }).catch(() => {});
go(...(ROUTES[location.hash.slice(1)] || ['alice', 'idle']), true);
