import type { StyleSpecification } from 'maplibre-gl'
import { BACKGROUND_COLOR, LAND_COLOR, OCEAN_COLOR } from '../config'

export type Projection = 'globe' | 'mercator'
export const FONT = ['Noto Sans Regular']
export const PLACES = 'places'

export function basemap(projection: Projection): StyleSpecification {
  return {
    version: 8,
    projection: { type: projection },
    sky: {
      'sky-color': BACKGROUND_COLOR,
      'horizon-color': '#476783',
      'sky-horizon-blend': 0.25,
      'atmosphere-blend': ['interpolate', ['linear'], ['zoom'], 0, 0.65, 4, 0.3, 6, 0],
    },
    glyphs: 'https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf',
    sources: {
      // The TileJSON includes OpenFreeMap, OpenMapTiles and OSM attribution.
      openmaptiles: { type: 'vector', url: 'https://tiles.openfreemap.org/planet' },
    },
    layers: [
      {
        id: 'land',
        type: 'background',
        paint: { 'background-color': LAND_COLOR },
      },
      {
        id: 'water',
        type: 'fill',
        source: 'openmaptiles',
        'source-layer': 'water',
        paint: { 'fill-color': OCEAN_COLOR },
      },
      {
        id: PLACES,
        type: 'symbol',
        source: 'openmaptiles',
        'source-layer': 'place',
        minzoom: 3,
        filter: ['step', ['zoom'],
          ['==', ['get', 'class'], 'city'],
          6, ['in', ['get', 'class'], ['literal', ['city', 'town']]],
          9, ['in', ['get', 'class'], ['literal', ['city', 'town', 'village']]],
        ],
        layout: {
          'text-field': ['coalesce', ['get', 'name:en'], ['get', 'name']],
          'text-font': FONT,
          'text-size': ['interpolate', ['linear'], ['zoom'], 3, 10, 12, 14],
          'text-padding': 5,
          'symbol-sort-key': ['coalesce', ['get', 'rank'], 100],
        },
        paint: {
          'text-color': '#c7d3df',
          'text-halo-color': '#1a2633',
          'text-halo-width': 1.25,
        },
      },
    ],
  }
}
