import * as THREE from 'three';
import { app } from '../js/ui/app.js';
import { combatScreen, elementColor } from '../js/ui/screens/combat.js';
import { drawScene, vignette } from '../js/art/fx.js';
import { partyMembers, memberId, weaponType } from '../js/game/state.js';
import { RULES } from '../js/data/constants.js';
import { ITEMS } from '../js/data/world.js';
import { Stage3D, PX, SW, SH, ELEMENT, GLOW } from './stage.js';
import { Hero, Ox, figureOf, loadHero, loadOx } from './heroes.js';
import { Creature, Hooded, Cart, makeFoe, mercLook } from './creatures.js';

/**
 * The battle screen with solid people in it. Orders, rules, panels and keys are the main game's
 * combat screen; this only replaces who is standing on the field and how they move.
 *
 * Until the figurines have loaded, or if the browser has no WebGL, the pixel battle plays instead.
 */

const RATE = { slow: 0.8, normal: 1, fast: 1.6 };
const rate = () => RATE[app.settings.battleSpeed] || 1;
const CART = { x: 58, y: 316 };
const FEET = 338;

let stage = null; // one WebGL context for the whole session
let broken = false;

function getStage() {
  if (!stage && !broken) {
    try {
      stage = new Stage3D(document.getElementById('figures'));
    } catch (err) {
      broken = true;
      console.warn('No WebGL, so battles stay in pixels.', err);
    }
  }
  return stage;
}

const over = () => document.getElementById('over');
const flat = combatScreen;

/** Load ahead: whoever is in the party. */
export function warmUp(state) {
  const ids = state ? partyMembers(state).filter((m) => m.kind !== 'merc').map((m) => m.id) : ['alice'];
  return Promise.all(ids.map((id) => loadHero(figureOf(id, state?.flags || {})))).catch(() => {});
}

