import type { FeatureCollection, MultiPolygon, Polygon } from 'geojson'

export interface BorderSnapshot {
  id: string
  from: number
  to: number
  file: string
}

export interface BorderFeatureProps {
  id: string
  entity?: string
  name: string
  names?: [number, string][]
  from?: number
  to?: number
  entityFrom?: number
  entityTo?: number
  members: { iso3: string; w: number }[]
  labelLon: number
  labelLat: number
  areaKm2: number
  status?: string
}

export type BorderCollection = FeatureCollection<Polygon | MultiPolygon, BorderFeatureProps>

interface MetricBase {
  id: string
  title: string
  description: string
  source: { name: string; url: string; license: string; citation: string }
  startYear: number
  endYear: number
  file: string
}

export interface NumericMeta extends MetricBase {
  kind: 'numeric'
  unit: string
  decimals: number
  higherIsBetter: boolean
  domain: [number, number]
  scale: 'linear' | 'log'
  tolerance: number
}

export interface ConflictMeta extends MetricBase {
  kind: 'conflict'
}

export type MetricMeta = NumericMeta | ConflictMeta

export interface MetricFile {
  id: string
  startYear: number
  endYear: number
  world: (number | null)[]
  values: Record<string, (number | null)[]>
}

export interface ConflictFile {
  startYear: number
  endYear: number
  conflicts: {
    name: string
    type: 'interstate' | 'civil' | 'internationalized-civil' | 'extrastate'
    from: number
    to: number
    source: 'cow' | 'ucdp'
  }[]
  years: Record<number, Record<string, [index: number, level: 1 | 2][]>>
  gwByIso3: Record<string, number>
}
