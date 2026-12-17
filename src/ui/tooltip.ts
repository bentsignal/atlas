import type { Map as MapLibreMap } from 'maplibre-gl'
import { colorFor } from '../color'
import { NO_DATA_COLOR } from '../config'
import { polygonValue } from '../data/metrics'
import type { BorderFeatureProps } from '../data/types'
import type { Choropleth, MetricView } from '../map/choropleth'
import type { Countries, CountryHit } from '../map/countries'
import { formatValue, sparkline } from './sparkline'

// Feature properties belong to one cached border snapshot, even when ids recur.
const charts = new WeakMap<BorderFeatureProps, Map<string, ReturnType<typeof sparkline>>>()

function chartFor(country: BorderFeatureProps, { meta, file }: MetricView) {
  let cache = charts.get(country)
  if (!cache) {
    cache = new Map()
    charts.set(country, cache)
  }
  let chart = cache.get(meta.id)
  if (!chart) {
    const exact = { ...meta, tolerance: 0 }
    const values = file.world.map((_, i) =>
      polygonValue(exact, file, country.members, file.startYear + i)?.value ?? null)
    chart = sparkline(values, file.startYear, 140, 32, meta.domain)
    cache.set(meta.id, chart)
  }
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
  const chip = card.querySelector<HTMLElement>('.chip')!
  const reading = card.querySelector<HTMLElement>('.value')!
  const notes = card.querySelector<HTMLElement>('.notes')!
  const trend = card.querySelector<HTMLElement>('.trend')!
  let pinned: CountryHit | null = null
  let hovered: CountryHit | null = null
  let rendered: MetricView | null = null
  let featureId: string | undefined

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
      if (!country) {
        card.hidden = true
        return
      }
      featureId = target.id
      rendered = view
      const { meta, year } = view
      const result = choropleth.valueFor(target.id)
      name.textContent = country.name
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
      const chart = chartFor(country, view)
      if (trend.firstChild !== chart.svg) trend.replaceChildren(chart.svg)
      chart.mark(year)
    }
    card.hidden = false
    position(card, point.x, point.y, legend.getBoundingClientRect(), timeline.getBoundingClientRect())
  }

  countries.onHover(country => {
    if (pinned) return
    hovered = country
    update()
  })
  countries.onClick(country => {
    hovered = null
    pinned = country
    update()
  })
  window.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
      pinned = hovered = null
      update()
    }
  })
  map.on('movestart', () => {
    hovered = null
    card.hidden = true
  })
  map.on('moveend', update)
  map.on('projectiontransition', update)
  return update
}
