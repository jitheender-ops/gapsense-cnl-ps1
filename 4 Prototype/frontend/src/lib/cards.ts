import { humanize } from './format'
import type { Card } from './types'

export const ENGINE_LABEL: Record<string, string> = {
  cross_sell: 'Cross-sell',
  solution_gap: 'Solution gap',
  renewal: 'Renewal',
}

const VERB: Record<string, string> = { cross_sell: 'Offer', solution_gap: 'Add', renewal: 'Renew' }

/** "Add Honeywell structured cabling" — the action line of the slide-8 card. */
export function actionTitle(c: Card): string {
  const what = c.product_name ?? humanize(c.category)
  const brand = c.brand && !what.toLowerCase().includes(c.brand.toLowerCase()) ? `${c.brand} ` : ''
  const qty = c.qty > 1 ? ` × ${c.qty}` : ''
  return `${VERB[c.engine] ?? 'Offer'} ${brand}${what}${qty}`
}

export const contextTitle = (c: Card) => (c.project_name ? `${c.party_name} · ${c.project_name}` : c.party_name)
