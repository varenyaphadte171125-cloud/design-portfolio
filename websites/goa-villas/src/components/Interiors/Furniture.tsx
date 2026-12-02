import type { Room, Dir } from '../../config/villas'
import type { VillaMaterials } from '../../lib/materials'
import { Box } from '../Villas/VillaParts'
import { levelBase } from '../Villas/VillaParts'
import { FLOOR_H, SLAB } from '../../config/villas'

/**
 * Low-poly furniture placed in a room-local frame where -x is the room's
 * main view (window) side. Swap any of these for GLB furniture later.
 */

export const yawFor = (v: Dir) => (v === '-x' ? 0 : v === '+x' ? Math.PI : v === '-z' ? -Math.PI / 2 : Math.PI / 2)

export function roomFrame(r: Room) {
  const [x0, z0, x1, z1] = r.rect
  const alongX = r.view === '-x' || r.view === '+x'
  const hf = (alongX ? x1 - x0 : z1 - z0) / 2
  const hl = (alongX ? z1 - z0 : x1 - x0) / 2
  return { cx: (x0 + x1) / 2, cz: (z0 + z1) / 2, hf, hl, yaw: yawFor(r.view), y: levelBase(r.level) }
}

function Plant({ p, m, s = 1 }: { p: [number, number, number]; m: VillaMaterials; s?: number }) {
  return (
    <group position={p} scale={s}>
      <Box p={[0, 0.25, 0]} s={[0.45, 0.5, 0.45]} m={m.ceramic} />
      <mesh position={[0, 1.0, 0]} material={m.plant} castShadow>
        <icosahedronGeometry args={[0.45, 0]} />
      </mesh>
      <mesh position={[0.1, 1.45, 0.05]} material={m.plant} castShadow>
        <icosahedronGeometry args={[0.32, 0]} />
      </mesh>
    </group>
  )
}

function Bed({ hf, w, m }: { hf: number; w: number; m: VillaMaterials }) {
  const L = 2.15
  const x = hf - L / 2 - 0.05
  return (
    <group>
      <Box p={[x, 0.2, 0]} s={[L, 0.4, w + 0.2]} m={m.timber} />
      <Box p={[x - 0.05, 0.5, 0]} s={[L - 0.15, 0.22, w]} m={m.fabric} />
      <Box p={[x + 0.55, 0.64, 0]} s={[0.7, 0.06, w + 0.04]} m={m.fabricDark} />
      <Box p={[x + L / 2 - 0.25, 0.75, 0.42]} s={[0.25, 0.25, 0.6]} m={m.fabric} />
      <Box p={[x + L / 2 - 0.25, 0.75, -0.42]} s={[0.25, 0.25, 0.6]} m={m.fabric} />
      {/* timber headboard wall panel */}
      <Box p={[hf - 0.04, 1.2, 0]} s={[0.06, 2.4, w + 1.6]} m={m.timber} />
      {/* bedside tables + lamps */}
      {[1, -1].map((s) => (
        <group key={s}>
          <Box p={[hf - 0.3, 0.25, s * (w / 2 + 0.45)]} s={[0.45, 0.5, 0.5]} m={m.timberDark} />
          <Box p={[hf - 0.3, 0.75, s * (w / 2 + 0.45)]} s={[0.22, 0.5, 0.22]} m={m.lightPanel} cast={false} />
        </group>
      ))}
    </group>
  )
}

