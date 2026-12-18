import type { FeatureCollection, Point } from 'geojson'
import type { ExpressionSpecification, GeoJSONSource, LngLat, Map as MapLibreMap } from 'maplibre-gl'
import { hatch, HATCH_GRADES } from '../certainty'
import { MAX_YEAR, MIN_YEAR, NO_DATA_COLOR } from '../config'
import { displayName, loadBorders, snapshotForYear } from '../data/borders'
import type { BorderCollection, BorderFeatureProps, BorderSnapshot, Grade } from '../data/types'
import { FONT, PLACES } from './style'

const EMPTY: BorderCollection = { type: 'FeatureCollection', features: [] }
const LABELS = 'country-labels'
const labelSize: ExpressionSpecification = ['>=', ['get', 'areaKm2'],
  ['step', ['zoom'], 1500000, 2, 600000, 3, 150000, 4, 25000, 5, 2500, 6, 0]]

function labelPoints(features: BorderFeatureProps[], year: number): FeatureCollection<Point> {
  return {
    type: 'FeatureCollection',
    features: features.map(p => ({
      type: 'Feature',
      properties: { name: displayName(p, year), areaKm2: p.areaKm2 },
      geometry: { type: 'Point', coordinates: [p.labelLon, p.labelLat] },
    })),
  }
}

function addLayers(map: MapLibreMap, source: string, borders: BorderCollection) {
  // Only the ID is used by the tiled layers. Keep names and crosswalks on the main thread.
  const data: FeatureCollection = {
    type: 'FeatureCollection',
    features: borders.features.map(({ geometry, properties: { id } }) => ({
      type: 'Feature', properties: { id }, geometry,
    })),
  }
  // A 2px hover stroke is the widest mark. Keep a small tile margin for
  // joins without duplicating whole versions across adjacent tiles.
  // Thin repeated Cliopatria shorelines at overview zoom. Each successive
  // tile zoom restores detail from the full-resolution GeoJSON.
  const tolerance = source.startsWith('countries-cliopatria') ? 0.75 : 0.375
  map.addSource(source, { type: 'geojson', data, promoteId: 'id', buffer: 8, tolerance })
  // Skip drawing whole inactive snapshots without unloading their tiles.
  // Within the current snapshot, feature state still selects each version.
  const visible: ExpressionSpecification = ['case', ['==', ['global-state', 'borderSource'], source], 1, 0]
  const fill = { 'fill-layer-opacity': visible, 'fill-layer-opacity-transition': { duration: 0 } }
  const line = { 'line-layer-opacity': visible, 'line-layer-opacity-transition': { duration: 0 } }
  const active: ExpressionSpecification = ['boolean', ['feature-state', 'active'], false]
  map.addLayer({
    id: source + '-fill',
    type: 'fill',
    source,
    paint: {
      ...fill,
      // MSAA and the line layer already smooth the outline.
      'fill-antialias': false,
      'fill-color': ['coalesce', ['feature-state', 'color'], NO_DATA_COLOR],
      'fill-opacity': ['case', active, 0.85, 0],
    },
  }, PLACES)
  for (const grade of HATCH_GRADES) {
    map.addLayer({
      id: source + '-grade-' + grade,
      type: 'fill',
      source,
      paint: {
        ...fill,
        'fill-antialias': false,
        'fill-pattern': 'hatch-' + grade,
        'fill-opacity': ['case', ['all', active, ['==', ['feature-state', 'grade'], grade]], 1, 0],
      },
    }, PLACES)
  }
  map.addLayer({
    id: source + '-line',
    type: 'line',
    source,
    paint: {
      ...line,
      'line-color': '#c5d2df',
      'line-opacity': ['case', active, 0.6, 0],
      'line-width': ['interpolate', ['linear'], ['zoom'], 0, 0.4, 5, 0.9, 10, 1.6],
    },
  }, PLACES)
  map.addLayer({
    id: source + '-hover',
    type: 'line',
    source,
    paint: {
      ...line,
      'line-color': '#f0f8ff',
      'line-width': 2,
      'line-opacity': ['case', ['all', active, ['boolean', ['feature-state', 'hover'], false]], 1, 0],
    },
  }, PLACES)
}

