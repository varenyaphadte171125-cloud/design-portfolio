import * as THREE from 'three'
import { useMemo } from 'react'
import { Html, Line } from '@react-three/drei'
import {
  ALL_PLOTS,
  ASSUMPTIONS,
  CORNERS,
  EAST_X1,
  EXISTING_ROAD,
  INTERNAL_ROAD,
  SELECTED_PLOTS,
  SITE_NORTH_Z,
  SITE_SOUTH_Z_WEST,
  WEST_X0,
  centroid,
} from '../../config/plots'
import { asphalt, grassDry } from '../../lib/textures'
import { Frangipani, Mountains, Palms, Shrubs, Trees, type Instance } from '../Landscaping/Vegetation'
import { VILLA_FRANGIPANI, VILLA_PALMS, VILLA_SHRUBS, toWorld } from '../../lib/placement'
import { VILLAS } from '../../config/villas'
import { useStore } from '../../state/store'

function rng(seed: number) {
  let s = seed >>> 0
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0
    return s / 4294967296
  }
}

const insideSite = (x: number, z: number, pad = 0) =>
  x > WEST_X0 - pad && x < EAST_X1 + pad && z > SITE_NORTH_Z - pad - 10 && z < SITE_SOUTH_Z_WEST + pad

export function Terrain() {
  const ground = useMemo(() => new THREE.MeshStandardMaterial({ map: grassDry([500, 500]), roughness: 1, color: '#9fb07a' }), [])
  const clearing = useMemo(() => new THREE.MeshStandardMaterial({ map: grassDry([20, 30]), roughness: 1, color: '#fff6e8' }), [])
  const cw = EAST_X1 - WEST_X0 + 22
  const cl = SITE_SOUTH_Z_WEST - SITE_NORTH_Z + 26
  return (
    <group>
      <mesh rotation-x={-Math.PI / 2} position={[0, 0, 0]} material={ground} receiveShadow>
        <planeGeometry args={[6000, 6000]} />
      </mesh>
      <mesh rotation-x={-Math.PI / 2} position={[0, 0.01, (SITE_NORTH_Z + SITE_SOUTH_Z_WEST) / 2 + 2]} material={clearing} receiveShadow>
        <planeGeometry args={[cw, cl]} />
      </mesh>
      <Mountains bearing={ASSUMPTIONS.mountainBearing} />
    </group>
  )
}

export function Roads() {
  const asp = useMemo(() => new THREE.MeshStandardMaterial({ map: asphalt([4, 60]), roughness: 0.95 }), [])
  const aspX = useMemo(() => new THREE.MeshStandardMaterial({ map: asphalt([120, 2]), roughness: 0.95 }), [])
  const shoulder = useMemo(() => new THREE.MeshStandardMaterial({ color: '#9a7558', roughness: 1 }), [])
  const iw = INTERNAL_ROAD.x1 - INTERNAL_ROAD.x0
  const il = INTERNAL_ROAD.z1 - INTERNAL_ROAD.z0
  const ez = (EXISTING_ROAD.z0 + EXISTING_ROAD.z1) / 2
  const ew = EXISTING_ROAD.z1 - EXISTING_ROAD.z0
  return (
    <group>
      {/* 6 m internal road reserve (laterite shoulders + asphalt carriageway) */}
      <mesh rotation-x={-Math.PI / 2} position={[0, 0.02, INTERNAL_ROAD.z0 + il / 2]} material={shoulder} receiveShadow>
        <planeGeometry args={[iw, il]} />
      </mesh>
      <mesh rotation-x={-Math.PI / 2} position={[0, 0.03, INTERNAL_ROAD.z0 + il / 2]} material={asp} receiveShadow>
        <planeGeometry args={[iw - 2, il]} />
      </mesh>
      {/* crisp white edge lines */}
      {[-1, 1].map((k) => (
        <mesh key={k} rotation-x={-Math.PI / 2} position={[k * (iw / 2 - 1.15), 0.035, INTERNAL_ROAD.z0 + il / 2]}>
          <planeGeometry args={[0.12, il]} />
          <meshBasicMaterial color="#e9e6df" />
        </mesh>
      ))}
      {/* existing Vazre – Talekhol road (width assumed) */}
      <mesh rotation-x={-Math.PI / 2} position={[0, 0.02, ez]} material={shoulder} receiveShadow>
        <planeGeometry args={[1400, ew + 2]} />
      </mesh>
      <mesh rotation-x={-Math.PI / 2} position={[0, 0.03, ez]} material={aspX} receiveShadow>
        <planeGeometry args={[1400, ew - 1]} />
      </mesh>
      {[-1, 1].map((k) => (
        <mesh key={k} rotation-x={-Math.PI / 2} position={[0, 0.035, ez + k * ((ew - 1) / 2 - 0.25)]}>
          <planeGeometry args={[1400, 0.12]} />
          <meshBasicMaterial color="#e9e6df" />
        </mesh>
      ))}
    </group>
  )
}

