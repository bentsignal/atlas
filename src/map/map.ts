import { AttributionControl, Map, setWorkerUrl } from 'maplibre-gl'
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url'
import { basemap, type Projection } from './style'

// Vite cannot discover MapLibre's dynamically constructed sibling worker URL.
setWorkerUrl(workerUrl)

export const phone = matchMedia('(pointer: coarse) and ((width <= 620px) or (height <= 500px))')

// Include the home indicator clearance in the space reserved for the timeline.
function timelineHeight() {
  if (!phone.matches) return 112
  const style = getComputedStyle(document.querySelector('#timeline')!)
  return parseFloat(style.height) + parseFloat(style.bottom)
}

// MapLibre's globe sky is transparent beyond the atmosphere.
function addStars(map: Map) {
  const canvas = document.querySelector<HTMLCanvasElement>('#stars')!
  function draw() {
    const ctx = canvas.getContext('2d')
    if (!ctx) return
    const { clientWidth: width, clientHeight: height } = map.getContainer()
    const ratio = window.devicePixelRatio
    canvas.width = Math.round(width * ratio)
    canvas.height = Math.round(height * ratio)
    ctx.scale(ratio, ratio)
    ctx.fillStyle = '#d2e4ff'
    let seed = 12345
    const random = () => (seed = seed * 16807 % 2147483647) / 2147483647
    const count = Math.min(800, Math.ceil(width * height / 2400))
    for (let i = 0; i < count; i++) {
      ctx.globalAlpha = 0.2 + random() * 0.42
      ctx.beginPath()
      ctx.arc(random() * width, random() * height, 0.4 + random() ** 2 * 0.65, 0, 2 * Math.PI)
      ctx.fill()
    }
  }

  map.on('projectiontransition', event => { canvas.hidden = event.newProjection !== 'globe' })
  map.on('resize', draw)
  draw()
}

export function overviewZoom(container: HTMLElement, projection: Projection): number {
  const { clientWidth, clientHeight } = container
  // Perspective foreshortens the globe more in a landscape viewport.
  const worldSize = projection === 'globe'
    ? Math.min(clientWidth * 2.95, Math.max(clientHeight - timelineHeight(), clientHeight / 2) * 3.3)
    : Math.max(clientWidth, clientHeight)
  return Math.log2(worldSize / 512)
}

export function createMap(container: HTMLElement, projection: Projection): Map {
  let overview = overviewZoom(container, projection)
  const map = new Map({
    container,
    style: basemap(projection),
    center: [14, 22],
    zoom: overview,
    // A quick second tap dismisses the country card. Pinch still zooms.
    doubleClickZoom: !phone.matches,
    canvasContextAttributes: { antialias: true },
    attributionControl: false,
  })
  map.setPadding({ bottom: timelineHeight() })
  // Refit on rotation, preserving any zoom the user chose.
  function currentOverview() {
    return overviewZoom(container, map.getProjection().type === 'globe' ? 'globe' : 'mercator')
  }
  map.on('projectiontransition', () => { if (phone.matches) overview = currentOverview() })
  map.on('resize', () => {
    if (!phone.matches) return
    const atOverview = Math.abs(map.getZoom() - overview) < 0.01
    overview = currentOverview()
    map.setPadding({ bottom: timelineHeight() })
    if (atOverview) map.setZoom(overview)
  })
  addStars(map)
  map.addControl(new AttributionControl({
    compact: true,
    customAttribution: '<a href="https://icr.ethz.ch/data/cshapes/" target="_blank" rel="noopener">CShapes 2.0</a> · '
      + '<a href="https://github.com/Seshat-Global-History-Databank/cliopatria" target="_blank" rel="noopener">Cliopatria</a> · '
      + '<a href="https://www.naturalearthdata.com/" target="_blank" rel="noopener">Natural Earth</a>',
  }), 'bottom-left')
  const attribution = container.querySelector<HTMLDetailsElement>('.maplibregl-ctrl-attrib')!
  function collapse() {
    if (phone.matches && attribution.open) attribution.querySelector('summary')!.click()
  }
  collapse()
  document.addEventListener('pointerdown', event => {
    if (!attribution.contains(event.target as Node)) collapse()
  })
  // Allow the headless screenshot script to frame a region in development.
  if (import.meta.env.DEV) Object.assign(window, { __map: map })
  return map
}
