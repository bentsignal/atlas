export const MIN_YEAR = 1000
export const MAX_YEAR = new Date().getFullYear()
// Increasing [year, track position] pairs, clipped to MIN_YEAR and the metric's last year.
export const TIMELINE_SCALE: [number, number][] = [
  [1000, 0],
  [1500, 0.1],
  [1800, 0.25],
  [1900, 0.45],
  [MAX_YEAR, 1],
]
export const DATA_BASE = import.meta.env.BASE_URL + 'data/'

export const NO_DATA_COLOR = '#565b63'
export const OCEAN_COLOR = '#102337'
export const LAND_COLOR = '#354251'
export const BACKGROUND_COLOR = '#070d16'