/** Plot boundaries, survey pegs, corner labels. */
export function PlotLines() {
  const mode = useStore((s) => s.mode)
  const pegs = useMemo(() => {
    const out: [number, number][] = []
    for (const p of ALL_PLOTS) for (const v of p.polygon) out.push(v)
    return out
  }, [])
  const showLabels = mode === 'overview' || mode === 'intro'
  return (
    <group>
      {ALL_PLOTS.filter((p) => !p.selected).map((p) => (
        <Line
          key={p.id}
          points={[...p.polygon, p.polygon[0]].map(([x, z]) => [x, 0.08, z] as [number, number, number])}
          color={p.openSpace ? '#cfe8b0' : '#f3ead8'}
          lineWidth={1.2}
          transparent
          opacity={0.75}
        />
      ))}
      {pegs.map(([x, z], i) => (
        <mesh key={i} position={[x, 0.25, z]}>
          <boxGeometry args={[0.15, 0.5, 0.15]} />
          <meshStandardMaterial color="#f5f3ee" />
        </mesh>
      ))}
      {showLabels &&
        (Object.keys(CORNERS) as (keyof typeof CORNERS)[]).map((k) => (
          <Html key={k} position={[CORNERS[k][0], 3, CORNERS[k][1]]} center zIndexRange={[5, 0]}>
            <div className="corner-label">{k}</div>
          </Html>
        ))}
      {showLabels && (
        <>
          <Html position={[0, 2, EXISTING_ROAD.z0 - 2]} center zIndexRange={[5, 0]}>
            <div className="map-label">Vazre – Talekhol Road</div>
          </Html>
          <Html position={[0, 2, -40]} center zIndexRange={[5, 0]}>
            <div className="map-label">6 m internal road</div>
          </Html>
        </>
      )}
    </group>
  )
}

/** All planting: villa gardens + scrub on unbuilt plots + surrounding woodland. */
export function Landscape() {
  const quality = useStore((s) => s.quality)
  const data = useMemo(() => {
    const r = rng(42)
    const palms: Instance[] = []
    const shrubs: Instance[] = []
    const trees: Instance[] = []
    const frang: Instance[] = []

    // villa gardens (local → world, mirrored with each villa)
    VILLAS.forEach((_, i) => {
      for (const [x, z, s] of VILLA_PALMS) palms.push({ p: toWorld(i, [x, 0, z]).toArray() as [number, number, number], s, r: r() * 6.28 })
      for (const [x, z] of VILLA_FRANGIPANI) frang.push({ p: toWorld(i, [x, 0, z]).toArray() as [number, number, number], s: 1.1, r: r() * 6.28 })
      for (const [x, z, s] of VILLA_SHRUBS) shrubs.push({ p: toWorld(i, [x, 0, z]).toArray() as [number, number, number], s, r: r() * 6.28 })
    })

    // scrub hedges along the internal road (seen in the drone footage), not in front of the villas
    const vz = SELECTED_PLOTS.map((p) => p.polygon.map((v) => v[1]))
    const villaZ0 = Math.min(...vz.flat())
    for (let z = INTERNAL_ROAD.z0 + 2; z < INTERNAL_ROAD.z1; z += 1.6 + r() * 1.2) {
      if (r() > 0.15) shrubs.push({ p: [INTERNAL_ROAD.x1 + 0.4 + r() * 0.6, 0, z], s: 0.7 + r() * 0.6, r: r() * 6 })
      if (z < villaZ0 - 1 && r() > 0.15) shrubs.push({ p: [INTERNAL_ROAD.x0 - 0.4 - r() * 0.6, 0, z], s: 0.7 + r() * 0.6, r: r() * 6 })
    }
    // scrub patches on unbuilt plots
    for (const p of ALL_PLOTS) {
      if (p.selected) continue
      const [cx, cz] = centroid(p.polygon)
      const n = p.openSpace ? 10 : 3 + Math.floor(r() * 4)
      for (let k = 0; k < n; k++) {
        const x = cx + (r() - 0.5) * 18
        const z = cz + (r() - 0.5) * 10
        shrubs.push({ p: [x, 0, z], s: 0.5 + r() * 0.9, r: r() * 6 })
      }
      if (p.openSpace) for (let k = 0; k < 4; k++) trees.push({ p: [cx + (r() - 0.5) * 14, 0, cz + (r() - 0.5) * 30], s: 0.8 + r() * 0.4, r: r() * 6 })
    }
    // surrounding land: dense tropical forest around the cleared site (drone clips 0004–0011)
    const nForest = quality === 'high' ? 7500 : 3200
    for (let k = 0; k < nForest; k++) {
      const a = r() * Math.PI * 2
      const d = 22 + Math.pow(r(), 1.35) * 520
      const x = Math.cos(a) * d * 1.15
      const z = Math.sin(a) * d * 1.05
      if (insideSite(x, z, 9 + r() * 10)) continue
      if (z > EXISTING_ROAD.z0 - 4 && z < EXISTING_ROAD.z1 + 4) continue
      trees.push({ p: [x, 0, z], s: 1.4 + r() * 1.3, r: r() * 6 })
    }
    for (let k = 0; k < 500; k++) {
      const x = (r() - 0.5) * 300
      const z = (r() - 0.5) * 340
      if (insideSite(x, z, 2)) continue
      shrubs.push({ p: [x, 0, z], s: 0.5 + r(), r: r() * 6 })
    }
    return { palms, shrubs, trees, frang }
  }, [quality])

  return (
    <group>
      <Palms items={data.palms} />
      <Shrubs items={data.shrubs} />
      <Trees items={data.trees} />
      <Frangipani items={data.frang} />
    </group>
  )
}