export const battle3d = {
  ...flat,

  enter(params) {
    this.actors = new Map();
    this.live = false;
    this.shown = null;
    this.token = {};
    this.placed = false;
    this.trial = params.trial || null;
    flat.enter.call(this, params);
    const { token } = this;
    this.raise(token).finally(() => {
      if (this.token === token) this.placed = true;
    });
  },

  exit() {
    flat.exit.call(this);
    this.token = null;
    this.live = false;
    for (const a of this.actors.values()) a.dispose();
    this.actors.clear();
    this.cart?.dispose();
    this.cart = null;
    this.rings?.forEach((r) => stage.drop(r));
    this.rings = null;
    stage?.clearEffects();
    document.getElementById('figures').hidden = true;
    over().hidden = true;
  },

  /** Load everyone, then swap the pixels for figurines. */
  async raise(token) {
    const st = getStage();
    if (!st) return;
    const s = app.state;
    try {
      const heroes = partyMembers(s).filter((m) => m.kind !== 'merc');
      const [ox, ...figs] = await Promise.all([this.c.bossId === 'white_ox' ? loadOx() : null, ...heroes.map((m) => loadHero(figureOf(m.id, s.flags)))]);
      if (this.token !== token) return;
      this.figs = Object.fromEntries(heroes.map((m, i) => [m.id, figs[i]]));
      this.oxFig = ox;
    } catch (err) {
      console.warn('A figurine would not load, so this battle stays in pixels.', err);
      if (this.token === token) app.toast('The figurines couldn’t be loaded. Fighting in pixels.', false);
      return;
    }
    st.mood(this.c.bg);
    this.cart = new Cart(st);
    this.cart.place(st.ground(CART.x, CART.y), true);
    this.rings = [];
    this.live = true;
    this.muster(true);
    st.resize(app.scale);
    document.getElementById('figures').hidden = false;
    over().hidden = false;
    this.sync();
  },

  settled() {
    return this.placed;
  },

  // ─── who stands where ────────────────────────────────────────────────────

  heroSlots() {
    if (!this.live) return flat.heroSlots.call(this);
    const list = flat.heroSlots.call(this);
    const n = list.length;
    const gap = Math.min(n > 3 ? 98 : 112, 400 / Math.max(1, n - 1));
    return list.map((s, i) => ({ ...s, x: Math.round(268 + (i - (n - 1) / 2) * gap), y: FEET + (i % 2 ? 12 : 0) }));
  },

  /**
   * The rules settle a whole round at once, before any of it is shown. While it plays out, keep
   * the fallen on their feet until the blow that fells them, and newcomers off stage until called.
   */
  foeSlots() {
    if (!this.live) return flat.foeSlots.call(this);
    const list = this.shown ? this.c.enemies.filter((e) => this.shown.foes.has(e.uid)) : this.c.enemies.filter((e) => e.alive);
    const n = list.length;
    // a guardian stands a little apart, with room for its name between it and the party
    if (list[0]?.bossId) {
      const alone = n === 1 ? 50 : 0;
      return list.map((e, i) => (i ? { e, x: 786 + ((i - 1) % 2) * 106, y: FEET + (i % 2 ? 10 : 0) } : { e, x: 640 + alone, y: FEET - (e.bossId === 'white_ox' ? 10 : 4) }));
    }
    const span = Math.min(380, 132 * (n - 1));
    const x0 = 712 - span / 2;
    return list.map((e, i) => ({ e, x: Math.round(x0 + (n > 1 ? (span / (n - 1)) * i : 0)), y: FEET + (i % 2 ? 12 : 0) }));
  },

  foeHeight(e) {
    const a = this.live && this.actors?.get(e.uid);
    return a ? Math.round(a.height * PX) : flat.foeHeight.call(this, e);
  },

  /** Make sure everyone who should be on the field is, and nobody else. */
  muster(first) {
    const on = new Set();
    const flags = app.state.flags;
    for (const { m, id, x, y } of this.heroSlots()) {
      on.add(id);
      let a = this.actors.get(id);
      const spot = stage.ground(x, y);
      if (!a) {
        a = m.kind === 'merc' ? new Hooded(stage, mercLook(m), 1) : new Hero(stage, figureOf(m.id, flags), this.figs[m.id]);
        this.actors.set(id, a);
        a.place(spot, true);
        if (m.hp <= 0) {
          a.down = true;
          a.fallen = 1;
        }
      }
      a.place(spot);
      if (!this.shown) a.down = m.hp <= 0;
    }
    for (const { e, x, y } of this.foeSlots()) {
      on.add(e.uid);
      let a = this.actors.get(e.uid);
      const spot = stage.ground(x, y);
      if (!a) {
        a = e.bossId === 'white_ox' ? new Ox(stage, this.oxFig) : makeFoe(stage, e);
        this.actors.set(e.uid, a);
        a.place(spot, true);
        if (!first) a.appear();
      }
      a.place(spot);
      if (a.learn && (!this.shown || this.shown.learnt.has(e.uid)) && a.learn(e) && !first) {
        stage.shards(a.chest(), ELEMENT[e.element] && (e.identified || e.seen?.profile) ? ELEMENT[e.element] : '#6a5e7c', 12, 3);
      }
    }
    for (const [id, a] of this.actors) {
      if (!on.has(id) && !a.leaving) a.vanish();
      if (a.gone) {
        a.dispose();
        this.actors.delete(id);
      }
    }
  },

  // ─── showing the round ───────────────────────────────────────────────────

  endTurn() {
    if (!this.live) return flat.endTurn.call(this);
    const c = this.c;
    const before = {
      foes: new Set(c.enemies.filter((e) => e.alive).map((e) => e.uid)),
      learnt: new Set(),
      hp: Object.fromEntries([...c.enemies.map((e) => [e.uid, e.hp]), ...partyMembers(app.state).map((m) => [memberId(m), m.hp])]),
    };
    this.shown = before;
    flat.endTurn.call(this);
    if (!this.playing && c.phase === 'plan') this.shown = null; // not everyone had orders
  },

  finishRound() {
    this.shown = null;
    for (const a of this.actors.values()) a.ease?.();
    if (this.trial && this.c.phase === 'lost') {
      this.logLine = '';
      app.toast('Beaten. Nothing lost but pride.', false);
      const token = this.token;
      setTimeout(() => this.token === token && app.go('title'), 1200);
      return;
    }
    flat.finishRound.call(this);
  },

  hitDelay(ev) {
    if (!this.live) return flat.hitDelay.call(this, ev);
    const id = ev.type.startsWith('strike') ? ev.who : ev.enemy;
    const a = this.actors.get(id);
    const m = a instanceof Hero ? app.state.heroes[id] : null;
    const at = m ? Hero.hit(a.figure, weaponType(app.state, m, this.c)) : a instanceof Ox ? Ox.hit : Creature.hit;
    return Math.round((at / rate()) * 1000);
  },

  /** Health bars fall when the blow lands, not when the round is decided. */
  settle(id, change) {
    if (!this.shown || !(id in this.shown.hp)) return;
    const m = this.c.enemies.find((e) => e.uid === id) || partyMembers(app.state).find((x) => memberId(x) === id);
    this.shown.hp[id] = Math.max(0, Math.min(m?.maxHp ?? 99, this.shown.hp[id] + change));
  },

  later(ms, fn) {
    const token = this.token;
    setTimeout(() => this.token === token && this.live && fn(), ms);
  },

  animate(ev) {
    if (!this.live) return flat.animate.call(this, ev);
    this.ev = ev;
    const get = (id) => this.actors.get(id);
    const delay = ev.who || ev.enemy ? this.hitDelay(ev) : 0;
    let length = 0; // how long this needs on stage, in seconds at normal speed
    const redraw = () => this.playing && this.sync();
    switch (ev.type) {
      case 'strike': {
        length = 1;
        this.later(delay, () => {
          const foe = get(ev.enemy);
          if (!foe) return;
          const color = ELEMENT[ev.element] || '#fff2d8';
          const big = ev.tags.some((t) => t === 'weak' || t === 'super' || t === 'exposed');
          stage.flash(foe.chest(), color, big ? 90 : 45);
          stage.shards(foe.chest(), color, big ? 20 : 10, big ? 5 : 3.5);
          if (get(ev.who)?.figure === 'hestia') stage.pillar(foe.at, '#fff0b8', 0.9);
          this.settle(ev.enemy, -ev.dmg);
          redraw();
        });
        break;
      }
      case 'strikeBlocked':
        length = 1;
        this.later(delay, () => this.shieldFor(ev.enemy));
        break;
      case 'study':
        length = 0.8;
        this.shown?.learnt.add(ev.enemy);
        this.later(160, () => {
          const foe = get(ev.enemy);
          if (foe) stage.shield(foe.chest(), 0, '#d8c0ff', 1.3, 1);
        });
        break;
      case 'observe':
        this.shown?.learnt.add(ev.enemy);
        break;
      case 'item': {
        get(ev.who)?.emote('item');
        const to = ev.to ? [ev.to] : [...this.actors].filter(([, a]) => a.facing > 0 && !a.down).map(([id]) => id);
        for (const id of to) {
          const m = partyMembers(app.state).find((x) => memberId(x) === id);
          if (ev.item === 'salts') get(id)?.revive();
          this.settle(id, ev.item === 'salts' ? Math.ceil((m?.maxHp || 0) / 2) : ITEMS[ev.item]?.heal || 0);
          const a = get(id);
          if (a) stage.pillar(a.at, '#8af0a0', 0.8, 0.9);
        }
        break;
      }
      case 'enemyAttack':
        length = 1;
        this.later(delay, () => {
          if (ev.to === 'payload') {
            this.cart.hurt(ev.ransack);
            stage.shards(this.cart.chest(), '#f0e8dc', 14, 4);
          } else {
            if (ev.guarded) this.shieldFor(ev.to);
            else stage.flash(get(ev.to)?.chest() || this.cart.chest(), '#ff6a50', 40);
            this.settle(ev.to, -ev.dmg);
            redraw();
          }
        });
        break;
      case 'sweep':
        length = 1.2;
        this.later(delay, () => {
          for (const hit of ev.hits) {
            if (hit.guarded) this.shieldFor(hit.to);
            this.settle(hit.to, -(hit.dmg || 0));
          }
          stage.ripple(stage.ground(260, FEET), '#ffb0a0', 7, 0.7);
          redraw();
        });
        break;
      case 'enemyGuard':
        this.shieldFor(ev.enemy, '#c8b0ff');
        break;
      case 'enemyIdle':
        get(ev.enemy)?.ponder?.();
        break;
      case 'enemyDown': {
        const a = get(ev.enemy);
        if (a) {
          stage.shards(a.chest(), '#4a4058', 22, 4.5);
          a.vanish();
        }
        this.later(650, () => this.shown?.foes.delete(ev.enemy));
        break;
      }
      case 'memberDown':
        get(ev.who)?.fall();
        break;
      case 'summon':
        get(ev.enemy)?.summon?.();
        this.shown?.foes.add(ev.spawned);
        this.muster();
        break;
      case 'toll': {
        length = 1.2;
        const heroes = [...this.actors.values()].filter((a) => a.facing > 0 && !a.down);
        get(ev.enemy)?.toll?.(heroes.map((a) => a.at));
        break;
      }
      case 'assist':
        get('victoria')?.dashTo?.(this.beside('mitzi'), 0.9);
        break;
      default:
    }
    const wait = flat.animate.call(this, ev);
    return Math.max(wait, Math.round((length / rate()) * 1000));
  },

  /** What the main screen's little nudges mean for a figurine. */
  kick(id, props) {
    flat.kick.call(this, id, props);
    const a = this.live && (id === 'cart' ? null : this.actors.get(id));
    if (!a) return;
    const ev = this.ev || {};
    a.rate = rate();
    if (props.lunge) {
      if (ev.type === 'sweep') return a.sweep();
      const target = props.lunge > 0 ? this.actors.get(ev.enemy) : ev.to === 'payload' ? this.cart : this.actors.get(ev.to);
      if (!target) return;
      const m = a instanceof Hero ? app.state.heroes[id] : null;
      a.strike(target, { type: m ? weaponType(app.state, m, this.c) : null, element: ev.element });
    } else if (props.hurt) a.hurt((ev.tags || []).some((t) => t === 'weak' || t === 'exposed' || t === 'super'));
    else if (props.guard) a.guard();
    else if (props.hop) {
      if (ev.type === 'interfere') a.dashTo?.(this.beside('mitzi'), 1.1);
      else a.emote('study');
    }
  },

  /** A spot between someone and the enemy. */
  beside(id) {
    const a = this.actors.get(id) || this.cart;
    return a.at.clone().add(new THREE.Vector3(1.15, 0, 0.5));
  },

  shieldFor(id, color = '#9cc8ff') {
    const a = this.actors.get(id);
    if (!a) return;
    const at = a.chest();
    at.x += a.facing * ((a.girth || 0.8) + 0.45);
    at.z += 0.5;
    stage.shield(at, a.facing * 0.95, color, Math.min(2.1, 0.75 + a.height * 0.26), 0.9);
  },

  doPeek(uid) {
    const left = this.c.visionLeft;
    flat.doPeek.call(this, uid);
    if (!this.live || this.c.visionLeft === left) return;
    this.actors.get('alice')?.emote?.('glimpse');
    const foe = this.actors.get(uid);
    if (foe) stage.shield(foe.chest().add(new THREE.Vector3(0, 0, 1.3)), 0, '#ffd880', 0.9 + foe.height * 0.22, 1.1);
  },

  showVictory() {
    this.shown = null;
    flat.showVictory.call(this);
    if (this.live) for (const a of this.actors.values()) if (a.facing > 0) a.cheer();
  },

  leave() {
    if (!this.trial) return flat.leave.call(this);
    if (this.leaving) return;
    this.leaving = true;
    app.go('title');
  },

  canSave() {
    return !this.trial && flat.canSave.call(this);
  },
  get saveBlockedReason() {
    return this.trial ? 'This is only a sparring match. There is nothing to save.' : flat.saveBlockedReason;
  },

  // ─── interface ───────────────────────────────────────────────────────────

  foeDom(slot, guide) {
    if (!this.shown) return flat.foeDom.call(this, slot, guide);
    const { e } = slot;
    const view = Object.create(e, { hp: { value: this.shown.hp[e.uid] ?? e.hp }, alive: { value: true } });
    flat.foeDom.call(this, { ...slot, e: view }, guide);
  },

  heroDom(slot) {
    if (!this.shown) return flat.heroDom.call(this, slot);
    const view = Object.create(slot.m, { hp: { value: this.shown.hp[slot.id] ?? slot.m.hp } });
    flat.heroDom.call(this, { ...slot, m: view });
  },

  // ─── render ──────────────────────────────────────────────────────────────

  render(ctx, t, dt = 16) {
    if (!this.c) return;
    if (!this.live) {
      flat.render.call(this, ctx, t);
      if (!broken) {
        ctx.font = '13px "Pixelify Sans", monospace';
        ctx.textAlign = 'center';
        ctx.fillStyle = `rgba(236,226,216,${0.5 + 0.3 * Math.sin(t / 250)})`;
        ctx.fillText('Setting out the figurines…', 480, 384);
      }
      return;
    }
    const c = this.c;
    const sec = dt / 1000;
    drawScene(ctx, c.bg, t);
    this.muster();
    this.cart.stock(app.state.supplies / RULES.supplyMax);
    this.cart.update(sec);
    for (const a of this.actors.values()) a.update(sec);
    this.markGround(t);
    stage.resize(app.scale);
    stage.render(sec, app.fx.offset(t));

    const o = over().getContext('2d');
    o.clearRect(0, 0, SW, SH);
    if (c.phase === 'plan' && !this.playing) this.drawPlanLines(o, t);
    for (const { m, x, y } of this.heroSlots()) if (m.exposed && m.hp > 0) gem(o, x + 34, y - 150, m.exposed, t);
    for (const { e, x, y } of this.foeSlots()) if (e.exposed && e.alive) gem(o, x + 52, y - 60, e.exposed, t);
    vignette(o, 0.45);
  },

  /** Rings on the ground: gold under whoever is choosing, red under whoever can be chosen. */
  markGround(t) {
    const want = [];
    if (this.c.phase === 'plan' && !this.playing) {
      const me = this.actors.get(this.active);
      if (me) want.push([me, '#ffd98a', 0.85]);
      if (this.mode === 'target') for (const { e } of this.foeSlots()) if (this.actors.has(e.uid)) want.push([this.actors.get(e.uid), '#ff9080', 0.55 + 0.35 * Math.sin(t / 150)]);
      if (this.mode === 'ally') for (const { id } of this.heroSlots()) if (this.actors.has(id)) want.push([this.actors.get(id), '#90f0a0', 0.55 + 0.35 * Math.sin(t / 150)]);
    }
    while (this.rings.length < want.length) {
      const r = new THREE.Mesh(new THREE.RingGeometry(0.88, 1, 48).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ ...GLOW }));
      stage.scene.add(r);
      this.rings.push(r);
    }
    this.rings.forEach((r, i) => {
      const w = want[i];
      r.visible = !!w;
      if (!w) return;
      r.position.copy(w[0].at).setY(0.04);
      r.scale.setScalar((w[0].girth || 0.8) + 0.35);
      r.material.color.set(w[1]);
      r.material.opacity = w[2];
    });
  },
};

function gem(ctx, x, y, element, t) {
  ctx.fillStyle = elementColor(element);
  ctx.fillRect(Math.round(x) - 3, Math.round(y + Math.sin(t / 200) * 2), 6, 6);
}
