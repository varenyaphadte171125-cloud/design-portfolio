# Three Tropical Villas — Production Plan

Interactive 3D concept for three modern Balinese villas on plots 21, 22 and 23
(Vazre, Sattari, North Goa). This document covers the analysis, the design
concept, the technical architecture, the **credit-light** Luma / Higgsfield
asset list, and the staged implementation plan.

> Conceptual only. Every area, dimension, setback and structural decision must be
> checked by a qualified architect and structural engineer, and approved under
> the applicable Goa TCP / panchayat rules, before any construction.

---

## 1. Property analysis (Stage 1)

### What was analysed

| Source | Status | Findings |
|---|---|---|
| Layout sheet photo | ✅ analysed | Corners A–D; "6.00 m wide internal road"; "Existing road to plot – Vazre to Talekhol road"; plot areas readable; **dimension labels not legible** |
| Drone footage (Google Drive, 11 DJI Mini 4 Pro clips, 4K HEVC, 1 Dec 2024) | ✅ analysed | Clip 0012 fully; all 11 from Drive's full-HD preview frames (Drive's download limit blocked full clips). The cleared site is surrounded by **dense tropical forest**. The narrow black internal road runs straight off a winding existing road, with a hamlet near the road. A **large flat-topped mountain ridge** rises beyond the south end of the site (clip 0010). |
| Drone GPS telemetry | ✅ decoded | ≈ **15.6271° N, 74.0382° E**: Sattari taluka, North Goa. Clip 0012: camera heading ≈ 10°, gimbal pitch −84° (near-nadir), height ≈ 41 m |
| Viraaj Homes brochure (PDF) | ❌ not received | Not in the repository or the chat |
| Reference videos (presentation style) | ❌ not received | Not in the repository or the chat |

![layout](reference/layout-sheet-photo.jpg)

### Layout reading

- **West column** (D → C), 13 plots: 247, 375, 370, 370, 375, 325, 320, 320, 325, 320, **320 (21), 320 (22), 325 (23)** m².
- **East column** (A → B): 340, 370, 370, 370, 370, open space 779, 301, 400, 365, 325, 360 m².
- **Client plots:** the three blue plots near corner C are **21, 22 and 23**, the last three of the west column. Their east side fronts the 6 m internal road, which ends a few metres into plot 23's row. Plot 23's south edge (C–B) slants.
- **Consistency check:** with an assumed plot depth of 22 m, the west column totals ≈ 196 m and the east column ≈ 198 m. The areas agree with each other.

### Drone footage reading (clip 0012, nadir)

![drone](reference/drone-0012-nadir.jpg)

- Open, **dry-season grassland** in pink-gold tones on laterite soil.
- A **line of white survey pegs** marks a plot boundary.
- A dense **green scrub hedge** separates the plot from a **narrow asphalt road**.
- No buildings or coconut palms appear in this frame.

These tones and elements are what the 3D surroundings reproduce. **Per your
instruction, the surroundings stay as in the drone footage**: no invented
forest. Only the dull parts are cleaned up, the roads are rendered clean black,
and the **mountain view is the main attraction**.

---

## 2. Proposed 3D site arrangement (Stage 2)

All values live in `src/config/plots.ts` and can be edited.

| Item | Value | Basis |
|---|---|---|
| Plot depth (both columns) | 22 m | **Assumed, now cross-checked**: column lengths agree, and the drone frame at 41 m height measures ≈ 25 m from the survey-peg line to the road edge (22 m plot + 3 m shoulder) |
| Plot frontage | area ÷ 22 → 14.55 m (21, 22), 14.77 m (23) | Derived |
| Internal road | 6 m reserve: 4 m black asphalt with white edge lines, plus laterite shoulders | Printed on sheet |
| Existing road | 7 m | **Assumed** |
| North | Top of the sheet, ±10° | **Verified from drone telemetry**: the nadir clip faces heading ≈ 10°, with the road running up the frame and the plot strip on its west side, matching the sheet |
| Main mountain | Bearing ≈ 200° (south-southwest) | **From drone clip 0010**: the camera over the existing road, looking down the internal road, sees the ridge beyond the far end |
| Villa gardens | Raised 0.5 m on a laterite-edged platform | Design choice (monsoon drainage) |
| Compound walls | 1.2 m Goan laterite, car gate + pedestrian gate on the road side | Design choice |

