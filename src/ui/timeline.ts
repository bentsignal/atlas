import { MIN_YEAR } from '../config'

function addTicks(track: HTMLElement, max: number) {
  track.replaceChildren()
  const span = max - MIN_YEAR
  if (!span) return
  const labels = new Map<number, HTMLElement>()
  for (let year = Math.ceil(MIN_YEAR / 10) * 10; year <= max; year += 10) {
    const tick = document.createElement('span')
    tick.style.left = `${100 * (year - MIN_YEAR) / span}%`
    track.append(tick)
    if (year % 20 === 0) labels.set(year, tick)
  }

  const observer = new ResizeObserver(([entry]) => {
    const spacing = entry.contentRect.width * 20 / span
    const interval = 20 * Math.max(1, Math.ceil(44 / spacing))
    const first = Math.ceil(MIN_YEAR / 20) * 20
    for (const [year, tick] of labels) {
      tick.textContent = (year - first) % interval === 0 ? String(year) : ''
    }
  })
  observer.observe(track)
  return observer
}

export function createTimeline(year: number, max: number, onChange: (year: number) => void) {
  const panel = document.querySelector<HTMLElement>('#timeline')!
  const readout = panel.querySelector<HTMLElement>('.year')!
  const button = panel.querySelector('button')!
  const slider = panel.querySelector('input')!
  slider.min = String(MIN_YEAR)
  slider.max = String(max)
  const ticks = panel.querySelector<HTMLElement>('.ticks')!
  let observer = addTicks(ticks, max)

  let timer: number | undefined
  function pause() {
    window.clearInterval(timer)
    timer = undefined
    button.classList.remove('playing')
    button.setAttribute('aria-label', 'Play')
  }

  function render() {
    slider.value = String(year)
    readout.textContent = String(year)
    const fraction = (year - MIN_YEAR) / Math.max(1, max - MIN_YEAR)
    slider.style.setProperty('--progress', `${100 * fraction}%`)
  }

  function change(next: number) {
    next = Math.max(MIN_YEAR, Math.min(max, next))
    if (next === max) pause()
    if (next === year) return
    year = next
    render()
    onChange(year)
  }

  function togglePlayback() {
    if (timer !== undefined) return pause()
    if (year === max) change(MIN_YEAR)
    timer = window.setInterval(() => change(year + 1), 150)
    button.classList.add('playing')
    button.setAttribute('aria-label', 'Pause')
  }

  button.addEventListener('click', togglePlayback)
  slider.addEventListener('input', () => change(slider.valueAsNumber))
  // Capture shortcuts before MapLibre's canvas handles arrow keys for panning.
  window.addEventListener('keydown', event => {
    if (event.ctrlKey || event.metaKey || event.altKey) return
    const target = event.target
    if (target instanceof HTMLElement && (target.isContentEditable || target.closest('#metric-options') ||
      (event.key === ' ' && target.matches('#metric-title')) ||
      target.matches('textarea, select, input:not([type=range])'))) return

    const step = event.shiftKey ? 10 : 1
    switch (event.key) {
      case 'ArrowLeft': change(year - step); break
      case 'ArrowRight': change(year + step); break
      case 'Home': change(MIN_YEAR); break
      case 'End': change(max); break
      case ' ':
        if (!event.repeat) togglePlayback()
        break
      default: return
    }
    event.preventDefault()
    event.stopPropagation()
  }, { capture: true })

  render()
  panel.hidden = false

  return function setMax(next: number) {
    if (next !== max) {
      max = next
      slider.max = String(max)
      observer?.disconnect()
      observer = addTicks(ticks, max)
      year = Math.min(year, max)
      if (year === max) pause()
      render()
    }
    return year
  }
}
