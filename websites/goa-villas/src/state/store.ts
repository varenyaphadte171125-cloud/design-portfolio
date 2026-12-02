import { create } from 'zustand'

export type Mode = 'loading' | 'intro' | 'overview' | 'plot' | 'villa' | 'interior'
export type ExteriorView = 'front' | 'rear' | 'left' | 'right' | 'orbit'
export type Overlay = null | 'plans' | 'film' | 'info'

interface State {
  mode: Mode
  villaIndex: number | null
  hoverIndex: number | null
  exteriorView: ExteriorView
  roomId: string | null
  level: 0 | 1
  evening: boolean
  overlay: Overlay
  quality: 'high' | 'low'
  /** bumps to ask the camera to re-apply the current shot */
  shotNonce: number
  setMode: (m: Mode) => void
  selectVilla: (i: number) => void
  setHover: (i: number | null) => void
  enterVilla: () => void
  setExteriorView: (v: ExteriorView) => void
  enterRoom: (id: string, level: 0 | 1) => void
  setLevel: (l: 0 | 1) => void
  exitInterior: () => void
  backToAerial: () => void
  toggleEvening: () => void
  setOverlay: (o: Overlay) => void
  setQuality: (q: 'high' | 'low') => void
  resetCamera: () => void
}

export const useStore = create<State>((set) => ({
  mode: 'loading',
  villaIndex: null,
  hoverIndex: null,
  exteriorView: 'front',
  roomId: null,
  level: 0,
  evening: false,
  overlay: null,
  quality: 'high',
  shotNonce: 0,
  setMode: (mode) => set({ mode }),
  selectVilla: (i) => set({ villaIndex: i, mode: 'plot', roomId: null, exteriorView: 'front' }),
  setHover: (hoverIndex) => set({ hoverIndex }),
  enterVilla: () => set({ mode: 'villa', exteriorView: 'front' }),
  setExteriorView: (exteriorView) => set((s) => ({ exteriorView, shotNonce: s.shotNonce + 1 })),
  enterRoom: (roomId, level) => set({ mode: 'interior', roomId, level }),
  setLevel: (level) => set({ level, roomId: null }),
  exitInterior: () => set({ mode: 'villa', roomId: null, exteriorView: 'front' }),
  backToAerial: () => set({ mode: 'overview', villaIndex: null, roomId: null }),
  toggleEvening: () => set((s) => ({ evening: !s.evening })),
  setOverlay: (overlay) => set({ overlay }),
  setQuality: (quality) => set({ quality }),
  resetCamera: () => set((s) => ({ shotNonce: s.shotNonce + 1 })),
}))
