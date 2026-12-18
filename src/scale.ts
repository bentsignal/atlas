import { MAX_YEAR, MIN_YEAR, TIMELINE_SCALE } from './config'

export function timelineMax(endYear: number) {
  return Math.min(MAX_YEAR, endYear)
}

// Interpolate in either direction along the same piecewise linear scale.
function interpolate(value: number, axis: 0 | 1) {
  let i = 1
  while (i < TIMELINE_SCALE.length - 1 && TIMELINE_SCALE[i][axis] < value) i++
  const a = TIMELINE_SCALE[i - 1]
  const b = TIMELINE_SCALE[i]
  const t = (value - a[axis]) / (b[axis] - a[axis])
  return a[1 - axis] + t * (b[1 - axis] - a[1 - axis])
}

export function timelineScale(endYear: number) {
  const max = timelineMax(endYear)
  const start = interpolate(MIN_YEAR, 0)
  const span = interpolate(max, 0) - start
  const position = (year: number) => span ? (interpolate(year, 0) - start) / span : 0
  const yearAt = (fraction: number) => Math.round(interpolate(start + fraction * span, 1))
  const percent = (year: number) => `${100 * position(year)}%`
  return { max, position, yearAt, percent }
}

export type TimelineScale = ReturnType<typeof timelineScale>
