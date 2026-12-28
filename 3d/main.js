import { app } from '../js/ui/app.js';
import { h, btn } from '../js/ui/dom.js';
import { loadArt } from '../js/art/refart.js';
import { FxLayer } from '../js/art/fx.js';
import { initDebug } from '../js/ui/sheets/debug.js';
import { titleScreen } from '../js/ui/screens/title.js';
import { storyScreen } from '../js/ui/screens/story.js';
import { townScreen } from '../js/ui/screens/town.js';
import { mapScreen } from '../js/ui/screens/map.js';
import { trailScreen } from '../js/ui/screens/trail.js';
import { endingScreen, gameOverScreen } from '../js/ui/screens/ending.js';
import { saveUnder, latestSave, loadGame } from '../js/game/state.js';
import { stageState, bossNodeIndex } from '../js/game/debug.js';
import { startExpedition, startBattle } from '../js/game/expedition.js';
import { DUNGEONS, MERC_TEMPLATES } from '../js/data/world.js';
import { battle3d, warmUp } from './battle.js';

/**
 * Clockwork 3D: the same game, with the figurines fighting its battles.
 * Its saves are its own, so nothing here can touch a run in the main game.
 */
saveUnder('clockwork3d.save');

// ─── sparring: any fight, straight from the title screen ───────────────────

const BOUTS = [
  { label: 'Two Thugs', note: 'the first lesson', opts: { kind: 'tutorial', bg: 'outskirts', label: 'Two Thugs' }, stage: 'town_1' },
  { label: 'Dead Woods', note: 'strangers in the dark', dungeon: 'woods' },
  { label: 'The Hollow Stag', note: 'guardian of the Dead Woods', dungeon: 'woods', boss: true },
  { label: 'The Caldera', note: 'with a hired blade', dungeon: 'volcano', hire: true },
  { label: 'Cinder Maw', note: 'guardian of the Caldera', dungeon: 'volcano', boss: true },
  { label: 'Abandoned Fort', note: 'four at once', dungeon: 'fort', battle: 5 },
  { label: 'The Gatewarden', note: 'guardian of the Fort', dungeon: 'fort', boss: true },
  { label: 'The Ruins', note: 'Hestia comes along', dungeon: 'ruins', hestia: true },
  { label: 'The Reliquary', note: 'guardian of the Ruins', dungeon: 'ruins', boss: true },
  { label: 'The White Ox', note: 'the end of the road', stage: 'ox', opts: { kind: 'boss', bossId: 'white_ox', tier: 5, bg: 'manor', label: 'The White Ox' } },
];

function spar(bout) {
  const { state } = stageState(bout.stage || (bout.boss ? `${bout.dungeon}_boss` : bout.dungeon), { good: true });
  app.state = state;
  app.closeSheet(true);
  if (bout.opts) return app.go('combat', { opts: bout.opts, trial: bout });
  if (bout.hestia && !state.roster.includes('hestia')) state.roster.push('hestia');
  if (bout.hire) {
    const t = MERC_TEMPLATES[Math.floor(Math.random() * MERC_TEMPLATES.length)];
    state.hired.push({ ...t, kind: 'merc', uid: `merc_${t.id}`, template: t.id, maxHp: t.hp, exposed: null });
  }
  startExpedition(state, bout.dungeon);
  state.expedition.battle = bout.boss ? 6 : bout.battle ?? 3;
  state.expedition.node = bout.boss ? bossNodeIndex(bout.dungeon) : DUNGEONS[bout.dungeon].nodes.findIndex((n) => n.type === 'battle');
  startBattle(state);
  app.go('combat', { trial: bout });
}

function openBouts() {
  app.openSheet((close) =>
    h(
      'div.panel.sheet',
      h('div.sheet-head', h('div', h('h2', 'Sparring'), h('div.sub', 'Any fight, right now. Your journey stays where you left it.')), h('div.spacer'), btn('✕', close, { cls: 'small ghost' })),
      h('div.sheet-body', h('div.bouts', BOUTS.map((b) => btn(h('span.bout', h('b', b.label), h('small', b.note)), () => spar(b), { cls: 'small' })))),
    ),
  );
}

const title3d = {
  ...titleScreen,
  enter() {
    app.state = null;
    titleScreen.enter.call(this);
    app.ui.querySelector('.title-sub').textContent = 'a dim tale of Gehenna, in the round';
    const menu = app.ui.querySelector('.title-menu');
    const memories = [...menu.children].find((b) => b.textContent.includes('Memories'));
    menu.insertBefore(btn('Sparring', openBouts), memories || null);
  },
};

app.register('title', title3d);
app.register('story', storyScreen);
app.register('town', townScreen);
app.register('map', mapScreen);
app.register('trail', trailScreen);
app.register('combat', battle3d);
app.register('ending', endingScreen);
app.register('gameover', gameOverScreen);

// numbers, sparks and flashes belong in front of the figurines
const front = document.getElementById('over');
app.fx.draw = function draw(ctx, now) {
  FxLayer.prototype.draw.call(this, front.hidden ? ctx : front.getContext('2d'), now);
};

async function boot() {
  initDebug();
  app.init();
  const art = loadArt(new URL('../assets/art/', import.meta.url).href);
  try {
    await Promise.race([document.fonts.ready, new Promise((r) => setTimeout(r, 1500))]);
  } catch {
    /* fonts are a nicety */
  }
  await art;
  app.go('title', {}, { fade: false });
  // fetch the party while the player reads the menu
  const last = latestSave();
  warmUp(last ? loadGame(last.slot)?.state : null);
}

boot();

window.__clockwork = app;
