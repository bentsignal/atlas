import type { NumericMeta } from './data/types'

// Worst to best, evenly spaced in the normalized metric domain.
export const STOPS = [
  '#a50f15', '#d6452a', '#f08c4a', '#f3cf72', '#9fcf8f', '#3fae9f', '#2b7bb9',
] as const

export const CONFLICT_COLORS = [STOPS[STOPS.length - 1], STOPS[2], STOPS[0]] as const

function linear(byte: number) {
  const c = byte / 255
  return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4
}

function hexChannel(c: number) {
  const srgb = c <= 0.0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - 0.055
  return Math.round(255 * Math.max(0, Math.min(1, srgb))).toString(16).padStart(2, '0')
}

// Linear sRGB to OKLab via the cube roots of the LMS cone responses.
function toLab(hex: string) {
  const rgb = parseInt(hex.slice(1), 16)
  const r = linear(rgb >> 16)
  const g = linear((rgb >> 8) & 255)
  const b = linear(rgb & 255)
  const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
  const m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
  const s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
  return [
    0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
    1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
    0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s,
  ]
}

function fromLab([lightness, a, b]: number[]) {
  const l = (lightness + 0.3963377774 * a + 0.2158037573 * b) ** 3
  const m = (lightness - 0.1055613458 * a - 0.0638541728 * b) ** 3
  const s = (lightness - 0.0894841775 * a - 1.2914855480 * b) ** 3
  const r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
  const g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
  const blue = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
  return '#' + hexChannel(r) + hexChannel(g) + hexChannel(blue)
}

const labs = STOPS.map(toLab)

export function colorFor(meta: NumericMeta, value: number): string {
  const [min, max] = meta.domain
  const clamped = Math.max(min, Math.min(max, value))
  const t = meta.scale === 'log'
    ? Math.log(clamped / min) / Math.log(max / min)
    : (clamped - min) / (max - min)
  const position = (meta.higherIsBetter ? t : 1 - t) * (labs.length - 1)
  const i = Math.min(Math.floor(position), labs.length - 2)
  return fromLab(labs[i].map((v, channel) => v + (labs[i + 1][channel] - v) * (position - i)))
}
