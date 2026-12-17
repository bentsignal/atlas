import { MAX_YEAR, MIN_YEAR } from './config'
import type { MetricMeta } from './data/types'
import type { Projection } from './map/style'

const storageKey = 'chronoglobe.projection'
const params = new URLSearchParams(location.hash.slice(1))

export function initialProjection(): Projection {
  const view = params.get('view')
  if (view === 'flat') return 'mercator'
  if (view === 'globe') return 'globe'
  try {
    if (localStorage.getItem(storageKey) === 'mercator') return 'mercator'
  } catch {
    // Storage may be unavailable in private browsing.
  }
  return 'globe'
}

export function saveProjection(projection: Projection) {
  try {
    localStorage.setItem(storageKey, projection)
  } catch {
    // The URL still records the choice.
  }
}

export function initialSelection(metrics: MetricMeta[]) {
  const meta = metrics.find(metric => metric.id === params.get('metric')) ?? metrics[0]
  if (!meta) throw new Error('Empty metric index')
  const max = Math.min(MAX_YEAR, meta.endYear)
  const year = Number(params.get('year'))
  return { meta, max, year: Number.isInteger(year) && year >= MIN_YEAR && year <= max ? year : max }
}

// Keep the last tick of a drag without writing to history on every input event.
let timer: number | undefined
let lastWrite = -Infinity
let hash: string

export function syncHash(year: number, metric: string, projection: Projection) {
  const view = projection === 'mercator' ? 'flat' : 'globe'
  hash = '#' + new URLSearchParams({ year: String(year), metric, view })
  if (timer !== undefined) return
  const delay = 350 - (performance.now() - lastWrite)
  if (delay > 0) timer = window.setTimeout(writeHash, delay)
  else writeHash()
}

function writeHash() {
  timer = undefined
  lastWrite = performance.now()
  history.replaceState(history.state, '', hash)
}
