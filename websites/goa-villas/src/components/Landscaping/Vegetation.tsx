import * as THREE from 'three'
import { useLayoutEffect, useMemo, useRef } from 'react'
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js'

/** Instanced, vertex-coloured vegetation: one draw call per species. */

function colorize(g0: THREE.BufferGeometry, c: THREE.Color, jitter = 0) {
  // normalise so every part merges: non-indexed, position + normal + color only
  const g = g0.index ? g0.toNonIndexed() : g0
  g.deleteAttribute('uv')
  if (!g.attributes.normal) g.computeVertexNormals()
  const n = g.attributes.position.count
  const arr = new Float32Array(n * 3)
  for (let i = 0; i < n; i++) {
    const k = 1 + (Math.random() - 0.5) * jitter
    arr[i * 3] = c.r * k
    arr[i * 3 + 1] = c.g * k
    arr[i * 3 + 2] = c.b * k
  }
  g.setAttribute('color', new THREE.BufferAttribute(arr, 3))
  return g
}

function palmGeometry() {
  const parts: THREE.BufferGeometry[] = []
  // gently curved trunk
  const curve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0, 0, 0),
    new THREE.Vector3(0.25, 3, 0),
    new THREE.Vector3(0.7, 6, 0),
    new THREE.Vector3(1.2, 9, 0),
  ])
  const trunk = new THREE.TubeGeometry(curve, 10, 0.17, 6, false)
  parts.push(colorize(trunk, new THREE.Color('#7b6a55'), 0.25))
  const top = new THREE.Vector3(1.2, 9, 0)
  // fronds: tapered drooping ribbons
  const N = 11
  for (let i = 0; i < N; i++) {
    const a = (i / N) * Math.PI * 2 + Math.random() * 0.3
    const len = 3.4 + Math.random() * 0.8
    const pts: number[] = []
    const seg = 7
    for (let s = 0; s <= seg; s++) {
      const t = s / seg
      const r = t * len
      const y = Math.sin(t * Math.PI * 0.55) * 1.1 - t * t * 2.2
      const w = Math.sin(t * Math.PI) * 0.55 + 0.05
      const cx = Math.cos(a) * r
      const cz = Math.sin(a) * r
      const px = -Math.sin(a) * w
      const pz = Math.cos(a) * w
      pts.push(cx - px, y - 0.1 * t, cz - pz, cx + px, y - 0.1 * t, cz + pz)
    }
    const pos: number[] = []
    for (let s = 0; s < seg; s++) {
      const i0 = s * 6
      const i1 = (s + 1) * 6
      const v = (k: number) => pts.slice(k, k + 3)
      pos.push(...v(i0), ...v(i1), ...v(i0 + 3), ...v(i0 + 3), ...v(i1), ...v(i1 + 3))
    }
    const g = new THREE.BufferGeometry()
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3))
    g.translate(top.x, top.y, top.z)
    g.computeVertexNormals()
    parts.push(colorize(g, new THREE.Color(i % 3 === 0 ? '#5d7f2c' : '#4b6f25'), 0.2))
  }
  const coconuts = new THREE.IcosahedronGeometry(0.35, 0)
  coconuts.translate(top.x, top.y - 0.3, top.z)
  parts.push(colorize(coconuts, new THREE.Color('#6b5a2a')))
  const g = mergeGeometries(parts)!
  return g
}

function shrubGeometry() {
  const g = new THREE.IcosahedronGeometry(1, 1)
  const p = g.attributes.position
  for (let i = 0; i < p.count; i++) {
    const v = new THREE.Vector3().fromBufferAttribute(p, i)
    v.multiplyScalar(0.8 + Math.sin(v.x * 5 + v.z * 3) * 0.12 + Math.cos(v.y * 7) * 0.08)
    v.y *= 0.75
    p.setXYZ(i, v.x, v.y + 0.55, v.z)
  }
  g.computeVertexNormals()
  return colorize(g, new THREE.Color('#5f8f2f'), 0.35)
}

