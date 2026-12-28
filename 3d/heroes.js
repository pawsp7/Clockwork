import * as THREE from 'three';
import { Actor, keys, arc, lerp, clamp01 } from './actor.js';
import { loadFigure } from './cast.js';
import { ELEMENT, GLOW } from './stage.js';

/**
 * The party. Idles, guards and victory poses are the figurines' own animations; the blows are posed
 * here, on the same skeletons, because the gallery never needed anyone to hit anything.
 *
 * Every bone of these rigs is a direct child of the figure (none are nested), so turning a limb
 * means turning a list of bones about a shared joint.
 */

const HAIR = ['hairB', 'hairL', 'hairR', 'hair2B', 'hair2L', 'hair2R'];
const HAND_R = ['itemR', 'clockh', 'clockm'];
const ARM_R = ['armR', 'foreR', ...HAND_R];
const ARM_L = ['armL', 'foreL', 'itemL', 'glass', 'rose', 'flame'];
const UPPER = ['spine', 'head', ...HAIR, ...ARM_R, ...ARM_L];
const X = new THREE.Vector3(1, 0, 0);
const Y = new THREE.Vector3(0, 1, 0);

/** clip = which animation; at = where in it the face or the pose is taken from. */
const ALICE = {
  // before the Caldera
  alice: { idle: ['idle'], guard: ['peek', 0.02], fierce: ['swing', 1.5], hurt: ['shiver', 1.35], item: ['ponder', 0.4, 3.6], win: ['twirl', 0.3, 3.7], study: ['peek', 1.6, 3.4], glimpse: ['idle', 0.5, 2.7] },
  alice_short: { idle: ['idle'], guard: ['startle', 0.02], fierce: ['startle', 1.5], hurt: ['startle', 3.15], item: ['startle', 0.4, 3.2], win: ['idle', 2.6, 4.8], study: ['startle', 0.4, 3.2], glimpse: ['idle', 0.4, 2.8] },
  alice_patch: { idle: ['idle'], guard: ['stand', 0.02], fierce: ['stand', 1.5], hurt: ['idle', 1.05], item: ['stand', 0.4, 3.6], win: ['stand', 0.4, 4.6], study: ['stand', 0.4, 3.6], glimpse: ['stand', 0.6, 3.4] },
};
const LOOKS = {
  ...ALICE,
  mitzi: { idle: ['idle'], guard: ['lift', 1.02], fierce: ['lift', 1.0], hurt: ['spin', 1.8], item: ['kiss', 0.9, 3.3], win: ['dance'], study: ['wink', 0.4, 2.6] },
  victoria: { idle: ['idle'], guard: ['guard', 1.4], fierce: ['challenge', 1.7], hurt: ['salute', 2.25], item: ['rose', 0.5, 3.4], win: ['hair_toss', 0.2, 3.5], study: ['challenge', 0.4, 3] },
  // she keeps her eyes shut and sings; her idle in the gallery gives too much away for the Ruins
  hestia: { idle: ['hymn'], guard: ['bless', 2.5], fierce: ['bless', 2.5], hurt: ['bless', 1.0], item: ['bless', 0.6, 4.4], win: ['offer', 0.6, 4.4], study: ['offer', 0.6, 3.6] },
};

/** Which figurine a hero is, at this point in the story. */
export function figureOf(id, flags) {
  if (id !== 'alice') return id;
  return flags.eyepatch ? 'alice_patch' : flags.shortHair ? 'alice_short' : 'alice';
}

export const loadHero = (figure) => loadFigure(figure, [...new Set(Object.values(LOOKS[figure]).map((l) => l[0]))]);

// ─── what the watch unfolds into ───────────────────────────────────────────

