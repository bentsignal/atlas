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
