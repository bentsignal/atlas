import type { FeatureCollection, Point } from 'geojson'
import type { GeoJSONSource, LngLat, Map, MapLayerMouseEvent } from 'maplibre-gl'
import { NO_DATA_COLOR } from '../config'
import { loadBorders, snapshotForYear } from '../data/borders'
import type { BorderCollection, BorderSnapshot } from '../data/types'
import { FONT, PLACES } from './style'

const EMPTY: BorderCollection = { type: 'FeatureCollection', features: [] }
const SOURCE = 'countries'
const LABELS = 'country-labels'
const FILL = 'countries-fill'

function labelPoints(data: BorderCollection): FeatureCollection<Point> {
  return {
    type: 'FeatureCollection',
    features: data.features.map(({ properties: { name, areaKm2, labelLon, labelLat } }) => ({
      type: 'Feature',
      properties: { name, areaKm2 },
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
    id: 'countries-line',
    type: 'line',
    source: SOURCE,
    paint: {
      'line-color': '#c5d2df',
      'line-opacity': 0.6,
      'line-width': ['interpolate', ['linear'], ['zoom'], 0, 0.4, 5, 0.9, 10, 1.6],
    },
  }, PLACES)
  map.addLayer({
    id: 'countries-hover',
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
    filter: ['>=', ['get', 'areaKm2'],
      ['step', ['zoom'], 1500000, 2, 600000, 3, 150000, 4, 25000, 5, 2500, 6, 0]],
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

function hit(event: MapLayerMouseEvent): CountryHit | null {
  const id = event.features?.[0]?.id
  return typeof id === 'string' ? { id, lngLat: event.lngLat } : null
}

type CountryListener = (country: CountryHit | null) => void

export class Countries {
  private data = EMPTY
  private selected?: BorderSnapshot
  private pending = Promise.resolve()
  private hovered?: string
  private hoverListeners = new Set<CountryListener>()

  constructor(private map: Map, private snapshots: BorderSnapshot[]) {
    addLayers(map)
    map.on('mousemove', FILL, event => this.hover(hit(event)))
    map.on('mouseleave', FILL, () => this.hover(null))
  }

  get features() {
    return this.data.features
  }

  setBorderYear(year: number): Promise<void> {
    const snapshot = snapshotForYear(this.snapshots, year)
    if (snapshot === this.selected) return this.pending
    this.selected = snapshot
    this.pending = this.swap(snapshot)
    return this.pending
  }

  private async swap(snapshot?: BorderSnapshot) {
    let data: BorderCollection
    try {
      data = snapshot ? await loadBorders(snapshot) : EMPTY
    } catch (error) {
      if (snapshot !== this.selected) return
      console.warn('Could not load borders.', error)
      this.selected = undefined
      return this.replaceData(EMPTY)
    }
    // A later selection may have overtaken a slow download.
    if (snapshot === this.selected) await this.replaceData(data)
  }

  private async replaceData(data: BorderCollection) {
    if (data === this.data) return

    this.hover(null)
    this.map.removeFeatureState({ source: SOURCE })
    this.data = data
    await Promise.all([
      this.map.getSource<GeoJSONSource>(SOURCE)!.setData(data),
      this.map.getSource<GeoJSONSource>(LABELS)!.setData(labelPoints(data)),
    ])
  }

  setColor(id: string, color: string | null) {
    this.map.setFeatureState({ source: SOURCE, id }, { color })
  }

  onClick(listener: CountryListener) {
    const subscription = this.map.on('click', event => {
      const id = this.map.queryRenderedFeatures(event.point, { layers: [FILL] })[0]?.id
      listener(typeof id === 'string' ? { id, lngLat: event.lngLat } : null)
    })
    return () => subscription.unsubscribe()
  }

  onHover(listener: CountryListener) {
    this.hoverListeners.add(listener)
    return () => this.hoverListeners.delete(listener)
  }

  private hover(country: CountryHit | null) {
    if (country?.id !== this.hovered) {
      if (this.hovered) this.map.removeFeatureState({ source: SOURCE, id: this.hovered }, 'hover')
      this.hovered = country?.id
      if (country) this.map.setFeatureState({ source: SOURCE, id: country.id }, { hover: true })
      this.map.getCanvas().style.cursor = country ? 'pointer' : ''
    }
    for (const listener of this.hoverListeners) listener(country)
  }
}