function watchWeapon(form) {
  const g = new THREE.Group();
  const gold = new THREE.MeshStandardMaterial({ color: '#e0b050', roughness: 0.25, metalness: 0.85, emissive: '#ffd070', emissiveIntensity: 0.25 });
  const pale = new THREE.MeshStandardMaterial({ color: '#fff6e0', roughness: 0.3, emissive: '#fff0c8', emissiveIntensity: 0.35 });
  const add = (geo, m, y = 0) => {
    const o = new THREE.Mesh(geo, m);
    o.position.y = y;
    o.castShadow = true;
    g.add(o);
    return o;
  };
  add(new THREE.CapsuleGeometry(0.05, 0.3, 4, 10), gold, -0.06);
  if (form === 'sword') {
    // a minute hand, sharpened
    const s = new THREE.Shape();
    s.moveTo(-0.07, 0).lineTo(-0.15, 0.55).lineTo(-0.06, 0.75).lineTo(-0.09, 1.55).lineTo(0, 1.95).lineTo(0.09, 1.55).lineTo(0.06, 0.75).lineTo(0.15, 0.55).lineTo(0.07, 0);
    const blade = add(new THREE.ExtrudeGeometry(s, { depth: 0.03, bevelEnabled: true, bevelSize: 0.025, bevelThickness: 0.025, bevelSegments: 2 }), pale, 0.3);
    blade.rotation.y = Math.PI / 2;
    blade.position.x = -0.015;
  }
  if (form !== 'whip') {
    const y = form === 'wand' ? 0.95 : 0.24;
    if (form === 'wand') add(new THREE.CylinderGeometry(0.035, 0.05, 0.9, 10), gold, 0.45);
    add(new THREE.TorusGeometry(0.2, 0.045, 10, 32), gold, y).rotation.y = Math.PI / 2;
    add(new THREE.CylinderGeometry(0.19, 0.19, 0.05, 32), pale, y).rotation.z = Math.PI / 2;
    if (form === 'wand') add(new THREE.OctahedronGeometry(0.13), pale, y + 0.36);
  }
  g.userData.glow = [gold, pale];
  g.userData.size = form === 'wand' ? 1.4 : 1;
  g.userData.tip = form === 'sword' ? 2.2 : form === 'wand' ? 1.8 : 0.3;
  return g;
}

/** The whip's lash: a run of gold links, placed along a curve every frame. */
class Lash {
  constructor(stage) {
    this.n = 34;
    this.mesh = new THREE.InstancedMesh(new THREE.TorusGeometry(0.075, 0.026, 6, 12), new THREE.MeshStandardMaterial({ color: '#e8b850', metalness: 0.8, roughness: 0.3, emissive: '#ffcf60', emissiveIntensity: 0.5 }), this.n);
    this.mesh.frustumCulled = false;
    this.mesh.castShadow = true;
    this.mesh.visible = false;
    this.d = new THREE.Object3D();
    stage.scene.add(this.mesh);
  }
  lay(from, to, out, t) {
    this.mesh.visible = out > 0.02;
    const { d } = this;
    for (let i = 0; i < this.n; i++) {
      const p = (i / (this.n - 1)) * out;
      d.position.lerpVectors(from, to, p);
      d.position.y += Math.sin(p * Math.PI) * 1.1 * (1.2 - out) + Math.sin(p * 13 - t * 26) * 0.16 * (1 - p * 0.5) * (1.3 - out);
      d.rotation.set(0, i % 2 ? 0 : Math.PI / 2, Math.PI / 2);
      d.updateMatrix();
      this.mesh.setMatrixAt(i, d.matrix);
    }
    this.mesh.instanceMatrix.needsUpdate = true;
  }
}

