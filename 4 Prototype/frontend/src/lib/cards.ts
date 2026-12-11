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
  // A solution gap can bundle several lines ("Honeywell cabling ×6 + CNL service AMC ×7"); say all of them.
  // A capped card keeps the product line, because its quantity was cut and the bundle text shows the old one.
  const lines = c.facts?.lines
  if (c.engine === 'solution_gap' && typeof lines === 'string' && lines.trim() && c.facts.capped_from_qty == null) return `Add ${lines.trim()}`
  const what = c.product_name ?? humanize(c.category)
  const brand = c.brand && !what.toLowerCase().includes(c.brand.toLowerCase()) ? `${c.brand} ` : ''
  const qty = c.qty > 1 ? ` × ${c.qty}` : ''
  return `${VERB[c.engine] ?? 'Offer'} ${brand}${what}${qty}`
}

export const contextTitle = (c: Card) => (c.project_name ? `${c.party_name} · ${c.project_name}` : c.party_name)

/** Chip text where the code name misleads: a capped card is not held, its quantity was cut. */
export const FLAG_LABEL: Record<string, string> = { exposure_capped: 'Qty cut to credit limit' }

/** Plain-words explanation for a guardrail chip, shown on hover or focus. */
export function flagHint(flag: string, card: Pick<Card, 'facts'>): string | null {
  switch (flag) {
    case 'exposure_capped': {
      const from = Number(card.facts?.capped_from_qty)
      return Number.isFinite(from) && from > 0
        ? `Quantity cut from ${from} to fit the account's credit limit`
        : "Quantity cut to fit the account's credit limit"
    }
    case 'ageing_stock':
      return 'This stock has sat in the warehouse; selling it frees cash'
    case 'awaiting_inbound':
      return 'Not enough on hand; more arrives with the next shipment'
    default:
      return null
  }
}

/** Exploration cards end with a bracketed tag ("[exploration slot]", "[अन्वेषण स्लॉट]"); the badge already says it. */
export const stripExplorationTag = (text: string) => text.replace(/\s*\[[^[\]]*\]\s*$/u, '')
