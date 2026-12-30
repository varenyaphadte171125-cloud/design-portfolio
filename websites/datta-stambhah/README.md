# Datta Stambhah: a concept tower

A scroll walkthrough and property page for an imagined 28-floor riverside tower, made as a concept for Datt Construction & Developers. *Stambhah* (स्तम्भः) is Sanskrit for a pillar. The sun goes down as you scroll, and the tower lights up at dusk.

Open `index.html` in a browser. It is plain HTML, CSS and JavaScript with no build step. Keep it beside `../datt-construction/`, which the contact button links to.

## How it was made
It follows the nine steps in Effectus Media's *Real estate films with Claude*. Everything pictured was modelled and rendered in Blender from the scripts in `film/`; no photographs or outside 3D models were used.

| File | What it holds |
| --- | --- |
| `film/scene.py` | The tower, the furnished home, the land, the materials and the light |
| `film/route.py` | The camera route and the angle of each still. Change the film here |
| `film/render.py` | Renders stills or frames |

```bash
pip install bpy
```

```bash
cd film && python render.py stills ../out/stills 1260 840 32
```

```bash
cd film && python render.py frames ../out/frames 1260 840 20 0 240 1
```

The last three numbers are first frame, end and step. A frame that already exists is skipped, so a stopped render carries on where it left off.

## Status
- `stills/`: finished pictures
- `frames/`: the film at 1260 × 840, numbered 000 to 239. Odd numbers are still being rendered; until they are in, `STEP` in `script.js` is 2

Fonts: Tiro Devanagari Marathi and Anek Latin, both under the SIL Open Font License.