/** A ribbon of light behind a swinging weapon, smoothed so that a slow machine still draws a curve. */
class Trail {
  constructor(stage) {
    this.n = 40;
    this.pts = [];
    const g = (this.geo = new THREE.BufferGeometry());
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(this.n * 6), 3));
    g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(this.n * 6), 3));
    const ix = [];
    for (let i = 0; i < this.n - 1; i++) ix.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2);
    g.setIndex(ix);
    this.mesh = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ ...GLOW, vertexColors: true, side: THREE.DoubleSide }));
    this.mesh.frustumCulled = false;
    this.mesh.visible = false;
    stage.scene.add(this.mesh);
  }
  update(tip, base, on, color, dt) {
    for (const p of this.pts) p.age += dt;
    this.pts = this.pts.filter((p) => p.age < 0.16);
    if (on) this.pts.unshift({ tip: tip.clone(), base: base.clone(), age: 0 });
    this.mesh.visible = this.pts.length > 1;
    if (!this.mesh.visible) return;
    const tips = new THREE.CatmullRomCurve3(this.pts.map((p) => p.tip));
    const bases = new THREE.CatmullRomCurve3(this.pts.map((p) => p.base));
    const pos = this.geo.attributes.position;
    const col = this.geo.attributes.color;
    const a = new THREE.Vector3();
    for (let i = 0; i < this.n; i++) {
      const u = i / (this.n - 1);
      const at = u * (this.pts.length - 1);
      const age = lerp(this.pts[Math.floor(at)].age, this.pts[Math.ceil(at)].age, at % 1);
      const k = (1 - u) ** 1.5 * (1 - age / 0.16) * 0.75;
      tips.getPoint(u, a);
      pos.setXYZ(2 * i, a.x, a.y, a.z);
      bases.getPoint(u, a);
      pos.setXYZ(2 * i + 1, a.x, a.y, a.z);
      col.setXYZ(2 * i, color.r * k, color.g * k, color.b * k);
      col.setXYZ(2 * i + 1, 0, 0, 0);
    }
    pos.needsUpdate = col.needsUpdate = true;
  }
}

const q = new THREE.Quaternion();
const q2 = new THREE.Quaternion();
const v = new THREE.Vector3();
const dir = new THREE.Vector3();

export class Hero extends Actor {
  constructor(stage, figure, fig) {
    super(stage, { facing: 1, yaw: 0.72, height: 3.3 });
    this.figure = figure;
    this.fig = fig;
    this.look = LOOKS[figure];
    this.thick = 0.62;
    this.girth = 0.7;
    this.body.add(fig.scene);
    this.own(fig.materials);
    this.bones = {};
    fig.scene.traverse((o) => { if (o.isBone) this.bones[o.name] = o; });
    this.rest = Object.values(this.bones).map((b) => ({ b, p: b.position.clone(), q: b.quaternion.clone(), s: b.scale.clone() }));
    this.isAlice = figure.startsWith('alice');
    this.trail = new Trail(stage);
    this.trailColor = new THREE.Color('#ffe0a0');
    this.sway = 0;
    this.swayV = 0;
    this.lastX = 0;
    fig.mixer.stopAllAction();
    this.act = null;
    this.idle(true);
  }

  // ─── the figurine's own animations ───────────────────────────────────────

  clip(name, { from = 0, to = null, fade = 0.2, hold = false } = {}) {
    const a = this.fig.clips[name];
    if (!a) return;
    a.reset();
    a.time = from;
    a.paused = hold;
    a.play();
    if (this.act && this.act !== a) {
      if (fade) a.crossFadeFrom(this.act, fade, false);
      else this.act.stop();
    }
    this.act = a;
    this.clipName = name;
    this.until = to;
  }

  idle(instant) {
    const [name] = this.look.idle;
    const T = this.fig.clips[name].getClip().duration;
    this.clip(name, { from: instant ? Math.random() * T : 0, fade: instant ? 0 : 0.3 });
    this.resting = true;
  }

  emote(kind) {
    const [name, from = 0, to = null] = this.look[kind] || this.look.idle;
    this.clip(name, { from, to });
    this.resting = false;
  }

  /** Give someone the face they have at a certain moment of a certain animation. */
  faceAt([name, t]) {
    let f = null;
    for (const [at, file] of this.fig.meta.moves[name].faces) if (f === null || at <= t + 1e-3) f = file;
    return f;
  }

  // ─── what the battle asks for ────────────────────────────────────────────

  guard() {
    this.guarding = true;
    const [name, at] = this.look.guard;
    this.clip(name, { from: at, hold: true, fade: 0.15 });
    this.resting = false;
  }

