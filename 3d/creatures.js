import * as THREE from 'three';
import { Actor, keys, arc, lerp } from './actor.js';
import { glowSprite } from './stage.js';
import { EYE_GLOW } from '../js/art/creatures.js';

/**
 * Everyone who has no figurine: the 36 creatures, the four guardians, the thugs, the hired blades
 * and the Hollow Faithful. Built out of simple solids with the figurines' soft vinyl finish.
 *
 * As in the 2D game, a creature only shows what the notebook knows. Unknown eyes are two dim
 * glints, an unknown shape is smoke, unknown limbs are lost in it, and colour waits until the
 * creature's element is known.
 */

const { MathUtils: M } = THREE;
const BODY = {
  fire: ['#a43f2e', '#64231f', '#f0a068'],
  water: ['#3c6a98', '#1f3454', '#98cdf0'],
  earth: ['#667d3a', '#334421', '#c4d480'],
  electric: ['#b58f2c', '#66491a', '#f6e494'],
};
const UNKNOWN = ['#4a4058', '#2a2334', '#6a5e7c'];

const vinyl = (color, o = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: 0.5, clearcoat: 0.35, clearcoatRoughness: 0.35, ...o });
const lit = (color, k = 1.6) => new THREE.MeshStandardMaterial({ color: '#000', emissive: color, emissiveIntensity: k, roughness: 0.4 });

function mesh(parent, geo, mat, x = 0, y = 0, z = 0) {
  const o = new THREE.Mesh(geo, mat);
  o.position.set(x, y, z);
  o.castShadow = o.receiveShadow = true;
  parent.add(o);
  return o;
}
const group = (parent, x = 0, y = 0, z = 0) => {
  const g = new THREE.Group();
  g.position.set(x, y, z);
  parent.add(g);
  return g;
};

/** A box with properly round corners. */
function roundBox(w, h, d, r, seg = 10) {
  const g = new THREE.BoxGeometry(w, h, d, seg, seg, seg);
  const p = g.attributes.position;
  const n = g.attributes.normal;
  const v = new THREE.Vector3();
  const c = new THREE.Vector3();
  const lim = new THREE.Vector3(w / 2 - r, h / 2 - r, d / 2 - r);
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    c.copy(v).clamp(lim.clone().negate(), lim);
    v.sub(c);
    if (v.lengthSq() < 1e-8) v.fromBufferAttribute(n, i);
    v.normalize();
    n.setXYZ(i, v.x, v.y, v.z);
    v.multiplyScalar(r).add(c);
    p.setXYZ(i, v.x, v.y, v.z);
  }
  return g;
}

/** Spin a profile of [radius, height] points, smoothed. */
function turned(points, seg = 36) {
  if (points[0][1] > points[points.length - 1][1]) points = [...points].reverse(); // bottom up, or it comes out inside out
  const c = new THREE.CatmullRomCurve3(points.map(([r, y]) => new THREE.Vector3(r, y, 0)), false, 'centripetal');
  return new THREE.LatheGeometry(c.getPoints(40).map((p) => new THREE.Vector2(Math.max(0.0001, p.x), p.y)), seg);
}

/** A bent, tapering limb through some points. */
function limb(points, r0, r1 = r0, seg = 14) {
  const curve = new THREE.CatmullRomCurve3(points.map((p) => new THREE.Vector3(...p)));
  const g = new THREE.TubeGeometry(curve, seg, 1, 9, false);
  const pos = g.attributes.position;
  const v = new THREE.Vector3();
  for (let i = 0; i <= seg; i++) {
    const c = curve.getPointAt(i / seg);
    const r = lerp(r0, r1, i / seg);
    for (let j = 0; j <= 9; j++) {
      const k = i * 10 + j;
      v.fromBufferAttribute(pos, k).sub(c).multiplyScalar(r).add(c);
      pos.setXYZ(k, v.x, v.y, v.z);
    }
  }
  return g;
}

