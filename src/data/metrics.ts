import { DATA_BASE } from '../config'
import type { BorderFeatureProps, MetricFile, MetricMeta } from './types'

const headers = { Accept: 'application/json' }
const cache = new Map<string, Promise<MetricFile>>()

export async function loadMetricIndex(): Promise<MetricMeta[]> {
  const response = await fetch(DATA_BASE + 'metrics/index.json', { headers })
  if (!response.ok) throw new Error(`${response.url} returned ${response.status}`)

  const { metrics }: { metrics: MetricMeta[] } = await response.json()
  return metrics.map(metric => ({
    ...metric,
    file: new URL(metric.file, response.url).href,
  }))
}

export function loadMetric({ id, file }: MetricMeta): Promise<MetricFile> {
  const cached = cache.get(id)
  if (cached) return cached

  const pending = fetch(file, { headers }).then(response => {
    if (!response.ok) throw new Error(`${file} returned ${response.status}`)
    return response.json() as Promise<MetricFile>
  }).catch(error => {
    cache.delete(id)
    throw error
  })
  cache.set(id, pending)
  return pending
}

export function lookup(series: MetricFile['world'], startYear: number, year: number, tolerance: number) {
  const index = year - startYear
  for (let offset = 0; offset <= tolerance; offset++) {
    const earlier = series[index - offset]
    if (earlier != null) return { value: earlier, year: year - offset }
    const later = series[index + offset]
    if (later != null) return { value: later, year: year + offset }
  }
  return null
}

export interface PolygonValue {
  value: number
  years: number[]
  approx: boolean
  composite: boolean
  contributors: number
  coverage: number
}

export function polygonValue(
  meta: MetricMeta, file: MetricFile, members: BorderFeatureProps['members'], year: number,
): PolygonValue | null {
  let sum = 0
  let coverage = 0
  let contributors = 0
  const years: number[] = []
  for (const { iso3, w } of members) {
    const series = file.values[iso3]
    if (!series || w <= 0) continue
    const observation = lookup(series, file.startYear, year, meta.tolerance)
    if (!observation) continue
    sum += w * observation.value
    coverage += w
    contributors++
    if (!years.includes(observation.year)) years.push(observation.year)
  }
  if (coverage < 0.5) return null
  return {
    value: sum / coverage,
    years,
    approx: years.some(y => y !== year),
    composite: contributors > 1,
    contributors,
    coverage,
  }
}

export function worldValue(meta: MetricMeta, file: MetricFile, year: number) {
  return lookup(file.world, file.startYear, year, meta.tolerance)
}
