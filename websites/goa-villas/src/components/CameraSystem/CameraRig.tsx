import { useEffect, useRef } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import { CameraControls } from '@react-three/drei'
import type CameraControlsImpl from 'camera-controls'
import * as THREE from 'three'
import { CLUSTER_CENTER } from '../../config/plots'
import { ROOMS, type Dir } from '../../config/villas'
import { toWorld } from '../../lib/placement'
import { roomFrame } from '../Interiors/Furniture'
import { levelBase } from '../Villas/VillaParts'
import { useStore } from '../../state/store'

type Shot = { pos: THREE.Vector3; target: THREE.Vector3 }
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z)
const [CX, CZ] = CLUSTER_CENTER

const fwd = (d: Dir): [number, number] => (d === '-x' ? [-1, 0] : d === '+x' ? [1, 0] : d === '-z' ? [0, -1] : [0, 1])

export function roomShot(villa: number, roomId: string): Shot {
  const room = ROOMS.find((r) => r.id === roomId)!
  const f = roomFrame(room)
  const [fx, fz] = fwd(room.view)
  const outdoor = room.type === 'balcony' || room.type === 'terrace'
  const d = outdoor ? 3.2 : Math.max(0.8, Math.min(f.hf, f.hl) * 0.85)
  const pos = toWorld(villa, [f.cx - fx * d, f.y + 1.6, f.cz - fz * d])
  const target = toWorld(villa, [f.cx + fx * 0.6, f.y + 1.25, f.cz + fz * 0.6])
  return { pos, target }
}

function shotFor(): Shot {
  const s = useStore.getState()
  const i = s.villaIndex
  switch (s.mode) {
    case 'loading':
      return { pos: V(40, 520, 120), target: V(0, 0, 0) }
    case 'intro':
    case 'overview':
      return { pos: V(CX + 34, 38, CZ - 72), target: V(CX - 14, 12, CZ + 40) }
    case 'plot':
      return { pos: toWorld(i!, [24, 15, -26]), target: toWorld(i!, [-3, 4, 6]) }
    case 'villa': {
      const v = s.exteriorView
      const t = toWorld(i!, [-1, 3.6, 0])
      if (v === 'front' || v === 'orbit') return { pos: toWorld(i!, [26, 6.5, 6]), target: t }
      if (v === 'rear') return { pos: toWorld(i!, [-26, 8, -4]), target: t }
      if (v === 'left') return { pos: toWorld(i!, [-1, 7, -27]), target: t }
      return { pos: toWorld(i!, [-1, 7, 27]), target: t }
    }
    case 'interior': {
      if (s.roomId) return roomShot(i!, s.roomId)
      const y = levelBase(s.level)
      return { pos: toWorld(i!, [13, y + 15, 11]), target: toWorld(i!, [-1, y, 0]) }
    }
  }
}

export function CameraRig() {
  const ref = useRef<CameraControlsImpl>(null)
  const mode = useStore((s) => s.mode)
  const villaIndex = useStore((s) => s.villaIndex)
  const exteriorView = useStore((s) => s.exteriorView)
  const roomId = useStore((s) => s.roomId)
  const level = useStore((s) => s.level)
  const nonce = useStore((s) => s.shotNonce)
  const camera = useThree((s) => s.camera)

  // Opening sequence: high altitude → descend over the site → settle on the three plots
  useEffect(() => {
    const c = ref.current
    if (!c || mode !== 'intro') return
    c.smoothTime = 1.6
    c.setLookAt(40, 520, 120, 0, 0, 0, false)
    const t1 = setTimeout(() => c.setLookAt(CX + 40, 170, CZ - 220, CX - 10, 10, CZ + 30, true), 600)
    const t2 = setTimeout(() => {
      const s = shotFor()
      c.setLookAt(s.pos.x, s.pos.y, s.pos.z, s.target.x, s.target.y, s.target.z, true)
    }, 4200)
    const t3 = setTimeout(() => useStore.getState().setMode('overview'), 7200)
    return () => {
      clearTimeout(t1)
      clearTimeout(t2)
      clearTimeout(t3)
    }
  }, [mode])

  // Every other state change → smooth move to the matching shot
  useEffect(() => {
    const c = ref.current
    if (!c || mode === 'intro' || mode === 'loading') return
    c.smoothTime = mode === 'interior' ? 0.7 : 0.9
    const inside = mode === 'interior' && !!roomId
    c.minDistance = inside ? 0.15 : mode === 'interior' ? 4 : mode === 'overview' ? 25 : 8
    c.maxDistance = inside ? 6 : mode === 'overview' ? 420 : mode === 'interior' ? 40 : 90
    c.maxPolarAngle = inside ? Math.PI * 0.85 : Math.PI * 0.47
    ;(camera as THREE.PerspectiveCamera).near = inside ? 0.05 : 0.5
    camera.updateProjectionMatrix()
    const s = shotFor()
    c.setLookAt(s.pos.x, s.pos.y, s.pos.z, s.target.x, s.target.y, s.target.z, true)
  }, [mode, villaIndex, exteriorView, roomId, level, nonce, camera])

  // 360° orbit
  useFrame((_, dt) => {
    const s = useStore.getState()
    if (ref.current && s.mode === 'villa' && s.exteriorView === 'orbit') ref.current.rotate(dt * 0.22, 0, true)
  })

  return <CameraControls ref={ref} makeDefault dollySpeed={0.6} truckSpeed={1} />
}
