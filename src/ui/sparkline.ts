import { MIN_YEAR } from '../config'
import type { NumericMeta } from '../data/types'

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
  values: (number | null)[], startYear: number, width: number, height: number, [low, high]: [number, number],
) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
  svg.setAttribute('viewBox', `0 0 ${width} ${height}`)
  svg.setAttribute('aria-hidden', 'true')
  svg.classList.add('sparkline')

  const observed = values.flatMap((value, i) => value === null ? [] : [{ i, value }])
  const x = (i: number) => 3 + (width - 6) * i / Math.max(1, values.length - 1)
  const y = (v: number) => {
    const t = Math.min(1, Math.max(0, (v - low) / (high - low)))
    return 3 + (height - 6) * (1 - t)
  }

  let line = ''
  let dots = ''
  observed.forEach(({ i, value }, k) => {
    const cx = x(i).toFixed(2)
    const cy = y(value).toFixed(2)
    const connected = k > 0 && i - observed[k - 1].i <= 5
    if (!connected && (!observed[k + 1] || observed[k + 1].i - i > 5)) {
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

  function mark(year: number, world?: number) {
    const i = year - startYear
    const value = values[i]
    cursor.setAttribute('d', i >= 0 && i < values.length ? `M${x(i)} 0V${height}` : '')
    reference.setAttribute('d', world === undefined ? '' : `M0 ${y(world)}H${width}`)
    // A borrowed observation must never look like a real point at the selected year.
    marker.setAttribute('visibility', value == null ? 'hidden' : 'visible')
    if (value != null) {
      marker.setAttribute('cx', String(x(i)))
      marker.setAttribute('cy', String(y(value)))
    }
  }

  return { svg, mark }
}

export function barcode(colors: string[]) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
  svg.setAttribute('viewBox', `0 0 ${colors.length} 14`)
  svg.setAttribute('aria-hidden', 'true')
  svg.classList.add('barcode')
  svg.innerHTML = colors.map((color, i) =>
    `<rect x="${i}" y="2" width="1" height="10" fill="${color}"/>`).join('') +
    '<path class="cursor" stroke="currentColor" stroke-width="1"/>'
  const cursor = svg.querySelector('.cursor')!
  function mark(year: number) {
    cursor.setAttribute('d', `M${year - MIN_YEAR + 0.5} 0V14`)
  }
  return { svg, mark }
}
