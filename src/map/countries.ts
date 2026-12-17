import type { FeatureCollection, Point } from 'geojson'
import type { ExpressionSpecification, GeoJSONSource, LngLat, Map } from 'maplibre-gl'
import { NO_DATA_COLOR } from '../config'
import { loadBorders, snapshotForYear } from '../data/borders'
import type { BorderCollection, BorderSnapshot } from '../data/types'
import { FONT, PLACES } from './style'

const EMPTY: BorderCollection = { type: 'FeatureCollection', features: [] }
const SOURCE = 'countries'
const LABELS = 'country-labels'
const FILL = 'countries-fill'
const LINE = 'countries-line'
const HOVER = 'countries-hover'
const labelSize: ExpressionSpecification = ['>=', ['get', 'areaKm2'],
  ['step', ['zoom'], 1500000, 2, 600000, 3, 150000, 4, 25000, 5, 2500, 6, 0]]

function labelPoints(data: BorderCollection): FeatureCollection<Point> {
  return {
    type: 'FeatureCollection',
    features: data.features.map(({ properties: { name, areaKm2, labelLon, labelLat, from, to } }) => ({
      type: 'Feature',
      properties: { name, areaKm2, from, to },
      geometry: { type: 'Point', coordinates: [labelLon, labelLat] },
    })),
  }
}

function addLayers(map: Map) {
  map.addSource(SOURCE, { type: 'geojson', data: EMPTY, promoteId: 'id' })
  map.addLayer({
    id: FILL,
    type: 'fill',
    source: SOURCE,
    paint: {
      'fill-color': ['coalesce', ['feature-state', 'color'], NO_DATA_COLOR],
      'fill-opacity': 0.85,
    },
  }, PLACES)
  map.addLayer({
    id: LINE,
    type: 'line',
    source: SOURCE,
    paint: {
      'line-color': '#c5d2df',
      'line-opacity': 0.6,
      'line-width': ['interpolate', ['linear'], ['zoom'], 0, 0.4, 5, 0.9, 10, 1.6],
    },
  }, PLACES)
  map.addLayer({
    id: HOVER,
    type: 'line',
    source: SOURCE,
    paint: {
      'line-color': '#f0f8ff',
      'line-width': 2,
      'line-opacity': ['case', ['boolean', ['feature-state', 'hover'], false], 1, 0],
    },
  }, PLACES)

  map.addSource(LABELS, { type: 'geojson', data: labelPoints(EMPTY) })
  map.addLayer({
    id: LABELS,
    type: 'symbol',
    source: LABELS,
    filter: labelSize,
    layout: {
      'text-field': ['get', 'name'],
      'text-font': FONT,
      'text-size': ['interpolate', ['linear'], ['zoom'], 1, 11, 4, 14, 8, 19],
      'text-letter-spacing': 0.06,
      'text-padding': 6,
      'symbol-sort-key': ['-', 0, ['get', 'areaKm2']],
    },
    paint: {
      'text-color': '#f2f5f8',
      'text-halo-color': '#1a2430',
      'text-halo-width': 1.5,
    },
  })
}

export interface CountryHit {
  id: string
  lngLat: LngLat
}

type CountryListener = (country: CountryHit | null) => void

export class Countries {
  private data = EMPTY
  private active = EMPTY.features
  private request = 0
  private pending?: Promise<void[]>
  private hovered?: string

  constructor(private map: Map, private snapshots: BorderSnapshot[]) {
    addLayers(map)
  }

  get features() {
    return this.active
  }

  get snapshot() {
    return this.data
  }

  async setBorderYear(year: number) {
    const request = ++this.request
    const snapshot = snapshotForYear(this.snapshots, year)
    let data: BorderCollection
    try {
      data = snapshot ? await loadBorders(snapshot) : EMPTY
    } catch (error) {
      if (request !== this.request) return
      console.warn('Could not load borders.', error)
      data = EMPTY
    }
    if (request !== this.request) return

    const active = data.features.filter(({ properties: { from, to } }) =>
      (from ?? -Infinity) <= year && year <= (to ?? Infinity))
    // Cached GeoJSON preserves object identity and order across years.
    if (data === this.data && active.length === this.active.length &&
      active.every((feature, i) => feature === this.active[i])) {
      await this.pending
      return
    }

    this.active = active
    if (data !== this.data) {
      // Keep the outgoing tiles colored while MapLibre prepares their replacements.
      this.data = data
      this.pending = Promise.all([
        this.map.getSource<GeoJSONSource>(SOURCE)!.setData(data),
        this.map.getSource<GeoJSONSource>(LABELS)!.setData(labelPoints(data)),
      ])
    }
    const filter: ExpressionSpecification = ['all',
      ['<=', ['coalesce', ['get', 'from'], year], year],
      ['>=', ['coalesce', ['get', 'to'], year], year]]
    for (const layer of [FILL, LINE, HOVER]) this.map.setFilter(layer, filter)
    this.map.setFilter(LABELS, ['all', filter, labelSize])
    await this.pending
  }

  setColor(id: string, color: string | null) {
    this.map.setFeatureState({ source: SOURCE, id }, { color })
  }

  hitAt(lngLat: LngLat): CountryHit | null {
    const id = this.map.queryRenderedFeatures(this.map.project(lngLat), { layers: [FILL] })[0]?.id
    return typeof id === 'string' ? { id, lngLat } : null
  }

  // A filter change can take several frames to reach the visible tiles.
  whenRendered(listener: () => void) {
    const subscription = this.map.on('render', () => {
      if (!this.map.isSourceLoaded(SOURCE)) return
      subscription.unsubscribe()
      listener()
    })
  }

  onClick(listener: CountryListener) {
    const subscription = this.map.on('click', event => listener(this.hitAt(event.lngLat)))
    return () => subscription.unsubscribe()
  }

  onHover(listener: CountryListener) {
    const move = this.map.on('mousemove', FILL, event => {
      const id = event.features?.[0]?.id
      listener(typeof id === 'string' ? { id, lngLat: event.lngLat } : null)
    })
    const leave = this.map.on('mouseleave', FILL, () => listener(null))
    return () => {
      move.unsubscribe()
      leave.unsubscribe()
    }
  }

  highlight(country: CountryHit | null) {
    if (country?.id !== this.hovered) {
      if (this.hovered) this.map.removeFeatureState({ source: SOURCE, id: this.hovered }, 'hover')
      this.hovered = country?.id
      if (country) this.map.setFeatureState({ source: SOURCE, id: country.id }, { hover: true })
      this.map.getCanvas().style.cursor = country ? 'pointer' : ''
    }
  }
}
