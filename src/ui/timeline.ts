import { MIN_YEAR, TIMELINE_SCALE } from '../config'
import { timelineScale, type TimelineScale } from '../scale'
import { saveSpeed, speeds, type Selection } from '../state'

function drawTicks(track: HTMLElement, width: number, scale: TimelineScale) {
  const { max } = scale
  track.replaceChildren()
  if (!width || max <= MIN_YEAR) return
  const labelWidth = 35
  // [major, minor] spacing in years. Reserve labels for segment boundaries first.
  const intervals = [[20, 10], [25, 5], [50, 25], [100, 50], [250, 50], [500, 100]]
  const breaks = TIMELINE_SCALE.map(([year]) => year).filter(year => year > MIN_YEAR && year < max)
  let from = MIN_YEAR
  let lastLabel = -Infinity
  for (const to of [...breaks, max]) {
    const pixelsPerYear = width * (scale.position(to) - scale.position(from)) / (to - from)
    const [major, minor] = intervals.find(([n]) => n * pixelsPerYear >= labelWidth) ?? [1000, 100]
    const last = to === max ? max : to - 1
    for (let year = from; year <= last; year += minor) {
      const tick = document.createElement('span')
      tick.style.left = scale.percent(year)
      const x = width * scale.position(year)
      const nearBreak = year !== from && to !== max && (to - year) * pixelsPerYear < labelWidth
      if ((year - from) % major === 0 && !nearBreak && x - lastLabel >= labelWidth) {
        tick.textContent = String(year)
        lastLabel = x
      }
      track.append(tick)
    }
    from = to
  }
}

export function createTimeline(
  { year, max, playback }: Selection,
  onChange: (year: number) => void,
  onPlayback: () => void,
) {
  const panel = document.querySelector<HTMLElement>('#timeline')!
  const readout = panel.querySelector<HTMLInputElement>('input.year')!
  const button = panel.querySelector<HTMLButtonElement>('.playback')!
  const speed = panel.querySelector<HTMLButtonElement>('.speed')!
  const loop = panel.querySelector<HTMLButtonElement>('.loop')!
  const bounds = panel.querySelector<HTMLElement>('.bounds')!
  const scrubber = panel.querySelector<HTMLElement>('.scrubber')!
  const slider = panel.querySelector<HTMLInputElement>('input[type=range]')!
  slider.min = String(MIN_YEAR)
  slider.max = String(max)
  const ticks = panel.querySelector<HTMLElement>('.ticks')!
  let scale = timelineScale(max)
  new ResizeObserver(([entry]) => drawTicks(ticks, entry.contentRect.width, scale)).observe(ticks)

  let timer: number | undefined
  let dragging = false
  function pause() {
    window.clearInterval(timer)
    timer = undefined
    button.classList.remove('playing')
    button.setAttribute('aria-label', 'Play')
    button.title = 'Play (Space)'
  }

  function render() {
    slider.value = String(year)
    if (document.activeElement !== readout) {
      readout.value = dragging ? `${playback.start}–${playback.end}` : String(year)
      readout.style.width = `${readout.value.length + 0.6}ch`
    }
    scrubber.style.setProperty('--progress', scale.percent(year))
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

  function keyboardYear(event: KeyboardEvent, current: number) {
    const step = event.shiftKey ? 10 : 1
    switch (event.key) {
      case 'ArrowLeft': case 'ArrowDown': return current - step
      case 'ArrowRight': case 'ArrowUp': return current + step
      case 'PageDown': return current - 10
      case 'PageUp': return current + 10
      case 'Home': return MIN_YEAR
      case 'End': return max
    }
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
      const initial = scale.position(playback[edge])
      const width = bounds.getBoundingClientRect().width
      handle.onpointermove = e => {
        if (e.pointerId === event.pointerId) move(scale.yearAt(initial + (e.clientX - event.clientX) / width))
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
      const next = keyboardYear(event, playback[edge])
      if (next === undefined) return
      move(next)
      event.preventDefault()
    })
    return () => {
      bounds.style.setProperty(`--${edge}`, scale.percent(playback[edge]))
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
  for (const step of panel.querySelectorAll<HTMLButtonElement>('.step')) {
    step.addEventListener('click', () => change(year + Number(step.dataset.step)))
  }
  readout.addEventListener('focus', () => {
    readout.style.width = '5.6ch'
    readout.select()
  })
  // Commit the typed year on Enter or blur. Anything that isn't a year keeps the current one.
  let cancelled = false
  readout.addEventListener('blur', () => {
    const typed = Number(readout.value.trim())
    if (!cancelled && readout.value.trim() && Number.isInteger(typed)) change(typed)
    cancelled = false
    render()
  })
  readout.addEventListener('keydown', event => {
    if (event.key === 'Enter') {
      readout.blur()
    } else if (event.key === 'Escape') {
      cancelled = true
      readout.blur()
    } else if (event.key === 'ArrowUp' || event.key === 'ArrowDown') {
      change(year + (event.key === 'ArrowUp' ? 1 : -1) * (event.shiftKey ? 10 : 1))
      readout.value = String(year)
      readout.select()
    } else return
    event.preventDefault()
  })
  speed.addEventListener('click', () => changeSpeed(1, true))
  loop.addEventListener('click', () => updateLoop(!playback.loop))
  slider.addEventListener('input', () => change(slider.valueAsNumber))
  // Keep the native range in calendar years for keyboards, assistive technology and scripts.
  scrubber.addEventListener('pointerdown', event => {
    if (event.target !== scrubber || !event.isPrimary || event.button !== 0 || dragging) return
    event.preventDefault()
    slider.focus({ preventScroll: true })
    scrubber.setPointerCapture(event.pointerId)
    const { left, width } = ticks.getBoundingClientRect()
    const scrub = (e: PointerEvent) => {
      if (e.pointerId === event.pointerId) change(scale.yearAt((e.clientX - left) / width))
    }
    scrub(event)
    scrubber.onpointermove = scrub
    scrubber.onlostpointercapture = () => { scrubber.onpointermove = null }
  })
  // Capture shortcuts before MapLibre's canvas handles arrow keys for panning.
  window.addEventListener('keydown', event => {
    if (event.ctrlKey || event.metaKey || event.altKey) return
    const target = event.target
    if (target instanceof HTMLElement && (target.isContentEditable || target.closest('#metric-options') ||
      (event.key === ' ' && target.matches('#metric-title, #legend-toggle')) ||
      target.matches('textarea, select, input:not([type=range])'))) return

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
      case ' ':
        if (!event.repeat) togglePlayback()
        break
      default: {
        if (target instanceof Node && bounds.contains(target)) return
        const next = keyboardYear(event, year)
        if (next === undefined) return
        change(next)
      }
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
      scale = timelineScale(max)
      drawTicks(ticks, ticks.clientWidth, scale)
      year = Math.min(year, max)
      if (year === max && !playback.loop) pause()
      renderLoop()
      render()
    }
    return year
  }
}