Villas, pools and gardens stay strictly inside plots 21–23. The road layout is unchanged.

---

## 3. Architectural concept (Stage 3)

**Style:** modern Balinese tropical with Goan cues.
- White render, teak timber, ledge-stone cladding.
- Floor-to-ceiling glass, timber screens, deep eaves.
- Laterite compound walls, coconut palms and frangipani.

**One shared plan type** keeps the three villas a family. **Variations** give each its own identity:

| | Villa 1 · Areca (Plot 21) | Villa 2 · Champa (Plot 22) | Villa 3 · Kelapa (Plot 23) |
|---|---|---|---|
| Roof | Hipped, dark shingle | Flat, deep timber soffit, roof garden | Steep hipped shingle |
| Pool | Linear lap pool + stone spout wall, 2.8 × 8.5 m | Pool + raised spa, 2.8 × 7.5 m | Pool + sunken lounge ledge, 3.0 × 8.0 m |
| Orientation | Standard | Mirrored (parking sides alternate) | Standard |
| Timber tone | Mid teak | Light teak | Dark teak |

### Plot zoning (road on the east)

```
 rear boundary (west)                                             internal road (east)
 | garden + palms | POOL | timber deck |   VILLA 10 × 11 m   | front garden | parking + carport | gate
```

### Ground floor ≈ 110 m²

- Open-plan living (30 m²), dining (15 m²) and kitchen with island (15 m²). The living room opens through sliding glass onto the pool deck.
- Guest bedroom (20 m²) with attached bath, opening to the garden under a timber pergola.
- Entrance foyer with a timber pivot door, dog-leg stair, and utility/store.

### First floor ≈ 88 m² enclosed

- Master bedroom (30 m²) with walk-in wardrobe, bath with freestanding tub, and a cantilevered balcony over the pool (≈ 11 m²).
- Bedroom 2 (20 m²) with attached bath.
- Front roof terrace (22 m²) with timber pergola and planters.

**Total:** 3 bedrooms and 3 bathrooms, ≈ 198 m² built (concept). Plans and room areas appear in the app under **Plans**, generated from `src/config/villas.ts`, the same data that builds the 3D model.

---

## 4. Technical architecture (Stages 6–9)

```
websites/goa-villas/
  src/
    config/        plots.ts (site, plots, assumptions) · villas.ts (plan, facades, variants) · project.ts
    state/         store.ts (zustand: mode, villa, view, room, level, evening, overlays, quality)
    components/
      Experience/    Canvas, adaptive quality, post-processing, shader pre-compile
      Terrain/       ground, black roads, plot boundaries, survey pegs, corner labels, planting
      Landscaping/   instanced palms / scrub / frangipani, Ghats mountain backdrop
      PlotSelection/ hit volumes, glowing boundaries, floating plot cards
      Villas/        Villa assembly, facades with real openings, roofs, slabs, stair
      Interiors/     room furniture, room hotspots
      SwimmingPools/ pool basin + animated water shader
      CameraSystem/  intro flight, plot fly-to, elevations, 360° orbit, room cameras
      Cinematic/     film shot manifest (12 shots)
      Interface/     loader, floating controls, plans overlay, film player, info
    lib/           procedural textures, materials, placement helpers
  public/videos/   Higgsfield shots go here (see §5)
  public/models/   optional GLB upgrades (furniture, palms)
```

- **Stack:** React 19, TypeScript, Vite 7, three.js r187, React Three Fiber 9, drei 10, postprocessing.
- **Geometry is real and procedural**, generated from the config files. No videos or images stand in for 3D.
- **Performance:**
  - Instanced vegetation: one draw call per species.
  - Procedural textures, so there are no image downloads.
  - Shadow frustum follows the focus, with a 2048 map on high quality and 1024 on low.
  - Interior point lights only in the focused villa, at evening.
  - `PerformanceMonitor` drops DPR, shadows and bloom on slow GPUs; touch devices start at a lower DPR.
