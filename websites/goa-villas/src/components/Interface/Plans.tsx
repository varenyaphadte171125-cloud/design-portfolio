import { useState } from 'react'
import { FF_RECT, GF_RECT, ROOMS, VILLAS, roomArea, AREA_SUMMARY, type Level } from '../../config/villas'
import { ALL_PLOTS, CORNERS, INTERNAL_ROAD, ASSUMPTIONS, EXISTING_ROAD } from '../../config/plots'
import { poolCenter } from '../../lib/placement'
import { useStore } from '../../state/store'

/** Conceptual floor plans + site plan, drawn from the same data as the 3D model. */
export function PlansOverlay() {
  const villaIndex = useStore((s) => s.villaIndex) ?? 0
  const setOverlay = useStore((s) => s.setOverlay)
  const [tab, setTab] = useState<'gf' | 'ff' | 'site'>('gf')
  const v = VILLAS[villaIndex]
  return (
    <div className="overlay" role="dialog" aria-label="Plans">
      <div className="overlay-card plans">
        <header className="overlay-head">
          <div>
            <div className="eyebrow">Conceptual drawings · {v.name} · Plot {v.plotSheetNo}</div>
            <h2>{tab === 'site' ? 'Site arrangement' : tab === 'gf' ? 'Ground floor plan' : 'First floor plan'}</h2>
          </div>
          <button className="icon-btn" onClick={() => setOverlay(null)} aria-label="Close">
            ✕
          </button>
        </header>
        <div className="seg">
          <button className={tab === 'gf' ? 'on' : ''} onClick={() => setTab('gf')}>
            Ground floor
          </button>
          <button className={tab === 'ff' ? 'on' : ''} onClick={() => setTab('ff')}>
            First floor
          </button>
          <button className={tab === 'site' ? 'on' : ''} onClick={() => setTab('site')}>
            Site
          </button>
        </div>
        {tab === 'site' ? <SitePlanSvg /> : <FloorPlanSvg level={tab === 'gf' ? 0 : 1} villa={villaIndex} />}
        <p className="fineprint">
          {tab === 'site'
            ? `Plot lengths are derived from the areas on the layout photo assuming a ${ASSUMPTIONS.plotDepth} m plot depth; replace with survey values in config/plots.ts.`
            : `Ground floor ≈ ${AREA_SUMMARY.groundFloor} m² · First floor ≈ ${AREA_SUMMARY.firstFloorEnclosed} m² + balcony ${AREA_SUMMARY.balcony} m² + terrace ${AREA_SUMMARY.terrace} m². Conceptual only — verify setbacks, coverage and FAR with a qualified architect.`}
        </p>
      </div>
    </div>
  )
}

