import { Html } from '@react-three/drei'
import { ROOMS } from '../../config/villas'
import { toWorld } from '../../lib/placement'
import { roomFrame } from './Furniture'
import { useStore } from '../../state/store'

/** Floating room markers inside the cut-away villa. */
export function RoomHotspots() {
  const mode = useStore((s) => s.mode)
  const i = useStore((s) => s.villaIndex)
  const level = useStore((s) => s.level)
  const roomId = useStore((s) => s.roomId)
  const enterRoom = useStore((s) => s.enterRoom)
  if (mode !== 'interior' || i === null) return null
  return (
    <group>
      {ROOMS.filter((r) => r.hotspot && r.level === level && r.id !== roomId).map((r) => {
        const f = roomFrame(r)
        const p = toWorld(i, [f.cx, f.y + 1.2, f.cz])
        return (
          <Html key={r.id} position={p} center zIndexRange={[30, 20]}>
            <button className="hotspot" onClick={() => enterRoom(r.id, r.level)} title={r.name}>
              <span className="hotspot-dot" />
              <span className="hotspot-label">{r.name}</span>
            </button>
          </Html>
        )
      })}
    </group>
  )
}
