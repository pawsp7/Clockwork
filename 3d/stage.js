import * as THREE from 'three';
import { RoomEnvironment } from '../gallery/lib/RoomEnvironment.js';

/**
 * The 3D battlefield: a transparent WebGL layer between the painted backdrop and the interface.
 * Its camera is set so that a pixel of the 960×540 stage and a spot on the ground convert into
 * each other, which lets the battle screen keep thinking in stage pixels.
 */

export const SW = 960;
export const SH = 540;
/** Pixels per world unit, for something standing in the middle of the field. A figurine is about 3.3 units tall. */
export const PX = 49;

const FOV = 24;
const DEPRESSION = 10; // how steeply the camera looks down at the feet, in degrees
const FOOT_LINE = 345;

/** Light for each battlefield: key and rim colours, how much light bounces around, and how strong the key is. */
const MOOD = {
  outskirts: { key: '#ffe9d0', rim: '#c8b8ff', sky: '#6a6480', env: 0.5, power: 2.1 },
  woods: { key: '#eaf2d8', rim: '#9fe0a0', sky: '#4a6a58', env: 0.42, power: 1.9 },
  volcano: { key: '#ffd8b8', rim: '#ff7a3a', sky: '#7a3a2a', env: 0.42, power: 2.0 },
  fort: { key: '#ffe4c0', rim: '#ffb060', sky: '#5a5468', env: 0.45, power: 2.0 },
  ruins: { key: '#dfe4ff', rim: '#7a8cff', sky: '#4a4c80', env: 0.45, power: 1.9 },
  manor: { key: '#fff0dc', rim: '#ffe2b0', sky: '#6a6070', env: 0.5, power: 2.0 },
};

/**
 * Light that adds to whatever is behind it, the painted backdrop included. Plain additive blending
 * would also add to the canvas's alpha, and the page would show dark patches around every glow.
 */
export const GLOW = {
  transparent: true,
  depthWrite: false,
  blending: THREE.CustomBlending,
  blendSrc: THREE.SrcAlphaFactor,
  blendDst: THREE.OneFactor,
  blendSrcAlpha: THREE.ZeroFactor,
  blendDstAlpha: THREE.OneFactor,
};

export const ELEMENT = { fire: '#ff7a3c', water: '#58b0ff', earth: '#a8d858', electric: '#ffe25a' };

/** Soft round glow, for eyes, flames and bolts. */
let glowTex = null;
export function glowSprite(color, size, opacity = 1) {
  if (!glowTex) {
    const c = document.createElement('canvas');
    c.width = c.height = 64;
    const x = c.getContext('2d');
    const g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    g.addColorStop(0, 'rgba(255,255,255,1)');
    g.addColorStop(0.35, 'rgba(255,255,255,0.35)');
    g.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = g;
    x.fillRect(0, 0, 64, 64);
    glowTex = new THREE.CanvasTexture(c);
  }
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ ...GLOW, map: glowTex, color, opacity }));
  s.scale.setScalar(size);
  return s;
}

/** A clock face of light: what a guard looks like in Gehenna. */
let dialTex = null;
function dialTexture() {
  if (dialTex) return dialTex;
  const c = document.createElement('canvas');
  c.width = c.height = 256;
  const x = c.getContext('2d');
  x.translate(128, 128);
  const g = x.createRadialGradient(0, 0, 20, 0, 0, 124);
  g.addColorStop(0, 'rgba(255,255,255,0.05)');
  g.addColorStop(0.8, 'rgba(255,255,255,0.16)');
  g.addColorStop(1, 'rgba(255,255,255,0.4)');
  x.fillStyle = g;
  x.beginPath();
  x.arc(0, 0, 122, 0, 7);
  x.fill();
  x.strokeStyle = '#fff';
  for (const [r, w] of [[121, 6], [96, 2]]) {
    x.lineWidth = w;
    x.beginPath();
    x.arc(0, 0, r, 0, 7);
    x.stroke();
  }
  for (let i = 0; i < 60; i++) {
    const five = i % 5 === 0;
    x.fillStyle = `rgba(255,255,255,${five ? 1 : 0.5})`;
    x.fillRect(five ? -3 : -1, -115, five ? 6 : 2, five ? 18 : 7);
    x.rotate(Math.PI / 30);
  }
  dialTex = new THREE.CanvasTexture(c);
  return dialTex;
}

