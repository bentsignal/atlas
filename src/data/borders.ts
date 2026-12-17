import type { Position } from 'geojson'
import { DATA_BASE } from '../config'
import type { BorderCollection, BorderFeatureProps, BorderSnapshot } from './types'

// Asking explicitly for JSON keeps Vite's HTML fallback from hiding a 404.
const headers = { Accept: 'application/json' }

export async function loadBorderIndex(): Promise<BorderSnapshot[]> {
  const response = await fetch(DATA_BASE + 'borders/index.json', { headers })
  if (!response.ok) throw new Error(`${response.url} returned ${response.status}`)

  const { snapshots }: { snapshots: BorderSnapshot[] } = await response.json()
  return snapshots.map(snapshot => ({
    ...snapshot,
    file: new URL(snapshot.file, response.url).href,
  }))
}

export function snapshotForYear(snapshots: BorderSnapshot[], year: number) {
  return snapshots.find(({ from, to }) => from <= year && year <= to)
}

export function displayName({ name, names }: BorderFeatureProps, year: number) {
  if (!names) return name
  for (const [from, label] of names) {
    if (from > year) break
    name = label
  }
  return name
}

function inRing(ring: Position[], x: number, y: number) {
  let inside = false
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const a = ring[i], b = ring[j]
    if ((a[1] > y) !== (b[1] > y) &&
      x < a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1])) inside = !inside
  }
  return inside
}

// Index each part separately so distant islands don't widen the mainland's bounding box.
export function indexPolygons(features: BorderCollection['features']) {
  const parts = features.flatMap(({ geometry, properties }) => {
    const polygons = geometry.type === 'Polygon' ? [geometry.coordinates] : geometry.coordinates
    return polygons.map(([outer, ...holes]) => {
      let west = Infinity, south = Infinity, east = -Infinity, north = -Infinity
      for (const [x, y] of outer) {
        west = Math.min(west, x)
        east = Math.max(east, x)
        south = Math.min(south, y)
        north = Math.max(north, y)
      }
      return { west, south, east, north, outer, holes, properties }
    })
  })
  return function* at(x: number, y: number) {
    for (const part of parts) {
      if (x < part.west || x > part.east || y < part.south || y > part.north) continue
      if (inRing(part.outer, x, y) && !part.holes.some(hole => inRing(hole, x, y))) yield part.properties
    }
  }
}

const cache = new Map<string, Promise<BorderCollection>>()

export function loadBorders({ file }: BorderSnapshot): Promise<BorderCollection> {
  const cached = cache.get(file)
  if (cached) return cached

  const pending = fetch(file, { headers }).then(response => {
    if (!response.ok) throw new Error(`${file} returned ${response.status}`)
    return response.json() as Promise<BorderCollection>
  }).catch(error => {
    cache.delete(file)
    throw error
  })
  cache.set(file, pending)
  return pending
}
