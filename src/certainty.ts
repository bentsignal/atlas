export const HATCH_GRADES = [2, 1] as const
export const GRADE_LABEL = { 2: 'Estimate', 1: 'Uncertain' } as const

// Tile the same stroke on the map and in the legend, including both corner joins.
export function hatch(grade: 1 | 2) {
  const size = grade === 2 ? 12 : 6
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = size
  const ctx = canvas.getContext('2d')!
  ctx.strokeStyle = 'rgba(0, 0, 0, 0.42)'
  for (const x of [0, size, 2 * size]) {
    ctx.moveTo(x + 1, -1)
    ctx.lineTo(x - size - 1, size + 1)
  }
  ctx.stroke()
  return ctx
}
