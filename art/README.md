# Extra art

Standalone pixel art of Clockwork's cast and world. None of it is used by the game.

| Folder | What |
| --- | --- |
| `portraits/` | Alice, Mitzi, Victoria, Hestia and Charon, each with a backdrop from the game. 96×96 originals and 768×768 (8×) copies, as PNG and Paint Shop Pro (`.psp`). `cast_lineup.png` shows all five. The `_transparent` files are the same portraits without the background. |
| `watch/` | *Through the Watch*: Alice falling through the pocket watch into Gehenna. 128×128 and 1024×1024 (8×) as PNG and `.psp`, plus a looping animated GIF. |
| `src/` | The Python scripts that draw the portraits and the watch, and the PSP converter. |
| `renders/` | The cast as 3D figurines, modelled and rendered in Blender: for each character a front view, a `_face` close-up, a `_back` view and a `_transparent` cut-out (1200×1600), plus `cast.png` with all five (2560×1200). Each `.blend` is that character's front-view scene, ready to open and render. Hestia's other forms are here too: `hestia_unveiled`, `hestia_ascendant`, `white_ox` and `white_ox_open`, with `forms.png` showing the whole change. |
| `animations/` | Looping animations: nine of each figurine, four of each of Hestia's other forms, and two of each of Alice's later looks, as `.mp4` (540×720) and `.gif` (360×480), 12 frames a second. Each `.blend` holds the posable skeleton, the facial expressions and all the keys, at 24 frames a second. |
| `blender/` | The Python scripts that build and render those figurines. |

## Redrawing

The scripts need Python 3 and Pillow. Each one writes its PNGs, with and without the background, into the folder you give it:

```bash
python3 art/src/hestia.py art/portraits
python3 art/src/watch.py art/watch
```

The portrait scripts share `pix.py` (drawing primitives) and `bust.py` (faces, eyes and hair). To make Paint Shop Pro copies of any PNGs (transparency is kept):

```bash
python3 art/src/to_psp.py art/portraits art/portraits/hestia_portrait.png
```

## Rendering the figurines

The models are built entirely in code, from the sprites and portraits in `references/Art`. They need Python 3.13, Pillow and Blender's own Python module (5.3), not the Blender app:

```bash
pip install bpy pillow
python3 art/blender/render.py alice --out art/renders
python3 art/blender/render.py cast --out art/renders
```

Add `--view face`, `back` or `side` for other angles, `--transparent` to drop the backdrop, `--save` to write the `.blend` too, and `--scale 0.4 --samples 12` for a quick preview. `cast.py` holds the characters, `face.py` paints their faces, and `kit.py` has the modelling helpers.

To animate a character (this also needs `ffmpeg`):

```bash
python3 art/blender/render.py mitzi --animate --step 2 --scale 0.45 --samples 16 --out art/animations
```

`--step 1` gives the full 24 frames a second, and `--only 24,60` writes just those frames as stills. The movements are short lists of timed poses in `motion.py`; `rig.py` builds the skeletons. Hair and skirts follow on springs, so changing a pose is enough. In a `.blend`, switch faces with the `face: …` values in the head's material.

