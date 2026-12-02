/**
 * SITE & PLOT CONFIGURATION
 * -------------------------------------------------------------
 * Everything here is EDITABLE and CONCEPTUAL.
 *
 * Source: phone photograph of the layout sheet (corners A, B, C, D;
 * "6.00 m wide internal road"; "Existing road to plot – Vazre to Talekhol road").
 * Only the plot AREAS are readable on the photo. Dimension labels are not
 * legible, so every length below is DERIVED, not surveyed:
 *
 *   frontage (m) = area (m²) / ASSUMED_PLOT_DEPTH
 *
 * With a 22 m depth, both columns add up to ~196–198 m, so the areas are at
 * least consistent with each other. Replace with the survey drawing values
 * (polygon corner coordinates) as soon as they are available — every scene
 * object reads from this file.
 *
 * World axes: x = east (right on the sheet), z = south (down on the sheet),
 * y = up. 1 unit = 1 metre. The top of the sheet is north (±10°) — VERIFIED
 * from drone telemetry: clip 0012 is a nadir shot with camera heading ≈ 10°,
 * showing the road running up the frame with the plot strip on its west side.
 * The same frame (41 m altitude) measures ≈ 25 m from the survey-peg line to
 * the road edge, consistent with a 22 m plot + 3 m road shoulder.
 */

export type Vec2 = [number, number] // [x, z]

export interface Plot {
  id: string
  /** number printed on the layout sheet */
  sheetNo: string
  area: number
  polygon: Vec2[]
  /** one of the three villa plots */
  selected?: boolean
  openSpace?: boolean
}

export const ASSUMPTIONS = {
  plotDepth: 22, // m, west & east columns (not legible on photo)
  internalRoadWidth: 6, // m, printed on the sheet: "6.00 m wide internal road"
  existingRoadWidth: 7, // m, assumed
  northIsUp: true, // verified ±10° from drone telemetry (heading 10°)
  /** Bearing (deg, 0 = north/up, 90 = east) of the main mountain. From drone clip 0010
   *  (camera over the existing road looking down the internal road, i.e. south): a large
   *  flat-topped ridge rises beyond the south end of the site, centre-right of frame. */
  mountainBearing: 200,
  gps: { lat: 15.6271, lon: 74.0382, source: 'DJI Mini 4 Pro telemetry, clip DJI_20241201124749_0012' },
}

const D = ASSUMPTIONS.plotDepth
const R = ASSUMPTIONS.internalRoadWidth
export const ROAD_X0 = -R / 2
export const ROAD_X1 = R / 2
export const WEST_X0 = ROAD_X0 - D
export const EAST_X1 = ROAD_X1 + D
export const SITE_NORTH_Z = -98

/** West column, top (D) to bottom (C). Areas read from the photo. */
const WEST: { no: string; area: number }[] = [
  { no: '11', area: 247 },
  { no: '12', area: 375 },
  { no: '13', area: 370 },
  { no: '14', area: 370 },
  { no: '15', area: 375 },
  { no: '16', area: 325 },
  { no: '17', area: 320 },
  { no: '18', area: 320 },
  { no: '19', area: 325 },
  { no: '20', area: 320 },
  { no: '21', area: 320 },
  { no: '22', area: 320 },
  { no: '23', area: 325 },
]

/** East column, top (A) to bottom (B). */
const EAST: { no: string; area: number; openSpace?: boolean }[] = [
  { no: '1', area: 340 },
  { no: '2', area: 370 },
  { no: '3', area: 370 },
  { no: '4', area: 370 },
  { no: '5', area: 370 },
  { no: 'OS', area: 779, openSpace: true },
  { no: '6', area: 301 },
  { no: '7', area: 400 },
  { no: '8', area: 365 },
  { no: '9', area: 325 },
  { no: '10', area: 360 },
]

/** The client's three plots (blue, near corner C). */
export const SELECTED_SHEET_NOS = ['21', '22', '23']

function stack(
  rows: { no: string; area: number; openSpace?: boolean }[],
  x0: number,
  x1: number,
  side: 'W' | 'E',
): Plot[] {
  let z = SITE_NORTH_Z
  return rows.map((r, i) => {
    const f = r.area / D
    const z0 = z
    const z1 = z + f
    z = z1
    let poly: Vec2[] = [
      [x0, z0],
      [x1, z0],
      [x1, z1],
      [x0, z1],
    ]
    // Corner-C plot: the south boundary C–B is drawn slanting on the sheet.
    // Keep the area identical while slanting the south edge by ±0.8 m.
    if (side === 'W' && i === rows.length - 1) {
      poly = [
        [x0, z0],
        [x1, z0],
        [x1, z1 - 0.8],
        [x0, z1 + 0.8],
      ]
    }
    return {
      id: `${side}-${r.no}`,
      sheetNo: r.no,
      area: r.area,
      polygon: poly,
      selected: side === 'W' && SELECTED_SHEET_NOS.includes(r.no),
      openSpace: r.openSpace,
    }
  })
}

export const WEST_PLOTS = stack(WEST, WEST_X0, ROAD_X0, 'W')
export const EAST_PLOTS = stack(EAST, ROAD_X1, EAST_X1, 'E')
export const ALL_PLOTS = [...WEST_PLOTS, ...EAST_PLOTS]
export const SITE_SOUTH_Z_WEST = WEST_PLOTS[WEST_PLOTS.length - 1].polygon[3][1]
export const SITE_SOUTH_Z_EAST = EAST_PLOTS[EAST_PLOTS.length - 1].polygon[2][1]

/** Site corners as labelled on the sheet. */
export const CORNERS: Record<'A' | 'B' | 'C' | 'D', Vec2> = {
  D: [WEST_X0, SITE_NORTH_Z],
  A: [EAST_X1, SITE_NORTH_Z],
  B: [EAST_X1, SITE_SOUTH_Z_EAST],
  C: [WEST_X0, SITE_SOUTH_Z_WEST],
}

/** Internal road ends a few metres into the last plot row (as drawn). */
export const INTERNAL_ROAD = {
  x0: ROAD_X0,
  x1: ROAD_X1,
  z0: SITE_NORTH_Z - 0.01,
  z1: WEST_PLOTS[WEST_PLOTS.length - 1].polygon[0][1] + 6,
}

export const EXISTING_ROAD = {
  z0: SITE_NORTH_Z - ASSUMPTIONS.existingRoadWidth - 1.5,
  z1: SITE_NORTH_Z - 1.5,
}

export function centroid(poly: Vec2[]): Vec2 {
  let x = 0
  let z = 0
  for (const p of poly) {
    x += p[0]
    z += p[1]
  }
  return [x / poly.length, z / poly.length]
}

export const SELECTED_PLOTS = WEST_PLOTS.filter((p) => p.selected)

/** Centre of the three-villa cluster (camera focus). */
export const CLUSTER_CENTER: Vec2 = (() => {
  const c = SELECTED_PLOTS.map((p) => centroid(p.polygon))
  return [c.reduce((a, b) => a + b[0], 0) / c.length, c.reduce((a, b) => a + b[1], 0) / c.length]
})()
