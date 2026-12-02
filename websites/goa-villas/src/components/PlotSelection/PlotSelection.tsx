import { Html, Line } from '@react-three/drei'
import { useMemo } from 'react'
import { centroid } from '../../config/plots'
import { VILLAS } from '../../config/villas'
import { VILLA_GROUND, villaPlacement } from '../../lib/placement'
import { useStore } from '../../state/store'

export function PlotSelection() {
  const mode = useStore((s) => s.mode)
  const villaIndex = useStore((s) => s.villaIndex)
  const hover = useStore((s) => s.hoverIndex)
  const setHover = useStore((s) => s.setHover)
  const select = useStore((s) => s.selectVilla)
  const interactive = mode === 'overview' || mode === 'plot'

  return (
    <group>
      {VILLAS.map((v, i) => (
        <PlotItem
          key={v.id}
          index={i}
          interactive={interactive}
          active={villaIndex === i}
          hovered={hover === i}
          showLabel={mode === 'overview' || (mode === 'plot' && villaIndex !== i)}
          onHover={(h) => {
            setHover(h ? i : null)
            document.body.style.cursor = h ? 'pointer' : ''
          }}
          onSelect={() => select(i)}
        />
      ))}
    </group>
  )
}

function PlotItem({
  index,
  interactive,
  active,
  hovered,
  showLabel,
  onHover,
  onSelect,
}: {
  index: number
  interactive: boolean
  active: boolean
  hovered: boolean
  showLabel: boolean
  onHover: (h: boolean) => void
  onSelect: () => void
}) {
  const { design, plot } = villaPlacement(index)
  const [cx, cz] = centroid(plot.polygon)
  const outline = useMemo(
    () => [...plot.polygon, plot.polygon[0]].map(([x, z]) => [x, VILLA_GROUND + 1.28, z] as [number, number, number]),
    [plot],
  )
  const xs = plot.polygon.map((p) => p[0])
  const zs = plot.polygon.map((p) => p[1])
  const w = Math.max(...xs) - Math.min(...xs)
  const d = Math.max(...zs) - Math.min(...zs)
  const lit = active || hovered

  return (
    <group>
      {interactive && (
        <mesh
          position={[cx, 5, cz]}
          onPointerOver={(e) => {
            e.stopPropagation()
            onHover(true)
          }}
          onPointerOut={() => onHover(false)}
          onClick={(e) => {
            e.stopPropagation()
            onSelect()
          }}
        >
          <boxGeometry args={[w, 10, d]} />
          <meshBasicMaterial transparent opacity={0} depthWrite={false} />
        </mesh>
      )}
      <Line points={outline} color={lit ? '#f2c46d' : '#ffffff'} lineWidth={lit ? 4 : 2} transparent opacity={lit ? 1 : 0.7} />
      {showLabel && (
        <Html position={[cx, 14, cz]} center zIndexRange={[20, 10]}>
          <button className={`plot-tag ${lit ? 'lit' : ''}`} onClick={onSelect} onPointerEnter={() => onHover(true)} onPointerLeave={() => onHover(false)}>
            <span className="plot-tag-no">Plot {plot.sheetNo}</span>
            <span className="plot-tag-name">{design.name}</span>
            <span className="plot-tag-area">≈ {plot.area} m²</span>
          </button>
        </Html>
      )}
    </group>
  )
}
