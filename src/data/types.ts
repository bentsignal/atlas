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

export interface MetricMeta {
  id: string
  title: string
  unit: string
  decimals: number
  higherIsBetter: boolean
  domain: [number, number]
  scale: 'linear' | 'log'
  tolerance: number
  description: string
  source: { name: string; url: string; license: string; citation: string }
  startYear: number
  endYear: number
  file: string
}

export interface MetricFile {
  id: string
  startYear: number
  endYear: number
  world: (number | null)[]
  values: Record<string, (number | null)[]>
}
