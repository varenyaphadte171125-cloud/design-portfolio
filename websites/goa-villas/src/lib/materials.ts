import * as THREE from 'three'
import { useEffect, useMemo } from 'react'
import { deckBoards, render, roofShingle, stone, terrazzo, timber } from './textures'
import type { VillaDesign } from '../config/villas'

export interface VillaMaterials {
  render: THREE.MeshStandardMaterial
  white: THREE.MeshStandardMaterial
  timber: THREE.MeshStandardMaterial
  timberDark: THREE.MeshStandardMaterial
  stone: THREE.MeshStandardMaterial
  roof: THREE.MeshStandardMaterial
  glass: THREE.MeshPhysicalMaterial
  frame: THREE.MeshStandardMaterial
  floor: THREE.MeshStandardMaterial
  deck: THREE.MeshStandardMaterial
  fabric: THREE.MeshStandardMaterial
  fabricDark: THREE.MeshStandardMaterial
  metal: THREE.MeshStandardMaterial
  ceramic: THREE.MeshStandardMaterial
  lightPanel: THREE.MeshStandardMaterial
  plant: THREE.MeshStandardMaterial
}

export function useVillaMaterials(d: VillaDesign, evening: boolean): VillaMaterials {
  const m = useMemo<VillaMaterials>(() => {
    const roofIsTile = d.roof !== 'flat'
    return {
      render: new THREE.MeshStandardMaterial({ map: render([2, 2]), roughness: 0.92, color: '#ffffff' }),
      white: new THREE.MeshStandardMaterial({ color: '#f2eee6', roughness: 0.85 }),
      timber: new THREE.MeshStandardMaterial({ map: timber(d.timber, [1, 1]), roughness: 0.6 }),
      timberDark: new THREE.MeshStandardMaterial({ map: timber('#4a3020', [1, 1]), roughness: 0.6 }),
      stone: new THREE.MeshStandardMaterial({ map: stone(d.stoneTone, [2, 1]), roughness: 0.95 }),
      roof: roofIsTile
        ? new THREE.MeshStandardMaterial({ map: roofShingle(d.roofTone, [4, 4]), roughness: 0.85, side: THREE.DoubleSide })
        : new THREE.MeshStandardMaterial({ color: d.roofTone, roughness: 0.9 }),
      glass: new THREE.MeshPhysicalMaterial({
        color: '#bcd6d8',
        roughness: 0.05,
        metalness: 0.1,
        transparent: true,
        opacity: 0.28,
        envMapIntensity: 1.5,
        side: THREE.DoubleSide,
        depthWrite: false,
      }),
      frame: new THREE.MeshStandardMaterial({ color: '#2b2622', roughness: 0.5, metalness: 0.4 }),
      floor: new THREE.MeshStandardMaterial({ map: terrazzo([3, 3]), roughness: 0.45 }),
      deck: new THREE.MeshStandardMaterial({ map: deckBoards(d.timber, [2, 2]), roughness: 0.75 }),
      fabric: new THREE.MeshStandardMaterial({ color: '#e7dfd0', roughness: 1 }),
      fabricDark: new THREE.MeshStandardMaterial({ color: '#5c6650', roughness: 1 }),
      metal: new THREE.MeshStandardMaterial({ color: '#c9b48a', roughness: 0.35, metalness: 0.8 }),
      ceramic: new THREE.MeshStandardMaterial({ color: '#fbfaf7', roughness: 0.2 }),
      lightPanel: new THREE.MeshStandardMaterial({ color: '#fff4e0', emissive: '#ffcf8a', emissiveIntensity: 0 }),
      plant: new THREE.MeshStandardMaterial({ color: '#3f6b2c', roughness: 0.9 }),
    }
  }, [d])

  useEffect(() => {
    m.lightPanel.emissiveIntensity = evening ? 3.2 : 0.15
    m.glass.emissive = new THREE.Color(evening ? '#ffb46a' : '#000000')
    m.glass.emissiveIntensity = evening ? 0.55 : 0
    m.glass.opacity = evening ? 0.42 : 0.28
  }, [evening, m])

  return m
}
