import { test } from 'node:test';
import assert from 'node:assert/strict';
import { seed } from '../js/core/rng.js';
import { createState } from '../js/game/state.js';
import { createCombat, setPlan, resolveRound } from '../js/game/combat.js';
import { rememberOrders, repeatOrders, condition, alarm } from '../js/game/auto.js';

function fight(size = 3) {
  seed(5);
  const s = createState();
  s.roster = ['alice', 'mitzi'];
  s.cleared.woods = true;
  const c = createCombat(s, { kind: 'battle', tier: 1, size });
  return { s, c };
}
/** Play the round's orders without fighting it, then start planning afresh. */
const next = (s) => {
  rememberOrders(s);
  s.combat.plans = {};
};

test('auto battle repeats each member’s last order', () => {
  const { s, c } = fight();
  const [a, b] = c.enemies;
  setPlan(s, 'alice', { action: 'guard', target: b.uid });
  setPlan(s, 'mitzi', { action: 'wait' });
  next(s);
  repeatOrders(s);
  assert.equal(c.plans.alice.action, 'guard');
  assert.equal(c.plans.alice.target, b.uid);
  assert.equal(c.plans.mitzi.action, 'wait');
  // a newer order replaces the old one; an order already given is left alone
  c.plans = {};
  setPlan(s, 'alice', { action: 'strike', target: a.uid });
  repeatOrders(s);
  assert.equal(c.plans.alice.auto, undefined);
  next(s);
  repeatOrders(s);
  assert.equal(c.plans.alice.action, 'strike');
});

test('auto battle moves on when its target has fallen, and in the next fight', () => {
  const { s, c } = fight();
  const [, b, d] = c.enemies;
  setPlan(s, 'alice', { action: 'strike', target: b.uid });
  next(s);
  b.alive = false;
  repeatOrders(s);
  assert.equal(c.plans.alice.target, d.uid, 'the one now standing in its place');
  // orders it gave itself don't change what is remembered
  next(s);
  assert.equal(s.orders.alice.target, b.uid);
  const c2 = createCombat(s, { kind: 'battle', tier: 1, size: 1 });
  repeatOrders(s);
  assert.equal(c2.plans.alice.target, c2.enemies[0].uid);
});

test('auto battle never uses items, and strikes with nothing to repeat', () => {
  const { s, c } = fight();
  assert.ok(setPlan(s, 'alice', { action: 'item', item: 'salve', ally: 'mitzi' }));
  next(s);
  repeatOrders(s);
  for (const id of ['alice', 'mitzi']) assert.equal(c.plans[id].action, 'strike');
});

test('auto battle repeats a gem only while there is mana for it', () => {
  const { s, c } = fight();
  s.heroes.alice.bracelet.gems = ['fire'];
  s.mana = 20;
  setPlan(s, 'alice', { action: 'strike', target: c.enemies[0].uid, gem: 'fire' });
  next(s);
  repeatOrders(s);
  assert.equal(c.plans.alice.gem, 'fire');
  c.plans = {};
  s.mana = 0;
  repeatOrders(s);
  assert.equal(c.plans.alice.action, 'strike');
  assert.ok(!c.plans.alice.gem);
});

test('auto battle studies someone new, then strikes once all are known', () => {
  const { s, c } = fight(2);
  s.notebook.unlocked = true;
  const [a, b] = c.enemies;
  a.identified = b.identified = false;
  assert.ok(setPlan(s, 'mitzi', { action: 'study', target: a.uid }));
  next(s);
  a.identified = true;
  repeatOrders(s);
  assert.deepEqual([c.plans.mitzi.action, c.plans.mitzi.target], ['study', b.uid]);
  c.plans = {};
  b.identified = true;
  repeatOrders(s);
  assert.equal(c.plans.mitzi.action, 'strike');
});

test('auto battle hands back control when someone falls or supplies run low', () => {
  const { s } = fight();
  const before = condition(s);
  assert.equal(alarm(s, before), null);
  s.supplies = 20;
  assert.match(alarm(s, before), /Supplies/);
  s.combat.events = [{ type: 'memberDown', who: 'mitzi' }];
  s.heroes.mitzi.hp = 1; // won all the same, and back on her feet
  assert.match(alarm(s, before), /Mitzi/);
  s.combat.events = [];
  assert.equal(alarm(s, condition(s)), null, 'only once');
});

test('auto battle can finish fights by itself, and survives a save', () => {
  let { s, c } = fight(2);
  s = JSON.parse(JSON.stringify(s));
  delete s.orders; // a save from before auto battle
  let rounds = 0;
  while (s.combat.phase === 'plan' && rounds++ < 80) {
    rememberOrders(s);
    repeatOrders(s);
    resolveRound(s);
  }
  assert.ok(['won', 'lost'].includes(s.combat.phase));
  void c;
});
