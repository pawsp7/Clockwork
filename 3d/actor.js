import * as THREE from 'three';

/** Everyone on the battlefield, hero or creature: where they stand, how they dash, flinch, fall and vanish. */

export const lerp = (a, b, p) => a + (b - a) * p;
export const clamp01 = (x) => Math.max(0, Math.min(1, x));

/** Read a value off a list of [time, value] keys, easing between them. */
export function keys(t, ...ks) {
  if (t <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) {
    const [t1, v1] = ks[i];
    if (t < t1) {
      const [t0, v0] = ks[i - 1];
      const p = (t - t0) / (t1 - t0);
      return v0 + (v1 - v0) * p * p * (3 - 2 * p);
    }
  }
  return ks[ks.length - 1][1];
}

/** A leap: nothing outside [a, b], an arc of the given height inside. */
export const arc = (t, a, b, h) => (t <= a || t >= b ? 0 : Math.sin(((t - a) / (b - a)) * Math.PI) * h);

export class Actor {
  /** facing: +1 looks right (the party), -1 looks left (the enemy). */
  constructor(stage, { facing = 1, yaw = 0.72, height = 3 } = {}) {
    this.stage = stage;
    this.facing = facing;
    this.yaw = yaw * facing;
    this.height = height;
    this.root = new THREE.Group(); // where they are and which way they look
    this.body = new THREE.Group(); // leaning, squashing, falling over
    this.root.add(this.body);
    this.root.rotation.y = this.yaw;
    this.home = new THREE.Vector3();
    this.at = new THREE.Vector3();
    this.fallen = 0;
    this.down = false;
    this.guarding = false;
    this.braced = 0;
    this.size = 1;
    this.alpha = 1;
    this.hurtT = 9;
    this.rate = 1;
    this.action = null;
    this.materials = [];
    this.clock = Math.random() * 10;
    stage.scene.add(this.root);
  }

  /** Call once the materials exist: remembers their colours so blows can flash and knock-outs can dim them. */
  own(materials) {
    this.materials = materials.filter((m) => m.emissive).map((m) => ({ m, e: m.emissive.clone(), i: m.emissiveIntensity, c: m.color.clone() }));
  }

  place(v, instant) {
    this.home.copy(v);
    if (instant) this.at.copy(v);
  }

  /** The middle of the body, in the world. */
  chest(out = new THREE.Vector3()) {
    return out.copy(this.root.position).setY(this.root.position.y + this.height * 0.45);
  }

  /** Perform `pose(t, p)` every frame for `dur` seconds; p collects where the body should be. */
  perform(dur, pose, extra = {}) {
    if (this.action) this.at.copy(this.root.position).setY(0); // cut short: carry on from here
    this.action = { t: 0, dur, pose, ...extra };
  }

  /** A spot just in front of another actor, for someone coming from this side. */
  reach(target, gap) {
    const v = target.root ? target.at.clone() : target.clone();
    v.x -= this.facing * (gap + (target.girth || 0.8));
    v.z += 0.35;
    return v;
  }

  hurt(strong) {
    this.hurtT = 0;
    this.hurtBy = strong ? 1.5 : 1;
  }

  fall() {
    this.down = true;
    this.guarding = false;
  }

  revive() {
    this.down = false;
  }

  appear() {
    this.size = 0.01;
    this.growing = true;
  }

  /** Shrink away for good. The battle screen removes the actor when `gone` turns true. */
  vanish() {
    this.leaving = 0.001;
  }

  update(dt) {
    this.clock += dt;
    this.at.lerp(this.home, 1 - Math.exp(-dt * 7));
    const p = { go: 0, goal: null, hop: 0, yaw: null, turn: 0, lean: 0, tilt: 0, squash: 0, back: 0 };
    const a = this.action;
    if (a) {
      a.t += dt * this.rate;
      if (a.t >= a.dur) this.action = null;
      else a.pose(a.t, p);
    }
    this.hurtT += dt;
    const h = this.hurtT < 0.45 ? (1 - this.hurtT / 0.45) ** 2 * this.hurtBy : 0;
    if (h) {
      p.back += h * 0.45;
      p.lean -= h * 0.32;
      p.tilt += Math.sin(this.hurtT * 60) * 0.05 * h;
    }
    this.braced = lerp(this.braced, this.guarding ? 1 : 0, 1 - Math.exp(-dt * 10));
    this.fallen = this.down ? Math.min(1, this.fallen + dt * 2) : Math.max(0, this.fallen - dt * 2.5);
    if (this.growing) {
      this.size = Math.min(1, this.size + dt * 3);
      if (this.size === 1) this.growing = false;
    }
    if (this.leaving) {
      this.leaving = Math.min(1, this.leaving + dt * 2);
      this.size = Math.max(0.001, 1 - this.leaving ** 2);
      if (this.leaving === 1) this.gone = true;
    }

    this.pose = p;
    this.animate?.(dt, p);

    const pos = this.root.position.copy(this.at);
    if (p.goal) {
      pos.lerp(p.goal, p.go);
      pos.z += clamp01(p.go) * (1 - clamp01(p.go)) * 5; // run past in front of the others, not through them
    }
    pos.x -= this.facing * p.back;
    pos.y += p.hop;
    this.root.rotation.y = (p.yaw === null ? this.yaw : p.yaw) + p.turn;

    const f = 1 - Math.cos((this.fallen * Math.PI) / 2);
    this.layDown(f, p);
    const s = this.size;
    this.body.scale.set(s * (1 + p.squash * 0.5), s * (1 - p.squash), s * (1 + p.squash * 0.5));

    // flash on a hit, dim when out cold
    const flash = this.hurtT < 0.22 ? 1 - this.hurtT / 0.22 : 0;
    if (flash || this._lit || f !== this._f) {
      for (const { m, e, i, c } of this.materials) {
        if (flash) {
          m.emissive.copy(e).multiplyScalar(i).lerp(HIT, flash * 0.75);
          m.emissiveIntensity = 1;
        } else {
          m.emissive.copy(e);
          m.emissiveIntensity = i * (1 - f * 0.8);
        }
        m.color.copy(c).multiplyScalar(1 - f * 0.5);
      }
      this._lit = flash > 0;
      this._f = f;
    }
  }

  layDown(f, p) {
    this.body.rotation.set(p.lean, 0, p.tilt);
    this.body.position.y = 0;
    if (f) {
      this.body.rotation.x -= f * 1.42;
      this.body.position.y = f * (this.thick || 0.6);
    }
  }

  dispose() {
    this.stage.scene.remove(this.root);
  }
}

const HIT = new THREE.Color('#ff5a48');
