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
  private values = new Map<string, Reading>()

  constructor(private countries: Countries) {}

  async show(meta: MetricMeta, year: number) {
    const request = ++this.request
    const [, metric] = await Promise.all([
      this.countries.setBorderYear(year), loadMetric(meta, this.countries.snapshots),
    ])
    if (request !== this.request) return

    this.current = { metric, year }
    this.values.clear()
    for (const { properties } of this.countries.features) {
      const { id } = properties
      const result = metric.read(properties, year)
      if (result) this.values.set(id, result)
      this.countries.setColor(id, result?.color ?? null)
    }
    return this.current
  }

  valueFor(featureId: string): Reading | null {
    return this.values.get(featureId) ?? null
  }
}
