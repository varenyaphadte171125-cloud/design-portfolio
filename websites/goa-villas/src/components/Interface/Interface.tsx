import { useEffect, useRef, useState } from 'react'
import { useStore, type ExteriorView } from '../../state/store'
import { PROJECT } from '../../config/project'
import { ROOMS, VILLAS, AREA_SUMMARY } from '../../config/villas'
import { ASSUMPTIONS } from '../../config/plots'
import { villaPlacement } from '../../lib/placement'
import { SHOTS } from '../Cinematic/shots'
import { PlansOverlay } from './Plans'

export function Interface() {
  const mode = useStore((s) => s.mode)
  const overlay = useStore((s) => s.overlay)
  return (
    <div className="ui">
      <Loader />
      {mode !== 'loading' && (
        <>
          <TopBar />
          {mode === 'intro' && <IntroCaption />}
          {mode === 'overview' && <OverviewDock />}
          {mode === 'plot' && <PlotDock />}
          {mode === 'villa' && <VillaDock />}
          {mode === 'interior' && <InteriorDock />}
        </>
      )}
      {overlay === 'plans' && <PlansOverlay />}
      {overlay === 'film' && <FilmOverlay />}
      {overlay === 'info' && <InfoOverlay />}
    </div>
  )
}

function Loader() {
  const mode = useStore((s) => s.mode)
  const [gone, setGone] = useState(false)
  useEffect(() => {
    if (mode !== 'loading') {
      const t = setTimeout(() => setGone(true), 1200)
      return () => clearTimeout(t)
    }
  }, [mode])
  if (gone) return null
  return (
    <div className={`loader ${mode !== 'loading' ? 'out' : ''}`}>
      <div className="loader-inner">
        <div className="eyebrow">{PROJECT.subtitle}</div>
        <h1>{PROJECT.title}</h1>
        <div className="loader-bar">
          <span />
        </div>
        <p>Preparing the site model…</p>
      </div>
    </div>
  )
}

function TopBar() {
  const evening = useStore((s) => s.evening)
  const toggleEvening = useStore((s) => s.toggleEvening)
  const setOverlay = useStore((s) => s.setOverlay)
  const reset = useStore((s) => s.resetCamera)
  const back = useStore((s) => s.backToAerial)
  const mode = useStore((s) => s.mode)
  return (
    <>
      <div className="brand">
        <div className="eyebrow">{PROJECT.subtitle}</div>
        <div className="brand-title">{PROJECT.title}</div>
      </div>
      <div className="tools">
        <button className={`pill ${evening ? 'on' : ''}`} onClick={toggleEvening} aria-pressed={evening} title="Day / golden hour">
          <span className="pill-ico">{evening ? '☾' : '☀'}</span>
          <span className="pill-txt">{evening ? 'Evening' : 'Day'}</span>
        </button>
        <button className="pill" onClick={() => setOverlay('plans')} title="Floor plans & site plan">
          <span className="pill-ico">▦</span>
          <span className="pill-txt">Plans</span>
        </button>
        <button className="pill" onClick={() => setOverlay('film')} title="Cinematic film">
          <span className="pill-ico">▶</span>
          <span className="pill-txt">Film</span>
        </button>
        {mode !== 'overview' && mode !== 'intro' && (
          <button className="pill" onClick={back} title="Return to aerial view">
            <span className="pill-ico">⌂</span>
            <span className="pill-txt">Aerial</span>
          </button>
        )}
        <button className="pill" onClick={reset} title="Reset camera">
          <span className="pill-ico">⟲</span>
          <span className="pill-txt">Reset</span>
        </button>
        <button className="pill" onClick={() => setOverlay('info')} title="About this visualisation">
          <span className="pill-ico">i</span>
        </button>
      </div>
    </>
  )
}

function IntroCaption() {
  const setMode = useStore((s) => s.setMode)
  return (
    <div className="dock intro">
      <p className="lede">{PROJECT.intro}</p>
      <button className="link" onClick={() => setMode('overview')}>
        Skip intro →
      </button>
    </div>
  )
}

