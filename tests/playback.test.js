// The combat screen plays a round that has already been settled. What it shows along the
// way must start from the field before the round and arrive, blow by blow, at the result.
import { test, mock } from 'node:test';
import assert from 'node:assert/strict';
import { seed, pick, chance } from '../js/core/rng.js';
import { app } from '../js/ui/app.js';
import { audio } from '../js/core/audio.js';
import { combatScreen } from '../js/ui/screens/combat.js';
import { stageState, bossNodeIndex } from '../js/game/debug.js';
import { startExpedition, startBattle } from '../js/game/expedition.js';
import { createCombat, setPlan } from '../js/game/combat.js';
import { livingMembers, partyMembers, memberId } from '../js/game/state.js';

const MIDDLE = { x: 480, y: 270 };

/** The screen, minus the page it draws on. */
function screenFor(state) {
  app.state = state;
  app.settings.battleAuto = false;
  app.fx = { text() {}, slash() {}, burst() {}, ring() {}, shake() {}, flash() {} };
  audio.sfx = () => {};
  return Object.assign(Object.create(combatScreen), {
    c: state.combat, anim: {}, gauges: {}, queue: [], shown: null, playing: false, sync() {}, finishRound() { this.finished = true; },
  });
}

function fight(stage) {
  const { state, go } = stageState(stage);
  if (go.to === 'ox') createCombat(state, { kind: 'boss', bossId: 'white_ox', tier: 5, bg: 'manor', label: 'Ox' });
  else {
    startExpedition(state, go.dungeon);
    state.expedition.node = bossNodeIndex(go.dungeon);
    startBattle(state);
  }
  state.items = { salve: 9, panacea: 9, salts: 9 };
  return state;
}

function randomOrders(state) {
  const c = state.combat;
  for (const m of livingMembers(state)) {
    const target = pick(c.enemies.filter((e) => e.alive)).uid;
    const down = partyMembers(state).find((x) => x.hp <= 0);
    if (down && chance(0.5)) setPlan(state, memberId(m), { action: 'item', item: 'salts', ally: memberId(down) });
    else if (chance(0.2)) setPlan(state, memberId(m), { action: 'item', item: pick(['salve', 'panacea']), ally: memberId(pick(partyMembers(state))) });
    else setPlan(state, memberId(m), { action: chance(0.25) ? 'guard' : 'strike', target });
  }
}

test('a round plays out from the field before it to the settled result', () => {
  mock.timers.enable({ apis: ['setTimeout'] });
  const seen = new Set();
  try {
    for (const stage of ['woods_boss', 'volcano_boss', 'fort_boss', 'ruins_boss', 'ox']) {
      for (let n = 1; n <= 12; n++) {
        seed(n);
        const state = fight(stage);
        if (n % 3 === 0) state.heroes.victoria.hp = 0; // someone to revive
        if (n % 3 === 1) for (const m of partyMembers(state)) m.hp = 6; // and some to fall
        const c = state.combat;
        const s = screenFor(state);
        for (let round = 0; round < 25 && c.phase === 'plan'; round++) {
          randomOrders(state);
          const before = { round: c.round, foes: c.enemies.filter((e) => e.alive).map((e) => e.uid), hp: partyMembers(state).map((m) => m.hp), supplies: state.supplies };
          s.finished = false;
          s.endTurn(); // plays the first event; nothing has landed yet
          assert.equal(s.shown.round, before.round);
          for (const uid of before.foes) assert.ok(s.foeSlots().some((f) => f.e.uid === uid), 'everyone who was standing is on show');
          for (let guard = 0; !s.finished && guard < 200; guard++) {
            const ev = s.c.events[s.c.events.length - s.queue.length - 1];
            seen.add(ev.type === 'item' ? ev.item : ev.type);
            if (ev.enemy) assert.notDeepEqual({ x: s.pos(ev.enemy).x, y: s.pos(ev.enemy).y }, MIDDLE, `${ev.type} has a place on the field`);
            mock.timers.tick(1000);
            if (ev.type === 'enemyDown') assert.ok(!s.foeSlots().some((f) => f.e.uid === ev.enemy), 'gone once its death has played');
            if (!s.queue.length) {
              assert.deepEqual([...s.shown.foes].sort(), c.enemies.filter((e) => e.alive).map((e) => e.uid).sort());
              for (const e of c.enemies) if (e.alive) assert.equal(s.hpOf(e.uid, e.hp), e.hp);
              // winning puts the fallen back on their feet with 1 HP, after the last blow
              for (const m of partyMembers(state)) assert.equal(s.hpOf(memberId(m)) || (c.phase === 'won' ? 1 : 0), m.hp);
              assert.equal(s.hpOf('payload'), state.supplies);
            }
            s.playNext();
          }
          assert.ok(s.finished);
          s.shown = null;
        }
      }
    }
  } finally {
    mock.timers.reset();
  }
  for (const type of ['strike', 'enemyDown', 'enemyAttack', 'sweep', 'summon', 'memberDown', 'salve', 'panacea', 'salts']) assert.ok(seen.has(type), `${type} was played`);
});

test('a killing blow lands on its target, and skipping past it leaves the next round alone', () => {
  mock.timers.enable({ apis: ['setTimeout'] });
  try {
    seed(3);
    const state = fight('fort_boss');
    const s = screenFor(state);
    const foe = state.combat.enemies.find((e) => !e.isBoss);
    foe.hp = 1;
    foe.intent = 'idle';
    setPlan(state, 'alice', { action: 'strike', target: foe.uid });
    const at = s.pos(foe.uid);
    const slashes = [];
    app.fx.slash = (x, y) => slashes.push([x, y]);
    s.endTurn();
    assert.equal(foe.alive, false, 'already settled');
    assert.equal(s.hpOf(foe.uid), 1, 'but the blow has not landed');
    const old = s.shown;
    const boss = state.combat.enemies.find((e) => e.isBoss);
    mock.timers.tick(300);
    assert.deepEqual(slashes, [[at.x, at.y]]);
    assert.equal(s.hpOf(foe.uid), 0);
    // a blow from a round that is over
    s.shown = s.snapshot();
    s.wound(old, boss.uid, 5);
    assert.equal(s.hpOf(boss.uid), boss.hp);
  } finally {
    mock.timers.reset();
  }
});

test('the next round cannot be glimpsed while this one plays out', () => {
  mock.timers.enable({ apis: ['setTimeout'] });
  try {
    seed(3);
    const state = fight('fort_boss');
    const c = state.combat;
    const s = screenFor(state);
    s.endTurn(); // nobody acts, so nobody falls: more foes than glimpses
    assert.ok(s.playing && c.visionLeft > 0);
    const { visionLeft } = c;
    for (const e of c.enemies) s.doPeek(e.uid);
    assert.equal(c.visionLeft, visionLeft);
    s.playing = false;
    s.doPeek(c.enemies[0].uid);
    assert.equal(c.visionLeft, visionLeft - 1, 'but it can be once orders are being given');
  } finally {
    mock.timers.reset();
  }
});
