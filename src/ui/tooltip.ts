import type { Map as MapLibreMap } from 'maplibre-gl'
import { colorFor } from '../color'
import { NO_DATA_COLOR } from '../config'
import { displayName } from '../data/borders'
import { polygonValue } from '../data/metrics'
import type { BorderCollection, BorderFeatureProps } from '../data/types'
import type { Choropleth, MetricView } from '../map/choropleth'
import type { Countries, CountryHit } from '../map/countries'
import { formatValue, sparkline } from './sparkline'

function historyLine({ entityFrom, entityTo, status }: BorderFeatureProps) {
  const facts = []
  // CShapes truncates lifetimes at its coverage edges.
  if (entityTo != null && entityTo < 2019) {
    facts.push(entityFrom == null || entityFrom === 1886 ? `until ${entityTo}` : `${entityFrom}–${entityTo}`)
  }
  if (status === 'dependency') facts.push('Dependency')
  return facts.join(' · ')
}

// At most one chart per polygon version, even after switching metrics.
type Chart = ReturnType<typeof sparkline>
const charts = new WeakMap<BorderCollection, Map<string, { metric: string; chart: Chart }>>()

function chartFor(snapshot: BorderCollection, country: BorderFeatureProps, { meta, file }: MetricView) {
  let cache = charts.get(snapshot)
  if (!cache) {
    cache = new Map()
    charts.set(snapshot, cache)
  }
  const cached = cache.get(country.id)
  if (cached?.metric === meta.id) return cached.chart
  const exact = { ...meta, tolerance: 0 }
  const values = file.world.map((_, i) =>
    polygonValue(exact, file, country.members, file.startYear + i)?.value ?? null)
  const chart = sparkline(values, file.startYear, 140, 32, meta.domain)
  cache.set(country.id, { metric: meta.id, chart })
  return chart
}

function position(card: HTMLElement, x: number, y: number, legend: DOMRect, timeline: DOMRect) {
  const offset = 14
  const width = card.offsetWidth
  const height = card.offsetHeight
  const left = x + offset + width <= innerWidth - 8 ? x + offset : Math.max(8, x - offset - width)
  const aboveTimeline = left + width > timeline.left && left < timeline.right
  const bottom = (aboveTimeline ? timeline.top : innerHeight) - 8
  const top = left < legend.right ? legend.bottom + 8 : 8
  const below = y + offset
  const above = y - offset - height
  const preferred = below + height <= bottom || above < top ? below : above
  card.style.left = `${left}px`
  card.style.top = `${Math.min(innerHeight - height - 8, Math.max(top, preferred))}px`
}

export function createTooltip(map: MapLibreMap, countries: Countries, choropleth: Choropleth) {
  const card = document.querySelector<HTMLElement>('#tooltip')!
  const legend = document.querySelector<HTMLElement>('#legend')!
  const timeline = document.querySelector<HTMLElement>('#timeline')!
  const name = card.querySelector<HTMLElement>('.country')!
  const history = card.querySelector<HTMLElement>('.history')!
  const chip = card.querySelector<HTMLElement>('.chip')!
  const reading = card.querySelector<HTMLElement>('.value')!
  const notes = card.querySelector<HTMLElement>('.notes')!
  const trend = card.querySelector<HTMLElement>('.trend')!
  let pinned: CountryHit | null = null
  let hovered: CountryHit | null = null
  let rendered: MetricView | null = null
  let featureId: string | undefined
  let refreshing = false

  function refreshHits() {
    refreshing = false
    if (map.isMoving()) return
    if (pinned) {
      pinned = countries.hitAt(pinned.lngLat)
      if (!pinned) hovered = null
    }
    if (hovered) hovered = countries.hitAt(hovered.lngLat)
    countries.highlight(hovered)
    update()
  }

  function update() {
    const target = pinned ?? hovered
    const view = choropleth.current
    if (!target || !view || map.isMoving()) {
      card.hidden = true
      return
    }

    const point = map.project(target.lngLat)
    if (pinned && (point.x < 0 || point.x > innerWidth || point.y < 0 || point.y > innerHeight ||
      map.unproject(point).distanceTo(target.lngLat) > 1000)) {
      // Dragging can put the pinned location behind the globe.
      card.hidden = true
      return
    }

    if (target.id !== featureId || rendered !== view) {
      const country = countries.features.find(f => f.properties.id === target.id)?.properties
      const staleHover = pinned && hovered && !countries.features.some(f => f.properties.id === hovered?.id)
      if ((!country || staleHover) && !refreshing) {
        refreshing = true
        countries.whenRendered(refreshHits)
      }
      if (!country) {
        card.hidden = true
        return
      }
      featureId = target.id
      rendered = view
      const { meta, year } = view
      const result = choropleth.valueFor(target.id)
      name.textContent = displayName(country, year)
      history.textContent = historyLine(country)
      chip.style.background = result ? colorFor(meta, result.value) : NO_DATA_COLOR
      reading.textContent = result ? formatValue(meta, result.value) : `No data for ${year}`
      reading.classList.toggle('muted', !result)
      const details = []
      if (result?.approx) {
        const years = [...result.years].sort((a, b) => a - b)
        details.push(`Data from ${years.length < 3 ? years.join('–') : years.join(', ')}`)
      }
      if (result?.composite) details.push(`Combined from ${result.contributors} modern countries`)
      notes.textContent = details.join('\n')
      const chart = chartFor(countries.snapshot, country, view)
      if (trend.firstChild !== chart.svg) trend.replaceChildren(chart.svg)
      chart.mark(year)
    }
    card.hidden = false
    position(card, point.x, point.y, legend.getBoundingClientRect(), timeline.getBoundingClientRect())
  }

  countries.onHover(country => {
    hovered = country
    countries.highlight(hovered)
    if (!pinned) update()
  })
  countries.onClick(country => {
    pinned = hovered = country
    countries.highlight(country)
    update()
  })
  window.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
      pinned = hovered = null
      countries.highlight(null)
      update()
    }
  })
  map.on('movestart', () => {
    hovered = null
    countries.highlight(null)
    card.hidden = true
  })
  map.on('moveend', update)
  map.on('projectiontransition', update)
  return update
}
