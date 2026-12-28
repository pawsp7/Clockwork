import { actionsFor, setPlan } from './combat.js';
import { livingMembers, memberId, memberById, memberGems } from './state.js';
import { RULES } from '../data/constants.js';

/**
 * Auto battle: everyone repeats the last order the player gave them, from one round and one fight
 * to the next. Items are never remembered, so nothing gets used up while nobody is watching.
 */

const AIMED = ['strike', 'guard', 'study'];
const standing = (state) => state.combat.enemies.filter((e) => e.alive);

/** Remember the orders the player has given this round. Orders auto battle gave don't count. */
export function rememberOrders(state) {
  state.orders ||= {};
  for (const id of Object.keys(state.orders)) if (!memberById(state, id)) delete state.orders[id]; // hired hands move on
  const foes = standing(state);
  for (const [id, plan] of Object.entries(state.combat.plans)) {
    if (plan.auto || plan.action === 'item') continue;
    const order = { action: plan.action };
    if (plan.gem) order.gem = plan.gem;
    if (plan.target) {
      order.target = plan.target;
      order.place = Math.max(0, foes.findIndex((e) => e.uid === plan.target));
    }
    state.orders[id] = order;
  }
}

/** The same enemy if it still stands, or else whoever is in its place. */
function aim(foes, order) {
  return foes.find((e) => e.uid === order.target) || foes[Math.min(order.place || 0, foes.length - 1)];
}

/** Give everyone who has no order yet their last one again. With none to repeat, they strike. */
export function repeatOrders(state) {
  const c = state.combat;
  if (!c || c.phase !== 'plan') return;
  const foes = standing(state);
  let mana = state.mana;
  for (const p of Object.values(c.plans)) if (p.gem) mana -= RULES.imbueCost;
  for (const m of livingMembers(state)) {
    const id = memberId(m);
    if (c.plans[id]) continue;
    const last = state.orders?.[id] || { action: 'strike', place: 0 };
    const can = (action) => actionsFor(state, m).some((a) => a.id === action && !a.disabled);
    let action = last.action;
    let target = AIMED.includes(action) ? aim(foes, last) : null;
    if (action === 'study' && target?.identified) {
      target = foes.find((e) => !e.identified); // nothing left to learn there: study another
      if (!target) action = 'strike';
    }
    if (!can(action)) action = can('strike') ? 'strike' : 'wait';
    if (action === 'wait') {
      setPlan(state, id, { action, auto: true });
      continue;
    }
    target ||= aim(foes, last);
    if (!target) continue;
    const gem = action === 'strike' && last.gem && memberGems(m).includes(last.gem) && mana >= RULES.imbueCost ? last.gem : null;
    if (setPlan(state, id, { action, target: target.uid, gem, auto: true }) && gem) mana -= RULES.imbueCost;
  }
}

export const LOW_SUPPLIES = 25;

/** How the party stands, to compare after the round. */
export const condition = (state) => ({ up: livingMembers(state).map(memberId), supplies: state.supplies });

/** Why auto battle should hand back control after a round, or null to carry on. */
export function alarm(state, before) {
  // ask what happened, not who is down now: winning puts the fallen back on their feet
  const fell = new Set(state.combat.events.filter((ev) => ev.type === 'memberDown').map((ev) => ev.who));
  const fallen = before.up.filter((id) => fell.has(id)).map((id) => memberById(state, id))[0];
  if (fallen) return `${fallen.name} is down. Auto battle stops.`;
  if (before.supplies > LOW_SUPPLIES && state.supplies <= LOW_SUPPLIES) return 'Supplies are running low. Auto battle stops.';
  return null;
}
