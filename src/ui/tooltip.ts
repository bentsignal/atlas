import type { Map as MapLibreMap } from 'maplibre-gl'
import { NO_DATA_COLOR } from '../config'
import { displayName, snapshotForYear } from '../data/borders'
import type { BorderCollection, BorderFeatureProps, BorderSnapshot } from '../data/types'
import type { Choropleth, MetricView } from '../map/choropleth'
import type { Countries, CountryHit } from '../map/countries'
import { phone } from '../map/map'
import type { Metric } from '../metric'

function historyLine({ entityFrom, entityTo, status }: BorderFeatureProps, snapshot?: BorderSnapshot) {
  const facts = []
  // A snapshot boundary is not evidence of a founding or dissolution.
  if (snapshot && entityTo != null && entityTo < snapshot.to) {
    facts.push(entityFrom == null || entityFrom <= snapshot.from ? `until ${entityTo}` : `${entityFrom}–${entityTo}`)
  }
  if (status === 'dependency') facts.push('Dependency')
  return facts.join(' · ')
}

// At most one chart per polygon version, even after switching metrics.
type Chart = ReturnType<Metric['chartFor']>
const charts = new WeakMap<BorderCollection, Map<string, { metric: string; chart: Chart }>>()

function chartFor(snapshot: BorderCollection, country: BorderFeatureProps, metric: Metric) {
  let cache = charts.get(snapshot)
  if (!cache) {
    cache = new Map()
    charts.set(snapshot, cache)
  }
  const cached = cache.get(country.id)
  if (cached?.metric === metric.meta.id) return cached.chart
  const chart = metric.chartFor(country)
  cache.set(country.id, { metric: metric.meta.id, chart })
  return chart
}

function position(card: HTMLElement, x: number, y: number, legend: DOMRect, timeline: DOMRect) {
  if (phone.matches) {
    // Dock across the map from the selection. Long histories scroll inside the card.
    const wide = innerWidth > 500
    const left = wide && x > innerWidth / 2
    const top = wide && !left ? legend.top + 48 : legend.bottom + 8
    const bottom = timeline.top - 8
    const above = !wide && y > (top + bottom) / 2
    card.style.top = above ? `${top}px` : 'auto'
    card.style.bottom = above ? 'auto' : `${innerHeight - bottom}px`
    card.style.left = !wide || left ? `${timeline.left}px` : 'auto'
    card.style.right = left ? 'auto' : `${innerWidth - timeline.right}px`
    card.style.maxHeight = `${wide ? bottom - top : Math.max(y - top, bottom - y) - 16}px`
    return
  }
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
  const flag = new Image()
  flag.alt = ''
  flag.className = 'flag'
  reading.before(flag)
  const notes = card.querySelector<HTMLElement>('.notes')!
  const trend = card.querySelector<HTMLElement>('.trend')!
  const source = document.createElement('div')
  source.className = 'source muted'
  const link = document.createElement('a')
  link.target = '_blank'
  link.rel = 'noopener'
  source.append('Source: ', link)
  card.append(source)
  let pinned: CountryHit | null = null
  let hovered: CountryHit | null = null
  let rendered: MetricView | null = null
  let featureId: string | undefined

  function update() {
    // All versions are already tiled, so a changed border can be re-picked immediately.
    if (!map.isMoving()) {
      if (pinned && !countries.country(pinned.id)) {
        const samePoint = hovered === pinned
        pinned = countries.hitAt(pinned.lngLat)
        if (!pinned || samePoint) hovered = pinned
      }
      if (hovered && !countries.country(hovered.id)) hovered = countries.hitAt(hovered.lngLat)
      countries.highlight(hovered)
    }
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
      const country = countries.country(target.id)
      if (!country) {
        card.hidden = true
        return
      }
      featureId = target.id
      rendered = view
      const { metric, year } = view
      const result = choropleth.valueFor(target.id)
      const details = result?.describe()
      name.textContent = displayName(country, year)
      history.textContent = historyLine(country, snapshotForYear(countries.snapshots, year))
      chip.style.background = result?.color ?? NO_DATA_COLOR
      flag.hidden = !details?.flag
      if (details?.flag && flag.getAttribute('src') !== details.flag) flag.src = details.flag
      reading.textContent = details?.label ?? (metric.meta.kind === 'sovereignty' ? 'No data' : `No data for ${year}`)
      reading.classList.toggle('muted', !result)
      const chart = chartFor(countries.snapshot, country, metric)
      let lines = details?.notes ?? []
      let current = -1
      notes.classList.toggle('periods', !!chart.periods)
      if (chart.periods) {
        const periods = chart.periods
        const selected = periods.findIndex(({ from, to }) => from <= year && year <= to)
        const start = Math.max(0, Math.min(selected - 7, periods.length - 8))
        const end = Math.min(periods.length, start + 8)
        lines = periods.slice(start, end).map(({ from, to, name }) =>
          `${from === to ? from : `${from}–${to}`} ${name}`)
        current = selected - start
        if (start > 0) {
          lines.unshift(`+${start} earlier`)
          current++
        }
        if (end < periods.length) lines.push(`+${periods.length - end} later`)
      }
      while (notes.childElementCount > lines.length) notes.lastElementChild!.remove()
      lines.forEach((text, i) => {
        const line = notes.children[i] ?? notes.appendChild(document.createElement('div'))
        if (line.textContent !== text) line.textContent = text
        line.classList.toggle('current', i === current)
      })
      if (trend.firstChild !== chart.svg) trend.replaceChildren(chart.svg)
      chart.mark(year)
      if (link.textContent !== metric.meta.source.name) link.textContent = metric.meta.source.name
    }
    // A click can pin the already-rendered hover without changing the feature or year.
    if (pinned) link.href = view.metric.meta.source.url
    else link.removeAttribute('href')
    card.hidden = false
    position(card, point.x, point.y, legend.getBoundingClientRect(), timeline.getBoundingClientRect())
  }

  countries.onHover(country => {
    if (phone.matches) return
    hovered = country
    countries.highlight(hovered)
    if (!pinned) update()
  })
  countries.onClick(country => {
    if (phone.matches && pinned?.id === country?.id) country = null
    pinned = hovered = country
    countries.highlight(country)
    update()
  })
  phone.addEventListener('change', () => {
    card.removeAttribute('style')
    hovered = pinned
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