function VillaCards({ compact = false }: { compact?: boolean }) {
  const select = useStore((s) => s.selectVilla)
  const current = useStore((s) => s.villaIndex)
  const setHover = useStore((s) => s.setHover)
  return (
    <div className={`cards ${compact ? 'compact' : ''}`}>
      {VILLAS.map((v, i) => {
        const { plot } = villaPlacement(i)
        return (
          <button
            key={v.id}
            className={`card ${current === i ? 'on' : ''}`}
            onClick={() => select(i)}
            onPointerEnter={() => setHover(i)}
            onPointerLeave={() => setHover(null)}
          >
            <span className="card-no">Villa {i + 1} · Plot {plot.sheetNo}</span>
            <span className="card-name">{v.name}</span>
            <span className="card-meta">≈ {plot.area} m² plot</span>
          </button>
        )
      })}
    </div>
  )
}

function OverviewDock() {
  return (
    <div className="dock">
      <div className="dock-head">
        <span className="eyebrow">Select a plot</span>
        <span className="hint">Drag to orbit · scroll / pinch to zoom</span>
      </div>
      <VillaCards />
    </div>
  )
}

function PlotDock() {
  const i = useStore((s) => s.villaIndex)!
  const enter = useStore((s) => s.enterVilla)
  const { design, plot } = villaPlacement(i)
  return (
    <div className="dock">
      <div className="detail">
        <div>
          <div className="eyebrow">
            Villa {i + 1} · Plot {plot.sheetNo} · ≈ {plot.area} m²
          </div>
          <h2>{design.name}</h2>
          <p className="muted">{design.tagline}</p>
          <ul className="facts">
            <li>G + 1 · 3 bedrooms · 3 baths</li>
            <li>≈ {AREA_SUMMARY.groundFloor + AREA_SUMMARY.firstFloorEnclosed} m² built (concept)</li>
            <li>
              Private pool {design.poolSize[0]} × {design.poolSize[1]} m
            </li>
            <li>Garden · parking · own gate</li>
          </ul>
        </div>
        <button className="cta" onClick={enter}>
          Enter villa
        </button>
      </div>
      <VillaCards compact />
    </div>
  )
}

const VIEWS: { id: ExteriorView; label: string }[] = [
  { id: 'front', label: 'Front' },
  { id: 'rear', label: 'Rear' },
  { id: 'left', label: 'Side L' },
  { id: 'right', label: 'Side R' },
  { id: 'orbit', label: '360°' },
]

function VillaDock() {
  const i = useStore((s) => s.villaIndex)!
  const view = useStore((s) => s.exteriorView)
  const setView = useStore((s) => s.setExteriorView)
  const enterRoom = useStore((s) => s.enterRoom)
  const setLevel = useStore((s) => s.setLevel)
  const setMode = useStore((s) => s.setMode)
  const select = useStore((s) => s.selectVilla)
  const { design } = villaPlacement(i)
  return (
    <div className="dock">
      <div className="dock-head">
        <span className="eyebrow">
          {design.name} · Exterior
        </span>
        <button className="link" onClick={() => select(i)}>
          ← Plot
        </button>
      </div>
      <div className="seg">
        {VIEWS.map((v) => (
          <button key={v.id} className={view === v.id ? 'on' : ''} onClick={() => setView(v.id)}>
            {v.label}
          </button>
        ))}
      </div>
      <div className="row">
        <button className="cta" onClick={() => enterRoom('living', 0)}>
          Walk inside
        </button>
        <button
          className="ghost"
          onClick={() => {
            setLevel(0)
            setMode('interior')
          }}
        >
          Cut-away · ground
        </button>
        <button
          className="ghost"
          onClick={() => {
            setLevel(1)
            setMode('interior')
          }}
        >
          Cut-away · first
        </button>
      </div>
    </div>
  )
}