export function RoomFurniture({ room, mats }: { room: Room; mats: VillaMaterials }) {
  const { cx, cz, hf, hl, yaw, y } = roomFrame(room)
  const ceil = FLOOR_H - SLAB
  const m = mats
  let items: React.ReactNode = null

  switch (room.type) {
    case 'living':
      items = (
        <>
          <Box p={[-0.2, 0.01, 0]} s={[3.2, 0.02, 3.6]} m={m.fabric} cast={false} />
          {/* L sofa facing the garden glass */}
          <Box p={[1.0, 0.22, 0]} s={[0.95, 0.44, 3.2]} m={m.fabric} />
          <Box p={[1.38, 0.6, 0]} s={[0.2, 0.5, 3.2]} m={m.fabric} />
          <Box p={[0.2, 0.22, 1.35]} s={[1.6, 0.44, 0.9]} m={m.fabric} />
          <Box p={[-0.3, 0.2, -0.1]} s={[1.0, 0.4, 1.4]} m={m.timberDark} />
          <Box p={[-1.5, 0.35, -1.4]} s={[0.8, 0.7, 0.8]} m={m.fabricDark} />
          <Plant p={[-hf + 0.4, 0, hl - 0.5]} m={m} s={1.3} />
          <Plant p={[hf - 0.4, 0, -hl + 0.5]} m={m} />
          {/* feature stone wall with timber console */}
          <Box p={[0, 1.4, -hl + 0.06]} s={[3.6, 2.8, 0.1]} m={m.stone} />
          <Box p={[0, 0.3, -hl + 0.3]} s={[2.4, 0.35, 0.45]} m={m.timber} />
        </>
      )
      break
    case 'dining':
      items = (
        <>
          <Box p={[0, 0.74, 0]} s={[1.0, 0.06, 2.4]} m={m.timber} />
          <Box p={[0, 0.37, 0.8]} s={[0.12, 0.72, 0.12]} m={m.timberDark} />
          <Box p={[0, 0.37, -0.8]} s={[0.12, 0.72, 0.12]} m={m.timberDark} />
          {[-0.8, 0, 0.8].flatMap((z) =>
            [1, -1].map((s) => <Box key={`${z}${s}`} p={[s * 0.75, 0.45, z]} s={[0.45, 0.9, 0.45]} m={m.fabricDark} />),
          )}
          <Box p={[0, ceil - 0.9, 0]} s={[0.35, 0.3, 1.8]} m={m.lightPanel} cast={false} />
        </>
      )
      break
    case 'kitchen':
      items = (
        <>
          {/* back counter along the far wall */}
          <Box p={[hf - 0.32, 0.45, 0]} s={[0.62, 0.9, hl * 2 - 0.3]} m={m.timberDark} />
          <Box p={[hf - 0.32, 0.92, 0]} s={[0.64, 0.04, hl * 2 - 0.3]} m={m.ceramic} />
          <Box p={[hf - 0.2, 1.9, 0]} s={[0.38, 0.8, hl * 2 - 0.3]} m={m.timber} />
          {/* island */}
          <Box p={[-0.3, 0.46, 0]} s={[0.95, 0.92, 2.4]} m={m.stone} />
          <Box p={[-0.3, 0.94, 0]} s={[1.05, 0.05, 2.5]} m={m.ceramic} />
          {[-0.7, 0, 0.7].map((z) => (
            <Box key={z} p={[-1.1, 0.38, z]} s={[0.38, 0.76, 0.38]} m={m.timber} />
          ))}
          <Box p={[-0.3, ceil - 0.8, 0]} s={[0.3, 0.25, 1.8]} m={m.lightPanel} cast={false} />
        </>
      )
      break
    case 'bedroom':
      items = (
        <>
          <Bed hf={hf} w={1.6} m={m} />
          <Box p={[-hf + 0.9, 0.22, -hl + 0.7]} s={[0.8, 0.44, 0.8]} m={m.fabricDark} />
          <Plant p={[-hf + 0.4, 0, hl - 0.4]} m={m} />
        </>
      )
      break
    case 'master':
      items = (
        <>
          <Bed hf={hf} w={1.9} m={m} />
          <Box p={[hf - 2.6, 0.22, 0]} s={[0.45, 0.44, 1.6]} m={m.fabric} />
          <Box p={[-hf + 0.9, 0.22, -hl + 0.8]} s={[0.85, 0.44, 0.85]} m={m.fabricDark} />
          <Box p={[-hf + 0.9, 0.22, -hl + 1.9]} s={[0.85, 0.44, 0.85]} m={m.fabricDark} />
          <Box p={[-hf + 1.0, 0.03, 0.2]} s={[2.2, 0.02, 3.0]} m={m.fabric} cast={false} />
          <Plant p={[-hf + 0.4, 0, hl - 0.4]} m={m} s={1.2} />
        </>
      )
      break
    case 'bath':
      items = (
        <>
          <Box p={[hf - 0.3, 0.42, 0]} s={[0.55, 0.84, Math.min(1.8, hl * 2 - 0.6)]} m={m.timber} />
          <Box p={[hf - 0.3, 0.86, 0]} s={[0.56, 0.04, Math.min(1.8, hl * 2 - 0.6)]} m={m.ceramic} />
          <Box p={[hf - 0.04, 1.5, 0]} s={[0.04, 0.9, Math.min(1.4, hl * 2 - 0.8)]} m={m.glass} cast={false} />
          {hl > 1.2 ? (
            <Box p={[-hf + 0.6, 0.3, 0]} s={[0.85, 0.6, 1.7]} m={m.ceramic} />
          ) : (
            <Box p={[-hf + 0.5, 1.0, 0]} s={[0.02, 2.0, hl * 2 - 0.2]} m={m.glass} cast={false} />
          )}
          <Box p={[0, 0.005, 0]} s={[hf * 2 - 0.1, 0.01, hl * 2 - 0.1]} m={m.stone} cast={false} />
        </>
      )
      break
    case 'walkin':
      items = (
        <>
          <Box p={[0, 1.1, hl - 0.33]} s={[hf * 2 - 0.2, 2.2, 0.6]} m={m.timber} />
          <Box p={[0, 1.1, -hl + 0.33]} s={[hf * 2 - 0.2, 2.2, 0.6]} m={m.timber} />
          <Box p={[0, 0.25, 0]} s={[0.9, 0.5, 0.6]} m={m.fabric} />
        </>
      )
      break
    case 'foyer':
      items = (
        <>
          <Box p={[0, 0.42, hl - 0.3]} s={[1.4, 0.84, 0.4]} m={m.timberDark} />
          <Plant p={[-0.5, 0, hl - 0.4]} m={m} s={1.4} />
          <Box p={[hf - 0.05, 1.5, 0]} s={[0.05, 3, hl * 2 - 1.2]} m={m.stone} />
        </>
      )
      break
    case 'utility':
      items = (
        <>
          <Box p={[0, 0.45, hl - 0.33]} s={[hf * 2 - 0.3, 0.9, 0.6]} m={m.white} />
          <Box p={[0, 1.9, hl - 0.2]} s={[hf * 2 - 0.3, 0.9, 0.35]} m={m.timber} />
        </>
      )
      break
    case 'balcony':
      items = (
        <>
          <Box p={[-0.1, 0.22, -1.2]} s={[0.8, 0.44, 0.8]} m={m.fabricDark} />
          <Box p={[-0.1, 0.22, 1.2]} s={[0.8, 0.44, 0.8]} m={m.fabricDark} />
          <Box p={[-0.1, 0.25, 0]} s={[0.5, 0.5, 0.5]} m={m.timber} />
          <Plant p={[0.4, 0, hl - 0.5]} m={m} />
        </>
      )
      break
    case 'terrace':
      items = (
        <>
          <Box p={[0, 0.25, -2.5]} s={[1.4, 0.5, 2.0]} m={m.fabric} />
          <Box p={[0, 0.3, 2.5]} s={[1.2, 0.6, 0.6]} m={m.timber} />
          <Box p={[-hf + 0.3, 0.3, 0]} s={[0.5, 0.6, hl * 2 - 1]} m={m.timberDark} />
          <Box p={[-hf + 0.3, 0.65, 0]} s={[0.45, 0.1, hl * 2 - 1.1]} m={m.plant} />
        </>
      )
      break
    default:
      items = null
  }

  const panel = room.type !== 'balcony' && room.type !== 'terrace' && room.type !== 'stair'
  return (
    <group position={[cx, y, cz]} rotation-y={yaw}>
      {items}
      {panel && <Box p={[0, ceil - 0.02, 0]} s={[Math.min(1.2, hf), 0.03, Math.min(1.2, hl)]} m={m.lightPanel} cast={false} receive={false} />}
    </group>
  )
}