/** Living smoke: a dark ball that will not hold still, thin at the edges. */
function smoke(r, opacity = 1) {
  const m = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: opacity > 0.9,
    uniforms: { t: { value: 0 }, a: { value: opacity }, lo: { value: new THREE.Color('#15111c') }, hi: { value: new THREE.Color('#5c4e75') } },
    vertexShader: `
      uniform float t; varying vec3 vN; varying vec3 vV; varying float vH;
      void main() {
        vec3 p = position; vec3 n = normalize(position);
        float w = sin(n.x * 5. + t * 1.3) * sin(n.y * 4. - t * 1.7) + sin(n.z * 6. + n.y * 3. + t) * .6;
        p += n * w * ${(r * 0.075).toFixed(4)};
        vH = n.y;
        vec4 mv = modelViewMatrix * vec4(p, 1.);
        vN = normalize(normalMatrix * n); vV = normalize(-mv.xyz);
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: `
      uniform float a; uniform vec3 lo; uniform vec3 hi; varying vec3 vN; varying vec3 vV; varying float vH;
      void main() {
        float f = clamp(dot(normalize(vN), normalize(vV)), 0., 1.);
        float l = clamp(dot(normalize(vN), normalize(vec3(-.5, .75, .45))), 0., 1.);
        gl_FragColor = vec4(mix(lo, hi, l * l * .8 + pow(1. - f, 3.) * .35), a * smoothstep(.0, .55, f));
        #include <colorspace_fragment>
      }`,
  });
  const o = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 12), m);
  o.castShadow = opacity > 0.9;
  return o;
}

// ─── shared behaviour ──────────────────────────────────────────────────────

/** Anything that fights on the far side (or was hired on ours). */
export class Creature extends Actor {
  static hit = 0.42;
  constructor(stage, opts) {
    super(stage, opts);
    this.rig = group(this.body);
    this.girth = opts.girth ?? 0.8;
    this.thick = opts.thick ?? 0.6;
    this.moving = []; // little idle motions: (t, dt, pose) => void
    this.attackT = 9;
    this.swing = 0;
  }
  done() {
    const mats = new Set();
    this.rig.traverse((o) => { if (o.material?.emissive) mats.add(o.material); });
    this.own([...mats]);
  }
  /** Jump at someone, or as much of the way as something this size should. */
  strike(target) {
    const goal = this.at.clone().lerp(this.reach(target, 0.7), this.lunge ?? 1);
    const turnTo = -1.35 * (this.facing < 0 ? 1 : -1);
    this.perform(1, (t, p) => {
      p.goal = goal;
      p.go = keys(t, [0, 0], [0.14, -0.05], [0.4, 1], [0.55, 1], [0.92, 0]);
      p.hop = arc(t, 0.14, 0.42, this.leap ?? 0.9) + arc(t, 0.56, 0.92, 0.35);
      p.yaw = lerp(this.yaw, turnTo, keys(t, [0, 0], [0.14, 1], [0.66, 1], [0.95, 0]) * (this.pivot ?? 1));
      p.lean = keys(t, [0, 0], [0.14, -0.22], [0.42, 0.38], [0.56, 0.25], [0.9, 0]);
      p.squash = keys(t, [0, 0], [0.12, 0.16], [0.26, -0.12], [0.42, 0.14], [0.6, 0]);
      p.swing = keys(t, [0, 0], [0.16, -1], [0.32, -1], [0.43, 1], [0.6, 0.8], [0.9, 0]);
    });
  }
  sweep() {
    this.perform(1.1, (t, p) => {
      p.turn = this.facing * keys(t, [0, 0], [0.2, 0.6], [0.5, -Math.PI * 2 + 0.2], [0.75, -Math.PI * 2], [1.09, -Math.PI * 2]);
      p.hop = arc(t, 0.1, 0.6, 0.6);
      p.swing = keys(t, [0, 0], [0.2, -1], [0.45, 1], [1, 0]);
    });
  }
  guard() { this.guarding = true; }
  ease() { this.guarding = false; }
  cheer() {
    if (this.down) return;
    this.perform(1.6, (t, p) => { p.hop = Math.abs(Math.sin(t * 5.9)) * 0.35; });
  }
  emote() {
    this.perform(0.8, (t, p) => { p.hop = arc(t, 0, 0.4, 0.3); p.tilt = arc(t, 0, 0.8, 0.12); });
  }
  summon() {
    this.perform(1.2, (t, p) => { p.lean = -arc(t, 0, 1, 0.3); p.squash = -arc(t, 0, 0.9, 0.1); p.swing = -arc(t, 0, 1, 1); });
  }
  ponder() {
    this.perform(0.9, (t, p) => { p.tilt = Math.sin(t * 7) * 0.08 * (1 - t / 0.9); });
  }
  animate(dt, p) {
    p.squash += Math.sin(this.clock * 2.1) * 0.012 + this.braced * 0.12;
    p.lean += this.braced * 0.14;
    if (!this.down) for (const m of this.moving) m(this.clock, dt, p);
  }
  dispose() {
    super.dispose();
    this.clearRig();
  }
  clearRig() {
    this.rig.traverse((o) => {
      if (!o.isSprite) o.geometry?.dispose();
      for (const m of [].concat(o.material || [])) m.dispose();
    });
    this.rig.clear();
    this.moving = [];
  }
}

// ─── the 36 ────────────────────────────────────────────────────────────────

function eyes(rig, { color, known, y, z, gap, size = 0.17 }) {
  const out = [];
  for (const s of [-1, 1]) {
    const g = group(rig, s * gap, y, z);
    g.rotation.y = s * 0.28;
    if (known) {
      const socket = mesh(g, new THREE.SphereGeometry(size * 1.35, 20, 16), vinyl('#120d16', { roughness: 0.3 }));
      socket.scale.set(1, 1.1, 0.5);
      const iris = mesh(g, new THREE.SphereGeometry(size, 20, 16), lit(color, 1.5), 0, 0, size * 0.42);
      iris.scale.set(0.95, 1.08, 0.5);
      const core = mesh(g, new THREE.SphereGeometry(size * 0.4, 12, 10), lit('#ffffff', 1.6), 0, size * 0.12, size * 0.84);
      core.scale.set(1, 1.2, 0.4);
      const halo = glowSprite(color, size * 5.5, 0.4);
      halo.position.z = size;
      g.add(halo);
      out.push(g);
    } else {
      mesh(g, new THREE.SphereGeometry(size * 0.3, 10, 8), lit('#8a8094', 0.8), 0, 0, size * 0.4);
      out.push(g);
    }
  }
  return out;
}

const knowledge = (e) => {
  const k = e.known || { eye: true, shape: true, limbs: true };
  return `${+!!k.eye}${+!!k.shape}${+!!k.limbs}${+!!(e.identified || e.seen?.profile)}${+!!e.identified}`;
};

export class Monster extends Creature {
  constructor(stage, e) {
    super(stage, { facing: -1, yaw: 0.6, height: 2.75, girth: 0.9, thick: 0.9 });
    this.sculpt(e);
  }

  /** Rebuild when the notebook learns something. Returns true if anything changed. */
  learn(e) {
    if (knowledge(e) === this.known) return false;
    this.clearRig();
    this.sculpt(e);
    return true;
  }

  sculpt(e) {
    this.known = knowledge(e);
    const k = e.known || { eye: true, shape: true, limbs: true };
    const colour = e.identified || e.seen?.profile;
    const [main, dark, pale] = (colour && BODY[e.element]) || UNKNOWN;
    const skin = vinyl(main);
    const deep = vinyl(dark);
    const bright = vinyl(pale, colour ? { emissive: pale, emissiveIntensity: 0.12 } : {});
    const rig = this.rig;
    const shape = k.shape ? e.shape : 'smoke';
    const cy = 1.5;

    const torso = group(rig, 0, cy, 0);
    this.moving.push((t) => {
      torso.position.y = cy + Math.sin(t * 2.2) * 0.05;
      torso.rotation.z = Math.sin(t * 1.3) * 0.03;
    });

    let eye = { y: 0.12, z: 0.86, gap: 0.34 };
    if (shape === 'triangle') {
      // a soft three-cornered pyramid with a hooked tip
      const geo = turned([[0.001, 1.32], [0.1, 1.24], [0.34, 0.72], [0.72, 0.02], [1.02, -0.52], [0.98, -0.74], [0.6, -0.82], [0.001, -0.82]], 48);
      const p = geo.attributes.position;
      for (let i = 0; i < p.count; i++) {
        const x = p.getX(i);
        const z = p.getZ(i);
        const a = Math.atan2(x, z);
        const f = 1 + 0.13 * Math.cos(3 * (a - Math.PI / 3 + Math.PI));
        const y = p.getY(i);
        p.setXYZ(i, x * f, y, z * f - Math.max(0, y - 0.7) ** 2 * 0.5);
      }
      geo.computeVertexNormals();
      mesh(torso, geo, skin);
      eye = { y: -0.06, z: 0.79, gap: 0.27, size: 0.15 };
      if (e.identified) {
        for (let i = 0; i < 5; i++) {
          const s = mesh(torso, new THREE.ConeGeometry(0.1 + i * 0.012, 0.42, 10), bright, 0, 0.98 - i * 0.36, -0.3 - i * 0.17);
          s.rotation.x = -1.1;
        }
        for (const s of [-1, 1]) mesh(torso, new THREE.ConeGeometry(0.1, 0.42, 10), bright, s * 1.04, -0.42, 0.15).rotation.z = -s * 1.35;
      }
    } else if (shape === 'square') {
      mesh(torso, roundBox(1.72, 1.5, 1.36, 0.24), skin);
      eye = { y: 0.18, z: 0.68, gap: 0.37 };
      if (e.identified) {
        // strapped and riveted, like something that used to hold things
        for (const x of [-0.6, 0.6]) {
          mesh(torso, roundBox(0.2, 1.56, 1.42, 0.08, 6), deep, x);
          for (const y of [-0.5, 0.5]) mesh(torso, new THREE.SphereGeometry(0.06, 10, 8), bright, x, y, 0.71);
        }
        mesh(torso, roundBox(1.86, 0.2, 1.46, 0.08, 6), deep, 0, 0.62);
      }
    } else if (shape === 'circle') {
      mesh(torso, new THREE.SphereGeometry(0.96, 48, 32), skin).scale.set(1.02, 0.93, 0.98);
      eye = { y: 0.16, z: 0.8, gap: 0.36 };
      if (e.identified) {
        // a lantern on a stalk, and spots
        const stalk = group(torso, 0, 0.8, 0.1);
        mesh(stalk, limb([[0, 0, 0], [0, 0.35, -0.02], [0, 0.55, 0.22], [0, 0.48, 0.45]], 0.06, 0.035), deep);
        const bulb = mesh(stalk, new THREE.SphereGeometry(0.14, 16, 12), lit(EYE_GLOW[e.eye], 1.2), 0, 0.4, 0.5);
        const halo = glowSprite(EYE_GLOW[e.eye], 0.95, 0.5);
        bulb.add(halo);
        this.moving.push((t, dt, p) => { stalk.rotation.x = Math.sin(t * 2.4) * 0.08 - p.lean * 0.8; });
        for (const [x, y, z, r] of [[-0.62, 0.52, 0.42, 0.13], [0.7, 0.4, 0.42, 0.1], [0.5, 0.72, 0.1, 0.12], [-0.34, 0.82, 0, 0.1], [-0.86, 0.05, 0.3, 0.09]]) {
          const s = mesh(torso, new THREE.SphereGeometry(r, 14, 10), bright, x, y * 0.93, z);
          s.lookAt(torso.localToWorld(new THREE.Vector3(x * 3, y * 3, z * 3)));
          s.scale.z = 0.35;
        }
      }
    } else {
      const core = smoke(0.95);
      const haze = smoke(1.2, 0.35);
      torso.add(core, haze);
      const puffs = Array.from({ length: 5 }, (_, i) => {
        const s = smoke(0.2 + (i % 3) * 0.07, 0.5);
        torso.add(s);
        return s;
      });
      this.moving.push((t) => {
        core.material.uniforms.t.value = t;
        haze.material.uniforms.t.value = t * 0.8 + 9;
        puffs.forEach((s, i) => {
          const a = (i / 5) * Math.PI * 2 + t * 0.5;
          s.material.uniforms.t.value = t + i;
          s.position.set(Math.cos(a) * 1.15, Math.sin(t * 0.9 + i * 2) * 0.45 - 0.35, Math.sin(a) * 0.6 - 0.55);
        });
      });
    }

    const pair = eyes(torso, { ...eye, color: EYE_GLOW[e.eye], known: k.eye });
    this.moving.push((t) => {
      const shut = t % 4.3 < 0.13 ? 0.1 : 1;
      for (const g of pair) g.scale.y = shut;
    });
    if (k.shape && colour) {
      const my = shape === 'triangle' ? -0.4 : -0.3;
      const mouth = mesh(torso, new THREE.SphereGeometry(0.17, 18, 12), vinyl('#1a0c12', { roughness: 0.3 }), 0, my, shape === 'triangle' ? 1.0 : eye.z + 0.02);
      mouth.scale.set(1.3, 0.35, 0.4);
      for (const s of [-1, 1]) {
        const fang = mesh(mouth, new THREE.ConeGeometry(0.04, 0.16, 8), vinyl('#fff6e6'), s * 0.09, 0.02, 0.12);
        fang.rotation.x = Math.PI;
        fang.scale.set(0.8, 2.2, 1.6);
      }
      this.moving.push((t, dt, p) => { mouth.scale.y = 0.35 + Math.max(0, Math.abs(p.swing || 0)) * 0.75; });
    }

    if (k.limbs) this.limbs(e, torso, deep, skin);
    else if (k.shape) {
      // whatever it stands on is still a rumour
      const mist = [0, 1, 2, 3].map((i) => {
        const s = smoke(0.42, 0.55);
        rig.add(s);
        s.position.set(Math.cos(i * 1.6) * 0.55, 0.42, Math.sin(i * 1.6) * 0.45);
        return s;
      });
      this.moving.push((t) => mist.forEach((s, i) => { s.material.uniforms.t.value = t + i * 3; s.position.y = 0.42 + Math.sin(t * 1.4 + i) * 0.08; }));
    }
    this.done();
  }

  limbs(e, torso, deep, skin) {
    const wide = e.shape === 'square' ? 0.95 : e.shape === 'triangle' ? 0.8 : 0.86;
    // two limbs: legs. Four: legs and arms. Six: four legs and arms.
    const legs = e.limbs === 6 ? [[-0.62, 0.3], [0.62, 0.3], [-0.55, -0.42], [0.55, -0.42]] : [[-0.42, 0.05], [0.42, 0.05]];
    legs.forEach(([x, z], i) => {
      const g = group(this.rig, x, 0.92, z);
      const s = Math.sign(x);
      if (e.limbs === 6) mesh(g, limb([[0, 0, 0], [s * 0.38, 0.12, 0], [s * 0.55, -0.35, 0], [s * 0.58, -0.86, 0]], 0.13, 0.08), deep);
      else mesh(g, limb([[0, 0, 0], [s * 0.04, -0.4, 0], [s * 0.06, -0.84, 0]], 0.17, 0.13), deep);
      const foot = mesh(g, new THREE.SphereGeometry(e.limbs === 6 ? 0.14 : 0.21, 16, 12), skin, s * (e.limbs === 6 ? 0.58 : 0.06), -0.82, 0.08);
      foot.scale.set(1, 0.6, 1.35);
      this.moving.push((t, dt, p) => {
        const run = p.go > 0.02 && p.go < 0.98 ? 1 : 0;
        g.rotation.x = run ? Math.sin(t * 30 + i * Math.PI) * 0.7 : Math.sin(t * 2.2 + i * 1.7) * 0.03;
      });
    });
    if (e.limbs < 4) return;
    for (const s of [-1, 1]) {
      const g = group(torso, s * wide, 0, 0.1);
      mesh(g, limb([[-s * 0.1, 0, 0], [s * 0.3, -0.08, 0.05], [s * 0.42, -0.45, 0.2]], 0.13, 0.1), deep);
      mesh(g, new THREE.SphereGeometry(0.19, 16, 12), skin, s * 0.43, -0.54, 0.24);
      for (const c of [-1, 0, 1]) {
        const claw = mesh(g, new THREE.ConeGeometry(0.05, 0.2, 8), vinyl('#efe4d0'), s * 0.43 + c * 0.1, -0.68, 0.34);
        claw.rotation.x = 2.7;
      }
      this.moving.push((t, dt, p) => {
        g.rotation.x = Math.sin(t * 2 + s) * 0.1 - keys(p.swing || 0, [-1, 2.4], [0, 0], [1, 0.9]) - this.braced * 1.1;
        g.rotation.z = s * (Math.sin(t * 1.7) * 0.05 - this.braced * 0.35);
      });
    }
  }
}

// ─── people in hoods ───────────────────────────────────────────────────────

const MERC_CUT = { hood: {}, cap: { cap: true }, monk: { rope: true, wide: 1.08 }, brute: { wide: 1.28, tall: 1.06 } };

/** look: { cloth, trim, eye, wide, tall, weapon, cap, rope, sash, cross } */
export class Hooded extends Creature {
  constructor(stage, look, facing = -1) {
    super(stage, { facing, yaw: 0.66, height: 3 * (look.tall || 1), girth: 0.75, thick: 0.62 });
    this.look = look;
    const { rig } = this;
    const w = look.wide || 1;
    rig.scale.set(w, look.tall || 1, w);
    const cloth = vinyl(look.cloth, { roughness: 0.85, clearcoat: 0, side: THREE.DoubleSide, sheen: 0.5, sheenColor: new THREE.Color(look.cloth), sheenRoughness: 0.6 });
    const shade = vinyl(new THREE.Color(look.cloth).multiplyScalar(0.55), { roughness: 0.9, clearcoat: 0 });
    const trim = vinyl(look.trim || '#8a7a5a', { metalness: look.gold ? 0.6 : 0, roughness: 0.4 });
    const dark = vinyl('#17121c', { roughness: 0.7, clearcoat: 0 });
    // boots and robe
    for (const s of [-1, 1]) mesh(rig, new THREE.SphereGeometry(0.2, 18, 12), dark, s * 0.24, 0.12, 0.12).scale.set(0.95, 0.65, 1.4);
    const robe = mesh(rig, turned([[0.7, 0.16], [0.68, 0.24], [0.52, 0.7], [0.4, 1.1], [0.26, 1.42], [0.1, 1.52]]), cloth);
    this.moving.push((t, dt, p) => { robe.rotation.x = Math.sin(t * 1.5) * 0.02 - (p.lean || 0) * 0.25; });
    const belt = mesh(rig, new THREE.TorusGeometry(0.47, 0.055, 10, 36), trim, 0, 0.94);
    belt.rotation.x = Math.PI / 2;
    if (look.sash) mesh(rig, roundBox(0.2, 0.86, 0.06, 0.025, 4), trim, 0, 0.55, 0.585).rotation.x = -0.24;
    if (look.cross) {
      const g = group(rig, 0, 1.18, 0.42);
      mesh(g, roundBox(0.07, 0.3, 0.05, 0.02, 3), trim);
      mesh(g, roundBox(0.2, 0.07, 0.05, 0.02, 3), trim, 0, 0.05);
    }
    // the big head of a figurine, but nobody is home
    const head = group(rig, 0, 2.05, 0);
    const hoodGeo = new THREE.SphereGeometry(0.86, 48, 36);
    const p = hoodGeo.attributes.position;
    for (let i = 0; i < p.count; i++) {
      let [x, y, z] = [p.getX(i), p.getY(i), p.getZ(i)];
      const open = Math.max(0, z - 0.2) * Math.exp(-((x / 0.5) ** 4) - ((y + 0.02) / 0.56) ** 4);
      z -= open * 1.35; // press the face in
      if (!look.cap && z < 0 && y > 0.1) { y += -z * y * 0.55; z -= y * 0.18; } // the hood comes to a point behind
      p.setXYZ(i, x * 0.98, y, z);
    }
    hoodGeo.computeVertexNormals();
    mesh(head, hoodGeo, cloth);
    const face = mesh(head, new THREE.SphereGeometry(0.56, 32, 24), new THREE.MeshBasicMaterial({ color: '#0b080e' }), 0, -0.02, 0.18);
    face.scale.set(1, 1.05, 0.62);
    const rimG = new THREE.TorusGeometry(0.55, 0.07, 12, 48);
    mesh(head, rimG, shade, 0, -0.02, 0.56).scale.set(1, 1.08, 1);
    if (look.cap) {
      const brim = mesh(head, new THREE.CylinderGeometry(0.98, 1.04, 0.09, 40), shade, 0, 0.44, 0.06);
      brim.rotation.x = 0.1;
      mesh(head, turned([[0.001, 1.02], [0.5, 0.98], [0.76, 0.72], [0.84, 0.44]]), shade);
    }
    const es = [-1, 1].map((s) => {
      const e = mesh(head, new THREE.SphereGeometry(0.085, 16, 12), lit(look.eye, 1.7), s * 0.2, 0, 0.55);
      e.scale.set(1, 1.35, 0.5);
      const halo = glowSprite(look.eye, 0.5, 0.45);
      e.add(halo);
      return e;
    });
    this.moving.push((t, dt, pose) => {
      head.rotation.z = Math.sin(t * 1.1) * 0.03;
      head.rotation.y = Math.sin(t * 0.7) * 0.08;
      head.position.y = 2.05 + Math.sin(t * 2.1) * 0.02;
      head.rotation.x = -(pose.lean || 0) * 0.4;
      const shut = t % 5.1 < 0.12 ? 0.1 : 1.35;
      for (const e of es) e.scale.y = shut;
    });
    // sleeves, hands and whatever is in them
    for (const s of [-1, 1]) {
      const arm = group(rig, s * 0.32, 1.3, 0.04);
      mesh(arm, limb([[0, 0, 0], [s * 0.2, -0.22, 0.04], [s * 0.26, -0.46, 0.18]], 0.13, 0.18), cloth);
      mesh(arm, new THREE.SphereGeometry(0.12, 14, 10), look.hands ? vinyl(look.hands) : dark, s * 0.27, -0.56, 0.25);
      if (s < 0 && look.weapon) this.hold(arm, look.weapon, trim);
      this.moving.push((t, dt, pose) => {
        const sw = s < 0 ? keys(pose.swing || 0, [-1, 2.6], [0, 0.15], [1, 1.1]) : keys(pose.swing || 0, [-1, 0.4], [0, 0], [1, -0.4]);
        arm.rotation.x = -sw + Math.sin(t * 1.8 + s) * 0.05 - this.braced * (s < 0 ? 1.1 : 1.3);
      });
    }
    this.done();
  }

  hold(arm, kind, trim) {
    const steel = vinyl('#c9ced6', { metalness: 0.75, roughness: 0.28 });
    const wood = vinyl('#5e4230', { roughness: 0.75, clearcoat: 0 });
    const g = group(arm, -0.27, -0.56, 0.25);
    this.moving.push((t, dt, pose) => { g.rotation.x = 1.15 + keys(pose.swing || 0, [-1, 0.3], [0, 0], [1, 1.5]); });
    if (kind === 'knife' || kind === 'slashing') {
      const L = kind === 'knife' ? 0.62 : 1.15;
      mesh(g, new THREE.CylinderGeometry(0.05, 0.05, 0.26, 10), wood);
      const s = new THREE.Shape();
      s.moveTo(-0.07, 0).lineTo(-0.09, L * 0.75).quadraticCurveTo(-0.06, L * 0.95, 0.09, L).lineTo(0.08, 0);
      const b = mesh(g, new THREE.ExtrudeGeometry(s, { depth: 0.02, bevelSize: 0.015, bevelThickness: 0.015, bevelSegments: 1 }), steel, 0, 0.14);
      b.rotation.y = -Math.PI / 2;
      mesh(g, roundBox(0.09, 0.06, 0.28, 0.025, 3), trim, 0, 0.14);
    } else if (kind === 'blunt' || kind === 'club') {
      mesh(g, new THREE.CylinderGeometry(0.05, 0.05, 0.9, 10), wood, 0, 0.3);
      if (kind === 'club') mesh(g, new THREE.CapsuleGeometry(0.13, 0.42, 6, 14), wood, 0, 0.85);
      else {
        mesh(g, new THREE.SphereGeometry(0.22, 20, 14), steel, 0, 0.88);
        for (let i = 0; i < 8; i++) {
          const a = (i / 8) * Math.PI * 2;
          const c = mesh(g, new THREE.ConeGeometry(0.055, 0.16, 8), steel, Math.cos(a) * 0.25, 0.88, Math.sin(a) * 0.25);
          c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(Math.cos(a), 0, Math.sin(a)));
        }
      }
    } else {
      mesh(g, new THREE.CylinderGeometry(0.04, 0.04, 2.3, 10), wood, 0, 0.35);
      mesh(g, new THREE.ConeGeometry(0.1, 0.42, 4), steel, 0, 1.68);
    }
  }
}

export const mercLook = (m) => ({ cloth: m.tint || '#6a5a4a', eye: '#fff0c0', trim: '#c0a468', weapon: m.type, ...(MERC_CUT[m.look] || {}) });
export const THUG = {
  lanky: { cloth: '#474b58', eye: '#e8dc6a', trim: '#6a5a44', weapon: 'club', tall: 1.14, wide: 0.92, hands: '#b89a84' },
  knife: { cloth: '#5a4048', eye: '#ff9a6a', trim: '#8a6a4a', weapon: 'knife', tall: 0.94, wide: 1.04, hands: '#c0a08a' },
};
export const FAITHFUL_LOOK = { cloth: '#cdc5ba', eye: '#a8c8ea', trim: '#d0a850', gold: true, sash: true, cross: true };

// ─── the four guardians ────────────────────────────────────────────────────

class Guardian extends Creature {
  constructor(stage, opts) {
    super(stage, { facing: -1, yaw: 0.6, ...opts });
    this.lunge = opts.lunge ?? 0.8;
    this.leap = opts.leap ?? 0.5;
    this.pivot = 0.6;
    this.build(this.rig);
    this.done();
  }
}

/** A cathedral of antlers around an empty chest. */
class Stag extends Guardian {
  constructor(stage) { super(stage, { height: 4.6, girth: 1.5, thick: 1 }); }
  build(rig) {
    const hide = vinyl('#7a7064', { roughness: 0.7, clearcoat: 0.1 });
    const dark = vinyl('#3c352e', { roughness: 0.8, clearcoat: 0 });
    const bone = vinyl('#e6dac2', { roughness: 0.5 });
    const moss = vinyl('#6f8a4a', { roughness: 0.95, clearcoat: 0 });
    const ember = lit('#8cff70', 1.3);
    [[-0.42, 0.95], [0.42, 0.95], [-0.42, -1.02], [0.42, -1.02]].forEach(([x, z], i) => {
      const g = group(rig, x, 1.7, z);
      const k = z > 0 ? 1 : -1;
      mesh(g, limb([[0, 0.1, 0], [0, -0.6, k * 0.1], [0, -1.05, -k * 0.06], [0, -1.6, 0]], 0.2, 0.08), dark);
      mesh(g, new THREE.CylinderGeometry(0.09, 0.14, 0.2, 14), bone, 0, -1.6, 0.02);
      this.moving.push((t, dt, p) => { g.rotation.x = p.go > 0.02 && p.go < 0.98 ? Math.sin(t * 24 + i * 2) * 0.5 : 0; });
    });
    const trunk = group(rig, 0, 2.05, 0);
    this.moving.push((t) => { trunk.scale.setScalar(1 + Math.sin(t * 1.6) * 0.012); });
    // haunches and shoulders, joined by a spine: the middle is ribs and nothing
    mesh(trunk, new THREE.SphereGeometry(0.72, 32, 24), hide, 0, 0, -1.05).scale.set(0.95, 0.98, 0.78);
    mesh(trunk, new THREE.SphereGeometry(0.66, 32, 24), hide, 0, 0.1, 0.95).scale.set(0.95, 1.02, 0.66);
    mesh(trunk, limb([[0, 0.55, -1], [0, 0.66, 0], [0, 0.6, 0.9]], 0.2, 0.2), hide);
    for (let i = 0; i < 4; i++) {
      const r = mesh(trunk, new THREE.TorusGeometry(0.6, 0.05, 8, 32, Math.PI * 1.7), bone, 0, 0.03, -0.42 + i * 0.29);
      r.rotation.z = Math.PI * 0.65;
      r.scale.y = 1.05;
    }
    const heart = mesh(trunk, new THREE.IcosahedronGeometry(0.23, 1), ember, 0, -0.02, 0);
    const halo = glowSprite('#8cff70', 2.4, 0.55);
    heart.add(halo);
    this.moving.push((t) => {
      const b = 0.75 + 0.25 * Math.sin(t * 3) * Math.sin(t * 1.3);
      heart.scale.setScalar(0.8 + b * 0.3);
      heart.rotation.y = t;
      halo.material.opacity = 0.55 * b;
    });
    for (const [x, y, z, r] of [[-0.3, 0.7, -0.8, 0.3], [0.2, 0.78, -0.3, 0.24], [0.1, 0.72, 0.6, 0.28], [-0.35, 0.6, 0.35, 0.18]]) mesh(trunk, new THREE.SphereGeometry(r, 14, 10), moss, x, y, z).scale.y = 0.4;
    mesh(trunk, limb([[0, 0.2, -1.55], [0, -0.05, -1.82]], 0.14, 0.04), bone);
    // neck and head
    const neck = group(trunk, 0, 0.35, 1.12);
    mesh(neck, limb([[0, -0.15, -0.1], [0, 0.5, 0.25], [0, 1.0, 0.35]], 0.36, 0.22), hide);
    for (let i = 0; i < 6; i++) mesh(neck, new THREE.ConeGeometry(0.09, 0.4, 6), moss, (i % 2 ? 1 : -1) * 0.1, 0.1 + i * 0.1, 0.32 + i * 0.02).rotation.x = 2.8;
    const head = group(neck, 0, 1.1, 0.42);
    // a skull for a face
    mesh(head, new THREE.SphereGeometry(0.33, 28, 20), bone).scale.set(0.95, 0.9, 1);
    mesh(head, turned([[0.001, 0.62], [0.12, 0.58], [0.16, 0.4], [0.25, 0]]), bone, 0, -0.06, 0.12).rotation.x = Math.PI / 2 + 0.25;
    for (const s of [-1, 1]) {
      mesh(head, new THREE.SphereGeometry(0.11, 14, 10), vinyl('#0c0a08'), s * 0.19, 0.04, 0.22);
      const e = mesh(head, new THREE.SphereGeometry(0.055, 12, 10), ember, s * 0.21, 0.04, 0.3);
      e.add(glowSprite('#8cff70', 0.45, 0.4));
      const ear = mesh(head, new THREE.SphereGeometry(0.15, 14, 10), hide, s * 0.42, 0.1, -0.1);
      ear.scale.set(1.5, 0.5, 0.35);
      ear.rotation.z = s * 0.3;
      const a = [[s * 0.14, 0.26, -0.05], [s * 0.4, 0.75, -0.2], [s * 0.95, 1.15, -0.15], [s * 1.12, 1.75, 0.05]];
      mesh(head, limb(a, 0.075, 0.025, 24), bone);
      for (const [from, to] of [
        [[s * 0.36, 0.68, -0.18], [s * 0.18, 1.35, 0.05]],
        [[s * 0.68, 0.98, -0.18], [s * 0.6, 1.7, 0.02]],
        [[s * 0.95, 1.15, -0.15], [s * 1.55, 1.4, 0.05]],
        [[s * 1.05, 1.45, -0.05], [s * 0.88, 2.0, 0.1]],
        [[s * 0.24, 0.45, -0.1], [s * 0.42, 0.62, 0.42]],
      ]) mesh(head, limb([from, [lerp(from[0], to[0], 0.6), lerp(from[1], to[1], 0.45), from[2]], to], 0.05, 0.012, 10), bone);
    }
    this.moving.push((t, dt, p) => {
      neck.rotation.x = Math.sin(t * 0.9) * 0.05 + keys(p.swing || 0, [-1, -0.35], [0, 0], [1, 1.0]) + this.braced * 0.45;
      head.rotation.y = Math.sin(t * 0.6) * 0.14;
    });
  }
}

/** All mouth, no apology. */
class Maw extends Guardian {
  constructor(stage) { super(stage, { height: 3.5, girth: 1.9, thick: 1.5, leap: 1.3 }); }
  build(rig) {
    // cooled lava: dark crust, bright cracks
    const c = document.createElement('canvas');
    c.width = c.height = 512;
    const x = c.getContext('2d');
    x.fillStyle = '#000';
    x.fillRect(0, 0, 512, 512);
    let seed = 7;
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 46; i++) {
      let [px, py, a] = [rnd() * 512, rnd() * 512, rnd() * 6.3];
      for (let j = 0; j < 9; j++) {
        const nx = px + Math.cos(a) * 22;
        const ny = py + Math.sin(a) * 16;
        for (const [w, col] of [[9, 'rgba(255,60,10,.22)'], [4, 'rgba(255,110,30,.7)'], [1.6, '#ffd080']]) {
          x.lineWidth = w * (1 - j / 11);
          x.strokeStyle = col;
          x.beginPath();
          x.moveTo(px, py);
          x.lineTo(nx, ny);
          x.stroke();
        }
        [px, py] = [nx, ny];
        a += (rnd() - 0.5) * 1.7;
      }
    }
    const cracks = new THREE.CanvasTexture(c);
    cracks.wrapS = THREE.RepeatWrapping;
    cracks.colorSpace = THREE.SRGBColorSpace;
    const rock = new THREE.MeshStandardMaterial({ color: '#2e282c', roughness: 0.95, emissive: '#ffffff', emissiveMap: cracks, emissiveIntensity: 2, side: THREE.DoubleSide });
    const gum = vinyl('#7a1c18', { roughness: 0.3, side: THREE.DoubleSide, emissive: '#ff4a18', emissiveIntensity: 0.35 });
    const tooth = vinyl('#ffe2b4', { roughness: 0.3 });
    const R = 1.75;
    const half = (top) => {
      const g = new THREE.SphereGeometry(R, 56, 28, 0, Math.PI * 2, top ? 0 : Math.PI / 2, Math.PI / 2);
      const p = g.attributes.position;
      const v = new THREE.Vector3();
      for (let i = 0; i < p.count; i++) {
        v.fromBufferAttribute(p, i);
        const n = Math.sin(v.x * 4.1) * Math.sin(v.y * 3.7 + 1) * Math.sin(v.z * 4.3 + 2);
        v.multiplyScalar(1 + n * 0.09 * Math.min(1, Math.abs(v.y) * 3));
        p.setXYZ(i, v.x, v.y * 0.92, v.z);
      }
      g.computeVertexNormals();
      return g;
    };
    const base = group(rig, 0, 1.55, 0);
    const jaws = [1, -1].map((s) => {
      const hinge = group(base, 0, 0, -1.2);
      const j = group(hinge, 0, 0, 1.2);
      mesh(j, half(s > 0), rock);
      const inside = mesh(j, new THREE.SphereGeometry(R * 0.93, 40, 16, 0, Math.PI * 2, s > 0 ? 0 : Math.PI / 2, Math.PI / 2), gum);
      inside.scale.y = 0.62;
      const lip = mesh(j, new THREE.TorusGeometry(R * 0.955, 0.11, 10, 64), rock);
      lip.rotation.x = Math.PI / 2;
      for (let i = 0; i < 17; i++) {
        const a = M.lerp(-1.75, 1.75, i / 16) + (s < 0 ? 0.1 : 0);
        const L = 0.52 - Math.abs(i - 8) * 0.022 + (i % 2) * 0.1;
        const t = mesh(j, new THREE.ConeGeometry(0.15, L, 12), tooth, Math.sin(a) * R * 0.9, -s * L * 0.42, Math.cos(a) * R * 0.9);
        if (s > 0) t.rotation.x = Math.PI;
      }
      return hinge;
    });
    const tongue = mesh(base, limb([[0, -0.45, -0.8], [0, -0.3, 0.1], [0, -0.26, 0.7], [0, -0.34, 1.2]], 0.42, 0.26, 20), vinyl('#e0482c', { roughness: 0.25, emissive: '#ff5020', emissiveIntensity: 0.5 }));
    tongue.scale.x = 1.5;
    const throat = glowSprite('#ff6a20', 3.6, 0.6);
    throat.position.set(0, 0, 0.5);
    base.add(throat);
    for (const s of [-1, 1]) {
      const e = group(jaws[0].children[0], s * 0.78, 1.02, 1.08);
      mesh(e, new THREE.SphereGeometry(0.29, 18, 14), rock);
      const g = mesh(e, new THREE.SphereGeometry(0.19, 18, 14), lit('#ffcf50', 1.8), s * 0.03, 0.05, 0.17);
      g.scale.set(1.15, 0.6, 0.7);
      g.rotation.z = -s * 0.45;
      g.add(glowSprite('#ffb040', 1.1, 0.6));
      mesh(rig, new THREE.SphereGeometry(0.42, 18, 12), rock, s * 0.85, 0.24, 0.55).scale.set(1, 0.6, 1.3);
    }
    for (const [a, h] of [[2.6, 0.7], [3.4, 0.9], [4.0, 0.6]]) mesh(jaws[0].children[0], new THREE.ConeGeometry(0.3, h, 9), rock, Math.sin(a) * 0.9, 1.35, Math.cos(a) * 0.9 - 0.1);
    this.moving.push((t, dt, p) => {
      const chew = 0.27 + Math.sin(t * 1.7) * 0.07;
      const open = keys(p.swing || 0, [-1, 0.85], [0, chew], [0.8, 0.02], [1, 0.05]) * (1 - this.braced * 0.9);
      jaws[0].rotation.x = -open;
      jaws[1].rotation.x = open * 0.35;
      throat.material.opacity = 0.25 + open * 0.6;
      rock.emissiveIntensity = 2.1 + Math.sin(t * 2.3) * 0.5;
      base.position.y = 1.55 + Math.sin(t * 1.7) * 0.04;
    });
  }
}

/** An empty suit of armour that still takes its post seriously. */
class Warden extends Guardian {
  constructor(stage) { super(stage, { height: 4.5, girth: 1.3, thick: 0.9, leap: 0.4, lunge: 0.9 }); }
  build(rig) {
    const steel = vinyl('#9aa3b0', { metalness: 0.75, roughness: 0.34 });
    const edge = vinyl('#5a616e', { metalness: 0.7, roughness: 0.45 });
    const gold = vinyl('#c9a050', { metalness: 0.8, roughness: 0.3 });
    const red = vinyl('#a02c40', { roughness: 0.8, clearcoat: 0, side: THREE.DoubleSide });
    const spark = lit('#ffe25a', 1.8);
    const wood = vinyl('#5e4634', { roughness: 0.8, clearcoat: 0 });
    for (const s of [-1, 1]) {
      const leg = group(rig, s * 0.42, 1.5, 0);
      mesh(leg, new THREE.CapsuleGeometry(0.25, 0.4, 6, 18), edge, 0, -0.25);
      mesh(leg, new THREE.SphereGeometry(0.25, 20, 14), gold, 0, -0.62, 0.1);
      mesh(leg, turned([[0.3, -1.28], [0.3, -1.05], [0.22, -0.7], [0.001, -0.66]]), steel);
      mesh(leg, roundBox(0.5, 0.26, 0.78, 0.11), steel, 0, -1.36, 0.14);
      this.moving.push((t, dt, p) => { leg.rotation.x = p.go > 0.02 && p.go < 0.98 ? Math.sin(t * 20 + s * 1.57) * 0.5 : 0; });
    }
    const top = group(rig, 0, 1.5, 0);
    mesh(top, turned([[0.62, -0.12], [0.6, 0.08], [0.55, 0.3], [0.78, 0.85], [0.8, 1.2], [0.5, 1.5], [0.2, 1.56]]), steel).scale.z = 0.8;
    mesh(top, new THREE.TorusGeometry(0.6, 0.07, 10, 40), gold, 0, 0.14).rotation.x = Math.PI / 2;
    mesh(top, roundBox(0.1, 1.15, 0.12, 0.04, 4), gold, 0, 0.82, 0.6).rotation.x = 0.06;
    for (let i = 0; i < 7; i++) {
      const a = (i / 7) * Math.PI * 2;
      const plate = mesh(top, roundBox(0.5, 0.5, 0.08, 0.035, 4), edge, Math.sin(a) * 0.62, -0.18, Math.cos(a) * 0.5);
      plate.rotation.set(0.16, a, 0, 'YXZ');
    }
    // a gap at the collar where a neck should be, and something crackling in it
    const gap = glowSprite('#ffe25a', 1.5, 0.6);
    gap.position.set(0, 1.62, 0.1);
    top.add(gap);
    const helm = group(top, 0, 2.05, 0);
    mesh(helm, turned([[0.001, 0.62], [0.3, 0.55], [0.5, 0.2], [0.52, -0.2], [0.42, -0.42], [0.44, -0.46]]), steel);
    mesh(helm, new THREE.CylinderGeometry(0.535, 0.535, 0.13, 40, 1, true, -1.15, 2.3), new THREE.MeshBasicMaterial({ color: '#08060a' }), 0, 0.03);
    mesh(helm, new THREE.CylinderGeometry(0.54, 0.54, 0.045, 40, 1, true, -0.95, 1.9), spark, 0, 0.03).castShadow = false;
    mesh(helm, roundBox(0.08, 0.6, 0.12, 0.03, 4), gold, 0, -0.1, 0.51);
    const plume = group(helm, 0, 0.55, -0.05);
    mesh(plume, limb([[0, 0, 0], [0, 0.45, -0.05], [0, 0.6, -0.5], [0, 0.2, -0.85]], 0.16, 0.05, 18), red);
    const cape = mesh(top, new THREE.PlaneGeometry(1.35, 2.1, 10, 14), red, 0, 0.35, -0.7);
    const flat = cape.geometry.attributes.position.clone();
    this.moving.push((t, dt, p) => {
      const pos = cape.geometry.attributes.position;
      for (let i = 0; i < pos.count; i++) {
        const k = (1.05 - flat.getY(i)) / 2.1;
        pos.setZ(i, -k * 0.35 - Math.sin(t * 2.4 + k * 5 + flat.getX(i) * 2) * 0.09 * k - Math.abs(p.go || 0) * k * 0.3);
        pos.setX(i, flat.getX(i) * (0.75 + k * 0.45));
      }
      pos.needsUpdate = true;
      cape.geometry.computeVertexNormals();
      plume.rotation.x = Math.sin(t * 2) * 0.06 - (p.lean || 0) * 0.6;
      helm.rotation.y = Math.sin(t * 0.7) * 0.16;
      helm.position.y = 2.05 + Math.sin(t * 1.9) * 0.035;
      gap.material.opacity = 0.35 + Math.random() * 0.35;
      spark.emissiveIntensity = 1.6 + Math.sin(t * 9) * 0.3;
    });
    for (const s of [-1, 1]) {
      const arm = group(top, s * 0.92, 1.18, 0);
      mesh(arm, new THREE.SphereGeometry(0.42, 28, 20), steel, 0, 0.06).scale.set(1, 0.9, 1);
      mesh(arm, new THREE.TorusGeometry(0.39, 0.05, 8, 32), gold, 0, -0.03).rotation.x = Math.PI / 2;
      mesh(arm, new THREE.CapsuleGeometry(0.18, 0.4, 6, 16), edge, s * 0.08, -0.42, 0);
      const fore = group(arm, s * 0.1, -0.74, 0.02);
      fore.rotation.x = -0.75;
      mesh(fore, turned([[0.25, 0.05], [0.18, -0.4], [0.2, -0.5]]), steel);
      mesh(fore, new THREE.SphereGeometry(0.21, 18, 14), edge, 0, -0.6);
      if (s < 0) {
        const pole = group(fore, 0, -0.6, 0);
        pole.rotation.x = 0.75;
        mesh(pole, new THREE.CylinderGeometry(0.06, 0.06, 4, 12), wood, 0, 0.75);
        mesh(pole, new THREE.ConeGeometry(0.11, 0.7, 4), steel, 0, 3.05);
        const sh = new THREE.Shape();
        sh.moveTo(0, -0.3).quadraticCurveTo(0.55, -0.62, 0.78, -0.5).quadraticCurveTo(0.95, 0, 0.78, 0.5).quadraticCurveTo(0.5, 0.42, 0, 0.3);
        const blade = mesh(pole, new THREE.ExtrudeGeometry(sh, { depth: 0.05, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 2 }), steel, 0.025, 2.4);
        blade.rotation.y = -Math.PI / 2;
        const spike = mesh(pole, new THREE.ConeGeometry(0.12, 0.55, 8), steel, 0, 2.4, -0.3);
        spike.rotation.x = -Math.PI / 2;
        mesh(pole, new THREE.CylinderGeometry(0.1, 0.1, 0.5, 12), gold, 0, 2.4);
        this.moving.push((t, dt, p) => { pole.rotation.x = 0.75 + keys(p.swing || 0, [-1, 1.9], [0, 0], [1, 2.4]); });
      }
      this.moving.push((t, dt, p) => {
        const sw = keys(p.swing || 0, [-1, 2.5], [0, 0], [1, 0.9]);
        arm.rotation.x = Math.sin(t * 1.6 + s) * 0.03 - (s < 0 ? sw : sw * 0.4) - this.braced * 0.8;
        arm.rotation.z = -s * this.braced * 0.4;
      });
    }
    this.moving.push((t) => { top.rotation.y = Math.sin(t * 0.8) * 0.03; });
  }
}

/** A saint-shaped box of needles, still praying. */
class Reliquary extends Guardian {
  constructor(stage) { super(stage, { height: 4.5, girth: 1.3, thick: 0.8, leap: 0.5, lunge: 0.75 }); }
  build(rig) {
    const gold = vinyl('#d8ac54', { metalness: 0.8, roughness: 0.3 });
    const old = vinyl('#7e5f30', { metalness: 0.7, roughness: 0.5 });
    const steel = vinyl('#dbe4ee', { metalness: 0.8, roughness: 0.22 });
    const blue = lit('#9ad6ff', 1.7);
    const saint = vinyl('#2c3e60', { roughness: 0.7, emissive: '#3a70b0', emissiveIntensity: 0.12 });
    const box = group(rig, 0, 0.55, 0);
    this.moving.push((t) => {
      box.position.y = 0.55 + Math.sin(t * 1.4) * 0.1;
      box.rotation.z = Math.sin(t * 0.9) * 0.02;
    });
    const gothic = (s, w, h) => {
      s.moveTo(-w, 0).lineTo(-w, h * 0.62).quadraticCurveTo(-w * 0.95, h * 0.88, 0, h).quadraticCurveTo(w * 0.95, h * 0.88, w, h * 0.62).lineTo(w, 0).lineTo(-w, 0);
      return s;
    };
    const frame = gothic(new THREE.Shape(), 1.02, 3.45);
    const hole = new THREE.Path();
    hole.moveTo(-0.74, 0.35).lineTo(0.74, 0.35).lineTo(0.74, 2.12).quadraticCurveTo(0.7, 2.75, 0, 3.05).quadraticCurveTo(-0.7, 2.75, -0.74, 2.12).lineTo(-0.74, 0.35);
    frame.holes.push(hole);
    const bevel = { bevelEnabled: true, bevelSize: 0.05, bevelThickness: 0.05, bevelSegments: 3, curveSegments: 20 };
    mesh(box, new THREE.ExtrudeGeometry(frame, { depth: 0.75, ...bevel }), gold, 0, 0, -0.4);
    mesh(box, new THREE.ExtrudeGeometry(gothic(new THREE.Shape(), 0.95, 3.3), { depth: 0.08, ...bevel }), new THREE.MeshStandardMaterial({ color: '#0d1420', roughness: 0.9 }), 0, 0.05, -0.36);
    mesh(box, roundBox(2.5, 0.3, 1.2, 0.09), old, 0, -0.02);
    mesh(box, roundBox(2.2, 0.16, 1.05, 0.06), gold, 0, 0.18);
    for (const s of [-1, 1]) {
      mesh(box, new THREE.CylinderGeometry(0.1, 0.1, 2.3, 14), old, s * 1.05, 1.3, 0.38);
      mesh(box, new THREE.ConeGeometry(0.16, 0.6, 14), gold, s * 1.05, 2.72, 0.38);
      mesh(box, new THREE.SphereGeometry(0.13, 14, 10), gold, s * 1.05, 0.2, 0.38);
    }
    // inside: hands together, eyes open
    const who = group(box, 0, 0.35, 0.02);
    mesh(who, turned([[0.52, 0], [0.4, 0.8], [0.26, 1.35], [0.1, 1.45]]), saint).scale.z = 0.62;
    mesh(who, new THREE.SphereGeometry(0.34, 24, 18), saint, 0, 1.78, 0).scale.y = 1.12;
    for (const s of [-1, 1]) {
      mesh(who, limb([[s * 0.3, 1.2, 0], [s * 0.32, 0.92, 0.24], [s * 0.03, 1.1, 0.4]], 0.09, 0.07), saint);
      const e = mesh(who, new THREE.SphereGeometry(0.055, 12, 10), blue, s * 0.12, 1.8, 0.31);
      e.add(glowSprite('#9ad6ff', 0.55, 0.7));
    }
    const glow = glowSprite('#5aa8ff', 2.6, 0.3);
    glow.position.set(0, 1.6, 0.1);
    box.add(glow);
    const halo = mesh(box, new THREE.TorusGeometry(0.85, 0.045, 10, 64), blue, 0, 3.75, 0);
    halo.castShadow = false;
    this.moving.push((t) => {
      halo.rotation.set(Math.PI / 2 + Math.sin(t) * 0.12, Math.cos(t * 0.8) * 0.12, 0);
      halo.position.y = 3.75 + Math.sin(t * 1.4 + 1) * 0.06;
      glow.material.opacity = 0.18 + 0.08 * Math.sin(t * 2.2);
    });
    // needles, which come out when it means it
    const pins = [];
    for (const s of [-1, 1]) for (let i = 0; i < 9; i++) {
      const g = group(box, s * 0.95, 0.55 + i * 0.24, 0);
      g.rotation.z = -s * (Math.PI / 2 - (i - 3) * 0.09);
      mesh(g, new THREE.ConeGeometry(0.045, 1, 8), steel, 0, 0.45);
      pins.push([g, i]);
    }
    this.moving.push((t, dt, p) => {
      for (const [g, i] of pins) g.scale.y = keys(p.swing || 0, [-1, 0.15], [0, 0.62 + Math.sin(t * 2 + i * 1.7) * 0.12], [1, 1.7]) * (1 + this.braced * 0.7);
    });
  }
}

const GUARDIANS = { hollow_stag: Stag, cinder_maw: Maw, gatewarden: Warden, reliquary: Reliquary };

export function makeFoe(stage, e) {
  if (e.human) return new Hooded(stage, THUG[e.look] || THUG.lanky);
  if (e.faithful) return new Hooded(stage, FAITHFUL_LOOK);
  if (GUARDIANS[e.bossId]) return new GUARDIANS[e.bossId](stage);
  return new Monster(stage, e);
}

/** The cart: crates of milk that empty as supplies fall. */
export class Cart extends Creature {
  constructor(stage) {
    super(stage, { facing: 1, yaw: 0.35, height: 1.5, girth: 0.9 });
    const { rig } = this;
    const wood = vinyl('#6e4e38', { roughness: 0.8, clearcoat: 0 });
    const dark = vinyl('#3c2a20', { roughness: 0.85, clearcoat: 0 });
    const milk = vinyl('#f6f2ea', { roughness: 0.2 });
    const tin = vinyl('#b8bcc4', { metalness: 0.7, roughness: 0.35 });
    mesh(rig, roundBox(1.75, 0.12, 1.05, 0.04, 4), wood, 0, 0.55);
    for (const z of [-0.5, 0.5]) mesh(rig, roundBox(1.75, 0.2, 0.07, 0.03, 4), dark, 0, 0.7, z);
    for (const x of [-0.85, 0.85]) mesh(rig, roundBox(0.07, 0.2, 1.0, 0.03, 4), dark, x, 0.7);
    for (const z of [-0.3, 0.3]) mesh(rig, limb([[0.8, 0.55, z], [1.3, 0.6, z], [1.7, 0.8, z]], 0.04, 0.04), wood);
    for (const [x, z] of [[-0.5, 0.58], [0.5, 0.58], [-0.5, -0.58], [0.5, -0.58]]) {
      mesh(rig, new THREE.TorusGeometry(0.3, 0.055, 8, 28), dark, x, 0.34, z);
      for (let i = 0; i < 3; i++) mesh(rig, new THREE.CylinderGeometry(0.025, 0.025, 0.58, 6), wood, x, 0.34, z).rotation.z = (i * Math.PI) / 3;
      mesh(rig, new THREE.SphereGeometry(0.07, 10, 8), tin, x, 0.34, z);
    }
    this.crates = [];
    for (let i = 0; i < 6; i++) {
      const g = group(rig, -0.53 + (i % 3) * 0.53, i < 3 ? 0.83 : 1.27, i < 3 ? 0 : -0.02);
      mesh(g, roundBox(0.48, 0.3, 0.72, 0.03, 4), wood);
      for (const y of [-0.08, 0.08]) mesh(g, roundBox(0.5, 0.05, 0.74, 0.02, 3), dark, 0, y);
      for (const [x, z] of [[-0.12, 0.18], [0.12, 0.18], [-0.12, -0.18], [0.12, -0.18]]) {
        mesh(g, new THREE.CapsuleGeometry(0.08, 0.16, 4, 12), milk, x, 0.15, z);
        mesh(g, new THREE.CylinderGeometry(0.05, 0.05, 0.05, 12), tin, x, 0.32, z);
      }
      this.crates.push(g);
    }
    this.done();
  }
  /** frac: how full it is, 0 to 1. */
  stock(frac) {
    this.crates.forEach((g, i) => { g.visible = i < Math.ceil(frac * 6); });
  }
  animate() {}
}
