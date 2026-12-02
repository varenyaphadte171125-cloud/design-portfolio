import * as THREE from 'three'
import { useMemo } from 'react'
import { FACADES, FF_RECT, FLOOR_H, GF_RECT, PARTITIONS, PLINTH, ROOMS, type Rect } from '../../config/villas'
import { useVillaMaterials, type VillaMaterials } from '../../lib/materials'
import { laterite, lawn } from '../../lib/textures'
import { VILLA_GROUND, localPolygon, poolCenter, villaPlacement } from '../../lib/placement'
import { Box, FacadeWall, Partitions, Roof, Slab, Span, Stair, levelBase } from './VillaParts'
import { RoomFurniture } from '../Interiors/Furniture'
import { Pool } from '../SwimmingPools/Pool'

interface Props {
  index: number
  evening: boolean
  showRoof?: boolean
  showUpper?: boolean
  /** interior lights (point lights) only for the villa in focus — keeps GPU cost down */
  focused?: boolean
}

export function Villa({ index, evening, showRoof = true, showUpper = true, focused = false }: Props) {
  const { design, c, m } = villaPlacement(index)
  const mats = useVillaMaterials(design, evening)
  const yRoof = PLINTH + 2 * FLOOR_H

  return (
    <group position={[c[0], VILLA_GROUND, c[1]]} scale={[1, 1, m]}>
      <Grounds index={index} mats={mats} />
      <Pool center={poolCenter(index)} size={design.poolSize} style={design.pool} evening={evening} mats={mats} />

      {/* ---------- Ground floor ---------- */}
      <group>
        {/* stone plinth with terrazzo floor */}
        <Span a={[GF_RECT[0], 0, GF_RECT[1]]} b={[GF_RECT[2], PLINTH - 0.02, GF_RECT[3]]} m={mats.stone} />
        <Span a={[GF_RECT[0], PLINTH - 0.02, GF_RECT[1]]} b={[GF_RECT[2], PLINTH, GF_RECT[3]]} m={mats.floor} cast={false} />
        {FACADES[0].map((f, i) => (
          <FacadeWall key={i} f={f} level={0} mats={mats} />
        ))}
        <Partitions list={PARTITIONS[0]} level={0} mats={mats} />
        {ROOMS.filter((r) => r.level === 0).map((r) => (
          <RoomFurniture key={r.id} room={r} mats={mats} />
        ))}
        <Stair mats={mats} />
        {/* rear pergola outside the guest bedroom */}
        <Pergola rect={[-7.0, 0.8, -5.5, 5.5]} y={PLINTH + 2.8} mats={mats} />
      </group>

      {/* ---------- First floor ---------- */}
      {showUpper && (
        <group>
          <Slab rects={[[-5.5, -5.5, 2.5, 2.25], [-5.5, 2.25, 0, 5.5]]} yTop={levelBase(1)} mats={mats} />
          <Slab rects={[[2.5, -5.5, 4.5, 5.5]]} yTop={levelBase(1)} mats={mats} topMat={mats.deck} />
          <Slab rects={[[-7.3, -5.5, -5.5, 0.5]]} yTop={levelBase(1)} mats={mats} topMat={mats.deck} soffit />
          {FACADES[1].map((f, i) => (
            <FacadeWall key={i} f={f} level={1} mats={mats} />
          ))}
          <Partitions list={PARTITIONS[1]} level={1} mats={mats} />
          {ROOMS.filter((r) => r.level === 1).map((r) => (
            <RoomFurniture key={r.id} room={r} mats={mats} />
          ))}
          <GlassRail a={[-7.3, -5.5]} b={[-7.3, 0.5]} y={levelBase(1)} mats={mats} />
          <GlassRail a={[-7.3, -5.5]} b={[-5.5, -5.5]} y={levelBase(1)} mats={mats} />
          <GlassRail a={[-7.3, 0.5]} b={[-5.5, 0.5]} y={levelBase(1)} mats={mats} />
          <GlassRail a={[4.5, -5.5]} b={[4.5, 5.5]} y={levelBase(1)} mats={mats} />
          <GlassRail a={[2.5, -5.5]} b={[4.5, -5.5]} y={levelBase(1)} mats={mats} />
          <GlassRail a={[2.5, 5.5]} b={[4.5, 5.5]} y={levelBase(1)} mats={mats} />
          <Pergola rect={[2.5, -5.5, 4.6, 5.5]} y={levelBase(1) + 2.7} mats={mats} posts />
        </group>
      )}

      {showUpper && showRoof && (
        <group>
          <Slab rects={[FF_RECT]} yTop={yRoof} mats={mats} topMat={mats.white} />
          <Roof style={design.roof} rect={FF_RECT} yBase={yRoof} mats={mats} />
        </group>
      )}

      {evening && focused && (
        <>
          <pointLight position={[-3, PLINTH + 2.6, -2.5]} color="#ffc684" intensity={10} distance={9} decay={2} />
          <pointLight position={[-3, levelBase(1) + 2.6, -2.5]} color="#ffc684" intensity={8} distance={8} decay={2} />
          <pointLight position={[2.8, PLINTH + 2.6, 3]} color="#ffc684" intensity={5} distance={6} decay={2} />
        </>
      )}
    </group>
  )
}

