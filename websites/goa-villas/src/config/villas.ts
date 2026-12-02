/**
 * VILLA CONFIGURATION — conceptual design, editable.
 * -------------------------------------------------------------
 * One shared floor-plan "type" (so the three villas read as one family)
 * plus per-villa variations (roof, pool, screens, timber tone, mirroring).
 *
 * Villa-local axes: +x points to the internal road (front / entrance),
 * -x to the rear garden & pool (west, sunset side if north is up),
 * z runs along the road. The local origin is the plot centroid.
 *
 * ALL areas and dimensions are conceptual and must be checked by a
 * qualified architect & structural engineer against Goa TCP / panchayat
 * rules (setbacks, FAR, height, coverage) before any construction.
 */

export type Rect = [number, number, number, number] // x0, z0, x1, z1
export type Dir = '+x' | '-x' | '+z' | '-z'
export type Level = 0 | 1

export type RoomType =
  | 'living'
  | 'dining'
  | 'kitchen'
  | 'bedroom'
  | 'master'
  | 'bath'
  | 'foyer'
  | 'stair'
  | 'utility'
  | 'hall'
  | 'walkin'
  | 'balcony'
  | 'terrace'

export interface Room {
  id: string
  name: string
  level: Level
  type: RoomType
  rect: Rect
  /** main view / window direction — furniture faces it, the camera looks along it */
  view: Dir
  /** show as a walkthrough hotspot */
  hotspot?: boolean
}

export type OpeningType = 'glass' | 'window' | 'door' | 'screen'
export interface Opening {
  from: number
  to: number
  type: OpeningType
}
/** Exterior wall of one floor: a straight run from a to b with openings measured from a. */
export interface Facade {
  a: [number, number]
  b: [number, number]
  openings: Opening[]
  /** clad in natural stone instead of white render */
  stone?: boolean
}

export const FLOOR_H = 3.3 // floor-to-floor
export const SLAB = 0.3
export const PLINTH = 0.45 // ground floor raised above garden (monsoon)

// ---- Shared footprint -------------------------------------------------
// Ground floor: x -5.5 → 4.5 (10 m) × z -5.5 → 5.5 (11 m) = 110 m²
// First floor enclosed: x -5.5 → 2.5 (8 m) × 11 m = 88 m²
//   + rear balcony 1.8 × 6 m, + front roof terrace 2 × 11 m
export const GF_RECT: Rect = [-5.5, -5.5, 4.5, 5.5]
export const FF_RECT: Rect = [-5.5, -5.5, 2.5, 5.5]