  ease() {
    this.cheering = false;
    if (this.guarding || !this.resting) this.idle();
    this.guarding = false;
  }

  cheer() {
    if (this.down) return;
    this.guarding = false;
    this.emote('win');
    this.cheering = true;
  }

  /** How long after the start of a blow it lands, in seconds. */
  static hit(figure, type) {
    if (figure === 'mitzi') return 0.52;
    if (figure.startsWith('alice') && type === 'piercing') return 0.5;
    return 0.42;
  }

  /** opts: { type, element } */
  strike(target, { type, element }) {
    this.type = type;
    this.trailColor.set(ELEMENT[element] || (this.figure === 'hestia' ? '#fff0b8' : this.figure === 'victoria' ? '#ff6a7a' : this.figure === 'mitzi' ? '#c8a0ff' : '#ffe0a0'));
    this.element = element;
    this.clip(this.look.fierce[0], { from: this.look.fierce[1], hold: true, fade: 0.1 });
    this.resting = false;
    const done = { end: () => this.guarding || this.idle() };
    if (this.figure === 'mitzi') this.slam(target, done);
    else if (this.figure === 'victoria') this.thrust(target, done);
    else if (this.figure === 'hestia') (type === 'piercing' ? this.thrust(target, done) : this.swing(target, done));
    else {
      const form = { slashing: 'sword', blunt: 'whip', piercing: 'wand' }[type] || 'sword';
      this.arm(form);
      if (form === 'sword') this.swing(target, done);
      else if (form === 'whip') this.crack(target, done);
      else this.cast(target, done);
    }
  }

  arm(form) {
    this.weapons ||= {};
    if (!this.weapons[form]) {
      this.weapons[form] = watchWeapon(form);
      this.fig.scene.add(this.weapons[form]);
    }
    if (form === 'whip') this.lash ||= new Lash(this.stage);
    for (const [k, w] of Object.entries(this.weapons)) w.visible = k === form;
    this.weapon = this.weapons[form];
    const c = ELEMENT[this.element];
    this.weapon.userData.glow.forEach((m, i) => {
      m.emissive.set(c || (i ? '#fff0c8' : '#ffd070'));
      m.emissiveIntensity = c ? 0.9 : 0.35;
    });
  }

  /** Sword or crosier: in, over the head, down, and back. */
  swing(target, x) {
    const goal = this.reach(target, 1.25);
    this.perform(1, (t, p) => {
      p.goal = goal;
      p.go = keys(t, [0, 0], [0.26, 1], [0.6, 1], [0.94, 0]);
      p.hop = arc(t, 0.02, 0.4, 1.05) + arc(t, 0.6, 0.94, 0.4);
      p.yaw = lerp(this.yaw, 1.22, keys(t, [0, 0], [0.16, 1], [0.7, 1], [0.95, 0]));
      p.lean = keys(t, [0, 0], [0.1, 0.2], [0.26, -0.28], [0.34, -0.3], [0.43, 0.42], [0.6, 0.36], [0.9, 0]);
      p.hold = keys(t, [0, 0], [0.12, 1], [0.74, 1], [0.97, 0]);
      p.aim = keys(t, [0, 10], [0.24, -48], [0.33, -56], [0.43, 112], [0.6, 122], [0.9, 20]);
      p.raise = keys(t, [0, 20], [0.24, 175], [0.33, 180], [0.43, 78], [0.6, 62], [0.9, 10]);
      p.trail = t > 0.3 && t < 0.5;
    }, x);
  }