function FloorPlanSvg({ level, villa }: { level: Level; villa: number }) {
  const S = 34 // px per metre
  // draw with the road (+x) on the right; rotate so z runs down
  const minX = -11
  const minZ = -7.3
  const W = 22 * S
  const H = 14.6 * S
  const tx = (x: number) => (x - minX) * S
  const tz = (z: number) => (z - minZ) * S
  const rooms = ROOMS.filter((r) => r.level === level)
  const fp = level === 0 ? GF_RECT : FF_RECT
  const pc = poolCenter(villa)
  const [pw, pl] = VILLAS[villa].poolSize
  return (
    <svg className="plan-svg" viewBox={`-10 -10 ${W + 20} ${H + 40}`} role="img" aria-label="floor plan">
      <rect x={0} y={0} width={W} height={H} className="plot-bg" />
      {level === 0 && (
        <>
          <rect x={tx(pc[0] - pw / 2)} y={tz(pc[1] - pl / 2)} width={pw * S} height={pl * S} className="pool" />
          <text x={tx(pc[0])} y={tz(pc[1])} className="lbl small" textAnchor="middle">
            Pool
          </text>
          <rect x={tx(-7)} y={tz(-6.6)} width={1.5 * S} height={12.8 * S} className="deck" />
          <rect x={tx(5)} y={tz(-6.9)} width={5.9 * S} height={3.4 * S} className="park" />
          <text x={tx(7.9)} y={tz(-5.1)} className="lbl small" textAnchor="middle">
            Parking
          </text>
          <text x={tx(9.3)} y={tz(3.6)} className="lbl small" textAnchor="middle">
            Entry ↓
          </text>
        </>
      )}
      <rect x={tx(fp[0])} y={tz(fp[1])} width={(fp[2] - fp[0]) * S} height={(fp[3] - fp[1]) * S} className="footprint" />
      {rooms.map((r) => {
        const [x0, z0, x1, z1] = r.rect
        const outdoor = r.type === 'balcony' || r.type === 'terrace'
        return (
          <g key={r.id}>
            <rect x={tx(x0)} y={tz(z0)} width={(x1 - x0) * S} height={(z1 - z0) * S} className={outdoor ? 'room outdoor' : 'room'} />
            <text x={tx((x0 + x1) / 2)} y={tz((z0 + z1) / 2) - 4} className="lbl" textAnchor="middle">
              {r.name}
            </text>
            <text x={tx((x0 + x1) / 2)} y={tz((z0 + z1) / 2) + 12} className="lbl small" textAnchor="middle">
              {roomArea(r).toFixed(1)} m²
            </text>
          </g>
        )
      })}
      <text x={W - 4} y={H + 24} className="lbl small" textAnchor="end">
        Internal road →  (garden &amp; pool ←)   0 — 5 m
      </text>
      <line x1={8} y1={H + 20} x2={8 + 5 * S} y2={H + 20} className="scale" />
    </svg>
  )
}

function SitePlanSvg() {
  // whole layout, north up
  const S = 2.6
  const xs = ALL_PLOTS.flatMap((p) => p.polygon.map((v) => v[0]))
  const zs = ALL_PLOTS.flatMap((p) => p.polygon.map((v) => v[1]))
  const minX = Math.min(...xs) - 12
  const minZ = Math.min(...zs) - 18
  const W = (Math.max(...xs) + 12 - minX) * S
  const H = (Math.max(...zs) + 8 - minZ) * S
  const tx = (x: number) => (x - minX) * S
  const tz = (z: number) => (z - minZ) * S
  return (
    <svg className="plan-svg site" viewBox={`0 0 ${W} ${H}`} role="img" aria-label="site plan">
      <rect x={0} y={tz(EXISTING_ROAD.z0)} width={W} height={(EXISTING_ROAD.z1 - EXISTING_ROAD.z0) * S} className="road" />
      <rect x={tx(INTERNAL_ROAD.x0)} y={tz(INTERNAL_ROAD.z0)} width={6 * S} height={(INTERNAL_ROAD.z1 - INTERNAL_ROAD.z0) * S} className="road" />
      {ALL_PLOTS.map((p) => (
        <g key={p.id}>
          <polygon points={p.polygon.map(([x, z]) => `${tx(x)},${tz(z)}`).join(' ')} className={p.selected ? 'sel' : p.openSpace ? 'os' : 'plot'} />
          <text x={tx((p.polygon[0][0] + p.polygon[2][0]) / 2)} y={tz((p.polygon[0][1] + p.polygon[2][1]) / 2) + 3} className="lbl tiny" textAnchor="middle">
            {p.openSpace ? 'Open space' : p.sheetNo}
          </text>
        </g>
      ))}
      {(Object.keys(CORNERS) as (keyof typeof CORNERS)[]).map((k) => (
        <text key={k} x={tx(CORNERS[k][0]) + (CORNERS[k][0] < 0 ? -10 : 10)} y={tz(CORNERS[k][1]) + 4} className="lbl corner" textAnchor="middle">
          {k}
        </text>
      ))}
    </svg>
  )
}