- **Build:** ≈ 425 KB gzipped JS, no runtime asset downloads (Google Fonts optional).

---

## 5. Luma AI & Higgsfield — credit-light asset plan (Stages 4–5)

**Neither account can be operated from here.**
- Luma is not connected to this session.
- The Higgsfield connector can only browse workspaces and check balance. It cannot generate.

You run each generation manually. To **save credits**:
- Generate **once per item in draft / standard quality**, and upscale only the keepers.
- Make **one** consistent hero villa image and reuse it as the reference for everything else.
- Use your **real drone footage for the aerial shots** (zero credits).
- Skip anything the interactive 3D already shows well.

### 5a. Luma (images): 6 generations total

Use Luma **Photon** in image mode, **16:9**, one generation each, draft first. Upload the reference images listed.

| # | Output file → `public/textures/refs/` | Upload as reference | Prompt |
|---|---|---|---|
| L1 | `villa-hero-day.jpg` | App screenshot `docs/reference/app-villa-rear.jpg` + a brochure exterior page | *Photorealistic architectural photograph of a two-storey modern Balinese tropical villa in Goa, India: white rendered concrete, natural teak timber screens and soffits, dark shingle hipped roof with deep eaves, floor-to-ceiling glass, ledge-stone cladding, cantilevered first-floor balcony with glass railing, linear swimming pool with timber deck in the foreground, coconut palms and frangipani, laterite compound wall, green Western Ghats mountains in the background, soft afternoon light, no people, no text* |
| L2 | `villa-hero-evening.jpg` | L1 result | *Same villa and camera as reference, golden hour: warm interior lights glowing through the glass, illuminated turquoise pool, garden bollard lights, orange-pink sky over green mountains, photorealistic, no text* |
| L3 | `masterplan-aerial.jpg` | `docs/reference/app-overview.jpg` + one drone still | *Photorealistic drone aerial of three adjacent two-storey modern Balinese villas in a row, each with its own swimming pool, lawn, palms and laterite compound wall, beside a clean black asphalt internal road, surrounded by dry golden grassland and green scrub exactly as in the reference, green mountain range on the horizon as the main view, late-afternoon light, no extra buildings, no text* |
| L4 | `living-room.jpg` | L1 + a brochure interior page | *Luxury tropical living room, double sliding floor-to-ceiling glass opening to a pool deck, teak ceiling and joinery, ledge-stone feature wall, linen sofas, terrazzo floor, indoor plants, soft daylight, photorealistic, no text* |
| L5 | `master-bedroom.jpg` | L1 + a brochure bedroom page | *Luxury master bedroom, teak headboard wall, white linen bed, floor-to-ceiling glass to a balcony overlooking a pool and coconut palms, mountains in the distance, warm natural light, photorealistic, no text* |
| L6 | `bathroom.jpg` | L4 | *Tropical luxury bathroom, freestanding white stone bathtub, teak vanity, ledge-stone wall, large window to greenery, soft light, photorealistic, no text* |

Optional (only if credits remain): **Luma Genie** text-to-3D for small props such as a lounger, planter or parasol, exported as **GLB** into `public/models/`. Buildings stay procedural, because AI 3D buildings are not dimensionally reliable.

### 5b. Higgsfield (video): 8 generations, plus 4 shots from your own drone footage

Use **image-to-video**, **16:9**, **5 s**, standard quality, **one take each**. Pick the camera-motion preset named per shot. Export as **MP4 (H.264, 1920 × 1080, ≤ 8 Mbps)** and save into `public/videos/` with the exact file name. The in-app **Film** player picks them up automatically.