  /** The hammer goes up slowly and comes down all at once. */
  slam(target, x) {
    const goal = this.reach(target, 1.15);
    this.perform(1.2, (t, p) => {
      p.goal = goal;
      p.go = keys(t, [0, 0], [0.16, 0.08], [0.42, 1], [0.78, 1], [1.14, 0]);
      p.hop = arc(t, 0.12, 0.54, 1.5) + arc(t, 0.8, 1.12, 0.35);
      p.yaw = lerp(this.yaw, 1.22, keys(t, [0, 0], [0.2, 1], [0.86, 1], [1.15, 0]));
      p.lean = keys(t, [0, 0], [0.14, 0.18], [0.4, -0.4], [0.46, -0.4], [0.53, 0.5], [0.76, 0.42], [1.1, 0]);
      p.hold = keys(t, [0, 0], [0.14, 1], [0.95, 1], [1.18, 0]);
      p.aim = keys(t, [0, 150], [0.14, 150], [0.36, -40], [0.45, -60], [0.53, 118], [0.76, 122], [1.1, 160]);
      p.raise = keys(t, [0, 10], [0.36, 172], [0.45, 180], [0.53, 74], [0.76, 60], [1.1, 0]);
      p.both = 1;
      p.squash = arc(t, 0.52, 0.7, 0.1);
      p.trail = t > 0.42 && t < 0.6;
      if (t > 0.53 && !x.thud) {
        x.thud = true;
        const at = target.root ? target.at : target;
        this.stage.ripple(at, this.trailColor, 2.8);
      }
    }, x);
  }

  /** Spear first, no wasted movement. */
  thrust(target, x) {
    const goal = this.reach(target, 1.9);
    this.perform(1, (t, p) => {
      p.goal = goal;
      p.go = keys(t, [0, 0], [0.12, -0.06], [0.4, 1], [0.58, 1], [0.92, 0]);
      p.hop = arc(t, 0.6, 0.9, 0.45) + arc(t, 0.14, 0.36, 0.2);
      p.yaw = lerp(this.yaw, 1.2, keys(t, [0, 0], [0.12, 1], [0.7, 1], [0.95, 0]));
      p.lean = keys(t, [0, 0], [0.12, -0.12], [0.42, 0.34], [0.58, 0.3], [0.9, 0]);
      p.hold = keys(t, [0, 0], [0.1, 1], [0.72, 1], [0.97, 0]);
      p.aim = keys(t, [0, 60], [0.12, 92], [0.42, 68], [0.6, 70], [0.9, 30]);
      p.twist = keys(t, [0, 0], [0.14, -0.3], [0.32, -0.3], [0.42, 0.05]);
      p.raise = keys(t, [0, 20], [0.14, 30], [0.32, 40], [0.42, 92], [0.58, 88], [0.9, 10]);
      p.push = keys(t, [0.12, -0.5], [0.34, -0.55], [0.42, 0.75], [0.58, 0.6], [0.8, 0]);
      p.trail = t > 0.32 && t < 0.5;
    }, x);
  }

  /** The watch chain, let all the way out. */
  crack(target, x) {
    const goal = this.reach(target, 2.7);
    goal.z += 0.5;
    this.perform(1, (t, p) => {
      p.goal = goal;
      p.go = keys(t, [0, 0], [0.24, 1], [0.6, 1], [0.92, 0]);
      p.hop = arc(t, 0.02, 0.24, 0.35) + arc(t, 0.62, 0.92, 0.3);
      p.yaw = lerp(this.yaw, 1.22, keys(t, [0, 0], [0.16, 1], [0.7, 1], [0.95, 0]));
      p.turn = keys(t, [0.1, 0], [0.28, 0.5], [0.42, -0.35], [0.7, 0]);
      p.lean = keys(t, [0, 0], [0.26, -0.22], [0.42, 0.3], [0.6, 0.2], [0.9, 0]);
      p.hold = keys(t, [0, 0], [0.12, 1], [0.74, 1], [0.97, 0]);
      p.aim = keys(t, [0, 0], [0.26, -50], [0.42, 80], [0.6, 90], [0.9, 20]);
      p.raise = keys(t, [0, 20], [0.26, 170], [0.42, 92], [0.6, 80], [0.9, 10]);
      p.lash = keys(t, [0.24, 0.02], [0.42, 1], [0.52, 1], [0.76, 0]);
      p.lashTo = target;
    }, x);
  }

