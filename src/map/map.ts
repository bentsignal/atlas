import { AttributionControl, Map, setWorkerUrl } from 'maplibre-gl'
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url'
import { basemap, type Projection } from './style'

// Vite cannot discover MapLibre's dynamically constructed sibling worker URL.
setWorkerUrl(workerUrl)

// Keep the globe's southern edge clear of the timeline at overview zoom.
const timelineHeight = 112

export function overviewZoom(container: HTMLElement, projection: Projection): number {
  const { clientWidth, clientHeight } = container
  // Perspective foreshortens the globe more in a landscape viewport.
  const worldSize = projection === 'globe'
    ? Math.min(clientWidth * 2.95, Math.max(clientHeight - timelineHeight, clientHeight / 2) * 3.3)
    : Math.max(clientWidth, clientHeight)
  return Math.log2(worldSize / 512)
}

export function createMap(container: HTMLElement, projection: Projection): Map {
  const map = new Map({
    container,
    style: basemap(projection),
    center: [14, 22],
    zoom: overviewZoom(container, projection),
    canvasContextAttributes: { antialias: true },
    attributionControl: false,
  })
  map.setPadding({ bottom: timelineHeight })
  map.addControl(new AttributionControl({ compact: true }), 'bottom-left')
  // Allow the headless screenshot script to frame a region in development.
  if (import.meta.env.DEV) Object.assign(window, { __map: map })
  return map
}
