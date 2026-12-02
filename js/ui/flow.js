import { app } from './app.js';
import { createState, saveGame, loadGame, clone, clearSaves, latestSave, migrate } from '../game/state.js';
import { startExpedition, finishExpedition, peekNext, advance } from '../game/expedition.js';
import { refreshQuests, mingle } from '../game/town.js';
import { computeEnding } from '../game/endings.js';
import { markTalk } from '../story/talks.js';

/** Game progression: which screen comes next, saves, rewinds. */

export function newGame() {
  clearSaves();
  app.state = createState();
  playScene('prologue');
}

export function continueGame() {
  const latest = latestSave();
  if (!latest) return newGame();
  loadSlot(latest.slot);
}

/** Load any slot and drop the player back where they saved. */
export function loadSlot(slot) {
  const data = loadGame(slot);
  if (!data) return;
  app.state = migrate(data.state);
  const s = app.state;
  if (s.combat && s.combat.phase === 'plan') return app.go('combat', {});
  s.combat = null;
  if (s.expedition) return toTrail({ arriving: true });
  toTown();
}

export function playScene(id, extra = {}) {
  app.go('story', { scene: id, ...extra });
}

/** A conversation in town: play it, then step inside the building it happened in. */
export function playTalk(talk) {
  markTalk(app.state, talk.id);
  playScene(talk.id);
}

/** Story scenes end with a destination ('town:smithy' returns to town and opens the Smithy). */
export function onSceneEnd(then) {
  if (typeof then === 'string' && then.startsWith('town:')) return toTown({ open: then.slice(5) });
  switch (then) {
    case 'town':
      return toTown();
    case 'trail':
      return toTrail();
    case 'return':
      return returnFromExpedition();
    case 'ending':
      return app.go('ending', { ending: computeEnding(app.state) });
    default:
      return toTown();
  }
}

export function toTown(params = {}) {
  const s = app.state;
  s.combat = null;
  if (!s.quests.board.length) refreshQuests(s);
  if (!s.mercPool.length) mingle(s, { free: true });
  saveGame(s, 'auto');
  app.go('town', params);
}

export function depart(dungeonId) {
  const s = app.state;
  const snapshot = startExpedition(s, dungeonId);
  saveGame(snapshot, 'rewind');
  saveGame(s, 'auto');
  toTrail({ arriving: true });
}

/**
 * Back to the trail. When the next stop is a conversation, fade straight into it
 * rather than flashing the trail map first; story stops cost nothing to walk to.
 */
export function toTrail(params = {}) {
  const s = app.state;
  if (peekNext(s)?.type === 'story') {
    const ex = s.expedition;
    if (ex.note) {
      app.toast(ex.note, false);
      ex.note = null;
    }
    saveGame(s, 'auto');
    const node = advance(s);
    return playScene(node.scene);
  }
  app.go('trail', params);
}

function returnFromExpedition() {
  const summary = finishExpedition(app.state);
  refreshQuests(app.state);
  mingle(app.state, { free: true });
  saveGame(app.state, 'auto');
  app.go('town', { summary });
}

/** Defeat: offer to rewind to the last departure (or last rest). */
export function defeat(reason) {
  app.state.stats.defeats = (app.state.stats.defeats || 0) + 1;
  app.go('gameover', { reason });
}

export function rewind() {
  const rw = loadGame('rewind') || loadGame('auto');
  if (!rw) return newGame();
  const stats = app.state?.stats;
  app.state = clone(rw.state);
  if (stats) app.state.stats = { ...stats, rewinds: (stats.rewinds || 0) + 1 };
  if (app.state.expedition) return toTrail({ arriving: true });
  toTown();
}

/** Snapshot before a story battle we might lose (the White Ox). */
export function checkpoint() {
  saveGame(app.state, 'rewind');
}
