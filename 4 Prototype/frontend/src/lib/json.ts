import { formatInt, formatPct, humanize } from './format.ts'
import type { Json } from './types.ts'

// Helpers for the free-form /api/eval JSON.

export type Obj = { [k: string]: Json }
export const isObj = (v: Json | undefined): v is Obj => typeof v === 'object' && v !== null && !Array.isArray(v)
export const isRows = (v: Json | undefined): v is Obj[] => Array.isArray(v) && v.length > 0 && v.every(isObj)

const RATE = /(^p|prec|recall|rate|hit|share|lift|pct|ci|delta|uplift|coverage|improvement|accuracy|ndcg|map|excess)/i

/** Plain names for the recommender ids the evaluation scripts write. */
export const METHOD_LABEL: Record<string, string> = {
  popularity: 'Popularity',
  segment_popularity: 'Segment popularity',
  itemknn: 'Item-kNN',
  item_knn: 'Item-kNN',
  ease: 'EASE',
  itemknn_value_weighted: 'Item-kNN + value weight (shipped)',
}

const HEADER_LABEL: Record<string, string> = {
  p_at_10: 'P@10',
  ci_low: '95% CI low',
  ci_high: '95% CI high',
  captured_share: 'Captured share',
}

/** Column or field name as a reader sees it: P@10, 95% CI low, "Recall, Item-kNN" for recall_itemknn. */
export function headerLabel(key: string): string {
  if (HEADER_LABEL[key]) return HEADER_LABEL[key]
  const m = /^(recall|excess)_(.+)$/.exec(key)
  if (m && METHOD_LABEL[m[2]]) return `${humanize(m[1])}, ${METHOD_LABEL[m[2]]}`
  return humanize(key)
}

const METHOD_FIELD = /^(method|config|model)$/i

export function formatCell(key: string, v: Json): string {
  if (v === null) return '–'
  if (typeof v === 'string' && METHOD_FIELD.test(key) && METHOD_LABEL[v]) return METHOD_LABEL[v]
  if (typeof v === 'boolean') return v ? 'Yes' : 'No'
  if (typeof v === 'number') {
    if (RATE.test(key) && Math.abs(v) <= 50 && (!Number.isInteger(v) || v === 0 || v === 1)) return formatPct(v, 2) // fractions (1.0 = 100%); a 50× lift is not plausible
    if (Number.isInteger(v)) return formatInt(v)
    return String(Number(v.toFixed(4)))
  }
  if (Array.isArray(v)) {
    if (v.length === 2 && v.every((x) => typeof x === 'number')) return `${formatCell(key, v[0])} to ${formatCell(key, v[1])}`
    return v.map((x) => formatCell(key, x)).join(', ')
  }
  if (isObj(v)) return JSON.stringify(v)
  return /^[a-z0-9]+(_[a-z0-9]+)+$/.test(v) ? humanize(v) : v // snake_case ids (item_knn) read as words
}

/** Finds the first array of row objects anywhere in the tree whose rows satisfy `test`. */
export function findRows(data: Json, test: (row: Obj) => boolean): { key: string; rows: Obj[] } | null {
  const walk = (v: Json, key: string): { key: string; rows: Obj[] } | null => {
    if (isRows(v) && v.some(test)) return { key, rows: v }
    if (isObj(v)) {
      for (const [k, child] of Object.entries(v)) {
        const hit = walk(child, k)
        if (hit) return hit
      }
    }
    return null
  }
  return walk(data, '')
}

/** First key in a row matching re. */
export const keyLike = (row: Obj, re: RegExp) => Object.keys(row).find((k) => re.test(k))