  /** She does not even have to walk over there. */
  cast(target, x) {
    this.perform(1.05, (t, p) => {
      p.yaw = lerp(this.yaw, 1.2, keys(t, [0, 0], [0.16, 1], [0.7, 1], [0.95, 0]));
      p.hop = arc(t, 0.04, 0.6, 0.3);
      p.lean = keys(t, [0, 0], [0.24, -0.2], [0.34, 0.2], [0.6, 0.12], [0.9, 0]);
      p.hold = keys(t, [0, 0], [0.12, 1], [0.76, 1], [1, 0]);
      p.aim = keys(t, [0, 0], [0.22, -30], [0.33, 82], [0.6, 76], [0.9, 10]);
      p.raise = keys(t, [0, 20], [0.22, 165], [0.33, 96], [0.6, 90], [0.9, 10]);
      if (t > 0.31 && !x.shot) {
        x.shot = true;
        const from = this.tip.clone();
        const to = target.chest ? target.chest() : target;
        this.stage.bolt(from, to, ELEMENT[this.element] || '#ffe6a8', 0.19 / this.rate);
      }
    }, x);
  }

  /** Victoria, between her sister and whatever is coming. */
  dashTo(spot, dur = 0.9) {
    this.perform(dur, (t, p) => {
      p.goal = spot;
      p.go = keys(t, [0, 0], [0.2, 1], [dur - 0.3, 1], [dur, 0]);
      p.hop = arc(t, 0, 0.2, 0.4) + arc(t, dur - 0.3, dur, 0.3);
      p.lean = arc(t, 0, 0.25, 0.3);
    });
    if (!this.guarding) {
      const [name, at] = this.look.guard;
      this.clip(name, { from: at, hold: true, fade: 0.1 });
      this.resting = false;
      this.action.end = () => this.guarding || this.idle();
    }
  }

  // ─── every frame ─────────────────────────────────────────────────────────

  /** Turn a set of bones together about a joint. */
  turn(names, pivot, axis, angle) {
    if (!angle) return;
    q.setFromAxisAngle(axis, angle);
    for (const n of names) {
      const b = this.bones[n];
      if (!b) continue;
      b.position.sub(pivot).applyQuaternion(q).add(pivot);
      b.quaternion.premultiply(q);
    }
  }

