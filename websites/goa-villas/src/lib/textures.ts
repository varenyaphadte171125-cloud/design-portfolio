import * as THREE from 'three'

/**
 * Procedural canvas textures — generated at runtime so the experience needs
 * no image downloads. Tones for the ground are sampled from the client's
 * drone footage (dry pink-gold grass, laterite soil, green scrub).
 * Drop real PBR textures into /public/textures later and swap them in here.
 */

const cache = new Map<string, THREE.Texture>()

function rng(seed: number) {
  let s = seed >>> 0
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0
    return s / 4294967296
  }
}

function make(
  key: string,
  size: number,
  draw: (ctx: CanvasRenderingContext2D, s: number, r: () => number) => void,
  repeat: [number, number] = [1, 1],
  color = true,
) {
  const k = `${key}:${repeat.join('x')}`
  const hit = cache.get(k)
  if (hit) return hit
  const c = document.createElement('canvas')
  c.width = c.height = size
  const ctx = c.getContext('2d')!
  draw(ctx, size, rng(key.length * 7919 + size))
  const t = new THREE.CanvasTexture(c)
  t.wrapS = t.wrapT = THREE.RepeatWrapping
  t.repeat.set(repeat[0], repeat[1])
  t.anisotropy = 4
  if (color) t.colorSpace = THREE.SRGBColorSpace
  cache.set(k, t)
  return t
}

function speckle(ctx: CanvasRenderingContext2D, s: number, r: () => number, colors: string[], n: number, min: number, max: number, alpha = 0.5) {
  for (let i = 0; i < n; i++) {
    ctx.globalAlpha = alpha * (0.4 + r() * 0.6)
    ctx.fillStyle = colors[Math.floor(r() * colors.length)]
    const w = min + r() * (max - min)
    ctx.beginPath()
    ctx.ellipse(r() * s, r() * s, w, w * (0.3 + r() * 0.7), r() * Math.PI, 0, Math.PI * 2)
    ctx.fill()
  }
  ctx.globalAlpha = 1
}

/** Dry season grassland, as seen in the drone footage. */
export function grassDry(repeat: [number, number]) {
  return make('grassDry', 512, (ctx, s, r) => {
    ctx.fillStyle = '#9c8458'
    ctx.fillRect(0, 0, s, s)
    speckle(ctx, s, r, ['#b39a6a', '#8f6f55', '#a7826d', '#c8b07e', '#7d6a48'], 900, 6, 40, 0.35)
    speckle(ctx, s, r, ['#6f7d3b', '#58702f', '#87924a'], 120, 4, 22, 0.45)
    // grass strokes
    ctx.lineWidth = 1
    for (let i = 0; i < 5000; i++) {
      ctx.strokeStyle = ['#d8c391', '#7a5e44', '#b08f6f', '#e2d1a2'][Math.floor(r() * 4)]
      ctx.globalAlpha = 0.25
      const x = r() * s
      const y = r() * s
      const a = r() * Math.PI
      ctx.beginPath()
      ctx.moveTo(x, y)
      ctx.lineTo(x + Math.cos(a) * 6, y + Math.sin(a) * 6)
      ctx.stroke()
    }
    ctx.globalAlpha = 1
  }, repeat)
}

/** Irrigated villa lawn. */
export function lawn(repeat: [number, number]) {
  return make('lawn', 256, (ctx, s, r) => {
    ctx.fillStyle = '#4f7a34'
    ctx.fillRect(0, 0, s, s)
    speckle(ctx, s, r, ['#5f8c3c', '#44702c', '#6a9645', '#3d6527'], 1400, 1, 6, 0.5)
  }, repeat)
}

export function asphalt(repeat: [number, number]) {
  return make('asphalt', 256, (ctx, s, r) => {
    ctx.fillStyle = '#1b1d1f'
    ctx.fillRect(0, 0, s, s)
    speckle(ctx, s, r, ['#25282a', '#141617', '#2c2f31'], 900, 0.5, 1.5, 0.35)
  }, repeat)
}

/** Goan laterite block — the region's traditional compound-wall stone. */
export function laterite(repeat: [number, number]) {
  return make('laterite', 256, (ctx, s, r) => {
    ctx.fillStyle = '#9a4f33'
    ctx.fillRect(0, 0, s, s)
    const rows = 4
    const h = s / rows
    for (let y = 0; y < rows; y++) {
      const off = (y % 2) * (s / 4)
      for (let x = -1; x < 3; x++) {
        ctx.fillStyle = ['#a65a3a', '#8f4a30', '#b0643f', '#99502f'][Math.floor(r() * 4)]
        ctx.fillRect(x * (s / 2) + off + 2, y * h + 2, s / 2 - 4, h - 4)
      }
    }
    speckle(ctx, s, r, ['#5e2e1d', '#c27a52', '#6f3a24'], 900, 1, 4, 0.5)
  }, repeat)
}

