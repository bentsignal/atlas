import { GRADE_LABEL } from './certainty'
import { colorFor, CONFLICT_COLORS } from './color'
import { MIN_YEAR, NO_DATA_COLOR } from './config'
import { conflictHistory } from './data/conflicts'
import { polygonValue, worldValue } from './data/metrics'
import { sovereigntyHistory, type ControlPeriod } from './data/sovereignty'
import type {
  BorderFeatureProps, BorderSnapshot, ConflictFile, ConflictMeta, Grade, MetricFile, MetricMeta, NumericMeta,
  SovereigntyFile, SovereigntyMeta,
} from './data/types'
import { timelineScale } from './scale'
import { barcode, formatUnit, formatValue, sparkline } from './ui/sparkline'

export interface Reading {
  color: string
  grade?: Grade
  describe(): { label: string; notes: string[]; flag?: string }
}

export interface LegendRow {
  label: string
  color?: string
  flag?: string
  share: string
}

export interface Metric {
  meta: MetricMeta
  grades?: ReadonlySet<Grade>
  scale: { ticks: string[] } | { swatches: { label: string; color: string }[] } | { byYear: Map<number, LegendRow[]> }
  worldChart: ReturnType<typeof sparkline>
  world(year: number): { label: string; value?: number }
  read(country: BorderFeatureProps, year: number): Reading | null
  chartFor(country: BorderFeatureProps): ReturnType<typeof sparkline> & { periods?: ControlPeriod[] }
}

// Cache the prepared charts and histories along with each lazily loaded file.
const cache = new Map<MetricMeta, Promise<Metric>>()

export function loadMetric(meta: MetricMeta, snapshots: BorderSnapshot[]): Promise<Metric> {
  const cached = cache.get(meta)
  if (cached) return cached

  const pending = fetch(meta.file, { headers: { Accept: 'application/json' } }).then(async response => {
    if (!response.ok) throw new Error(`${meta.file} returned ${response.status}`)
    const file = await response.json()
    if (meta.kind === 'conflict') return conflictMetric(meta, file, snapshots)
    if (meta.kind === 'sovereignty') return sovereigntyMetric(meta, file, snapshots)
    return numericMetric(meta, file)
  }).catch(error => {
    cache.delete(meta)
    throw error
  })
  cache.set(meta, pending)
  return pending
}

function numericMetric(meta: NumericMeta, file: MetricFile): Metric {
  const time = timelineScale(meta.endYear)
  const [min, max] = meta.domain
  const ticks = meta.scale === 'log' ? [min, Math.sqrt(min * max), max] : [min, max]
  if (!meta.higherIsBetter) ticks.reverse()
  const grades = new Set<Grade>()
  if (Object.values(file.estimated ?? {}).some(years => years.length)) grades.add(2)
  if (Object.values(file.uncertain ?? {}).some(years => years.length)) grades.add(1)
  return {
    meta,
    grades,
    scale: { ticks: ticks.map(v => formatUnit(meta, Number(v.toPrecision(4)).toLocaleString('en-US'))) },
    worldChart: sparkline(time, file.world, file.startYear, 250, 40, meta.domain),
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
        grade: result.grade,
        describe() {
          const notes = []
          if (result.approx) {
            const years = [...result.years].sort((a, b) => a - b)
            notes.push(`Data from ${years.length < 3 ? years.join('–') : years.join(', ')}`)
          }
          if (result.composite) notes.push(`Combined from ${result.contributors} modern countries`)
          if (result.grade !== 3) notes.push(GRADE_LABEL[result.grade])
          return { label: formatValue(meta, result.value), notes }
        },
      }
    },
    chartFor(country) {
      const exact = { ...meta, tolerance: 0 }
      const values = file.world.map((_, i) =>
        polygonValue(exact, file, country.members, file.startYear + i)?.value ?? null)
      return sparkline(time, values, file.startYear, 140, 32, meta.domain)
    },
  }
}

function percent(share: number) {
  return `${(100 * share).toFixed(1)}%`
}

async function sovereigntyMetric(
  meta: SovereigntyMeta, file: SovereigntyFile, snapshots: BorderSnapshot[],
): Promise<Metric> {
  const { years, seriesFor, placeHistory } = await sovereigntyHistory(file, snapshots)
  const time = timelineScale(meta.endYear)
  const byYear = new Map<number, LegendRow[]>()
  const foreign = Array.from({ length: file.endYear - file.startYear + 1 }, (_, i) => {
    const year = file.startYear + i
    const data = years.get(year)
    if (!data) return null
    const rows: LegendRow[] = data.ranked.slice(0, 8).map(({ name, color, flag, share }) =>
      ({ label: name, color, flag, share: percent(share) }))
    const other = data.ranked.slice(8).reduce((sum, state) => sum + state.share, 0)
    rows.push({ label: 'Other', share: percent(other) },
      { label: 'No data', color: NO_DATA_COLOR, share: percent(data.unknown) })
    byYear.set(year, rows)
    return year < (file.foreignFrom ?? file.startYear) ? null : data.foreign
  })
  const peak = Math.max(0, ...foreign.map(share => share ?? 0))
  return {
    meta,
    scale: { byYear },
    worldChart: sparkline(time, foreign, file.startYear, 250, 40, [0, peak || 1]),
    world(year) {
      const share = foreign[year - file.startYear]
      return { label: `Under foreign control ${year}: ${share == null ? 'No data' : percent(share)}` }
    },
    read(country, year) {
      const controller = seriesFor(country)[year - MIN_YEAR]
      if (!controller) return null
      return {
        color: controller.color,
        describe() {
          return { label: controller.name, flag: controller.flag, notes: [] }
        },
      }
    },
    chartFor(country) {
      const { colors, periods } = placeHistory(country)
      return { ...barcode(time, colors), periods }
    },
  }
}

async function conflictMetric(meta: ConflictMeta, file: ConflictFile, snapshots: BorderSnapshot[]): Promise<Metric> {
  const { counts, seriesFor } = await conflictHistory(file, snapshots)
  const time = timelineScale(meta.endYear)
  const wars = counts.map(count => count?.war ?? null)
  const peak = Math.max(1, ...wars.map(value => value ?? 0))
  const labels = ['No recorded conflict', 'Minor conflict', 'War']
  const grades = new Set<Grade>()
  for (const year of Object.values(file.years)) {
    for (const pairs of Object.values(year)) {
      for (const [, , grade] of pairs) if (grade && grade !== 3) grades.add(grade)
    }
  }
  return {
    meta,
    grades,
    scale: { swatches: [
      { label: 'War', color: CONFLICT_COLORS[2] },
      { label: 'Minor', color: CONFLICT_COLORS[1] },
      { label: 'No conflict', color: CONFLICT_COLORS[0] },
      { label: 'No data', color: NO_DATA_COLOR },
    ] },
    worldChart: sparkline(time, wars, MIN_YEAR, 250, 40, [0, peak]),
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
        grade: result.grade,
        describe() {
          const notes = result.conflicts.slice(0, 4).map(({ name, grade }) =>
            grade === 3 ? name : `${name} · ${GRADE_LABEL[grade].toLowerCase()}`)
          if (result.conflicts.length > 4) notes.push(`+${result.conflicts.length - 4} more`)
          return { label: labels[result.level], notes }
        },
      }
    },
    chartFor(country) {
      return barcode(time, seriesFor(country).map(value => value ? CONFLICT_COLORS[value.level] : NO_DATA_COLOR))
    },
  }
}
