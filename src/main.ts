import 'maplibre-gl/dist/maplibre-gl.css'
import './style.css'
import { MAX_YEAR } from './config'
import { loadBorderIndex } from './data/borders'
import { loadMetricIndex } from './data/metrics'
import { Choropleth } from './map/choropleth'
import { Countries } from './map/countries'
import { createMap, overviewZoom } from './map/map'
import { timelineMax } from './scale'
import { initialProjection, initialSelection, saveProjection, syncHash } from './state'
import { createLegend } from './ui/legend'
import { createTimeline } from './ui/timeline'
import { createTooltip } from './ui/tooltip'

let projection = initialProjection()
let selection: ReturnType<typeof initialSelection> | undefined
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
  saveProjection(projection)
  if (selection) syncHash(selection, projection)
}

map.once('style.load', async () => {
  updateButton()
  button.hidden = false
  button.addEventListener('click', toggleProjection)
  window.addEventListener('keydown', event => {
    if (event.repeat || event.ctrlKey || event.metaKey || event.altKey) return
    if (event.target instanceof Element && event.target.closest('#metric-options')) return
    if (event.key.toLowerCase() === 'p') toggleProjection()
  })

  let countries: Countries
  try {
    countries = new Countries(map, await loadBorderIndex())
  } catch (error) {
    console.warn('Borders unavailable. Showing the basemap only.', error)
    return
  }

  try {
    const metrics = await loadMetricIndex()
    const state = initialSelection(metrics)
    selection = state
    const choropleth = new Choropleth(countries)
    if (import.meta.env.DEV) Object.assign(window, { __chronoglobe: choropleth })
    const show = (year: number) => {
      state.year = year
      syncHash(state, projection)
      choropleth.show(state.meta, year, view => {
        updateLegend(view)
        updateTooltip()
        // Draw in this animation frame instead of scheduling a second one.
        if (!map.isMoving()) map.redraw()
      }).catch(error => console.warn('Metric unavailable.', error))
    }
    const setMax = createTimeline(state, show, () => syncHash(state, projection))
    const updateTooltip = createTooltip(map, countries, choropleth)
    const updateLegend = createLegend(metrics, meta => {
      state.meta = meta
      state.max = timelineMax(meta.endYear)
      show(setMax(state.max))
    })
    show(state.year)
  } catch (error) {
    console.warn('Metric index unavailable. Showing borders only.', error)
    await countries.prepareYear(MAX_YEAR)
    countries.setBorderYear(MAX_YEAR)
  }
})
