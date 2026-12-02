/**
 * Cinematic film manifest. Each shot is generated separately in Higgsfield
 * (see docs/PRODUCTION_PLAN.md → Higgsfield shot list) and exported as MP4
 * into /public/videos/ with exactly these file names. Missing files are shown
 * as "not added yet" — the player never substitutes stock footage.
 */
export interface Shot {
  no: number
  title: string
  file: string
}

export const SHOTS: Shot[] = [
  { no: 1, title: 'High-altitude drone view', file: 'videos/shot-01-high-altitude.mp4' },
  { no: 2, title: 'Cinematic approach to plots 21–23', file: 'videos/shot-02-approach.mp4' },
  { no: 3, title: 'Three-villa reveal', file: 'videos/shot-03-reveal.mp4' },
  { no: 4, title: 'Villa orbit', file: 'videos/shot-04-orbit.mp4' },
  { no: 5, title: 'Private pools & gardens', file: 'videos/shot-05-pool.mp4' },
  { no: 6, title: 'Entrance', file: 'videos/shot-06-entrance.mp4' },
  { no: 7, title: 'Living room', file: 'videos/shot-07-living.mp4' },
  { no: 8, title: 'Master bedroom', file: 'videos/shot-08-bedroom.mp4' },
  { no: 9, title: 'First floor balconies & terrace', file: 'videos/shot-09-first-floor.mp4' },
  { no: 10, title: 'Golden hour', file: 'videos/shot-10-sunset.mp4' },
  { no: 11, title: 'Night experience', file: 'videos/shot-11-night.mp4' },
  { no: 12, title: 'Final aerial reveal', file: 'videos/shot-12-final-aerial.mp4' },
]
