import * as THREE from 'three'
import { useMemo } from 'react'
import type { Facade, Level, Rect } from '../../config/villas'
import { FLOOR_H, PLINTH, SLAB } from '../../config/villas'
import type { VillaMaterials } from '../../lib/materials'

const WALL_T = 0.25
const PART_T = 0.12

/** Axis-aligned box helper: position is the CENTRE. */
export function Box({
  p,
  s,
  m,
  cast = true,
  receive = true,
  r = 0,
}: {
  p: [number, number, number]
  s: [number, number, number]
  m: THREE.Material
  cast?: boolean
  receive?: boolean
  r?: number
}) {
  return (
    <mesh position={p} rotation-y={r} material={m} castShadow={cast} receiveShadow={receive}>
      <boxGeometry args={s} />
    </mesh>
  )
}

/** A box spanning from (x0,y0,z0) to (x1,y1,z1). */
export function Span({ a, b, m, cast = true }: { a: [number, number, number]; b: [number, number, number]; m: THREE.Material; cast?: boolean }) {
  const s: [number, number, number] = [Math.abs(b[0] - a[0]) || 0.001, Math.abs(b[1] - a[1]) || 0.001, Math.abs(b[2] - a[2]) || 0.001]
  const p: [number, number, number] = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]
  return <Box p={p} s={s} m={m} cast={cast} />
}

export const levelBase = (l: Level) => PLINTH + l * FLOOR_H

/** Exterior wall with real openings: glass, windows, doors, timber screens. */
export function FacadeWall({ f, level, mats }: { f: Facade; level: Level; mats: VillaMaterials }) {
  const pieces = useMemo(() => {
    const [ax, az] = f.a
    const [bx, bz] = f.b
    const L = Math.hypot(bx - ax, bz - az)
    const dx = (bx - ax) / L
    const dz = (bz - az) / L
    const y0 = levelBase(level)
    const H = FLOOR_H
    const out: { u0: number; u1: number; y0: number; y1: number; kind: 'wall' | 'glass' | 'door' | 'frame' | 'screen' }[] = []
    let cursor = 0
    const ops = [...f.openings].sort((a, b) => a.from - b.from)
    for (const o of ops) {
      if (o.from > cursor) out.push({ u0: cursor, u1: o.from, y0: 0, y1: H, kind: 'wall' })
      if (o.type === 'glass') {
        out.push({ u0: o.from, u1: o.to, y0: 0, y1: 2.85, kind: 'glass' })
        out.push({ u0: o.from, u1: o.to, y0: 2.85, y1: H, kind: 'wall' })
        // timber mullions ~1.3 m apart
        const n = Math.max(1, Math.round((o.to - o.from) / 1.3))
        for (let i = 0; i <= n; i++) {
          const u = o.from + ((o.to - o.from) * i) / n
          out.push({ u0: u - 0.04, u1: u + 0.04, y0: 0, y1: 2.85, kind: 'frame' })
        }
      } else if (o.type === 'window') {
        out.push({ u0: o.from, u1: o.to, y0: 0, y1: 0.9, kind: 'wall' })
        out.push({ u0: o.from, u1: o.to, y0: 0.9, y1: 2.5, kind: 'glass' })
        out.push({ u0: o.from, u1: o.to, y0: 2.5, y1: H, kind: 'wall' })
        out.push({ u0: o.from, u1: o.to, y0: 0.86, y1: 0.92, kind: 'frame' })
      } else if (o.type === 'door') {
        out.push({ u0: o.from, u1: o.to, y0: 0, y1: 2.8, kind: 'door' })
        out.push({ u0: o.from, u1: o.to, y0: 2.8, y1: H, kind: 'wall' })
      } else if (o.type === 'screen') {
        out.push({ u0: o.from, u1: o.to, y0: 0, y1: H, kind: 'glass' })
        const n = Math.round((o.to - o.from) / 0.14)
        for (let i = 0; i <= n; i++) {
          const u = o.from + ((o.to - o.from) * i) / n
          out.push({ u0: u - 0.03, u1: u + 0.03, y0: 0, y1: H, kind: 'screen' })
        }
      }
      cursor = o.to
    }
    if (cursor < L) out.push({ u0: cursor, u1: L, y0: 0, y1: H, kind: 'wall' })
    return out.map((p) => {
      const um = (p.u0 + p.u1) / 2
      const len = p.u1 - p.u0
      return {
        ...p,
        pos: [ax + dx * um, y0 + (p.y0 + p.y1) / 2, az + dz * um] as [number, number, number],
        len,
        h: p.y1 - p.y0,
        rot: Math.atan2(-dz, dx),
      }
    })
  }, [f, level])

  return (
    <group>
      {pieces.map((p, i) => {
        const t = p.kind === 'glass' ? 0.03 : p.kind === 'frame' ? 0.12 : p.kind === 'screen' ? 0.06 : p.kind === 'door' ? 0.12 : WALL_T
        const m =
          p.kind === 'glass'
            ? mats.glass
            : p.kind === 'frame'
              ? mats.frame
              : p.kind === 'door'
                ? mats.timberDark
                : p.kind === 'screen'
                  ? mats.timber
                  : f.stone
                    ? mats.stone
                    : mats.render
        // screens sit just outside the facade line
        const off = p.kind === 'screen' ? 0.2 : 0
        const nx = Math.sin(p.rot) * off
        const nz = Math.cos(p.rot) * off
        return (
          <mesh
            key={i}
            position={[p.pos[0] + nx, p.pos[1], p.pos[2] + nz]}
            rotation-y={p.rot}
            material={m}
            castShadow={p.kind !== 'glass'}
            receiveShadow={p.kind !== 'glass'}
            renderOrder={p.kind === 'glass' ? 2 : 0}
          >
            <boxGeometry args={[p.len, p.h, t]} />
          </mesh>
        )
      })}
    </group>
  )
}

