import { DATA_BASE } from '../config'
import type { BorderFeatureProps, Grade, MetricFile, MetricMeta, NumericMeta } from './types'

const headers = { Accept: 'application/json' }

export async function loadMetricIndex(): Promise<MetricMeta[]> {
  const response = await fetch(DATA_BASE + 'metrics/index.json', { headers })
  if (!response.ok) throw new Error(`${response.url} returned ${response.status}`)

  const { metrics }: { metrics: (MetricMeta | Omit<NumericMeta, 'kind'>)[] } = await response.json()
  return metrics.map(metric => ({
    kind: 'numeric' as const,
    ...metric,
    file: new URL(metric.file, response.url).href,
  }))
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
  grade: Grade
  composite: boolean
  contributors: number
  coverage: number
}

export function polygonValue(
  meta: NumericMeta, file: MetricFile, members: BorderFeatureProps['members'], year: number,
): PolygonValue | null {
  let sum = 0
  let coverage = 0
  let contributors = 0
  let grade: Grade = 3
  const years: number[] = []
  for (const { iso3, w } of members) {
    const series = file.values[iso3]
    if (!series || w <= 0) continue
    const observation = lookup(series, file.startYear, year, meta.tolerance)
    if (!observation) continue
    sum += w * observation.value
    coverage += w
    contributors++
    if (file.uncertain?.[iso3]?.includes(observation.year)) grade = 1
    else if (grade === 3 && file.estimated?.[iso3]?.includes(observation.year)) grade = 2
    if (!years.includes(observation.year)) years.push(observation.year)
  }
  if (coverage < 0.5) return null
  return {
    value: sum / coverage,
    years,
    approx: years.some(y => y !== year),
    grade,
    composite: contributors > 1,
    contributors,
    coverage,
  }
}

export function worldValue(meta: NumericMeta, file: MetricFile, year: number) {
  return lookup(file.world, file.startYear, year, meta.tolerance)
}
