import { DATA_BASE, MAX_YEAR, MIN_YEAR, NO_DATA_COLOR } from '../config'
import { displayName, indexPolygons, loadBorders } from './borders'
import type { BorderFeatureProps, BorderSnapshot, SovereigntyFile } from './types'

interface Controller {
  name: string
  color: string
  flag?: string
  share: number
}

export interface ControlPeriod {
  from: number
  to: number
  name: string
}

function flagFor(flags: SovereigntyFile['states'][string]['flags'], year: number) {
  let path
  for (const [from, file] of flags) {
    if (from > year) break
    path = file
  }
  return path ? DATA_BASE + path : undefined
}

export async function sovereigntyHistory(file: SovereigntyFile, snapshots: BorderSnapshot[]) {
  const first = Math.max(MIN_YEAR, file.startYear)
  const last = Math.min(MAX_YEAR, file.endYear)
  const missing = Array<Controller | null>(MAX_YEAR - MIN_YEAR + 1).fill(null)
  const history = new Map<string, typeof missing>()
  const years = new Map<number, { ranked: Controller[]; unknown: number; foreign: number }>()

  const relevant = snapshots.filter(s => s.from <= last && s.to >= first)
  const indexed = await Promise.all(relevant.map(async snapshot => {
    const { features } = await loadBorders(snapshot)
    for (let year = Math.max(first, snapshot.from); year <= Math.min(last, snapshot.to); year++) {
      const active = features.filter(({ properties: p }) => (p.from ?? first) <= year && year <= (p.to ?? last))
      const mapped = active.reduce((sum, { properties: p }) => sum + p.areaKm2, 0)
      if (!mapped) continue
      // Shares are of world land, so land without a polygon counts as unknown.
      const total = Math.max(mapped, file.landKm2 ?? 0)
      const borders = new Map(active.map(({ properties: p }) => [p.entity ?? p.id, p]))
      const controllers = new Map<string, Controller>()
      let unknown = 0
      let foreign = 0
      for (const { properties: p } of active) {
        const key = p.entity ?? p.id
        const span = file.owners[key]?.find(([from, to]) => from <= year && year <= to)
        // An unassigned dependency can have a state record from its independent years.
        const owner = span ? span[2] : (p.status === 'dependency' ? undefined : key)
        if (!owner || !file.states[owner]) {
          unknown += p.areaKm2
          continue
        }
        if (owner !== key) foreign += p.areaKm2
        let controller = controllers.get(owner)
        if (!controller) {
          const state = file.states[owner]
          const border = borders.get(owner)
          controller = {
            name: border ? displayName(border, year) : state.name,
            color: state.color, flag: flagFor(state.flags, year), share: 0,
          }
          controllers.set(owner, controller)
        }
        controller.share += p.areaKm2 / total
        let series = history.get(key)
        if (!series) {
          series = missing.slice()
          history.set(key, series)
        }
        series[year - MIN_YEAR] = controller
      }
      const ranked = [...controllers.values()].sort((a, b) => b.share - a.share)
      years.set(year, { ranked, unknown: (unknown + total - mapped) / total, foreign: foreign / total })
    }
    return { snapshot, at: indexPolygons(features) }
  }))

  function seriesFor(p: BorderFeatureProps) {
    return history.get(p.entity ?? p.id) ?? missing
  }

  // Called only on a tooltip chart cache miss. Test each geometry once for its entire lifetime.
  function placeHistory({ labelLon, labelLat }: BorderFeatureProps) {
    const place = missing.slice()
    for (const { snapshot, at } of indexed) {
      for (const p of at(labelLon, labelLat)) {
        const series = seriesFor(p)
        const from = Math.max(first, snapshot.from, p.from ?? first)
        const to = Math.min(last, snapshot.to, p.to ?? last)
        for (let i = from - MIN_YEAR; i <= to - MIN_YEAR; i++) place[i] = series[i]
      }
    }
    const colors = place.map(controller => controller?.color ?? NO_DATA_COLOR)
    const periods: ControlPeriod[] = []
    for (let year = MIN_YEAR; year <= last; year++) {
      const i = year - MIN_YEAR
      const name = place[i]?.name ?? 'No data'
      const previous = periods.at(-1)
      if (previous?.name === name && colors[i] === colors[i - 1]) previous.to = year
      else periods.push({ from: year, to: year, name })
    }
    return { colors, periods }
  }

  return { years, seriesFor, placeHistory }
}
