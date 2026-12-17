import 'maplibre-gl/dist/maplibre-gl.css'
import './style.css'
import { MAX_YEAR } from './config'
import { loadBorderIndex } from './data/borders'
import { Countries } from './map/countries'
import { createMap, overviewZoom } from './map/map'
import type { Projection } from './map/style'

const storageKey = 'chronoglobe.projection'
let projection: Projection = 'globe'
try {
  if (localStorage.getItem(storageKey) === 'mercator') projection = 'mercator'
} catch {
  // Storage may be unavailable in private browsing.
}

const container = document.querySelector<HTMLElement>('#map')!
const map = createMap(container, projection)
const button = document.querySelector<HTMLButtonElement>('#projection')!

function updateButton() {
  const target = projection === 'globe' ? 'Flat' : 'Globe'
  button.dataset.target = target.toLowerCase()
  button.querySelector('span')!.textContent = target
  button.title = `Switch to ${target.toLowerCase()} view (P)`
}

function toggleProjection() {
  const atOverview = Math.abs(map.getZoom() - overviewZoom(container, projection)) < 0.01
  projection = projection === 'globe' ? 'mercator' : 'globe'
  map.setProjection({ type: projection })
  if (atOverview) map.setZoom(overviewZoom(container, projection))
  updateButton()
  try {
    localStorage.setItem(storageKey, projection)
  } catch {
    // The toggle still works for this session.
  }
}

map.once('style.load', async () => {
  updateButton()
  button.hidden = false
  button.addEventListener('click', toggleProjection)
  window.addEventListener('keydown', event => {
    if (event.repeat || event.ctrlKey || event.metaKey || event.altKey) return
    if (event.key.toLowerCase() === 'p') toggleProjection()
  })

  try {
    const countries = new Countries(map, await loadBorderIndex())
    await countries.setBorderYear(MAX_YEAR)
  } catch (error) {
    console.warn('Borders unavailable. Showing the basemap only.', error)
  }
})
