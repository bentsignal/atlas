import { MIN_YEAR } from '../config'
import { saveSpeed, speeds, type Selection } from '../state'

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

export function createTimeline(
  { year, max, playback }: Selection,
  onChange: (year: number) => void,
  onPlayback: () => void,
) {
  const panel = document.querySelector<HTMLElement>('#timeline')!
  const readout = panel.querySelector<HTMLElement>('.year')!
  const button = panel.querySelector<HTMLButtonElement>('.playback')!
  const speed = panel.querySelector<HTMLButtonElement>('.speed')!
  const loop = panel.querySelector<HTMLButtonElement>('.loop')!
  const bounds = panel.querySelector<HTMLElement>('.bounds')!
  const scrubber = panel.querySelector<HTMLElement>('.scrubber')!
  const slider = panel.querySelector('input')!
  slider.min = String(MIN_YEAR)
  slider.max = String(max)
  const ticks = panel.querySelector<HTMLElement>('.ticks')!
  let observer = addTicks(ticks, max)

  let timer: number | undefined
  let dragging = false
  function pause() {
    window.clearInterval(timer)
    timer = undefined
    button.classList.remove('playing')
    button.setAttribute('aria-label', 'Play')
    button.title = 'Play (Space)'
  }

  function position(value: number) {
    return `${100 * (value - MIN_YEAR) / Math.max(1, max - MIN_YEAR)}%`
  }

  function render() {
    slider.value = String(year)
    readout.textContent = dragging ? `${playback.start}–${playback.end}` : String(year)
    scrubber.style.setProperty('--progress', position(year))
  }

  function change(next: number) {
    next = Math.max(MIN_YEAR, Math.min(max, next))
    if (next === max && !playback.loop) pause()
    if (next === year) return
    year = next
    render()
    onChange(year)
  }

  function startTimer() {
    window.clearInterval(timer)
    timer = window.setInterval(() => {
      const { loop, start, end } = playback
      change(loop && (year < start || year >= end) ? start : year + 1)
    }, 150 / playback.speed)
  }

  function togglePlayback() {
    if (timer !== undefined) return pause()
    if (playback.loop) {
      if (year < playback.start || year > playback.end) change(playback.start)
    } else if (year === max) change(MIN_YEAR)
    startTimer()
    button.classList.add('playing')
    button.setAttribute('aria-label', 'Pause')
    button.title = 'Pause (Space)'
  }

  function renderSpeed() {
    speed.textContent = `${playback.speed}×`
    speed.setAttribute('aria-label', `Playback speed ${speed.textContent}`)
  }

  function changeSpeed(step: number, cycle = false) {
    const index = speeds.indexOf(playback.speed) + step
    const next = speeds[cycle ? index % speeds.length : index]
    if (next === undefined) return
    playback.speed = next
    if (timer !== undefined) startTimer()
    saveSpeed(next)
    renderSpeed()
    onPlayback()
  }

  function addHandle(edge: 'start' | 'end') {
    const handle = bounds.querySelector<HTMLElement>(`.${edge}`)!
    function move(value: number) {
      const min = edge === 'start' ? MIN_YEAR : playback.start
      const limit = edge === 'end' ? max : playback.end
      const next = Math.max(min, Math.min(limit, value))
      if (next === playback[edge]) return
      playback[edge] = next
      updateLoop(true)
    }

    handle.addEventListener('pointerdown', event => {
      if (!event.isPrimary || event.button !== 0 || dragging) return
      event.preventDefault()
      handle.setPointerCapture(event.pointerId)
      dragging = true
      readout.classList.add('range')
      render()
      // Keep the grab offset so a press anywhere in the hit area doesn't jump.
      const initial = playback[edge]
      const yearsPerPixel = (max - MIN_YEAR) / bounds.getBoundingClientRect().width
      handle.onpointermove = e => {
        if (e.pointerId === event.pointerId) move(initial + Math.round((e.clientX - event.clientX) * yearsPerPixel))
      }
      handle.onlostpointercapture = () => {
        handle.onpointermove = null
        dragging = false
        readout.classList.remove('range')
        render()
      }
    })
    handle.addEventListener('keydown', event => {
      if (event.ctrlKey || event.metaKey || event.altKey) return
      const step = event.shiftKey ? 10 : 1
      switch (event.key) {
        case 'ArrowLeft': case 'ArrowDown': move(playback[edge] - step); break
        case 'ArrowRight': case 'ArrowUp': move(playback[edge] + step); break
        case 'Home': move(MIN_YEAR); break
        case 'End': move(max); break
        default: return
      }
      event.preventDefault()
    })
    return () => {
      bounds.style.setProperty(`--${edge}`, position(playback[edge]))
      handle.setAttribute('aria-valuemin', String(edge === 'start' ? MIN_YEAR : playback.start))
      handle.setAttribute('aria-valuemax', String(edge === 'end' ? max : playback.end))
      handle.setAttribute('aria-valuenow', String(playback[edge]))
      handle.title = edge === 'start' ? `Loop start ${playback.start} ([)` : `Loop end ${playback.end} (])`
    }
  }

  const renderStart = addHandle('start')
  const renderEnd = addHandle('end')
  function renderLoop() {
    loop.setAttribute('aria-pressed', String(playback.loop))
    bounds.hidden = !playback.loop
    renderStart()
    renderEnd()
  }

  function updateLoop(enabled: boolean) {
    playback.loop = enabled
    if (!enabled && year === max) pause()
    renderLoop()
    if (dragging) render()
    onPlayback()
  }

  button.addEventListener('click', togglePlayback)
  speed.addEventListener('click', () => changeSpeed(1, true))
  loop.addEventListener('click', () => updateLoop(!playback.loop))
  slider.addEventListener('input', () => change(slider.valueAsNumber))
  // Capture shortcuts before MapLibre's canvas handles arrow keys for panning.
  window.addEventListener('keydown', event => {
    if (event.ctrlKey || event.metaKey || event.altKey) return
    const target = event.target
    if (target instanceof HTMLElement && (target.isContentEditable || target.closest('#metric-options') ||
      (event.key === ' ' && target.matches('#metric-title')) ||
      target.matches('textarea, select, input:not([type=range])'))) return

    const step = event.shiftKey ? 10 : 1
    if (target instanceof Node && bounds.contains(target) && /^(Arrow|Home|End)/.test(event.key)) return
    switch (event.key) {
      case 'l': case 'L':
        if (!event.repeat) updateLoop(!playback.loop)
        break
      case '[':
        playback.start = year
        playback.end = Math.max(year, playback.end)
        updateLoop(true)
        break
      case ']':
        playback.end = year
        playback.start = Math.min(year, playback.start)
        updateLoop(true)
        break
      case ',': changeSpeed(-1); break
      case '.': changeSpeed(1); break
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
  renderLoop()
  renderSpeed()
  panel.hidden = false

  return function setMax(next: number) {
    if (next !== max) {
      const fullRange = playback.start === MIN_YEAR && playback.end === max
      playback.end = fullRange ? next : Math.min(playback.end, next)
      playback.start = Math.min(playback.start, playback.end)
      max = next
      slider.max = String(max)
      observer?.disconnect()
      observer = addTicks(ticks, max)
      year = Math.min(year, max)
      if (year === max && !playback.loop) pause()
      renderLoop()
      render()
    }
    return year
  }
}
