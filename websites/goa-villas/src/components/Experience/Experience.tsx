import { Suspense, useState } from 'react'
import { Canvas } from '@react-three/fiber'
import { PerformanceMonitor, Preload } from '@react-three/drei'
import { Bloom, EffectComposer, Vignette } from '@react-three/postprocessing'
import * as THREE from 'three'
import { Lighting } from './Lighting'
import { Landscape, PlotLines, Roads, Terrain } from '../Terrain/Site'
import { PlotSelection } from '../PlotSelection/PlotSelection'
import { Villa } from '../Villas/Villa'
import { VILLAS } from '../../config/villas'
import { CameraRig } from '../CameraSystem/CameraRig'
import { RoomHotspots } from '../Interiors/RoomHotspots'
import { useStore } from '../../state/store'
import { SceneReady } from './SceneReady'

const coarse = typeof window !== 'undefined' && window.matchMedia('(pointer: coarse)').matches

export function Experience() {
  const [dpr, setDpr] = useState(coarse ? 1.25 : 1.75)
  const quality = useStore((s) => s.quality)
  const setQuality = useStore((s) => s.setQuality)
  const evening = useStore((s) => s.evening)

  return (
    <Canvas
      shadows
      dpr={dpr}
      camera={{ fov: coarse ? 55 : 45, near: 0.5, far: 6000, position: [40, 520, 120] }}
      gl={{ antialias: true, powerPreference: 'high-performance' }}
      onCreated={({ gl }) => {
        gl.toneMapping = THREE.ACESFilmicToneMapping
        gl.toneMappingExposure = 1.0
      }}
    >
      <PerformanceMonitor
        onDecline={() => {
          setDpr(1)
          setQuality('low')
        }}
        onIncline={() => setDpr(coarse ? 1.5 : 2)}
        flipflops={3}
      />
      <Suspense fallback={null}>
        <Lighting />
        <Terrain />
        <Roads />
        <PlotLines />
        <Landscape />
        <Villas />
        <PlotSelection />
        <RoomHotspots />
        <SceneReady />
        <Preload all />
      </Suspense>
      <CameraRig />
      {quality === 'high' && (
        <EffectComposer multisampling={0}>
          <Bloom intensity={evening ? 0.9 : 0.15} luminanceThreshold={evening ? 0.75 : 0.95} mipmapBlur />
          <Vignette offset={0.25} darkness={0.45} />
        </EffectComposer>
      )}
    </Canvas>
  )
}

function Villas() {
  const mode = useStore((s) => s.mode)
  const villaIndex = useStore((s) => s.villaIndex)
  const level = useStore((s) => s.level)
  const roomId = useStore((s) => s.roomId)
  const evening = useStore((s) => s.evening)
  return (
    <>
      {VILLAS.map((v, i) => {
        const focused = villaIndex === i
        const doll = focused && mode === 'interior' && !roomId
        return (
          <Villa
            key={v.id}
            index={i}
            evening={evening}
            focused={focused && mode !== 'overview'}
            showUpper={!(doll && level === 0)}
            showRoof={!doll}
          />
        )
      })}
    </>
  )
}
