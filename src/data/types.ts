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
  defaultYear?: number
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

export interface SovereigntyMeta extends MetricBase {
  kind: 'sovereignty'
}

export type MetricMeta = NumericMeta | ConflictMeta | SovereigntyMeta

export interface SovereigntyFile {
  startYear: number
  endYear: number
  /** First year with enough dependency review to report the foreign-control share. */
  foreignFrom?: number
  landKm2?: number
  states: Record<string, {
    name: string
    color: string
    flags: [year: number, path: string | null][]
  }>
  owners: Record<string, [from: number, to: number, controller: string | null][]>
}

export type Grade = 1 | 2 | 3

export interface MetricFile {
  id: string
  startYear: number
  endYear: number
  world: (number | null)[]
  values: Record<string, (number | null)[]>
  estimated?: Record<string, number[]>
  uncertain?: Record<string, number[]>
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
  years: Record<number, Record<string, [index: number, level: 1 | 2, grade?: Grade][]>>
  gwByIso3: Record<string, number>
  gwByHb: Record<string, number>
}
