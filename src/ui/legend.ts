import { STOPS } from '../color'
import { NO_DATA_COLOR } from '../config'
import type { MetricMeta } from '../data/types'
import type { MetricView } from '../map/choropleth'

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
  const swatches = panel.querySelector<HTMLElement>('.swatches')!
  const world = panel.querySelector<HTMLElement>('.world')!
  const source = panel.querySelector('a')!
  const gradient = panel.querySelector<HTMLElement>('.gradient')!
  gradient.style.background = `linear-gradient(to right in oklab, ${STOPS.join(',')})`
  panel.querySelector<HTMLElement>('.chip')!.style.background = NO_DATA_COLOR

  let current: MetricMeta | undefined
  return ({ metric, year }: MetricView) => {
    const { meta, scale, worldChart } = metric
    if (current !== meta) {
      current = meta
      setTitle(meta)
      panel.classList.toggle('discrete', 'swatches' in scale)
      if ('swatches' in scale) {
        swatches.replaceChildren(...scale.swatches.map(({ label, color }) => {
          const item = document.createElement('span')
          const chip = document.createElement('span')
          chip.className = 'chip'
          chip.style.background = color
          item.append(chip, label)
          return item
        }))
      } else {
        domain.replaceChildren(...scale.ticks.map(value => {
          const label = document.createElement('span')
          label.textContent = value
          return label
        }))
      }
      source.textContent = meta.source.name
      source.href = meta.source.url
      source.title = `${meta.source.citation} · ${meta.source.license}`
      panel.querySelector('.trend')!.replaceChildren(worldChart.svg)
      panel.hidden = false
    }

    const { label, value } = metric.world(year)
    world.textContent = label
    worldChart.mark(year, value)
  }
}
