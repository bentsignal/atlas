import { GRADE_LABEL, hatch, HATCH_GRADES } from '../certainty'
import { STOPS } from '../color'
import { NO_DATA_COLOR } from '../config'
import type { MetricMeta } from '../data/types'
import type { MetricView } from '../map/choropleth'
import type { LegendRow } from '../metric'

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

function rankedLegend(container: HTMLElement, byYear: Map<number, LegendRow[]>) {
  // Keep the small set of top-eight flags loaded even when their rank changes.
  const flags = new Map<string, HTMLImageElement>()
  let count = 0
  for (const rows of byYear.values()) {
    count = Math.max(count, rows.length)
    for (const { flag } of rows) {
      if (!flag || flags.has(flag)) continue
      const image = new Image()
      image.alt = ''
      image.className = 'flag'
      image.src = flag
      flags.set(flag, image)
    }
  }
  const items = Array.from({ length: count }, () => {
    const item = document.createElement('span')
    const chip = document.createElement('span')
    chip.className = 'chip'
    const label = document.createElement('span')
    label.className = 'controller'
    const share = document.createElement('span')
    share.className = 'share'
    item.append(chip, label, share)
    return { item, chip, label, share }
  })
  const caption = document.createElement('span')
  caption.className = 'caption'
  caption.textContent = 'Share of world land'
  container.replaceChildren(caption, ...items.map(row => row.item))
  return (year: number) => {
    const rows = byYear.get(year)
    items.forEach(({ item, chip, label, share }, i) => {
      const row = rows?.[i]
      item.hidden = !row
      if (!row) return
      chip.style.background = row.color ?? ''
      chip.classList.toggle('outline', !row.color)
      const flag = row.flag ? flags.get(row.flag) : undefined
      const previous = item.querySelector('img')
      if (previous !== (flag ?? null)) {
        previous?.remove()
        if (flag) label.before(flag)
      }
      if (label.textContent !== row.label) label.textContent = row.label
      if (share.textContent !== row.share) share.textContent = row.share
    })
  }
}

export function createLegend(metrics: MetricMeta[], select: (metric: MetricMeta) => void) {
  const panel = document.querySelector<HTMLElement>('#legend')!
  const toggle = panel.querySelector<HTMLButtonElement>('#legend-toggle')!
  function expand(open: boolean) {
    panel.classList.toggle('expanded', open)
    toggle.setAttribute('aria-expanded', String(open))
  }
  toggle.addEventListener('click', () => expand(!panel.classList.contains('expanded')))
  document.addEventListener('pointerdown', event => {
    if (panel.classList.contains('expanded') && !(event.target as Element).closest('#legend > :not(#picker)')) expand(false)
  })
  const setTitle = createPicker(metrics, select)
  const domain = panel.querySelector<HTMLElement>('.domain')!
  const swatches = panel.querySelector<HTMLElement>('.swatches')!
  const certainty = document.createElement('div')
  certainty.className = 'certainty'
  swatches.after(certainty)
  const world = panel.querySelector<HTMLElement>('.world')!
  const source = panel.querySelector('a')!
  const gradient = panel.querySelector<HTMLElement>('.gradient')!
  gradient.style.background = `linear-gradient(to right in oklab, ${STOPS.join(',')})`
  panel.querySelector<HTMLElement>('.chip')!.style.background = NO_DATA_COLOR

  let current: MetricMeta | undefined
  let updateRows: ((year: number) => void) | undefined
  return ({ metric, year }: MetricView) => {
    const { meta, scale, worldChart } = metric
    if (current !== meta) {
      current = meta
      setTitle(meta)
      certainty.replaceChildren()
      for (const grade of HATCH_GRADES) {
        if (!metric.grades?.has(grade)) continue
        const item = document.createElement('span')
        const chip = document.createElement('span')
        chip.className = 'chip'
        chip.style.background = `${STOPS[3]} url(${hatch(grade).canvas.toDataURL()})`
        item.append(chip, GRADE_LABEL[grade])
        certainty.append(item)
      }
      panel.classList.toggle('discrete', !('ticks' in scale))
      swatches.classList.toggle('ranked', 'byYear' in scale)
      updateRows = 'byYear' in scale ? rankedLegend(swatches, scale.byYear) : undefined
      if ('swatches' in scale) {
        swatches.replaceChildren(...scale.swatches.map(({ label, color }) => {
          const item = document.createElement('span')
          const chip = document.createElement('span')
          chip.className = 'chip'
          chip.style.background = color
          item.append(chip, label)
          return item
        }))
      } else if ('ticks' in scale) {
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

    updateRows?.(year)
    const { label, value } = metric.world(year)
    world.textContent = label
    worldChart.mark(year, value)
  }
}