  animate(dt, p) {
    const { bones: B, fig } = this;
    if (!this.action && this._acting) this._acting.end?.();
    this._acting = this.action;

    // the mixer only writes what changed, so undo last frame's posing first
    for (const r of this.rest) {
      r.b.position.copy(r.p);
      r.b.quaternion.copy(r.q);
      r.b.scale.copy(r.s);
    }
    fig.mixer.update(this.down ? dt * 0.35 : dt);
    for (const r of this.rest) {
      r.p.copy(r.b.position);
      r.q.copy(r.b.quaternion);
      r.s.copy(r.b.scale);
    }
    if (this.until !== null && this.act && this.act.time >= this.until) {
      if (this.cheering) this.emote('win');
      else this.idle();
    }

    this.showFace();

    // bracing: a low, forward stance (Victoria's guard is already one)
    const brace = this.braced * (this.figure === 'victoria' ? 0.3 : 1);
    if (brace > 0.01) {
      p.lean += brace * 0.1;
      p.squash += brace * 0.05;
      this.turn(ARM_L, v.copy(B.armL.position), X, -brace * 1.2);
    }

    const hold = p.hold || 0;
    const reach = THREE.MathUtils.degToRad(p.raise || 0) * hold;
    if (hold) {
      this.turn(ARM_R, v.copy(B.armR.position), X, -reach);
      if (p.both) this.turn(ARM_L, v.copy(B.armL.position), X, -reach);
      this.turn(UPPER, v.copy(B.spine.position), Y, (p.twist ?? keys(p.aim, [-60, -0.25], [110, 0.12])) * hold);
    }

    // the weapon: `aim` is the angle from straight up, tipping forward
    const hand = this.hand(p);
    const aim = THREE.MathUtils.degToRad(p.aim || 0);
    dir.set(0, Math.cos(aim), Math.sin(aim));
    const prop = B.prop;
    let tipAt = 0;
    if (hold && prop) {
      const hammer = this.figure === 'mitzi';
      // the hammer's bone sits in its head with the handle above; spear and crosier are held from the butt end
      const grip = hammer ? 1.2 : this.figure === 'hestia' ? -1.15 : -1.25;
      const at = v.copy(hand).addScaledVector(dir, grip + (p.push || 0));
      q2.setFromUnitVectors(Y, hammer ? dir.clone().negate() : dir);
      prop.position.lerp(at, hold);
      prop.quaternion.slerp(q2, hold);
      tipAt = hammer ? 1.45 : 2.2 + (p.push || 0);
    } else if (this.weapon) {
      const w = this.weapon;
      w.visible = hold > 0.05;
      w.position.copy(hand);
      w.quaternion.setFromUnitVectors(Y, dir);
      w.scale.setScalar(Math.max(0.01, hold * (w.userData.size || 1)));
      tipAt = w.userData.tip;
      // the watch itself has become the weapon
      for (const n of HAND_R) B[n]?.scale.multiplyScalar(Math.max(0.001, 1 - hold * 1.4));
    }

    // hair and skirt trail behind whatever the body just did
    const x = this.root.position.x;
    const vel = clamp01(Math.abs(x - this.lastX) / Math.max(dt, 0.004) / 22) * Math.sign(x - this.lastX);
    this.lastX = x;
    this.swayV += ((vel - this.sway) * 160 - this.swayV * 13) * Math.min(dt, 0.033);
    this.sway += this.swayV * Math.min(dt, 0.033);
    if (Math.abs(this.sway) > 0.004 && B.hairB) {
      const s = THREE.MathUtils.clamp(this.sway, -1, 1) * 0.55;
      for (const k of ['B', 'L', 'R']) {
        this.turn([`hair${k}`, `hair2${k}`], v.copy(B[`hair${k}`].position), X, s);
        this.turn([`hair2${k}`], v.copy(B[`hair2${k}`].position), X, s * 0.8);
      }
      this.turn(['skirt'], v.copy(B.skirt.position), X, s * 0.3);
    }

    // where the weapon's point is in the world: for the trail, the lash and the bolt
    fig.scene.updateWorldMatrix(true, false);
    const local = v.copy(hand).addScaledVector(dir, tipAt);
    this.tip = local.clone().applyMatrix4(fig.scene.matrixWorld);
    const base = hand.addScaledVector(dir, tipAt * 0.45).applyMatrix4(fig.scene.matrixWorld);
    this.trail.update(this.tip, base, !!p.trail, this.trailColor, dt);
    if (this.lash) {
      const to = p.lashTo ? (p.lashTo.chest ? p.lashTo.chest() : p.lashTo) : this.tip;
      if (p.lash) this.lash.lay(this.tip, to, p.lash, this.clock);
      else this.lash.mesh.visible = false;
    }
  }

  hand() {
    const b = this.bones.itemR && this.isAlice ? this.bones.itemR : null;
    if (b) return b.position.clone();
    // the end of the forearm
    const f = this.bones.foreR;
    return new THREE.Vector3(0, 0.3, 0).applyQuaternion(f.quaternion).add(f.position);
  }

  showFace() {
    const { fig, look } = this;
    if (!fig.head) return;
    let f;
    if (this.down || this.hurtT < 0.55) f = this.faceAt(look.hurt);
    else if (this.action?.end) f = this.faceAt(look.fierce);
    else f = this.faceAt([this.clipName, this.act.time % this.act.getClip().duration]);
    if (fig.faces[f] && fig.head.map !== fig.faces[f]) fig.head.map = fig.faces[f];
    fig.head.userData.glow.value = 0;
  }