function GlassRail({ a, b, y, mats }: { a: [number, number]; b: [number, number]; y: number; mats: VillaMaterials }) {
  return (
    <group>
      <Span a={[a[0] - 0.01, y, a[1] - 0.01]} b={[b[0] + 0.01, y + 1.05, b[1] + 0.01]} m={mats.glass} cast={false} />
      <Span a={[a[0] - 0.03, y + 1.05, a[1] - 0.03]} b={[b[0] + 0.03, y + 1.1, b[1] + 0.03]} m={mats.timber} />
    </group>
  )
}

function Pergola({ rect, y, mats, posts = true }: { rect: Rect; y: number; mats: VillaMaterials; posts?: boolean }) {
  const [x0, z0, x1, z1] = rect
  const beams = useMemo(() => {
    const out: number[] = []
    for (let z = z0 + 0.2; z <= z1 - 0.1; z += 0.45) out.push(z)
    return out
  }, [z0, z1])
  return (
    <group>
      {beams.map((z) => (
        <Box key={z} p={[(x0 + x1) / 2, y, z]} s={[x1 - x0, 0.18, 0.08]} m={mats.timber} />
      ))}
      <Box p={[x0 + 0.1, y - 0.15, (z0 + z1) / 2]} s={[0.15, 0.15, z1 - z0]} m={mats.timberDark} />
      <Box p={[x1 - 0.1, y - 0.15, (z0 + z1) / 2]} s={[0.15, 0.15, z1 - z0]} m={mats.timberDark} />
      {posts &&
        [z0 + 0.1, z1 - 0.1].map((z) => (
          <Box key={z} p={[x0 + 0.1, y / 2 + 0.1, z]} s={[0.15, y, 0.15]} m={mats.timberDark} />
        ))}
    </group>
  )
}

