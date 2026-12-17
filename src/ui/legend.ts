import { STOPS } from '../color'
import { NO_DATA_COLOR } from '../config'
import { worldValue } from '../data/metrics'
import type { MetricMeta } from '../data/types'
import type { MetricView } from '../map/choropleth'
import { formatUnit, formatValue, sparkline } from './sparkline'

function createPicker(metrics: MetricMeta[], select: (metric: MetricMeta) => void) {
  const picker = document.querySelector<HTMLElement>('#picker')!
  const title = picker.querySelector('button')!
  const options = picker.querySelector<HTMLElement>('#metric-options')!
  let active = 0

  function close() {
    options.hidden = true
    title.setAttribute('aria-expanded', 'false')
  }

  const buttons = metrics.map(metric => {
    const button = document.createElement('button')
    button.type = 'button'
    button.textContent = metric.title
    const description = document.createElement('small')
    description.textContent = metric.description
    button.title = metric.description
    button.append(description)
    button.addEventListener('click', () => {
      close()
      title.focus()
      select(metric)
    })
    options.append(button)
    return button
  })

  title.addEventListener('click', () => {
    if (!options.hidden) return close()
    options.hidden = false
    title.setAttribute('aria-expanded', 'true')
    buttons[active].focus()
  })
  options.addEventListener('keydown', event => {
    const i = buttons.indexOf(event.target as HTMLButtonElement)
    switch (event.key) {
      case 'ArrowDown': buttons[(i + 1) % buttons.length].focus(); break
      case 'ArrowUp': buttons[(i + buttons.length - 1) % buttons.length].focus(); break
      case 'Home': buttons[0].focus(); break
      case 'End': buttons[buttons.length - 1].focus(); break
      default: return
    }
    event.preventDefault()
  })
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !options.hidden) {
      event.stopPropagation()
      close()
      title.focus()
    }
  })
  function dismiss(event: Event) {
    if (!options.hidden && !picker.contains(event.target as Node)) close()
  }
  document.addEventListener('pointerdown', dismiss)
  document.addEventListener('focusin', dismiss)

  return (metric: MetricMeta) => {
    active = metrics.indexOf(metric)
    title.querySelector('span')!.textContent = metric.title
    buttons.forEach((button, i) => button.setAttribute('aria-current', String(i === active)))
  }
}

export function createLegend(metrics: MetricMeta[], select: (metric: MetricMeta) => void) {
  const panel = document.querySelector<HTMLElement>('#legend')!
  const setTitle = createPicker(metrics, select)
  const domain = panel.querySelector<HTMLElement>('.domain')!
  const world = panel.querySelector<HTMLElement>('.world')!
  const source = panel.querySelector('a')!
  const gradient = panel.querySelector<HTMLElement>('.gradient')!
  gradient.style.background = `linear-gradient(to right in oklab, ${STOPS.join(',')})`
  panel.querySelector<HTMLElement>('.chip')!.style.background = NO_DATA_COLOR

  let current: MetricMeta | undefined
  let chart: ReturnType<typeof sparkline>
  return ({ meta, file, year }: MetricView) => {
    if (current !== meta) {
      current = meta
      setTitle(meta)
      const [min, max] = meta.domain
      const ticks = meta.scale === 'log' ? [min, Math.sqrt(min * max), max] : [min, max]
      if (!meta.higherIsBetter) ticks.reverse()
      domain.replaceChildren(...ticks.map(value => {
        const label = document.createElement('span')
        label.textContent = formatUnit(meta, Number(value.toPrecision(4)).toLocaleString('en-US'))
        return label
      }))
      source.textContent = meta.source.name
      source.href = meta.source.url
      source.title = `${meta.source.citation} · ${meta.source.license}`
      chart = sparkline(file.world, file.startYear, 250, 40, meta.domain)
      panel.querySelector('.trend')!.replaceChildren(chart.svg)
      panel.hidden = false
    }

    const estimate = worldValue(meta, file, year)
    if (estimate) {
      const date = estimate.year === year ? year : `(${estimate.year})`
      world.textContent = `World ${date}: ${formatValue(meta, estimate.value)}`
    } else {
      world.textContent = `World ${year}: no data`
    }
    chart.mark(year, estimate?.value)
  }
}
