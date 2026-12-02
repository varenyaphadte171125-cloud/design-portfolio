import { useEffect } from 'react'
import { useThree } from '@react-three/fiber'
import { useStore } from '../../state/store'

/** Compiles shaders once the scene mounts, then starts the opening flight. */
export function SceneReady() {
  const gl = useThree((s) => s.gl)
  const scene = useThree((s) => s.scene)
  const camera = useThree((s) => s.camera)
  useEffect(() => {
    let cancelled = false
    const run = async () => {
      try {
        await gl.compileAsync(scene, camera)
      } catch {
        /* older drivers: fall back to lazy compile */
      }
      if (!cancelled) setTimeout(() => useStore.getState().mode === 'loading' && useStore.getState().setMode('intro'), 400)
    }
    run()
    return () => {
      cancelled = true
    }
  }, [gl, scene, camera])
  return null
}