function InteriorDock() {
  const i = useStore((s) => s.villaIndex)!
  const level = useStore((s) => s.level)
  const roomId = useStore((s) => s.roomId)
  const enterRoom = useStore((s) => s.enterRoom)
  const setLevel = useStore((s) => s.setLevel)
  const exit = useStore((s) => s.exitInterior)
  const { design } = villaPlacement(i)
  const rooms = ROOMS.filter((r) => r.hotspot && r.level === level)
  const room = ROOMS.find((r) => r.id === roomId)
  return (
    <div className="dock">
      <div className="dock-head">
        <span className="eyebrow">
          {design.name} · {room ? room.name : level === 0 ? 'Ground floor' : 'First floor'}
        </span>
        <button className="link" onClick={exit}>
          ← Exterior
        </button>
      </div>
      <div className="seg">
        <button className={level === 0 ? 'on' : ''} onClick={() => setLevel(0)}>
          Ground floor
        </button>
        <button className={level === 1 ? 'on' : ''} onClick={() => setLevel(1)}>
          First floor
        </button>
      </div>
      <div className="rooms">
        {rooms.map((r) => (
          <button key={r.id} className={`chip ${roomId === r.id ? 'on' : ''}`} onClick={() => enterRoom(r.id, r.level)}>
            {r.name}
          </button>
        ))}
      </div>
      {room && <span className="hint">Drag to look around · pinch / scroll to move closer</span>}
    </div>
  )
}

function FilmOverlay() {
  const setOverlay = useStore((s) => s.setOverlay)
  const [idx, setIdx] = useState(0)
  const [missing, setMissing] = useState<Record<number, boolean>>({})
  const vid = useRef<HTMLVideoElement>(null)
  const shot = SHOTS[idx]
  const available = SHOTS.filter((s) => !missing[s.no]).length
  return (
    <div className="overlay film" role="dialog" aria-label="Cinematic film">
      <div className="film-stage">
        {!missing[shot.no] ? (
          <video
            key={shot.file}
            ref={vid}
            src={shot.file}
            autoPlay
            playsInline
            muted
            controls
            onEnded={() => setIdx((idx + 1) % SHOTS.length)}
            onError={() => setMissing((m) => ({ ...m, [shot.no]: true }))}
          />
        ) : (
          <div className="film-missing">
            <div className="eyebrow">Shot {shot.no}</div>
            <h2>{shot.title}</h2>
            <p>
              Not added yet. Generate it in Higgsfield using the prompt in <code>docs/PRODUCTION_PLAN.md</code> and save it as <code>public/{shot.file}</code>.
            </p>
            <button className="ghost" onClick={() => setIdx((idx + 1) % SHOTS.length)}>
              Next shot →
            </button>
          </div>
        )}
      </div>
      <div className="film-rail">
        <div className="dock-head">
          <span className="eyebrow">Presentation film · {available === 0 ? 'no shots added yet' : `${available} of ${SHOTS.length} checked`}</span>
          <button className="icon-btn" onClick={() => setOverlay(null)} aria-label="Close">
            ✕
          </button>
        </div>
        <div className="rooms">
          {SHOTS.map((s, k) => (
            <button key={s.no} className={`chip ${k === idx ? 'on' : ''} ${missing[s.no] ? 'dim' : ''}`} onClick={() => setIdx(k)}>
              {s.no}. {s.title}
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}

function InfoOverlay() {
  const setOverlay = useStore((s) => s.setOverlay)
  return (
    <div className="overlay" role="dialog" aria-label="About">
      <div className="overlay-card">
        <header className="overlay-head">
          <div>
            <div className="eyebrow">About this visualisation</div>
            <h2>Conceptual model</h2>
          </div>
          <button className="icon-btn" onClick={() => setOverlay(null)} aria-label="Close">
            ✕
          </button>
        </header>
        <p>{PROJECT.disclaimer}</p>
        <ul className="facts block">
          <li>Plot areas (320 / 320 / 325 m²) read from the photographed layout sheet; dimension labels were not legible.</li>
          <li>Plot depth assumed {ASSUMPTIONS.plotDepth} m; internal road 6 m (as printed); existing road width assumed.</li>
          <li>Top of the layout sheet assumed to be north (no north arrow visible) — this sets sun direction.</li>
          <li>
            Location from drone telemetry ≈ {ASSUMPTIONS.gps.lat}° N, {ASSUMPTIONS.gps.lon}° E (Sattari, North Goa).
          </li>
          <li>Surroundings are representative (dry grassland, scrub hedges, laterite, woodland), not a survey.</li>
        </ul>
      </div>
    </div>
  )
}
