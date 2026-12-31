# Datta Stambhah: a concept tower

A scroll walkthrough and property page for an imagined 28-floor riverside tower, made as a concept for Datt Construction & Developers. *Stambhah* (स्तम्भः) is Sanskrit for a pillar. The sun goes down as you scroll, and the tower lights up at dusk.

Open `index.html` in a browser. It is plain HTML, CSS and JavaScript with no build step. Keep it beside `../datt-construction/`, which the contact button links to.

## How it was made
It follows the nine steps in Effectus Media's *Real estate films with Claude*. Everything pictured was modelled and rendered in Blender from the scripts in `film/`; no photographs or outside 3D models were used.

| File | What it holds |
| --- | --- |
| `film/scene.py` | The tower, the furnished home, the land, the materials and the light |
| `film/route.py` | The camera route and the angle of each still. Change the film here |
| `film/land.py` | The surroundings: river, banks, town, trees, bridge, temple, mist and lamps |
| `film/keys.json` | The 198 route positions to render, spaced so the picture moves evenly between them |
| `film/render.py` | Renders stills or frames |
| `film/depth.py` | Saves how far away everything is in each frame, and where the glass is |
| `film/assemble.py`, `tween.py`, `sprites.py` | Build 960 evenly paced film frames from 198 rendered ones, using that depth, and add birds, dust and insects |
| `film/encode.py` | Makes the video file and its index |

```bash
pip install bpy OpenEXR opencv-python-headless
```

```bash
cd film && python render.py stills ../out/stills 1260 840 32
```

```bash
cd film && python render.py frames ../out/frames 1600 1066 16 0 198 1
```

The last three numbers are first frame, end and step. A frame that already exists is skipped, so a stopped render carries on where it left off. Then build the film (this needs `ffmpeg`):

```bash
cd film && python depth.py ../out/depth 1600 1066 0 198 1 && python depth.py ../out/depth 1600 1066 0 198 1 glass
```

```bash
cd film && python assemble.py pace ../out/depth ../out/pace.json 960
```

```bash
cd film && python assemble.py frames ../out/depth ../out/frames ../out/pace.json ../out/film 1600 1066 0 960
```

A few film frames pass too close to a frame or railing to be built from their neighbours. Render those with `render.py film` (117 to 121 and 727 to 733 in this film) and give `assemble.py frames` that folder as its last argument.

```bash
cd film && python encode.py ../out/film ../out/pace.json ../film 1600 26 && python encode.py ../out/film ../out/pace.json ../film-small 840 28
```

## Status
- `stills/`: finished pictures
- `film.mp4`, `film-small.mp4`: the film for computers and for phones. The `.json` beside each one tells the page where every frame is
- `frames/`: 120 pictures for browsers that cannot decode the film

Fonts: Tiro Devanagari Marathi and Anek Latin, both under the SIL Open Font License.