export const ROOMS: Room[] = [
  // Ground floor
  { id: 'living', name: 'Living Room', level: 0, type: 'living', rect: [-5.5, -5.5, -0.5, 0.5], view: '-x', hotspot: true },
  { id: 'dining', name: 'Dining', level: 0, type: 'dining', rect: [-0.5, -5.5, 2, 0.5], view: '-z', hotspot: true },
  { id: 'kitchen', name: 'Kitchen', level: 0, type: 'kitchen', rect: [2, -5.5, 4.5, 0.5], view: '-z', hotspot: true },
  { id: 'foyer', name: 'Entrance Foyer', level: 0, type: 'foyer', rect: [2.5, 0.5, 4.5, 5.5], view: '-x' },
  { id: 'stair', name: 'Staircase', level: 0, type: 'stair', rect: [0, 2.25, 2.5, 5.5], view: '+z', hotspot: true },
  { id: 'utility', name: 'Utility / Store', level: 0, type: 'utility', rect: [0, 0.5, 2.5, 2.25], view: '-z' },
  { id: 'hall', name: 'Hall', level: 0, type: 'hall', rect: [-1.5, 0.5, 0, 2.5], view: '-x' },
  { id: 'guest', name: 'Guest Bedroom', level: 0, type: 'bedroom', rect: [-5.5, 0.5, -1.5, 5.5], view: '-x', hotspot: true },
  { id: 'guestbath', name: 'Guest Bathroom', level: 0, type: 'bath', rect: [-1.5, 2.5, 0, 5.5], view: '+z', hotspot: true },
  // First floor
  { id: 'master', name: 'Master Bedroom', level: 1, type: 'master', rect: [-5.5, -5.5, -0.5, 0.5], view: '-x', hotspot: true },
  { id: 'masterbath', name: 'Master Bathroom', level: 1, type: 'bath', rect: [-0.5, -5.5, 2.5, -1.5], view: '-z', hotspot: true },
  { id: 'walkin', name: 'Walk-in Wardrobe', level: 1, type: 'walkin', rect: [-0.5, -1.5, 2.5, 0.5], view: '+x' },
  { id: 'bed2', name: 'Bedroom 2', level: 1, type: 'bedroom', rect: [-5.5, 0.5, -1.5, 5.5], view: '-x', hotspot: true },
  { id: 'bath2', name: 'Bathroom 2', level: 1, type: 'bath', rect: [-1.5, 2.5, 0, 5.5], view: '+z' },
  { id: 'lobby', name: 'Upper Lobby', level: 1, type: 'hall', rect: [-1.5, 0.5, 2.5, 2.25], view: '+x' },
  { id: 'balcony', name: 'Master Balcony', level: 1, type: 'balcony', rect: [-7.3, -5.5, -5.5, 0.5], view: '-x', hotspot: true },
  { id: 'terrace', name: 'Roof Terrace', level: 1, type: 'terrace', rect: [2.5, -5.5, 4.5, 5.5], view: '+x', hotspot: true },
]

// Exterior walls (per floor). Opening offsets are measured from `a`.
export const FACADES: Record<Level, Facade[]> = {
  0: [
    // rear, x = -5.5, runs z -5.5 → 5.5 (garden / pool side): big sliding glass
    { a: [-5.5, -5.5], b: [-5.5, 5.5], openings: [{ from: 0.4, to: 5.6, type: 'glass' }, { from: 6.8, to: 10.4, type: 'glass' }] },
    // front, x = 4.5 (road side): stone wall, pivot door, kitchen window
    { a: [4.5, -5.5], b: [4.5, 5.5], stone: true, openings: [{ from: 1.0, to: 4.6, type: 'window' }, { from: 8.0, to: 9.4, type: 'door' }] },
    // south side, z = -5.5
    { a: [-5.5, -5.5], b: [4.5, -5.5], openings: [{ from: 0.5, to: 4.5, type: 'glass' }, { from: 7.6, to: 9.2, type: 'window' }] },
    // north side, z = 5.5
    { a: [-5.5, 5.5], b: [4.5, 5.5], openings: [{ from: 0.6, to: 3.4, type: 'window' }, { from: 5.7, to: 7.8, type: 'screen' }] },
  ],
  1: [
    { a: [-5.5, -5.5], b: [-5.5, 5.5], openings: [{ from: 0.4, to: 5.6, type: 'glass' }, { from: 6.8, to: 10.4, type: 'glass' }] },
    // front of first floor is at x = 2.5 (terrace beyond)
    { a: [2.5, -5.5], b: [2.5, 5.5], openings: [{ from: 1.0, to: 3.0, type: 'window' }, { from: 6.3, to: 7.3, type: 'glass' }] },
    { a: [-5.5, -5.5], b: [2.5, -5.5], stone: true, openings: [{ from: 0.6, to: 4.4, type: 'window' }] },
    { a: [-5.5, 5.5], b: [2.5, 5.5], openings: [{ from: 0.6, to: 3.4, type: 'window' }, { from: 5.7, to: 7.8, type: 'screen' }] },
  ],
}