export class Stage3D {
  constructor(canvas) {
    this.canvas = canvas;
    const r = (this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true }));
    r.setClearColor(0, 0);
    r.toneMapping = THREE.NeutralToneMapping;
    r.shadowMap.enabled = true;
    r.shadowMap.type = THREE.PCFShadowMap;

    this.scene = new THREE.Scene();
    this.scene.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), 0.04).texture;

    // put the ground's origin at the middle of the foot line
    const cam = (this.camera = new THREE.PerspectiveCamera(FOV, SW / SH, 1, 90));
    const half = Math.tan(THREE.MathUtils.degToRad(FOV / 2));
    const dist = SH / 2 / PX / half;
    const down = THREE.MathUtils.degToRad(DEPRESSION);
    const below = Math.atan(((FOOT_LINE - SH / 2) / (SH / 2)) * half);
    cam.position.set(0, Math.sin(down) * dist, Math.cos(down) * dist);
    cam.rotation.x = -(down - below);
    cam.updateMatrixWorld();

    this.key = new THREE.DirectionalLight('#fff', 2);
    this.key.castShadow = true;
    this.key.shadow.mapSize.set(2048, 2048);
    this.key.shadow.radius = 5;
    this.key.shadow.bias = -0.0006;
    this.key.shadow.normalBias = 0.03;
    this.key.position.set(-5, 12, 9);
    Object.assign(this.key.shadow.camera, { left: -12, right: 12, top: 8, bottom: -7, near: 1, far: 32 });
    this.rimL = new THREE.DirectionalLight('#fff', 2);
    this.rimL.position.set(-6, 4, -6);
    this.rimR = new THREE.DirectionalLight('#fff', 2);
    this.rimR.position.set(6, 5, -6);
    this.sky = new THREE.HemisphereLight('#fff', '#1a1218', 0.8);
    // one lamp, moved to wherever something flashes: adding lights later would rebuild every shader
    this.lamp = new THREE.PointLight('#fff', 0, 9, 1.6);
    this.scene.add(this.key, this.key.target, this.rimL, this.rimR, this.sky, this.lamp);

    const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 40).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: 0.5 }));
    ground.receiveShadow = true;
    this.scene.add(ground);

    this.effects = [];
    this.cap = 2.5; // most canvas pixels per stage pixel; comes down on machines that struggle
    this.pacing = { n: 0, sum: 0 };
    this.ray = new THREE.Raycaster();
    this.mood('woods');
  }

  mood(bg) {
    const m = MOOD[bg] || MOOD.woods;
    this.key.color.set(m.key);
    this.key.intensity = m.power;
    this.rimL.color.set(m.rim);
    this.rimR.color.set(m.rim);
    this.sky.color.set(m.sky);
    this.scene.environmentIntensity = m.env;
  }

  /** Match the canvas to the size the stage is really shown at. */
  resize(scale) {
    const k = Math.max(1, Math.min(scale * (window.devicePixelRatio || 1), this.cap));
    if (k === this.k) return;
    this.k = k;
    this.renderer.setPixelRatio(1);
    this.renderer.setSize(Math.round(SW * k), Math.round(SH * k), false);
  }

  /** The spot on the ground under a stage pixel. */
  ground(x, y, out = new THREE.Vector3()) {
    this.ray.setFromCamera(new THREE.Vector2((x / SW) * 2 - 1, 1 - (y / SH) * 2), this.camera);
    const { origin: o, direction: d } = this.ray.ray;
    return out.copy(d).multiplyScalar(-o.y / d.y).add(o);
  }

  /** The stage pixel a point in the world appears at. */
  pixel(v) {
    const p = v.clone().project(this.camera);
    return { x: ((p.x + 1) / 2) * SW, y: ((1 - p.y) / 2) * SH };
  }

  // ─── passing effects ─────────────────────────────────────────────────────

  /** Run `step(progress, seconds)` for `dur` seconds, then drop the object. */
  effect(obj, dur, step) {
    if (obj) this.scene.add(obj);
    this.effects.push({ obj, dur, step, t: 0 });
    step(0, 0);
    return obj;
  }

  flash(at, color, power = 40, dur = 0.35) {
    this.lamp.position.copy(at);
    this.lamp.color.set(color);
    this.effects = this.effects.filter((e) => !e.lamp);
    this.effects.push({ lamp: true, dur, t: 0, step: (p) => { this.lamp.intensity = power * (1 - p) ** 2; } });
  }

  /** A dial of light that snaps open in front of someone. `to` is the way it faces. */
  shield(at, yaw, color = '#9cc8ff', size = 1.5, dur = 0.9) {
    const m = new THREE.MeshBasicMaterial({ ...GLOW, map: dialTexture(), color, side: THREE.DoubleSide });
    const o = new THREE.Mesh(new THREE.CircleGeometry(size, 48), m);
    o.position.copy(at);
    o.rotation.y = yaw;
    return this.effect(o, dur, (p) => {
      const open = 1 - (1 - Math.min(1, p / 0.18)) ** 3;
      o.scale.setScalar(0.3 + 0.7 * open);
      o.rotation.z = -p * 1.2 - (1 - open) * 2;
      m.opacity = p < 0.55 ? open : 1 - (p - 0.55) / 0.45;
    });
  }

  /** A column of light: Hestia's blow, and the Ox's bell. */
  pillar(at, color, r = 0.7, dur = 0.6) {
    const m = new THREE.MeshBasicMaterial({ ...GLOW, color, side: THREE.DoubleSide });
    const o = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 9, 32, 1, true), m);
    o.position.copy(at).setY(4.5);
    return this.effect(o, dur, (p) => {
      const w = Math.sin(Math.min(1, p * 1.15) * Math.PI) ** 0.6;
      o.scale.set(w, 1, w);
      m.opacity = (r > 1.5 ? 0.26 : 0.5) * (1 - p);
    });
  }

  /** A ring of force along the ground. */
  ripple(at, color, r = 3, dur = 0.6) {
    const m = new THREE.MeshBasicMaterial({ ...GLOW, color, side: THREE.DoubleSide });
    const o = new THREE.Mesh(new THREE.RingGeometry(0.82, 1, 64).rotateX(-Math.PI / 2), m);
    o.position.copy(at).setY(0.05);
    return this.effect(o, dur, (p) => {
      o.scale.setScalar(0.2 + r * (1 - (1 - p) ** 3));
      m.opacity = 0.8 * (1 - p);
    });
  }

  /** A glowing bolt from one point to another. */
  bolt(from, to, color, dur = 0.25) {
    const g = new THREE.Group();
    g.add(glowSprite(color, 1.3), glowSprite('#ffffff', 0.6));
    return this.effect(g, dur, (p) => {
      g.position.lerpVectors(from, to, p);
      g.position.y += Math.sin(p * Math.PI) * 0.5;
    });
  }

  /** Chips that fly off and fall. */
  shards(at, color, n = 14, speed = 4) {
    const m = new THREE.MeshStandardMaterial({ color, roughness: 0.5, emissive: color, emissiveIntensity: 0.25, transparent: true });
    const o = new THREE.InstancedMesh(new THREE.TetrahedronGeometry(0.13), m, n);
    o.frustumCulled = false;
    const bits = Array.from({ length: n }, () => ({
      v: new THREE.Vector3(Math.random() - 0.5, Math.random() * 0.9 + 0.2, Math.random() - 0.5).normalize().multiplyScalar(speed * (0.5 + Math.random())),
      spin: new THREE.Euler(Math.random() * 9, Math.random() * 9, 0),
      s: 0.5 + Math.random(),
    }));
    const d = new THREE.Object3D();
    return this.effect(o, 0.8, (p, t) => {
      bits.forEach((b, i) => {
        d.position.copy(at).addScaledVector(b.v, t);
        d.position.y = Math.max(0.06, d.position.y - 6 * t * t);
        d.rotation.set(b.spin.x * t, b.spin.y * t, 0);
        d.scale.setScalar(b.s * (1 - p * 0.6));
        d.updateMatrix();
        o.setMatrixAt(i, d.matrix);
      });
      o.instanceMatrix.needsUpdate = true;
      m.opacity = p < 0.6 ? 1 : 1 - (p - 0.6) / 0.4;
    });
  }

  clearEffects() {
    for (const e of this.effects) if (e.obj) this.drop(e.obj);
    this.effects = [];
    this.lamp.intensity = 0;
  }

  drop(obj) {
    this.scene.remove(obj);
    obj.traverse((o) => {
      if (!o.isSprite) o.geometry?.dispose(); // sprites share one geometry between them
      for (const m of [].concat(o.material || [])) m.dispose();
      if (o.isInstancedMesh) o.dispose();
    });
  }

  /** Every couple of seconds, if frames are coming slowly, draw fewer pixels. */
  tune(dt) {
    const p = this.pacing;
    p.sum += dt;
    if (++p.n < 60) return;
    if (p.sum / p.n > 0.03 && this.cap > 1) this.cap = Math.max(1, Math.min(this.cap, this.k) - 0.5);
    p.n = p.sum = 0;
  }

  render(dt, [ox, oy] = [0, 0]) {
    this.tune(dt);
    this.effects = this.effects.filter((e) => {
      e.t += dt;
      const p = Math.min(1, e.t / e.dur);
      e.step(p, e.t);
      if (p < 1) return true;
      if (e.obj) this.drop(e.obj);
      return false;
    });
    this.canvas.style.transform = ox || oy ? `translate(${ox}px, ${oy}px)` : '';
    this.renderer.render(this.scene, this.camera);
  }
}