| | `--animate` on its own | and by name |
| --- | --- | --- |
| Alice | Peers at the watch until its hands run away with themselves, and jumps. | `wave`; `twirl`; `ponder`, until an idea arrives; `skip`; `curtsy`, and nearly topple; `swing` the watch until everything spins; `peek` round corners; `shiver` |
| Mitzi | Yawns, stretches, dozes off on her hammer, starts awake and laughs it off. | `wink`, tongue out; `giggle`; `lift`, one-handed, up onto her shoulder, and a yawn under it; `cat`, since she has the ears; `kiss`; `spin` the hammer and yawn while it goes; `pout`; `dance` |
| Victoria | Sweeps the dark on both sides, then grounds her spear. | `wine`, eyes shut, off duty; `hair_toss`; `challenge` at spear point; `salute`; `guard`, between you and her sister; `soften`, until she is caught; `rose`; `laugh`, then a very straight face |
| Hestia | Prays, serene, until the candle flares and for a moment her eyes turn red. | `bless`; `laugh`, quietly at first; `snuff`, and what the dark shows; `hush`; `knock` three times, and be answered; `offer` a light; `hymn`; `tilt`, further than a neck should |
| Charon | Flips a ferryman's coin, winks, and rattles her patient in its jar. | `smirk`; `shrug`; `bow`; `examine` her patient; `juggle` the jar; `ferry`, on a river that dried up; `cackle`; `pronounce` you dead |
| `alice_short` | Looks down at what she cut off, closes her fist on it, and is done looking. | `startle`: a sound behind her, and the watch goes up |
| `alice_patch` | Turns until her good eye has you, and waits. | `stand`, between you and everyone behind her |
| `hestia_unveiled` | The same prayer, without the mask. | `stare`; `flare`, as the flame climbs to meet her; `toss`, horns first |
| `hestia_ascendant` | Lifts off the ground, arms open. | `unfold`; `sing`, with the loose pages circling; `land` on both hooves |
| `white_ox` | Breathes. | `toll`, its own bell; `shelter`, under its wings; `listen` |
| `white_ox_open` | Wakes. | `bellow`; `loom`; `paw` the ground, three times |

For example, `render.py victoria --animate wine`.

## Alice, later on

Two designs follow the story (`volcano_hazard` and `ruins_trap` in `js/story/script.js`). Render them by name, or all three stages side by side with `render.py alice_change`.

| | |
| --- | --- |
| `alice_short` | After the Caldera. She has sawn her singed hair off at the jaw, and what she cut is still in her hand. One bow burned; there is soot on her cheeks. No more wide-eyed wonder: chin up, mouth set. |
| `alice_patch` | After the ruins. An eyepatch over her left eye, with Mitzi's stitches. A button and the headdress are gone, the colours have dulled, and she holds the watch out in front of her like a weapon. Head lowered, very still. |

## Eyes and hair

`face.py` paints each eye in layers and writes two more pictures beside the face: `_deep`, how far the iris lies under the surface, and `_glow`, the light a red eye sheds. `picture()` in `kit.py` uses them so that the iris slides under its lids as the head turns; `deepEyes()` in `gallery/gallery.js` does the same in the browser. Any iris whose middle colour is a strong red glows.

Hair is matte. Its shine is painted into the locks, as a band around the crown.

## Hestia's other forms

`forms.py` builds what is under the habit, after the game's own White Ox (`js/art/creatures.js`) and the scene at the Manor. Render one by name, or all of them side by side with `render.py forms`.

| | |
| --- | --- |
| `hestia_unveiled` | Red eyes, ivory horns, an ox's ears; the cross at her neck has become a bell and the candle burns red. |
| `hestia_ascendant` | The habit splits like a seed husk. Hooves, a halo, and the first hymn-sheet wings. |
| `white_ox` | The White Ox. Her hair, her fringe and her gold cross are still there, and the habit lies over its back. Its eyes stay closed: it does not need them for you. |
| `white_ox_open` | The ending, when it opens them. |

## The gallery

`gallery/` is a web page that shows the figurines live, at <https://clockwork-gallery-zeta.vercel.app>. Vercel redeploys it whenever `gallery/` changes on `main`. `web.py` exports a character for it, with all her animations baked into one `.glb` and her faces beside it:

```bash
python3 art/blender/web.py alice gallery/models
```

Every name `render.py` knows works, except `cast`, `forms` and `alice_change`. To list a new animation on the page, add it to `CAST` (or `FORMS`, for Alice's later looks and Hestia's other forms) in `gallery/gallery.js`. Its sounds go in `CUES` in `gallery/sound.js`, timed to the same seconds as its tracks.
