import { colorFor, CONFLICT_COLORS } from './color'
import { MIN_YEAR, NO_DATA_COLOR } from './config'
import { conflictHistory } from './data/conflicts'
import { polygonValue, worldValue } from './data/metrics'
import type {
  BorderFeatureProps, BorderSnapshot, ConflictFile, ConflictMeta, MetricFile, MetricMeta, NumericMeta,
} from './data/types'
import { barcode, formatUnit, formatValue, sparkline } from './ui/sparkline'

export interface Reading {
  color: string
  describe(): { label: string; notes: string[] }
}

export interface Metric {
  meta: MetricMeta
  scale: { ticks: string[] } | { swatches: { label: string; color: string }[] }
  worldChart: ReturnType<typeof sparkline>
  world(year: number): { label: string; value?: number }
  read(country: BorderFeatureProps, year: number): Reading | null
  chartFor(country: BorderFeatureProps): ReturnType<typeof sparkline>
}

// Cache the prepared charts and histories along with each lazily loaded file.
const cache = new Map<MetricMeta, Promise<Metric>>()

export function loadMetric(meta: MetricMeta, snapshots: BorderSnapshot[]): Promise<Metric> {
  const cached = cache.get(meta)
  if (cached) return cached

  const pending = fetch(meta.file, { headers: { Accept: 'application/json' } }).then(async response => {
    if (!response.ok) throw new Error(`${meta.file} returned ${response.status}`)
    return meta.kind === 'conflict'
      ? conflictMetric(meta, await response.json(), snapshots)
      : numericMetric(meta, await response.json())
  }).catch(error => {
    cache.delete(meta)
    throw error
  })
  cache.set(meta, pending)
  return pending
}

function numericMetric(meta: NumericMeta, file: MetricFile): Metric {
  const [min, max] = meta.domain
  const ticks = meta.scale === 'log' ? [min, Math.sqrt(min * max), max] : [min, max]
  if (!meta.higherIsBetter) ticks.reverse()
  return {
    meta,
    scale: { ticks: ticks.map(v => formatUnit(meta, Number(v.toPrecision(4)).toLocaleString('en-US'))) },
    worldChart: sparkline(file.world, file.startYear, 250, 40, meta.domain),
    world(year) {
      const estimate = worldValue(meta, file, year)
      if (!estimate) return { label: `World ${year}: no data` }
      const date = estimate.year === year ? year : `(${estimate.year})`
      return { label: `World ${date}: ${formatValue(meta, estimate.value)}`, value: estimate.value }
    },
    read(country, year) {
      const result = polygonValue(meta, file, country.members, year)
      if (!result) return null
      return {
        color: colorFor(meta, result.value),
        describe() {
          const notes = []
          if (result.approx) {
            const years = [...result.years].sort((a, b) => a - b)
            notes.push(`Data from ${years.length < 3 ? years.join('–') : years.join(', ')}`)
          }
          if (result.composite) notes.push(`Combined from ${result.contributors} modern countries`)
          return { label: formatValue(meta, result.value), notes }
        },
      }
    },
    chartFor(country) {
      const exact = { ...meta, tolerance: 0 }
      const values = file.world.map((_, i) =>
        polygonValue(exact, file, country.members, file.startYear + i)?.value ?? null)
      return sparkline(values, file.startYear, 140, 32, meta.domain)
    },
  }
}

async function conflictMetric(meta: ConflictMeta, file: ConflictFile, snapshots: BorderSnapshot[]): Promise<Metric> {
  const { counts, seriesFor } = await conflictHistory(file, snapshots)
  const wars = counts.map(count => count?.war ?? null)
  const peak = Math.max(1, ...wars.map(value => value ?? 0))
  const labels = ['No recorded conflict', 'Minor conflict', 'War']
  return {
    meta,
    scale: { swatches: [
      { label: 'War', color: CONFLICT_COLORS[2] },
      { label: 'Minor', color: CONFLICT_COLORS[1] },
      { label: 'No conflict', color: CONFLICT_COLORS[0] },
      { label: 'No data', color: NO_DATA_COLOR },
    ] },
    worldChart: sparkline(wars, MIN_YEAR, 250, 40, [0, peak]),
    world(year) {
      const count = counts[year - MIN_YEAR]
      if (!count) return { label: `World ${year}: no data` }
      return { label: `At war ${year}: ${count.war} · Minor: ${count.minor}` }
    },
    read(country, year) {
      const result = seriesFor(country)[year - MIN_YEAR]
      if (!result) return null
      return {
        color: CONFLICT_COLORS[result.level],
        describe() {
          const notes = result.conflicts.slice(0, 4).map(conflict => conflict.name)
          if (result.conflicts.length > 4) notes.push(`+${result.conflicts.length - 4} more`)
          return { label: labels[result.level], notes }
        },
      }
    },
    chartFor(country) {
      return barcode(seriesFor(country).map(value => value ? CONFLICT_COLORS[value.level] : NO_DATA_COLOR))
    },
  }
}