function treeGeometry() {
  const trunk = new THREE.CylinderGeometry(0.18, 0.28, 3, 6)
  trunk.translate(0, 1.5, 0)
  const parts = [colorize(trunk, new THREE.Color('#5d4a37'))]
  const blobs: [number, number, number, number][] = [
    [0, 4.2, 0, 2.2],
    [1.3, 3.6, 0.4, 1.5],
    [-1.1, 3.8, -0.6, 1.6],
    [0.2, 5.3, 0.3, 1.4],
  ]
  for (const [x, y, z, r] of blobs) {
    const b = new THREE.IcosahedronGeometry(r, 1)
    b.translate(x, y, z)
    parts.push(colorize(b, new THREE.Color('#3f6a28'), 0.3))
  }
  return mergeGeometries(parts)!
}

function frangipaniGeometry() {
  const trunk = new THREE.CylinderGeometry(0.1, 0.15, 1.6, 5)
  trunk.translate(0, 0.8, 0)
  const parts = [colorize(trunk, new THREE.Color('#8a7a68'))]
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2
    const b = new THREE.IcosahedronGeometry(0.7, 0)
    b.scale(1, 0.55, 1)
    b.translate(Math.cos(a) * 0.8, 2.0 + (i % 2) * 0.3, Math.sin(a) * 0.8)
    parts.push(colorize(b, new THREE.Color('#4d7a30'), 0.2))
    const f = new THREE.IcosahedronGeometry(0.22, 0)
    f.translate(Math.cos(a) * 0.9, 2.4 + (i % 2) * 0.3, Math.sin(a) * 0.9)
    parts.push(colorize(f, new THREE.Color('#f7efe0')))
  }
  return mergeGeometries(parts)!
}

export type Instance = { p: [number, number, number]; s?: number; r?: number }

function Instanced({ geo, items, cast = true }: { geo: THREE.BufferGeometry; items: Instance[]; cast?: boolean }) {
  const ref = useRef<THREE.InstancedMesh>(null)
  const mat = useMemo(() => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, side: THREE.DoubleSide }), [])
  useLayoutEffect(() => {
    const m = ref.current
    if (!m) return
    const o = new THREE.Object3D()
    items.forEach((it, i) => {
      o.position.set(...it.p)
      o.rotation.set(0, it.r ?? 0, 0)
      o.scale.setScalar(it.s ?? 1)
      o.updateMatrix()
      m.setMatrixAt(i, o.matrix)
    })
    m.instanceMatrix.needsUpdate = true
    m.computeBoundingSphere()
  }, [items])
  if (!items.length) return null
  return <instancedMesh ref={ref} args={[geo, mat, items.length]} castShadow={cast} receiveShadow frustumCulled={false} />
}

export function Palms({ items }: { items: Instance[] }) {
  const geo = useMemo(palmGeometry, [])
  return <Instanced geo={geo} items={items} />
}
export function Shrubs({ items }: { items: Instance[] }) {
  const geo = useMemo(shrubGeometry, [])
  return <Instanced geo={geo} items={items} cast={false} />
}
export function Trees({ items, cast = false }: { items: Instance[]; cast?: boolean }) {
  const geo = useMemo(treeGeometry, [])
  return <Instanced geo={geo} items={items} cast={cast} />
}
export function Frangipani({ items }: { items: Instance[] }) {
  const geo = useMemo(frangipaniGeometry, [])
  return <Instanced geo={geo} items={items} />
}

function ridge(a: number, seed: number) {
  // layered sine "fbm" along the angle — deterministic, no texture needed
  let h = 0
  let amp = 1
  let f = 1
  for (let k = 0; k < 6; k++) {
    h += Math.sin(a * f * 3.1 + seed * (k + 1) * 1.7) * amp + Math.sin(a * f * 7.3 - seed * k) * amp * 0.5
    amp *= 0.5
    f *= 2.1
  }
  return h
}

