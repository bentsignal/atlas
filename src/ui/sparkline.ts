import { MIN_YEAR } from '../config'
import type { NumericMeta } from '../data/types'
import type { TimelineScale } from '../scale'

export function formatUnit(meta: NumericMeta, number: string) {
  if (!meta.unit) return number
  return meta.unit === '%' ? `${number}%` : `${number} ${meta.unit}`
}

export function formatValue(meta: NumericMeta, value: number) {
  return formatUnit(meta, value.toLocaleString('en-US', {
    minimumFractionDigits: meta.decimals, maximumFractionDigits: meta.decimals,
  }))
}

// The line and dots are built once from observations. Scrubbing only moves the guides.
// The y range is the metric's fixed color domain, so every sparkline shares one scale and
// a dip only looks big when it is big.
export function sparkline(
  scale: TimelineScale, values: (number | null)[], startYear: number,
  width: number, height: number, [low, high]: [number, number],
) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
  svg.setAttribute('viewBox', `0 0 ${width} ${height}`)
  svg.setAttribute('aria-hidden', 'true')
  svg.classList.add('sparkline')

  const observed = values.flatMap((value, i) => {
    const year = startYear + i
    return value === null || year < MIN_YEAR || year > scale.max ? [] : [{ year, value }]
  })
  const x = (year: number) => width * scale.position(year)
  const y = (v: number) => {
    const t = Math.min(1, Math.max(0, (v - low) / (high - low)))
    return 3 + (height - 6) * (1 - t)
  }

  let line = ''
  let dots = ''
  observed.forEach(({ year, value }, k) => {
    const cx = x(year).toFixed(2)
    const cy = y(value).toFixed(2)
    const connected = k > 0 && year - observed[k - 1].year <= 5
    if (!connected && (!observed[k + 1] || observed[k + 1].year - year > 5)) {
      dots += `<circle cx="${cx}" cy="${cy}" r="1.6"/>`
    } else {
      line += `${connected ? 'L' : 'M'}${cx} ${cy}`
    }
  })
  svg.innerHTML = `
    <path class="reference" opacity=".25" stroke="currentColor"/>
    <path class="cursor" opacity=".55" stroke="currentColor"/>
    <path d="${line}" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/>
    ${dots}
    <circle class="marker" r="2.8"/>`
  const cursor = svg.querySelector('.cursor')!
  const reference = svg.querySelector('.reference')!
  const marker = svg.querySelector('.marker')!
  const left = x(Math.max(MIN_YEAR, startYear))

  function mark(year: number, world?: number) {
    const i = year - startYear
    const value = values[i]
    const cx = x(year)
    cursor.setAttribute('d', i >= 0 && i < values.length ? `M${cx} 0V${height}` : '')
    reference.setAttribute('d', world === undefined ? '' : `M${left} ${y(world)}H${width}`)
    // A borrowed observation must never look like a real point at the selected year.
    marker.setAttribute('visibility', value == null ? 'hidden' : 'visible')
    if (value != null) {
      marker.setAttribute('cx', String(cx))
      marker.setAttribute('cy', String(y(value)))
    }
  }

  return { svg, mark }
}

export function barcode(scale: TimelineScale, colors: string[]) {
  const width = 190
  const x = (year: number) => width * scale.position(year)
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
  svg.setAttribute('viewBox', `0 0 ${width} 14`)
  svg.setAttribute('aria-hidden', 'true')
  svg.classList.add('barcode')

  // One rect per color run. Half-year boundaries match the slider's rounding.
  let bars = ''
  let left = 0
  for (let year = MIN_YEAR; year <= scale.max; year++) {
    const i = year - MIN_YEAR
    if (year < scale.max && colors[i] === colors[i + 1]) continue
    const right = year === scale.max ? width : x(year + 0.5)
    bars += `<rect x="${left}" y="2" width="${right - left}" height="10" fill="${colors[i]}"/>`
    left = right
  }
  svg.innerHTML = bars + '<path class="cursor" stroke="currentColor" stroke-width="1"/>'
  const cursor = svg.querySelector('.cursor')!
  function mark(year: number) {
    cursor.setAttribute('d', `M${x(year)} 0V14`)
  }
  return { svg, mark }
}
