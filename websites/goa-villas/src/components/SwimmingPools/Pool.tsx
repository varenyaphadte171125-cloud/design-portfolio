import * as THREE from 'three'
import { useMemo, useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { poolTile } from '../../lib/textures'
import type { PoolStyle } from '../../config/villas'
import type { VillaMaterials } from '../../lib/materials'
import { Box } from '../Villas/VillaParts'

const vert = /* glsl */ `
  varying vec2 vUv;
  varying vec3 vWorld;
  void main() {
    vUv = uv;
    vec4 w = modelMatrix * vec4(position, 1.0);
    vWorld = w.xyz;
    gl_Position = projectionMatrix * viewMatrix * w;
  }
`
const frag = /* glsl */ `
  uniform float uTime;
  uniform float uEvening;
  uniform vec3 uDeep;
  uniform vec3 uShallow;
  uniform vec3 uSky;
  varying vec2 vUv;
  varying vec3 vWorld;
  float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
  float noise(vec2 p){
    vec2 i = floor(p); vec2 f = fract(p);
    vec2 u = f*f*(3.0-2.0*f);
    return mix(mix(hash(i), hash(i+vec2(1,0)), u.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), u.x), u.y);
  }
  void main() {
    vec2 p = vWorld.xz * 1.6;
    float t = uTime * 0.6;
    float n = noise(p + vec2(t, t*0.7)) * 0.5 + noise(p*2.3 - vec2(t*0.8, t*0.3)) * 0.5;
    // caustic-like bright web
    float c = pow(1.0 - abs(n - 0.5) * 2.0, 6.0);
    vec3 viewDir = normalize(cameraPosition - vWorld);
    float fres = pow(1.0 - clamp(viewDir.y, 0.0, 1.0), 3.0);
    vec3 col = mix(uShallow, uDeep, smoothstep(0.1, 0.9, abs(vUv.x - 0.5) * 2.0) * 0.4 + 0.3);
    col += c * mix(0.22, 0.45, uEvening);
    col = mix(col, uSky, fres * 0.55);
    // underwater lights at night
    col += uEvening * vec3(0.05, 0.35, 0.42) * (1.0 - fres);
    gl_FragColor = vec4(col, 1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`

export function useWaterMaterial(evening: boolean) {
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader: vert,
        fragmentShader: frag,
        uniforms: {
          uTime: { value: 0 },
          uEvening: { value: 0 },
          uDeep: { value: new THREE.Color('#0d6f7a') },
          uShallow: { value: new THREE.Color('#3fc2c4') },
          uSky: { value: new THREE.Color('#bfe3f0') },
        },
      }),
    [],
  )
  const target = evening ? 1 : 0
  useFrame((_, dt) => {
    mat.uniforms.uTime.value += dt
    const u = mat.uniforms.uEvening
    u.value += (target - u.value) * Math.min(1, dt * 2)
    ;(mat.uniforms.uSky.value as THREE.Color).set(evening ? '#f2a46b' : '#bfe3f0')
  })
  return mat
}

/**
 * Sunk pool: tiled basin, stone coping, animated water.
 * Positioned by its centre on the garden plane (y = 0 is garden level).
 */
export function Pool({
  center,
  size,
  style,
  evening,
  mats,
}: {
  center: [number, number]
  size: [number, number]
  style: PoolStyle
  evening: boolean
  mats: VillaMaterials
}) {
  const [w, l] = size
  const depth = 1.4
  const water = useWaterMaterial(evening)
  const tile = useMemo(() => new THREE.MeshStandardMaterial({ map: poolTile([4, 2]), roughness: 0.3 }), [])
  const tileInside = useMemo(() => new THREE.MeshStandardMaterial({ map: poolTile([4, 2]), roughness: 0.3, side: THREE.BackSide }), [])
  const glow = useRef<THREE.PointLight>(null)

  return (
    <group position={[center[0], 0, center[1]]}>
      {/* basin (inside faces) */}
      <mesh position={[0, -depth / 2, 0]} material={tileInside} receiveShadow>
        <boxGeometry args={[w, depth, l]} />
      </mesh>
      {/* water surface */}
      <mesh position={[0, -0.12, 0]} rotation-x={-Math.PI / 2} material={water}>
        <planeGeometry args={[w, l, 1, 1]} />
      </mesh>
      {/* coping */}
      <Box p={[w / 2 + 0.2, 0.03, 0]} s={[0.4, 0.06, l + 0.8]} m={mats.stone} />
      <Box p={[-w / 2 - 0.2, 0.03, 0]} s={[0.4, 0.06, l + 0.8]} m={mats.stone} />
      <Box p={[0, 0.03, l / 2 + 0.2]} s={[w, 0.06, 0.4]} m={mats.stone} />
      <Box p={[0, 0.03, -l / 2 - 0.2]} s={[w, 0.06, 0.4]} m={mats.stone} />
      {/* entry steps */}
      <Box p={[0, -0.35, l / 2 - 0.4]} s={[w - 0.1, 0.5, 0.8]} m={tile} />
      {style === 'spa' && (
        <group position={[0, 0, -l / 2 + 1.1]}>
          <Box p={[0, 0.2, 1.0]} s={[w, 0.4, 0.2]} m={mats.stone} />
          <Box p={[0, -0.4, 0]} s={[w - 0.2, 0.3, 1.8]} m={tile} />
        </group>
      )}
      {style === 'lounge' && (
        <group position={[w / 2 - 0.4, 0, -l / 2 + 1.4]}>
          <Box p={[0, -0.35, 0]} s={[0.7, 0.5, 2.4]} m={mats.stone} />
        </group>
      )}
      {style === 'linear' && (
        // water spout wall at the far end
        <Box p={[0, 0.5, -l / 2 - 0.55]} s={[w + 0.8, 1.0, 0.3]} m={mats.stone} />
      )}
      {evening && <pointLight ref={glow} position={[0, 0.3, 0]} color="#5fe3e8" intensity={6} distance={7} decay={2} />}
    </group>
  )
}
