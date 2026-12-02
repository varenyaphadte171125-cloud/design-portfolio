import * as THREE from 'three'
import { useEffect, useMemo, useRef } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import { Environment, Lightformer, Sky } from '@react-three/drei'
import { useStore } from '../../state/store'
import { CLUSTER_CENTER } from '../../config/plots'
import { toWorld } from '../../lib/placement'

/**
 * Day: high afternoon sun from the south-west (Goa, ~15.6° N).
 * Evening: golden hour, sun low in the west — behind the pool gardens
 * (assuming the top of the layout sheet is north).
 */
const DAY = { sun: new THREE.Vector3(-0.55, 0.78, 0.3).normalize(), color: '#fff3e2', intensity: 3.0, hemi: 0.9, fog: '#cfdde3' }
const EVE = { sun: new THREE.Vector3(-0.95, 0.16, 0.25).normalize(), color: '#ffa860', intensity: 2.8, hemi: 0.6, fog: '#e9b48c' }

export function Lighting() {
  const evening = useStore((s) => s.evening)
  const quality = useStore((s) => s.quality)
  const mode = useStore((s) => s.mode)
  const villaIndex = useStore((s) => s.villaIndex)
  const sun = useRef<THREE.DirectionalLight>(null)
  const hemi = useRef<THREE.HemisphereLight>(null)
  const scene = useThree((s) => s.scene)
  const cur = useMemo(() => ({ dir: DAY.sun.clone(), color: new THREE.Color(DAY.color), k: 0 }), [])

  useEffect(() => {
    scene.fog = new THREE.Fog(DAY.fog, 260, 1700)
  }, [scene])

  useFrame((_, dt) => {
    const t = evening ? 1 : 0
    cur.k += (t - cur.k) * Math.min(1, dt * 1.5)
    const k = cur.k
    cur.dir.copy(DAY.sun).lerp(EVE.sun, k).normalize()
    // shadow frustum follows what we look at
    const focus =
      villaIndex !== null && mode !== 'overview' ? toWorld(villaIndex, [0, 0, 0]) : new THREE.Vector3(CLUSTER_CENTER[0], 0, CLUSTER_CENTER[1])
    const l = sun.current
    if (l) {
      l.position.copy(focus).addScaledVector(cur.dir, 150)
      l.target.position.copy(focus)
      l.target.updateMatrixWorld()
      l.color.set(DAY.color).lerp(new THREE.Color(EVE.color), k)
      l.intensity = THREE.MathUtils.lerp(DAY.intensity, EVE.intensity, k)
      const ext = villaIndex !== null && mode !== 'overview' ? 26 : 45
      const cam = l.shadow.camera
      if (cam.right !== ext) {
        cam.left = -ext
        cam.right = ext
        cam.top = ext
        cam.bottom = -ext
        cam.updateProjectionMatrix()
      }
    }
    if (hemi.current) hemi.current.intensity = THREE.MathUtils.lerp(DAY.hemi, EVE.hemi, k)
    if (scene.fog instanceof THREE.Fog) scene.fog.color.set(DAY.fog).lerp(new THREE.Color(EVE.fog), k)
  })

  const mapSize = quality === 'high' ? 2048 : 1024
  const sunPos = (evening ? EVE.sun : DAY.sun).clone().multiplyScalar(1000)

  return (
    <>
      <Sky
        distance={4500}
        sunPosition={sunPos}
        turbidity={evening ? 9 : 5}
        rayleigh={evening ? 3.2 : 1.2}
        mieCoefficient={evening ? 0.012 : 0.005}
        mieDirectionalG={0.85}
      />
      <hemisphereLight ref={hemi} args={['#dbeaf5', '#6b5a3c', DAY.hemi]} />
      <directionalLight
        ref={sun}
        castShadow
        shadow-mapSize={[mapSize, mapSize]}
        shadow-bias={-0.0004}
        shadow-normalBias={0.04}
        shadow-camera-near={10}
        shadow-camera-far={400}
      />
      {/* procedural studio environment for glass / water reflections — no HDR download */}
      <Environment key={evening ? 'eve' : 'day'} resolution={128} frames={1}>
        <Lightformer form="rect" intensity={evening ? 1.2 : 2.5} color={evening ? '#ffb27a' : '#ffffff'} scale={[40, 10, 1]} position={[0, 12, -30]} />
        <Lightformer form="rect" intensity={evening ? 0.6 : 1.5} color={evening ? '#ff8a4a' : '#cfe6ff'} scale={[40, 20, 1]} position={[-30, 8, 0]} rotation-y={Math.PI / 2} />
        <Lightformer form="rect" intensity={0.8} color={evening ? '#4a3a6a' : '#e6f1ff'} scale={[60, 60, 1]} position={[0, 40, 0]} rotation-x={Math.PI / 2} />
        <Lightformer form="rect" intensity={0.4} color="#8a7a5a" scale={[60, 60, 1]} position={[0, -10, 0]} rotation-x={-Math.PI / 2} />
      </Environment>
    </>
  )
}