export function Partitions({ list, level, mats }: { list: Rect[]; level: Level; mats: VillaMaterials }) {
  const y0 = levelBase(level)
  const h = FLOOR_H - SLAB
  return (
    <group>
      {list.map(([x0, z0, x1, z1], i) => {
        const horizontal = Math.abs(z1 - z0) < 1e-3
        const len = horizontal ? Math.abs(x1 - x0) : Math.abs(z1 - z0)
        return (
          <mesh
            key={i}
            position={[(x0 + x1) / 2, y0 + h / 2, (z0 + z1) / 2]}
            rotation-y={horizontal ? 0 : Math.PI / 2}
            material={mats.white}
            castShadow
            receiveShadow
          >
            <boxGeometry args={[len + PART_T, h, PART_T]} />
          </mesh>
        )
      })}
    </group>
  )
}

/** Flat slab from a set of rects at height y (top surface), with optional timber soffit. */
export function Slab({ rects, yTop, mats, topMat, soffit }: { rects: Rect[]; yTop: number; mats: VillaMaterials; topMat?: THREE.Material; soffit?: boolean }) {
  return (
    <group>
      {rects.map(([x0, z0, x1, z1], i) => (
        <group key={i}>
          <Span a={[x0, yTop - SLAB, z0]} b={[x1, yTop - 0.02, z1]} m={mats.white} />
          <Span a={[x0, yTop - 0.02, z0]} b={[x1, yTop, z1]} m={topMat ?? mats.floor} cast={false} />
          {soffit && <Span a={[x0, yTop - SLAB - 0.03, z0]} b={[x1, yTop - SLAB, z1]} m={mats.timber} cast={false} />}
        </group>
      ))}
    </group>
  )
}

