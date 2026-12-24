# Extra art

Standalone pixel art of Clockwork's cast and world. None of it is used by the game.

| Folder | What |
| --- | --- |
| `portraits/` | Alice, Mitzi, Victoria, Hestia and Charon, each with a backdrop from the game. 96×96 originals and 768×768 (8×) copies, as PNG and Paint Shop Pro (`.psp`). `cast_lineup.png` shows all five. The `_transparent` files are the same portraits without the background. |
| `watch/` | *Through the Watch*: Alice falling through the pocket watch into Gehenna. 128×128 and 1024×1024 (8×) as PNG and `.psp`, plus a looping animated GIF. |
| `src/` | The Python scripts that draw the portraits and the watch, and the PSP converter. |
| `renders/` | The cast as 3D figurines, modelled and rendered in Blender: for each character a front view, a `_face` close-up, a `_back` view and a `_transparent` cut-out (1200×1600), plus `cast.png` with all five (2560×1200). Each `.blend` is that character's front-view scene, ready to open and render. |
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
