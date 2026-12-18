import { MAX_YEAR, MIN_YEAR } from '../config'
import { loadBorders } from './borders'
import type { BorderFeatureProps, BorderSnapshot, ConflictFile, Grade } from './types'

export interface ConflictValue {
  level: 0 | 1 | 2
  grade: Grade
  conflicts: { name: string; type: ConflictFile['conflicts'][number]['type']; level: 1 | 2; grade: Grade }[]
}

const none: ConflictValue = { level: 0, grade: 3, conflicts: [] }
const length = MAX_YEAR - MIN_YEAR + 1
const missing = Array<null>(length).fill(null)

export async function conflictHistory(file: ConflictFile, snapshots: BorderSnapshot[]) {
  const first = Math.max(MIN_YEAR, file.startYear)
  const last = Math.min(MAX_YEAR, file.endYear)
  const history = new Map<string, (ConflictValue | null)[]>()
  const counts = Array.from({ length }, () => ({ war: 0, minor: 0, active: 0 }))

  // Only join keys across snapshots for the history. Annual records use the polygon's own key.
  function key(entity: string) {
    const gw = entity.startsWith('iso:') ? file.gwByIso3[entity.slice(4)] : file.gwByHb[entity]
    return gw == null ? entity : `gw:${gw}`
  }

  const relevant = snapshots.filter(s => s.from <= last && s.to >= first)
  await Promise.all(relevant.map(async snapshot => {
    const borders = await loadBorders(snapshot)
    for (const { properties: p } of borders.features) {
      const entity = p.entity ?? p.id
      const id = key(entity)
      let series = history.get(id)
      if (!series) {
        series = missing.slice()
        history.set(id, series)
      }
      const from = Math.max(first, snapshot.from, p.from ?? first)
      const to = Math.min(last, snapshot.to, p.to ?? last)
      for (let year = from; year <= to; year++) {
        const i = year - MIN_YEAR
        if (series[i] || !file.years[year]) continue
        counts[i].active++
        const pairs = file.years[year][entity]
        if (!pairs?.length) {
          series[i] = none
          continue
        }
        // Show the best documented conflict at the displayed level first.
        const conflicts = pairs.map(([index, level, grade = 3]) => {
          const { name, type } = file.conflicts[index]
          return { name, type, level, grade }
        }).sort((a, b) => b.level - a.level || b.grade - a.grade)
        const { level, grade } = conflicts[0]
        series[i] = { level, grade, conflicts }
        if (level === 2) counts[i].war++
        else counts[i].minor++
      }
    }
  }))

  return {
    counts: counts.map(count => count.active ? count : null),
    seriesFor: (p: BorderFeatureProps) => history.get(key(p.entity ?? p.id)) ?? missing,
  }
}