/** Hipped roof geometry with a ridge along z. */
function hipGeometry(w: number, d: number, h: number) {
  const hw = w / 2
  const hd = d / 2
  const inset = Math.min(hw, hd * 0.9)
  const v = [
    [-hw, 0, -hd],
    [hw, 0, -hd],
    [hw, 0, hd],
    [-hw, 0, hd],
    [0, h, -hd + inset],
    [0, h, hd - inset],
  ]
  // faces (counter-clockwise from outside)
  const f = [
    [0, 4, 1], // south hip
    [2, 5, 3], // north hip
    [1, 4, 5, 2], // east slope
    [3, 5, 4, 0], // west slope
  ]
  const pos: number[] = []
  const uv: number[] = []
  const pushTri = (a: number, b: number, c: number) => {
    for (const k of [a, b, c]) {
      pos.push(...v[k])
      uv.push(v[k][0] / 3 + v[k][2] / 7, v[k][1] / 1.5 + v[k][2] / 3)
    }
  }
  for (const face of f) {
    if (face.length === 3) pushTri(face[0], face[1], face[2])
    else {
      pushTri(face[0], face[1], face[2])
      pushTri(face[0], face[2], face[3])
    }
  }
  const g = new THREE.BufferGeometry()
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3))
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2))
  g.computeVertexNormals()
  return g
}

export function Roof({ style, rect, yBase, mats }: { style: 'hip' | 'flat' | 'hip-steep'; rect: Rect; yBase: number; mats: VillaMaterials }) {
  const [x0, z0, x1, z1] = rect
  const cx = (x0 + x1) / 2
  const cz = (z0 + z1) / 2
  const over = style === 'flat' ? 1.4 : 1.2
  const w = x1 - x0 + over * 2
  const d = z1 - z0 + over * 2
  const h = style === 'hip-steep' ? 3.6 : 2.3
  const geo = useMemo(() => (style === 'flat' ? null : hipGeometry(w, d, h)), [style, w, d, h])

  if (style === 'flat') {
    return (
      <group position={[cx, yBase, cz]}>
        <Box p={[0, 0.25, 0]} s={[w, 0.5, d]} m={mats.white} />
        <Box p={[0, -0.02, 0]} s={[w - 0.1, 0.04, d - 0.1]} m={mats.timber} cast={false} />
        {/* roof garden strip */}
        <Box p={[0, 0.55, 0]} s={[w - 3.6, 0.1, d - 3.6]} m={mats.plant} />
      </group>
    )
  }
  return (
    <group position={[cx, yBase, cz]}>
      {/* timber fascia + soffit */}
      <Box p={[0, 0.12, 0]} s={[w, 0.24, d]} m={mats.timber} />
      <mesh geometry={geo!} material={mats.roof} position={[0, 0.24, 0]} castShadow receiveShadow />
      {/* ridge cap */}
      <Box
        p={[0, 0.24 + h + 0.06, 0]}
        s={[0.22, 0.14, Math.max(0.2, d - 2 * Math.min(w / 2, (d / 2) * 0.9)) + 0.2]}
        m={mats.timberDark}
      />
    </group>
  )
}

/** Dog-leg stair inside rect [0, 2.25, 2.5, 5.5] — two flights + landing. */
export function Stair({ mats }: { mats: VillaMaterials }) {
  const steps = useMemo(() => {
    const out: { p: [number, number, number]; s: [number, number, number] }[] = []
    const rise = FLOOR_H / 18
    const y0 = PLINTH
    // flight A: x 1.3–2.5, z 2.4 → 4.5 rising
    for (let i = 0; i < 9; i++) {
      const z = 2.4 + i * (2.1 / 9)
      out.push({ p: [1.9, y0 + rise * (i + 0.5), z + 0.117], s: [1.1, rise, 0.234] })
    }
    // landing
    out.push({ p: [1.25, y0 + rise * 9 + 0.0, 5.0], s: [2.4, 0.18, 0.95] })
    // flight B: x 0.05–1.2, z 4.5 → 2.4
    for (let i = 0; i < 9; i++) {
      const z = 4.5 - i * (2.1 / 9)
      out.push({ p: [0.62, y0 + rise * (10 + i + 0.5), z - 0.117], s: [1.1, rise, 0.234] })
    }
    return out
  }, [])
  return (
    <group>
      {steps.map((s, i) => (
        <Box key={i} p={s.p} s={s.s} m={mats.timber} />
      ))}
      {/* glass balustrade between flights */}
      <Span a={[1.24, PLINTH, 2.4]} b={[1.26, PLINTH + FLOOR_H + 1, 4.5]} m={mats.glass} cast={false} />
    </group>
  )
}