  dispose() {
    super.dispose();
    for (const o of [this.trail.mesh, this.lash?.mesh]) if (o) this.stage.drop(o);
    for (const w of Object.values(this.weapons || {})) w.removeFromParent();
    // the figurine is kept for the next battle: hand it back the way it was
    for (const { m, e, i, c } of this.materials) {
      m.emissive.copy(e);
      m.emissiveIntensity = i;
      m.color.copy(c);
    }
    for (const r of this.rest) {
      r.b.position.copy(r.p);
      r.b.quaternion.copy(r.q);
      r.b.scale.copy(r.s);
    }
    this.fig.mixer.stopAllAction();
    this.fig.scene.removeFromParent();
  }
}

// ─── the White Ox ──────────────────────────────────────────────────────────

const OX_MOVES = ['idle', 'toll', 'shelter', 'listen'];
export const loadOx = () => loadFigure('white_ox', OX_MOVES);

/** The last battle. Its bell, its sheltering wings and its listening are the figurine's own animations. */
export class Ox extends Actor {
  constructor(stage, fig) {
    super(stage, { facing: -1, yaw: 0.62, height: 5 });
    this.fig = fig;
    this.girth = 2.3;
    fig.scene.scale.setScalar(1.22);
    this.body.add(fig.scene);
    this.own(fig.materials);
    if (fig.head) fig.head.map = Object.values(fig.faces)[0];
    fig.mixer.stopAllAction();
    this.act = null;
    this.clip('idle');
  }
  clip(name, { from = 0, to = null, speed = 1 } = {}) {
    const a = this.fig.clips[name];
    a.reset();
    a.time = from;
    a.timeScale = speed;
    a.play();
    if (this.act && this.act !== a) a.crossFadeFrom(this.act, 0.35, false);
    this.act = a;
    this.until = to;
  }
  static hit = 0.5;
  strike(target) {
    const goal = this.at.clone().lerp(this.reach(target, 1), 0.45);
    this.clip('toll', { from: 0.25, to: 1.6, speed: 1.3 });
    this.perform(1.25, (t, p) => {
      p.goal = goal;
      p.go = keys(t, [0, 0], [0.24, -0.1], [0.5, 1], [0.72, 0.95], [1.2, 0]);
      p.yaw = lerp(this.yaw, -1.25, keys(t, [0, 0], [0.24, 1], [0.8, 1], [1.2, 0]));
      p.lean = keys(t, [0, 0], [0.24, -0.16], [0.5, 0.2], [0.75, 0.12], [1.2, 0]);
      p.hop = arc(t, 0.24, 0.5, 0.5);
    });
  }
  sweep() {
    this.clip('shelter', { from: 0.9, to: 4.6, speed: 2.6 });
    this.perform(1.2, (t, p) => {
      p.lean = keys(t, [0, 0], [0.3, -0.22], [0.5, 0.16], [1.1, 0]);
      p.hop = arc(t, 0.1, 0.5, 0.7);
    });
  }
  guard() {
    this.guarding = true;
    this.clip('shelter', { from: 0.9, to: 4.4, speed: 0.8 });
  }
  toll(at) {
    this.clip('toll', { from: 0.2, to: 4 });
    this.stage.pillar(this.at, '#ffe9b0', 2.4, 1.1);
    for (const v of at) this.stage.pillar(v, '#ffe9b0', 0.8, 0.9);
  }
  summon() { this.clip('listen', { from: 0.4, to: 4.5, speed: 1.4 }); }
  ponder() { this.clip('listen', { from: 0.4, to: 4.5 }); }
  ease() { this.guarding = false; }
  animate(dt) {
    this.fig.mixer.update(dt);
    if (this.until !== null && this.act.time >= this.until) this.clip('idle');
  }
  dispose() {
    super.dispose();
    for (const { m, e, i, c } of this.materials) {
      m.emissive.copy(e);
      m.emissiveIntensity = i;
      m.color.copy(c);
    }
    this.fig.mixer.stopAllAction();
    this.fig.scene.removeFromParent();
  }
}

