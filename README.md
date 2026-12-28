# Clockwork

*A dim pixel-art RPG set in Gehenna, the underground afterlife.*

Alice finds an old pocket watch in a drawer of broken things. One evening it opens by itself, and she falls through it into **Gehenna**, a town under a sky of stone where milk is the export, faith is the import, and nobody believes Charon when she says they're all dead. Two sisters (Victoria, who never lets go, and Mitzi, who never has to) walk the road with her. Hestia, keeper of the White Ox gospel, waits at the end of it. In between, the town has its own stories: Horace, the last clock-keeper, who hasn't blinked in forty years; Bede, who has driven the milk up the long road every morning for thirty, and never once seen who takes it.

## Play

**GitHub Pages:** <https://pawsp7.github.io/Clockwork/>

Or run it locally (ES modules need a server, not `file://`):

```bash
npm start
```

Then open <http://localhost:4173>.

Everything is self-contained: no build step, no dependencies, fonts are bundled, and the music, sound effects and each character's dialogue voice are synthesized live.

## How it plays

**The watch.** Each round Alice can glimpse one enemy's next move (two once her watch is reforged to level 3): *Attack*, *Guard*, *Idle* and, for bigger things, *Summon*, *Sweep* or *Toll*.

**Everyone acts.** Give each party member an order and a target:

| Order | What happens |
| --- | --- |
| **Strike** | Damage the target. If it attacks this round, you trade blows. If it guards, the strike is wasted. |
| **Guard** | If the target attacks, nothing gets through, except the extra from your own weakness. |
| **Study** | Mitzi notes one feature: eye colour, body shape or limb count. (Always key 5, so 1–4 mean the same order for everyone.) |
| **Item** | Salves, Panacea, Smelling Salts. |

**The cart.** Attacks nobody engaged hit your **supplies** instead, one blow at a time. Supplies also drain by one per traveller for every step and every battle. You leave town with 100. At zero, the party falls.

**Auto battle.** Press **A** (or *Auto*) and everyone repeats the last order you gave them, round after round and fight after fight: same action, same gem, same enemy, or whoever has taken its place. Anyone without an order yet strikes. It never uses items, and it hands back control when someone falls, when supplies drop to 25, at a guardian, or as soon as you give an order yourself.

**Elements.** Water beats Fire, Fire beats Earth, Earth beats Electric, Electric beats Water. Imbuing a strike with a gem costs mana, and using an element leaves the user *exposed* to its counter for the next round. That applies to enemies too.

**The notebook.** There are 36 creatures, one for every eye/shape/limb combination. They start as shadows. Whatever you see a creature do is written next to every feature you know. When the notes for an enemy's known features agree, the notebook predicts its attack, and the watch shows the prediction. Learn all three features and that species is named on sight forever after.

**Lore.** The Notebook's **Codex** fills in as you travel: people, places, the faith of the White Ox and the Old Faith of the clock, plus pages found in caches. Campfires and quiet stretches of the trail start conversations of their own, and between fights the trail shows you a glimpse of the place. Ask Charon about the town at her Clinic, and listen to the Pub's gossip, which changes with what you have done.

**Between expeditions.** Each chapter opens with a title card, and every return to town is a full evening, a night at the Inn and a morning before the road calls again. When someone in town has something to say, a **…** hangs over their door; step inside to hear it. These conversations are optional and never change the rules, but each one only lasts until you sleep or set out. They fill the Codex, colour later scenes (Horace's bell, Bede's brother, Mitzi's Thursdays) and add a closing card about the town to the endings that leave it behind.

**Gehenna.** Rest at the **Inn** to recover and let the story move on. Hire mercenaries and take odd jobs at the **Pub**: mingle for new faces, bargain at your peril, and finish a job if you took someone on a free trial. Reforge weapons, buy gems, widen bracelets and craft armour at the **Smithy**. Buy remedies (and unsolicited advice) at Charon's **Clinic**.

## The road

1. **Prologue**: a drawer of broken things, two thugs, and a tutorial in reading the future.
2. **Dead Woods**: Mitzi won't fight. How you talk to her decides when she learns to study.
3. **The Caldera**: Mitzi swings a hammer. Your words set her strength for the rest of the game. Alice's hair doesn't survive.
4. **Abandoned Fort**: Victoria keeps stepping in front of her sister. Your answers decide whether she keeps doing it, stops, or learns to help.
5. **The Ruins**: Hestia guides you, listening to your orders less and less. Were you suspicious enough? Alice's eye pays for it either way.
6. **The last night & the Manor**: one conversation to change a mind, then the White Ox.

Endings are composed from every arc: Alice's fate, each sister's, a word from Charon, and the Ox. Choices tell you when they matter (▲ / ▼), and key moments in every dungeon have their own illustrations. Revisit them from **Memories** on the title screen.

## Controls

Everything can be played with the mouse or with the keyboard alone.

| Where | Keys |
| --- | --- |
| Anywhere | **Esc** options menu (save, load, settings, controls). **Tab / Shift+Tab** and **↑ ↓** move between buttons, and **Enter** presses them. |
| Dialogue | **Enter / Space** next line · **1–9** or **↑ ↓ + Enter** choose · **A** auto-advance · **L** backlog |
| Gehenna | **1–5** Inn · Pub · Church · Smithy · Clinic · **M** leave town · **P** party · **N** notebook |
| Map | **← → ↑ ↓** pick a destination · **Enter** set out · **B** back |
| Trail | **Enter** continue (conversations start on their own) · **P** · **N** |
| Combat | **V** then a number: glimpse an enemy · **1–5** Strike / Guard / Item / Wait / Study, then the enemy's (or ally's) number · **G** cycle gem · **X** then a number: examine · **Tab** next member · **Backspace** cancel · **Enter** end turn, then **Enter / Space** for each blow as it lands · **S** speed up (blows play out by themselves) · **A** auto battle |