/** Interior partitions [x0, z0, x1, z1] — door gaps are simply left out. */
export const PARTITIONS: Record<Level, Rect[]> = {
  0: [
    [-5.5, 0.5, -1.5, 0.5], // living | guest
    [-1.5, 0.5, -1.5, 1.0], // guest | hall (door 1.0–1.9)
    [-1.5, 1.9, -1.5, 3.0], // (door to bath 3.0–3.8)
    [-1.5, 3.8, -1.5, 5.5],
    [-1.5, 2.5, 0, 2.5], // hall | guest bath
    [0, 0.5, 0, 5.5], // hall/bath | utility/stair
    [0, 0.5, 0.8, 0.5], // utility | kitchen (door 0.8–1.6)
    [1.6, 0.5, 2.5, 0.5],
    [0, 2.25, 2.5, 2.25], // utility | stair
    [2.5, 0.5, 2.5, 2.25], // utility | foyer
  ],
  1: [
    [-5.5, 0.5, -1.3, 0.5], // master | bed2 (door to lobby −1.3 → −0.5)
    [-0.5, 0.5, 2.5, 0.5], // walk-in | lobby
    [-0.5, -5.5, -0.5, -1.2], // master | bath (door to walk-in −1.2 → −0.4)
    [-0.5, -0.4, -0.5, 0.5],
    [-0.5, -1.5, 0.5, -1.5], // walk-in | bath (door 0.5–1.3)
    [1.3, -1.5, 2.5, -1.5],
    [-1.5, 0.5, -1.5, 0.9], // bed2 | lobby (door 0.9–1.8)
    [-1.5, 1.8, -1.5, 3.0], // (door to bath2 3.0–3.8)
    [-1.5, 3.8, -1.5, 5.5],
    [-1.5, 2.5, 0, 2.5], // lobby | bath2
    [0, 2.25, 0, 5.5], // bath2 | stair void
  ],
}

// ---- Per-villa variations ----------------------------------------------
export type RoofStyle = 'hip' | 'flat' | 'hip-steep'
export type PoolStyle = 'linear' | 'spa' | 'lounge'

export interface VillaDesign {
  id: string
  name: string
  plotSheetNo: string
  tagline: string
  roof: RoofStyle
  pool: PoolStyle
  /** mirror the layout along z so parking/entrances alternate along the road */
  mirror: boolean
  timber: string
  stoneTone: string
  roofTone: string
  /** pool size (local x-width, z-length) */
  poolSize: [number, number]
}

export const VILLAS: VillaDesign[] = [
  {
    id: 'v1',
    name: 'Villa Areca',
    plotSheetNo: '21',
    tagline: 'Hipped Balinese roof, linear lap pool facing the sunset garden',
    roof: 'hip',
    pool: 'linear',
    mirror: false,
    timber: '#8a5a36',
    stoneTone: '#b9a68c',
    roofTone: '#3b3029',
    poolSize: [2.8, 8.5],
  },
  {
    id: 'v2',
    name: 'Villa Champa',
    plotSheetNo: '22',
    tagline: 'Flat roof with deep timber soffits, pool with raised spa',
    roof: 'flat',
    pool: 'spa',
    mirror: true,
    timber: '#9a6a43',
    stoneTone: '#a8957c',
    roofTone: '#ece6dc',
    poolSize: [2.8, 7.5],
  },
  {
    id: 'v3',
    name: 'Villa Kelapa',
    plotSheetNo: '23',
    tagline: 'Steep shingled roof, pool with sunken lounge deck',
    roof: 'hip-steep',
    pool: 'lounge',
    mirror: false,
    timber: '#7a4e2e',
    stoneTone: '#c2b29a',
    roofTone: '#4a3a2c',
    poolSize: [3.0, 8.0],
  },
]

export function roomArea(r: Room) {
  return Math.abs((r.rect[2] - r.rect[0]) * (r.rect[3] - r.rect[1]))
}

export const AREA_SUMMARY = {
  groundFloor: 110,
  firstFloorEnclosed: 88,
  balcony: Math.round(1.8 * 6 * 10) / 10,
  terrace: 22,
}
