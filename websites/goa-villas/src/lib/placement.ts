import * as THREE from 'three'
import { SELECTED_PLOTS, centroid, type Vec2 } from '../config/plots'
import { VILLAS } from '../config/villas'

/** Villa gardens sit on a 0.5 m raised, laterite-edged platform (monsoon drainage). */
export const VILLA_GROUND = 0.5

export function villaPlacement(i: number) {
  const d = VILLAS[i]
  const plot = SELECTED_PLOTS.find((p) => p.sheetNo === d.plotSheetNo)
  if (!plot) throw new Error(`Plot ${d.plotSheetNo} for ${d.name} not found in config/plots.ts`)
  const c = centroid(plot.polygon)
  const m = d.mirror ? -1 : 1
  return { design: d, plot, c, m }
}

export function toWorld(i: number, local: [number, number, number]) {
  const { c, m } = villaPlacement(i)
  return new THREE.Vector3(c[0] + local[0], VILLA_GROUND + local[1], c[1] + local[2] * m)
}

export function localPolygon(i: number): Vec2[] {
  const { plot, c, m } = villaPlacement(i)
  return plot.polygon.map(([x, z]) => [x - c[0], (z - c[1]) * m] as Vec2)
}

/** Pool centre in villa-local coordinates. */
export function poolCenter(i: number): [number, number] {
  const { design } = villaPlacement(i)
  const [w, l] = design.poolSize
  return [-7.0 - 0.4 - w / 2 - 0.1, -5.5 + l / 2]
}

/** Landscape planting in villa-local coordinates (mirrored with the villa). */
export const VILLA_PALMS: [number, number, number][] = [
  // x, z, scale
  [-10.3, -6.6, 1.0],
  [-10.2, 5.2, 0.9],
  [-6.2, 6.6, 0.85],
  [10.3, 6.5, 0.95],
  [10.2, -2.6, 0.8],
]
export const VILLA_FRANGIPANI: [number, number][] = [
  [7.6, 0.6],
  [-10.0, 3.6],
]
export const VILLA_SHRUBS: [number, number, number][] = [
  [10.2, 0.2, 0.6],
  [10.3, 1.4, 0.55],
  [6.2, 6.6, 0.6],
  [7.4, 6.7, 0.5],
  [8.6, 6.6, 0.55],
  [-10.4, -3.0, 0.6],
  [-10.4, -1.5, 0.55],
  [-10.4, 0.0, 0.6],
  [-10.4, 1.5, 0.5],
  [5.4, -1.8, 0.45],
  [5.4, -0.6, 0.45],
]