**Saving.** Open the menu with **Esc**. There are three slots plus the autosave, and you can save in town, on the trail, or mid-fight while giving orders. If the party falls, the watch can rewind you to the morning you set out. Battle speed, *Speed up battles* and text speed are in Settings.

## Art

The character art for Alice, Mitzi, Victoria and Hestia comes from [`references/Art`](./references/Art), stored at native size in `assets/art`. Alice's portrait and Hestia's sprite are built from those same pixels by re-colouring and patching, and Hestia's expressions come from the frames of her own animation. Charon's portrait is painted in code to match (`js/art/charon.js`), as are the townsfolk's lantern-lit silhouettes (`js/art/portraits.js`), the creatures, backdrops and event illustrations. `dev/moods.html` previews every expression.

## Studio

**Clockwork Studio** is a pixel-art editor for drawing and editing the game's art, in the game's own colours: <https://pawsp7.github.io/Clockwork/studio/>, or <http://localhost:4173/studio/> after `npm start`. Like the game, it is plain ES modules with no build step, and nothing leaves your browser.

- **Tools:** pencil (with pixel-perfect lines), eraser, fill, line (Shift snaps to clean 1:1, 2:1 and 3:1 angles), rectangle, ellipse, dither (Bayer patterns that tile), shade (steps a pixel along the palette's ramp), eyedropper, marquee, magic wand, move and hand. Brushes go up to 32px, square or round, with left/right and top/bottom mirroring.
- **Layers and frames:** layer opacity, visibility and locking; an animation timeline with per-frame timing, onion skin and a looping preview; tiled preview for seamless tiles.
- **The game's art:** *File › Open Clockwork art* opens a copy of any sprite, portrait or the watch piece (walk cycles and Hestia's blink open as frames). The preset palettes are taken from the cast's own pixels (`studio/tools/palettes.py`) and sorted into ramps. Opening a scaled-up image, like the 16× files in `references/Art` (animated GIFs included), offers to shrink it back to its real pixels.
- **Files:** export PNG at any whole-number scale, sprite sheets, animated GIFs and Paint Shop Pro `.psp` files with their layers (the same format as `art/src/to_psp.py`). Palettes load and save as `.gpl`, `.pal` (JASC, Paint Shop Pro's own) and `.hex`. Projects save as `.studio.json`, and open drawings autosave in the browser.

Press **?** in the Studio for every shortcut.

## Clockwork 3D

The same game with its battles fought by the figurines: <https://pawsp7.github.io/Clockwork/3d/>, or <http://localhost:4173/3d/> after `npm start`. The story, rules, town and controls are the main game's own code; only the battlefield is different. **Sparring** on the title screen starts any fight right away.

- **The party** are the gallery's models and change with the story like their sprites do (Alice loses her hair, then her eye). Alice's watch unfolds into the sword, whip or wand it was reforged as.
- **Everyone else** has no figurine, so `3d/creatures.js` builds them in code: the 36 creatures (which still hide whatever the notebook doesn't know), the four guardians, the thugs, the hired blades and the Hollow Faithful. The White Ox is its own figurine.
- **Saves are separate** from the main game's. Without WebGL, battles fall back to the pixel version.
- `3d/models/` holds lighter copies of `gallery/models/`. After changing a figurine, run `3d/tools/slim.mjs` again.

## Figurines

The cast also exist as 3D figurines, modelled and animated in Blender. The gallery shows them live in the browser, every animation included: <https://pawsp7.github.io/Clockwork/gallery/>, or <http://localhost:4173/gallery/> after `npm start`. Hestia's page goes all the way to the White Ox. The models and renders are described in [`art/README.md`](./art/README.md).

## Development

**Debug mode.** Open the game with `?debug` in the URL, e.g. <https://pawsp7.github.io/Clockwork/?debug>. Then press **`** (backtick), or use the Esc menu or the title screen, to:
- jump straight to any stage: each town visit, each dungeon's entrance or guardian, the last night, the White Ox, or the ending (as a good or a bad run);
- use cheats: win the current fight, skip to the guardian, heal, fill supplies, add coins and gems, identify every creature, reveal the Codex;
- replay any story scene with the current save.

The setting is remembered in your browser; `?debug=0` turns it off.


```bash
npm test          # rules, story wiring, battle playback, full headless playthroughs, and the Studio's pixel code
npm run sim       # balance: supplies left per dungeon over 20 seeded runs
npm run balance   # per-battle rounds and supply loss
```

```
js/
  core/     rng, procedural audio
  data/     heroes, monsters (36 + bosses), items, dungeons
  game/     pure rules: combat, notebook, expedition, town, story runner, endings
  story/    the script, every line and branch; town conversations (talks.js); the lore (codex, Charon's answers, gossip)
  art/      reference-art pipeline, creatures, painted backdrops, event illustrations, effects
  ui/       app shell, screens, sheets
tests/      node:test suite + a headless driver that can play the whole game
dev/        art preview pages (sprites, portraits, creatures, scenes)
gallery/    the 3D figurine viewer (three.js is bundled in lib/)
3d/         Clockwork 3D: the main game with figurines in its battles
studio/     Clockwork Studio, the pixel-art editor
  js/core/  pure pixel code: raster tools, documents, undo, GIF, PSP, palettes (tested under Node)
  js/ui/    canvas, panels, dialogs, menus
```

The game's rules live in `js/game` and never touch the DOM, so the test suite can play the whole story, from the prologue to the White Ox, under Node.

The original design notes are in [`references/Clockwork Game Concept.txt`](./references/Clockwork%20Game%20Concept.txt).
