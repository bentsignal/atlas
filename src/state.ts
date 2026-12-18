import { MIN_YEAR } from './config'
import type { MetricMeta } from './data/types'
import type { Projection } from './map/style'
import { timelineMax } from './scale'

const storageKey = 'chronoglobe.projection'
const speedKey = 'chronoglobe.speed'
const params = new URLSearchParams(location.hash.slice(1))
export const speeds = [0.5, 1, 2, 4]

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

function initialSpeed() {
  const speed = Number(params.get('speed'))
  if (speeds.includes(speed)) return speed
  try {
    const saved = Number(localStorage.getItem(speedKey))
    if (speeds.includes(saved)) return saved
  } catch {
    // Storage may be unavailable in private browsing.
  }
  return 1
}

export function saveSpeed(speed: number) {
  try {
    localStorage.setItem(speedKey, String(speed))
  } catch {
    // The URL still records the choice.
  }
}

export function initialSelection(metrics: MetricMeta[]) {
  const meta = metrics.find(metric => metric.id === params.get('metric')) ?? metrics[0]
  if (!meta) throw new Error('Empty metric index')
  const max = timelineMax(meta.endYear)
  const defaultYear = Math.min(max, meta.defaultYear ?? max)
  const year = Number(params.get('year'))
  const range = /^(\d+)-(\d+)$/.exec(params.get('loop') ?? '')
  const start = Number(range?.[1])
  const end = Number(range?.[2])
  const loop = start >= MIN_YEAR && start <= end && end <= max
  return {
    meta, max,
    year: Number.isInteger(year) && year >= MIN_YEAR && year <= max ? year : defaultYear,
    playback: { speed: initialSpeed(), loop, start: loop ? start : MIN_YEAR, end: loop ? end : max },
  }
}

export type Selection = ReturnType<typeof initialSelection>

// Keep the last tick of a drag without writing to history on every input event.
let timer: number | undefined
let lastWrite = -Infinity
let hash: string

export function syncHash({ year, meta, playback }: Selection, projection: Projection) {
  const view = projection === 'mercator' ? 'flat' : 'globe'
  const next = new URLSearchParams({ year: String(year), metric: meta.id, view })
  if (playback.loop) next.set('loop', `${playback.start}-${playback.end}`)
  if (playback.speed !== 1) next.set('speed', String(playback.speed))
  hash = '#' + next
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