function addLabels(map: MapLibreMap) {
  map.addSource(LABELS, { type: 'geojson', data: EMPTY })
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
  private loaded = new Map<BorderSnapshot, BorderCollection>()
  private active = new Map<string, BorderFeatureProps>()
  private colors = new Map<string, { color: string | null; grade: Grade | null }>()
  private source = ''
  private data = EMPTY
  private labelYear = -Infinity
  private hovered?: string

  constructor(private map: MapLibreMap, readonly snapshots: BorderSnapshot[]) {
    for (const grade of HATCH_GRADES) {
      const ctx = hatch(grade)
      map.addImage('hatch-' + grade, ctx.getImageData(0, 0, ctx.canvas.width, ctx.canvas.height))
    }
    addLabels(map)
    // Tile each snapshot once so crossing a file boundary is also a paint-only change.
    for (const snapshot of snapshots) {
      if (snapshot.from <= MAX_YEAR && snapshot.to >= MIN_YEAR) void this.prepare(snapshot)
    }
  }

  private async prepare(snapshot: BorderSnapshot) {
    try {
      const data = await loadBorders(snapshot)
      if (this.loaded.has(snapshot)) return
      addLayers(this.map, 'countries-' + snapshot.id, data)
      this.loaded.set(snapshot, data)
    } catch (error) {
      console.warn('Could not load borders.', error)
    }
  }

  get features() {
    return this.active.values()
  }

  get snapshot() {
    return this.data
  }

  country(id: string) {
    return this.active.get(id)
  }

  prepareYear(year: number) {
    const snapshot = snapshotForYear(this.snapshots, year)
    if (snapshot && !this.loaded.has(snapshot)) return this.prepare(snapshot)
  }

  setBorderYear(year: number) {
    const snapshot = snapshotForYear(this.snapshots, year)
    const data = snapshot ? this.loaded.get(snapshot) ?? EMPTY : EMPTY
    const next = new Map<string, BorderFeatureProps>()
    for (const { properties } of data.features) {
      const { id, from, to } = properties
      if ((from ?? -Infinity) <= year && year <= (to ?? Infinity)) next.set(id, properties)
    }

    let changed = false
    for (const [id, feature] of this.active) {
      if (next.get(id) === feature) continue
      changed = true
      if (id === this.hovered) this.highlight(null)
      this.map.setFeatureState({ source: this.source, id }, { active: false })
      this.colors.delete(id)
    }
    const source = snapshot ? 'countries-' + snapshot.id : ''
    if (source !== this.source) this.map.setGlobalStateProperty('borderSource', source)
    this.source = source
    this.data = data
    for (const [id, feature] of next) {
      if (this.active.get(id) === feature) continue
      changed = true
      this.map.setFeatureState({ source: this.source, id }, { active: true })
    }
    this.active = next

    // Opacity-zero symbols still reserve collision boxes. Only active names go to
    // the small, independent point source. Never gate polygon paint on its worker.
    const features = [...next.values()]
    if (changed || features.some(p =>
      p.names && displayName(p, year) !== displayName(p, this.labelYear))) {
      this.labelYear = year
      void this.map.getSource<GeoJSONSource>(LABELS)!.setData(labelPoints(features, year))
    }
  }

  setColor(id: string, color: string | null, grade: Grade | null) {
    const previous = this.colors.get(id)
    if (previous?.color === color && previous.grade === grade) return
    const state = { color, grade }
    this.colors.set(id, state)
    this.map.setFeatureState({ source: this.source, id }, state)
  }

  hitAt(lngLat: LngLat, point = this.map.project(lngLat)): CountryHit | null {
    if (!this.active.size) return null
    const hits = this.map.queryRenderedFeatures(point, { layers: [this.source + '-fill'] })
    for (const { id } of hits) {
      if (typeof id === 'string' && this.active.has(id)) return { id, lngLat }
    }
    return null
  }

  onClick(listener: CountryListener) {
    const subscription = this.map.on('click', event => listener(this.hitAt(event.lngLat, event.point)))
    return () => subscription.unsubscribe()
  }

  onHover(listener: CountryListener) {
    const move = this.map.on('mousemove', event => listener(this.hitAt(event.lngLat, event.point)))
    const leave = this.map.on('mouseout', () => listener(null))
    return () => {
      move.unsubscribe()
      leave.unsubscribe()
    }
  }

  highlight(country: CountryHit | null) {
    if (country?.id !== this.hovered) {
      if (this.hovered) this.map.removeFeatureState({ source: this.source, id: this.hovered }, 'hover')
      this.hovered = country?.id
      if (country) this.map.setFeatureState({ source: this.source, id: country.id }, { hover: true })
      this.map.getCanvas().style.cursor = country ? 'pointer' : ''
    }
  }
}