/** Raised garden platform, lawn (with pool cut-out), compound walls, gates, parking, deck. */
function Grounds({ index, mats }: { index: number; mats: VillaMaterials }) {
  const { design } = villaPlacement(index)
  const poly = useMemo(() => localPolygon(index), [index])
  const pc = poolCenter(index)
  const [pw, pl] = design.poolSize

  const platform = useMemo(() => {
    const shape = new THREE.Shape(poly.map(([x, z]) => new THREE.Vector2(x, -z)))
    const hw = pw / 2 + 0.4
    const hl = pl / 2 + 0.4
    const hole = new THREE.Path([
      new THREE.Vector2(pc[0] - hw, -(pc[1] - hl)),
      new THREE.Vector2(pc[0] - hw, -(pc[1] + hl)),
      new THREE.Vector2(pc[0] + hw, -(pc[1] + hl)),
      new THREE.Vector2(pc[0] + hw, -(pc[1] - hl)),
    ])
    shape.holes.push(hole)
    const g = new THREE.ExtrudeGeometry(shape, { depth: VILLA_GROUND, bevelEnabled: false })
    g.rotateX(-Math.PI / 2)
    g.translate(0, -VILLA_GROUND, 0)
    return g
  }, [poly, pc, pw, pl])

  const platformMats = useMemo(() => {
    const top = new THREE.MeshStandardMaterial({ map: lawn([0.35, 0.35]), roughness: 1 })
    const side = new THREE.MeshStandardMaterial({ map: laterite([0.6, 0.6]), roughness: 0.95 })
    return [top, side]
  }, [])

  const lat = useMemo(() => new THREE.MeshStandardMaterial({ map: laterite([1, 0.5]), roughness: 0.95 }), [])

  // compound walls, inset 0.1 m; gates on the road edge (max x)
  const walls = useMemo(() => {
    const maxX = Math.max(...poly.map((p) => p[0]))
    const segs: { a: [number, number]; b: [number, number] }[] = []
    const gates: [number, number][] = [
      [-7.0, -3.4], // car gate
      [2.4, 4.0], // pedestrian gate
    ]
    for (let i = 0; i < poly.length; i++) {
      const a = poly[i]
      const b = poly[(i + 1) % poly.length]
      const onRoad = Math.abs(a[0] - maxX) < 0.01 && Math.abs(b[0] - maxX) < 0.01
      if (!onRoad) {
        segs.push({ a, b })
        continue
      }
      const zLo = Math.min(a[1], b[1])
      const zHi = Math.max(a[1], b[1])
      let z = zLo
      for (const [g0, g1] of gates.sort((p, q) => p[0] - q[0])) {
        const s0 = Math.max(zLo, g0)
        if (s0 > z) segs.push({ a: [maxX, z], b: [maxX, s0] })
        z = Math.min(zHi, g1)
      }
      if (z < zHi) segs.push({ a: [maxX, z], b: [maxX, zHi] })
    }
    // inset toward the centroid (local origin)
    return segs.map(({ a, b }) => {
      const mx = (a[0] + b[0]) / 2
      const mz = (a[1] + b[1]) / 2
      const L = Math.hypot(mx, mz) || 1
      const k = 0.1 / L
      return { a: [a[0] - mx * k, a[1] - mz * k] as [number, number], b: [b[0] - mx * k, b[1] - mz * k] as [number, number] }
    })
  }, [poly])

  return (
    <group>
      <mesh geometry={platform} material={platformMats} receiveShadow />
      {walls.map(({ a, b }, i) => {
        const len = Math.hypot(b[0] - a[0], b[1] - a[1])
        const rot = Math.atan2(-(b[1] - a[1]), b[0] - a[0])
        return (
          <mesh key={i} position={[(a[0] + b[0]) / 2, 0.6, (a[1] + b[1]) / 2]} rotation-y={rot} material={lat} castShadow receiveShadow>
            <boxGeometry args={[len, 1.2, 0.22]} />
          </mesh>
        )
      })}
      {/* gate pillars + timber gates */}
      {[-7.0, -3.4, 2.4, 4.0].map((z) => (
        <Box key={z} p={[10.9, 0.8, z]} s={[0.4, 1.6, 0.4]} m={mats.stone} />
      ))}
      <Box p={[10.85, 0.7, 3.2]} s={[0.06, 1.3, 1.2]} m={mats.timber} />
      {/* parking pad + timber carport */}
      <Span a={[5.0, 0.0, -6.9]} b={[10.9, 0.04, -3.5]} m={mats.stone} cast={false} />
      <Pergola rect={[5.2, -6.9, 10.6, -3.5]} y={2.6} mats={mats} />
      {[5.3, 10.5].map((x) => (
        <Box key={x} p={[x, 1.3, -3.6]} s={[0.15, 2.6, 0.15]} m={mats.timberDark} />
      ))}
      {/* stepping-stone entry path */}
      {Array.from({ length: 7 }, (_, i) => (
        <Box key={i} p={[10.3 - i * 0.85, 0.03, 3.2]} s={[0.6, 0.06, 1.1]} m={mats.stone} cast={false} />
      ))}
      {/* garden bollard lights along the path */}
      {[9.5, 7.8, 6.1].map((x) => (
        <Box key={x} p={[x, 0.3, 2.35]} s={[0.12, 0.6, 0.12]} m={mats.lightPanel} cast={false} />
      ))}
      {/* timber deck between living room and pool */}
      <Span a={[-7.0, 0.0, -6.6]} b={[-5.5, 0.08, 6.2]} m={mats.deck} cast={false} />
      {/* sun loungers */}
      {[-9.6, -8.3].map((x) => (
        <group key={x} position={[x, 0, pc[1] + pl / 2 + 1.4]}>
          <Box p={[0, 0.2, 0]} s={[0.7, 0.12, 1.9]} m={mats.timber} />
          <Box p={[0, 0.35, -0.75]} s={[0.66, 0.1, 0.5]} m={mats.fabric} />
        </group>
      ))}
      {/* parasol */}
      <Box p={[-9.0, 1.1, pc[1] + pl / 2 + 2.6]} s={[0.05, 2.2, 0.05]} m={mats.timberDark} />
      <mesh position={[-9.0, 2.25, pc[1] + pl / 2 + 2.6]} material={mats.fabric} castShadow>
        <coneGeometry args={[1.3, 0.4, 8]} />
      </mesh>
      {/* outdoor shower with timber screen */}
      <Box p={[-10.45, 1.1, 6.3]} s={[0.1, 2.2, 1.4]} m={mats.timber} />
      <Box p={[-10.25, 2.05, 6.3]} s={[0.4, 0.05, 0.05]} m={mats.metal} />
      <Box p={[-10.0, 0.03, 6.3]} s={[0.9, 0.06, 1.2]} m={mats.stone} cast={false} />
    </group>
  )
}