| Shot | File | Source | Motion | Prompt |
|---|---|---|---|---|
| 1 High-altitude | `shot-01-high-altitude.mp4` | **Your drone clip**, trimmed (0 credits) | — | — |
| 2 Approach | `shot-02-approach.mp4` | **Your drone clip**, trimmed (0 credits) | — | — |
| 3 Three-villa reveal | `shot-03-reveal.mp4` | L3 | Drone push-in | *Slow cinematic drone push toward three modern Balinese villas with pools, mountains behind, keep architecture and road unchanged, no extra buildings, no text* |
| 4 Villa orbit | `shot-04-orbit.mp4` | L1 | Orbit / arc | *Smooth slow orbit around the villa, consistent geometry, photorealistic* |
| 5 Pool | `shot-05-pool.mp4` | L1 | Low dolly | *Low gliding shot across the pool water toward the villa, gentle ripples, palms swaying* |
| 6 Entrance | — | — | — | **Skipped to save credits.** The app's front view covers it. |
| 7 Living room | `shot-07-living.mp4` | L4 | Slow dolly-in | *Slow dolly into the living room toward the glass and pool, soft daylight* |
| 8 Bedroom | `shot-08-bedroom.mp4` | L5 | Slow pan | *Slow pan across the master bedroom to the balcony view of pool and mountains* |
| 9 First floor | — | — | — | **Skipped.** Shown in the 3D cut-away. |
| 10 Sunset | `shot-10-sunset.mp4` | L2 | Crane up | *Slow crane up from the pool revealing the villas and mountains at golden hour* |
| 11 Night | `shot-11-night.mp4` | L2 | Slow push | *Blue-hour push toward the illuminated villa and glowing pool* |
| 12 Final aerial | `shot-12-final-aerial.mp4` | **Your drone clip**, pull-back (0 credits) | — | — |

Add to every Higgsfield prompt: *no text, no logos, no people, no extra buildings,
keep the road and plot layout unchanged, no distorted geometry.*

Total: **6 Luma images + 8 Higgsfield clips**, instead of 16 + 12.

---

## 6. Step-by-step implementation plan

| Stage | Work | Status |
|---|---|---|
| 1 Reference analysis | Layout photo, drone GPS and frames | ✅ partly done: 10 drone clips, brochure and reference videos outstanding |
| 2 Site model | Plots, roads, boundaries, pegs, surroundings as per footage, mountains | ✅ conceptual (assumed depth) |
| 3 Architecture | Shared plan, 3 variants, pools, gardens, parking, plans | ✅ concept |
| 4 Luma | 6 reference images (§5a) | ⏳ you run them |
| 5 Higgsfield | 8 clips + 4 drone edits (§5b) | ⏳ you run them |
| 6 Interactive 3D | Intro flight, plot selection, switching, labels | ✅ built & tested |
| 7 Walkthrough | Elevations, 360°, cut-aways, room hotspots, interior cameras | ✅ built & tested |
| 8 Cinematic | Film player + manifest, waiting for files | ✅ wiring done; videos pending |
| 9 Optimisation | Adaptive quality done; real-device tablet test pending | ⏳ |
| 10 Delivery | Deploy (e.g. Vercel), final QA | ⏳ |

### Next stage once inputs arrive

1. **Drone footage:** extract frames from all 11 clips and confirm the mountain direction, neighbouring land and vegetation, then tune the surroundings to match.
2. **Survey drawing:** replace the derived plot polygons with surveyed corner coordinates.
3. **Brochure:** refine facades, materials and interiors in `villas.ts`.
4. Drop in the Luma references (material tuning) and the Higgsfield clips.
5. Test on a real tablet and phone, then deploy.

## 7. Information still needed

1. **The other drone clips.** Google Drive hit its download quota. Either re-share later, or upload 2–3 key clips (≈ 30 s each, or 1080p exports) somewhere this session can reach.
2. **Viraaj Homes brochure PDF:** it's on your computer's Downloads folder. Attach it in the chat, or share that folder with this session (see the README).
3. **Your reference videos** for the presentation style.
4. **Survey / layout drawing with legible dimensions**, or the plot corner coordinates.

