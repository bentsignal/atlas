import type { MetricMeta } from '../data/types'
import { loadMetric, type Metric, type Reading } from '../metric'
import type { Countries } from './countries'

export interface MetricView {
  metric: Metric
  year: number
}

export class Choropleth {
  current: MetricView | null = null
  private request = 0
  private frame = 0
  private values = new Map<string, Reading>()

  constructor(private countries: Countries) {}

  async show(meta: MetricMeta, year: number, onApply: (view: MetricView) => void) {
    const request = ++this.request
    cancelAnimationFrame(this.frame)
    const borders = this.countries.prepareYear(year)
    const metric = this.current?.metric.meta === meta
      ? this.current.metric
      : await loadMetric(meta, this.countries.snapshots)
    if (borders) await borders
    if (request !== this.request) return

    this.frame = requestAnimationFrame(() => {
      this.countries.setBorderYear(year)
      this.values.clear()
      for (const country of this.countries.features) {
        const { id } = country
        const result = metric.read(country, year)
        if (result) this.values.set(id, result)
        this.countries.setColor(id, result?.color ?? null, result?.grade ?? null)
      }
      this.current = { metric, year }
      onApply(this.current)
    })
  }

  valueFor(featureId: string): Reading | null {
    return this.values.get(featureId) ?? null
  }
}