export function timber(tone: string, repeat: [number, number]) {
  return make('timber' + tone, 256, (ctx, s, r) => {
    ctx.fillStyle = tone
    ctx.fillRect(0, 0, s, s)
    for (let i = 0; i < 70; i++) {
      ctx.strokeStyle = r() > 0.5 ? 'rgba(40,20,8,0.22)' : 'rgba(255,220,170,0.10)'
      ctx.lineWidth = 0.5 + r() * 2
      const x = r() * s
      ctx.beginPath()
      ctx.moveTo(x, 0)
      for (let y = 0; y <= s; y += 16) ctx.lineTo(x + Math.sin(y * 0.03 + i) * 3, y)
      ctx.stroke()
    }
  }, repeat)
}

export function stone(tone: string, repeat: [number, number]) {
  return make('stone' + tone, 256, (ctx, s, r) => {
    ctx.fillStyle = '#7d7064'
    ctx.fillRect(0, 0, s, s)
    // ledgestone strips
    let y = 0
    while (y < s) {
      const h = 10 + r() * 16
      let x = -r() * 40
      while (x < s) {
        const w = 30 + r() * 70
        const c = new THREE.Color(tone).offsetHSL(0, (r() - 0.5) * 0.05, (r() - 0.5) * 0.12)
        ctx.fillStyle = `#${c.getHexString()}`
        ctx.fillRect(x + 1.5, y + 1.5, w - 3, h - 3)
        x += w
      }
      y += h
    }
    speckle(ctx, s, r, ['#000000', '#ffffff'], 600, 0.5, 2, 0.08)
  }, repeat)
}

export function roofShingle(tone: string, repeat: [number, number]) {
  return make('roof' + tone, 256, (ctx, s, r) => {
    ctx.fillStyle = tone
    ctx.fillRect(0, 0, s, s)
    const rows = 12
    const h = s / rows
    for (let y = 0; y < rows; y++) {
      const off = (y % 2) * 10
      for (let x = -1; x < 14; x++) {
        const c = new THREE.Color(tone).offsetHSL(0, 0, (r() - 0.5) * 0.08)
        ctx.fillStyle = `#${c.getHexString()}`
        ctx.fillRect(x * 20 + off + 1, y * h + 1, 18, h - 1)
      }
      ctx.fillStyle = 'rgba(0,0,0,0.35)'
      ctx.fillRect(0, y * h + h - 2, s, 2)
    }
  }, repeat)
}

export function poolTile(repeat: [number, number]) {
  return make('poolTile', 128, (ctx, s, r) => {
    ctx.fillStyle = '#e8f1ee'
    ctx.fillRect(0, 0, s, s)
    const n = 8
    for (let y = 0; y < n; y++)
      for (let x = 0; x < n; x++) {
        const c = new THREE.Color('#4fb3b0').offsetHSL(0, 0, (r() - 0.5) * 0.08)
        ctx.fillStyle = `#${c.getHexString()}`
        ctx.fillRect(x * (s / n) + 1, y * (s / n) + 1, s / n - 2, s / n - 2)
      }
  }, repeat)
}

export function deckBoards(tone: string, repeat: [number, number]) {
  return make('deck' + tone, 256, (ctx, s, r) => {
    ctx.fillStyle = '#2a1a10'
    ctx.fillRect(0, 0, s, s)
    const n = 8
    for (let i = 0; i < n; i++) {
      const c = new THREE.Color(tone).offsetHSL(0, 0, (r() - 0.5) * 0.08)
      ctx.fillStyle = `#${c.getHexString()}`
      ctx.fillRect(1, i * (s / n) + 1, s - 2, s / n - 2)
      ctx.fillStyle = 'rgba(0,0,0,0.25)'
      const j = r() * s
      ctx.fillRect(j, i * (s / n) + 1, 2, s / n - 2)
    }
  }, repeat)
}

export function terrazzo(repeat: [number, number]) {
  return make('terrazzo', 256, (ctx, s, r) => {
    ctx.fillStyle = '#e9e3d8'
    ctx.fillRect(0, 0, s, s)
    speckle(ctx, s, r, ['#b8ad9c', '#cfc5b5', '#9e9283', '#f6f1e8'], 900, 1, 4, 0.7)
  }, repeat)
}

export function render(repeat: [number, number]) {
  return make('render', 128, (ctx, s, r) => {
    ctx.fillStyle = '#f4f0e8'
    ctx.fillRect(0, 0, s, s)
    speckle(ctx, s, r, ['#e6e0d4', '#ffffff', '#ece6db'], 700, 1, 5, 0.5)
  }, repeat)
}
