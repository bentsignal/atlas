import { colorFor } from '../color'
import { loadMetric, polygonValue, type PolygonValue } from '../data/metrics'
import type { MetricFile, MetricMeta } from '../data/types'
import type { Countries } from './countries'

export interface MetricView {
  meta: MetricMeta
  file: MetricFile
  year: number
}

export class Choropleth {
  current: MetricView | null = null
  private request = 0
  private values = new Map<string, PolygonValue>()

  constructor(private countries: Countries) {}

  async show(meta: MetricMeta, year: number) {
    const request = ++this.request
    const [, file] = await Promise.all([this.countries.setBorderYear(year), loadMetric(meta)])
    if (request !== this.request) return

    this.current = { meta, file, year }
    this.values.clear()
    for (const { properties: { id, members } } of this.countries.features) {
      const result = polygonValue(meta, file, members, year)
      if (result) this.values.set(id, result)
      this.countries.setColor(id, result ? colorFor(meta, result.value) : null)
    }
    return this.current
  }

  valueFor(featureId: string): PolygonValue | null {
    return this.values.get(featureId) ?? null
  }
}
