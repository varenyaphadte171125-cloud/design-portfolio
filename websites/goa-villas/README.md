# Three Tropical Villas — Interactive 3D (Goa)

A full-screen, interactive 3D concept for three modern Balinese villas on plots 21, 22 and 23 (Vazre, Sattari, North Goa).

- Fly in over the site, which shows the surroundings from the drone footage with the mountain range as the backdrop.
- Pick a plot and explore its villa from every side, including a 360° orbit.
- Cut the villa open, then walk room by room.
- Switch between day and golden hour.

**Full analysis, design concept, Luma/Higgsfield asset list and stages:** [`docs/PRODUCTION_PLAN.md`](docs/PRODUCTION_PLAN.md)

![overview](docs/reference/app-overview.jpg)

## Run it

```bash
npm install
npm run dev        # http://localhost:5173
npm run build      # static site in dist/ — host anywhere
```

## Edit it

| What | Where |
|---|---|
| Plot areas, depth, roads, north, mountain direction | `src/config/plots.ts` |
| Floor plan, rooms, facades, per-villa roof/pool/timber | `src/config/villas.ts` |
| Title / intro / disclaimer text | `src/config/project.ts` |
| Film shots (Higgsfield exports) | `public/videos/` — names in `src/components/Cinematic/shots.ts` |

Conceptual only: dimensions are derived from a photographed layout sheet, so verify everything with a qualified architect and engineer.