interface Layer {
  dist: number
  depth: number
  height: number
  span: number // half-angle in radians around the bearing
  seed: number
  near: string
  far: string
  peak: string
}

/**
 * Mountain backdrop — the hero view. A main Western-Ghats-style range centred on
 * ASSUMPTIONS.mountainBearing, with paler layers behind it (aerial perspective),
 * plus a low ring of hills all round so no horizon is empty.
 * fog:false so the ridges stay crisp; haze is painted into the vertex colours.
 */
export function Mountains({ bearing }: { bearing: number }) {
  const geo = useMemo(() => {
    const b = (bearing * Math.PI) / 180
    const layers: Layer[] = [
      { dist: 900, depth: 500, height: 210, span: Math.PI * 0.42, seed: 1.3, near: '#3d5a34', far: '#5d7a55', peak: '#6f8a66' },
      { dist: 1350, depth: 600, height: 330, span: Math.PI * 0.5, seed: 2.9, near: '#5c7a68', far: '#7f9a8c', peak: '#93aa9f' },
      { dist: 1950, depth: 700, height: 460, span: Math.PI * 0.55, seed: 4.1, near: '#8aa2a4', far: '#a7b9bd', peak: '#bccbcf' },
      // low hills all around the horizon
      { dist: 700, depth: 450, height: 60, span: Math.PI, seed: 6.7, near: '#55703f', far: '#6d8656', peak: '#7d9264' },
    ]
    const parts: THREE.BufferGeometry[] = []
    for (const L of layers) {
      const segA = 220
      const segR = 8
      const pos: number[] = []
      const col: number[] = []
      const idx: number[] = []
      const cN = new THREE.Color(L.near)
      const cF = new THREE.Color(L.far)
      const cP = new THREE.Color(L.peak)
      for (let i = 0; i <= segA; i++) {
        const u = i / segA
        const a = b - L.span + u * L.span * 2
        // fade height toward the ends of a partial range
        const edge = L.span >= Math.PI ? 1 : Math.pow(Math.sin(u * Math.PI), 0.6)
        const crest = Math.max(0.15, 0.62 + ridge(a, L.seed) * 0.32) * L.height * edge
        for (let j = 0; j <= segR; j++) {
          const t = j / segR
          const r = L.dist + t * L.depth
          // profile: rises from 0 at the front edge to the crest at ~55% depth, then falls
          const prof = t < 0.55 ? Math.sin((t / 0.55) * Math.PI * 0.5) : Math.cos(((t - 0.55) / 0.45) * Math.PI * 0.5) * 0.9 + 0.1
          const y = crest * prof * (j === 0 ? 0 : 1) - (j === 0 ? 4 : 0)
          // world: bearing 0 = north (-z), 90 = east (+x)
          pos.push(Math.sin(a) * r, y, -Math.cos(a) * r)
          const k = y / Math.max(1, L.height)
          const c = cN.clone().lerp(cF, t * 0.6).lerp(cP, Math.max(0, k - 0.45) * 1.2)
          col.push(c.r, c.g, c.b)
        }
      }
      for (let i = 0; i < segA; i++)
        for (let j = 0; j < segR; j++) {
          const a0 = i * (segR + 1) + j
          const a1 = a0 + segR + 1
          idx.push(a0, a0 + 1, a1, a1, a0 + 1, a1 + 1)
        }
      const g = new THREE.BufferGeometry()
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3))
      g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3))
      g.setIndex(idx)
      g.computeVertexNormals()
      parts.push(g)
    }
    return mergeGeometries(parts)!
  }, [bearing])
  return (
    <mesh geometry={geo} receiveShadow={false}>
      <meshStandardMaterial vertexColors roughness={1} fog={false} side={THREE.DoubleSide} />
    </mesh>
  )
}
