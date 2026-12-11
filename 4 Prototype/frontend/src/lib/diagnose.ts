// "What is the customer facing?": sort a seller's plain-words note into one kind of gap, then look through the
// account's own data (sites, subscriptions, division records, credit, open cards) for the gaps of that kind,
// each with a time to close. Runs on the Account 360 the screen already loaded; nothing leaves the laptop.
import type { Account360, Card } from './types.ts'

export type GapKind = 'site' | 'expansion' | 'renewal' | 'records' | 'payment'

export const KINDS: Record<GapKind, { label: string; means: string; words: string[] }> = {
  site: {
    label: 'Site not complete',
    means: 'A site is missing parts it needs to work: cabling, recording, power backup, AMC or monitoring.',
    words: [
      'camera', 'cctv', 'record', 'footage', 'nvr', 'dvr', 'blind spot', 'not working', 'stopped', 'down', 'outage',
      'power cut', 'backup', 'ups', 'cable', 'cabling', 'wiring', 'signal', 'maintenance', 'amc', 'monitor', 'theft',
      'break-in', 'chori', 'kharab', 'band ho', 'install', 'site', 'floor',
    ],
  },
  expansion: {
    label: 'Growing, needs more',
    means: 'The customer is adding people, branches or workloads and does not yet buy what similar accounts buy.',
    words: [
      'new branch', 'new office', 'expand', 'expansion', 'more staff', 'hiring', 'new floor', 'growing', 'grow',
      'laptop', 'pc', 'computer', 'workstation', 'server', 'storage', 'upgrade', 'need more', 'naya', 'scale', 'slow',
    ],
  },
  renewal: {
    label: 'Renewal due',
    means: 'A licence, warranty, AMC or subscription is about to run out or already has.',
    words: [
      'expire', 'expiry', 'expiring', 'renew', 'licence', 'license', 'antivirus', 'kaspersky', 'subscription',
      'warranty', 'lapse', 'runs out', 'run out', 'khatam',
    ],
  },
  records: {
    label: 'Records do not match',
    means: 'The same company appears differently across divisions, so invoices, GST or history do not line up.',
    words: [
      'invoice', 'billing', 'bill', 'gst', 'gstin', 'pan', 'duplicate', 'mismatch', 'wrong name', 'records',
      'statement', 'ledger', 'two accounts', 'different name', 'division',
    ],
  },
  payment: {
    label: 'Payment or credit blocked',
    means: 'Orders are held because of overdue payments, a used-up credit limit or a Finance hold.',
    words: ['credit', 'payment', 'overdue', 'outstanding', 'limit', 'dues', 'blocked', 'on hold', 'hold', 'paisa'],
  },
}

export type Step = { what: string; days: number }
export type Gap = {
  title: string
  detail: string
  gp?: number // gross profit on the open card(s), rupees
  /** Time to close, in business days; steps add up to it. Minutes when under a day. */
  estimate: { label: string; steps: Step[]; deadline?: string }
}
export type Finding = { kind: GapKind; gaps: Gap[]; checked: string[] }

const SERVICES = new Set(['amc', 'monitoring'])

const label = (slot: string) => (slot === 'amc' ? 'AMC' : slot === 'ups' ? 'UPS' : slot === 'nvr' ? 'NVR' : slot.replace(/_/g, ' '))
const list = (xs: string[]) => (xs.length < 2 ? xs.join('') : `${xs.slice(0, -1).join(', ')} and ${xs[xs.length - 1]}`)

function days(steps: Step[]): string {
  const total = steps.reduce((s, x) => s + x.days, 0)
  if (total < 1) return `About ${Math.round(total * 8 * 60)} minutes`
  return `About ${total} business day${total === 1 ? '' : 's'}`
}

/** Words in the note, scored per kind. Kinds with no hit are left out; best first. */
export function classify(text: string): { kind: GapKind; matched: string[] }[] {
  const t = text.toLowerCase()
  // whole words, with plural and tense endings: "pan" must not fire on "company", "record" does on "recording"
  const hit = (w: string) => new RegExp(`\\b${w.replace(/[-]/g, '\\$&')}(?:s|es|d|ed|ing)?\\b`).test(t)
  return (Object.keys(KINDS) as GapKind[])
    .map((kind) => ({ kind, matched: KINDS[kind].words.filter(hit) }))
    .filter((k) => k.matched.length)
    .sort((a, b) => b.matched.length - a.matched.length)
}

const gpOf = (cards: Card[]) => cards.reduce((s, c) => s + c.est_gp, 0)

const CONTACT_QUOTE: Step[] = [
  { what: 'Contact and accept', days: 1 },
  { what: 'Quote', days: 1 },
]
const SALE_STEPS: Step[] = [...CONTACT_QUOTE, { what: 'Delivery from CNL stock', days: 2 }]
const RENEWAL_STEPS: Step[] = [
  { what: 'Renewal quote', days: 0.5 },
  { what: 'Order and new licence key', days: 0.5 },
]

/** Steps to fill a site's missing slots; cabling takes `cablingDays` to lay, other hardware a day. */
function siteSteps(missing: string[], cablingDays: number, where = ''): Step[] {
  const hardware = missing.filter((s) => !SERVICES.has(s))
  const services = missing.filter((s) => SERVICES.has(s))
  return [
    ...CONTACT_QUOTE,
    ...(hardware.length
      ? [
          { what: 'Delivery from CNL stock', days: 2 },
          { what: `Install ${list(hardware.map(label))}${where}`, days: hardware.includes('cabling') ? cablingDays : 1 },
        ]
      : []),
    ...(services.length ? [{ what: `Start ${list(services.map(label))}`, days: hardware.length ? 0 : 1 }] : []),
  ]
}

const KIND_OF_ENGINE: Record<Card['engine'], GapKind> = { solution_gap: 'site', cross_sell: 'expansion', renewal: 'renewal' }

/** One Today card's kind of gap and time to close. Cards carry no floor count, so cabling is sized at
 *  about 15 cameras a day (a 40-camera, 3-floor site comes out the same as the floor rule). */
export function cardGap(c: Card): { kind: GapKind; estimate: Gap['estimate'] } {
  const kind = KIND_OF_ENGINE[c.engine]
  if (kind === 'site') {
    const missing = String(c.facts.slot ?? c.category).split(/\s*\+\s*/).map((x) => x.trim().toLowerCase()).filter(Boolean)
    const cameras = Number(c.facts.cameras ?? 0)
    const steps = siteSteps(missing, Math.max(1, Math.ceil(cameras / 15)), cameras ? `, ${cameras} cameras` : '')
    return { kind, estimate: { label: days(steps), steps } }
  }
  if (kind === 'renewal') {
    const left = Number(c.facts.days_left ?? NaN)
    const deadline = Number.isNaN(left) ? undefined : left < 0 ? 'Already lapsed: renew now' : `Must finish within ${left} days`
    return { kind, estimate: { label: days(RENEWAL_STEPS), steps: RENEWAL_STEPS, deadline } }
  }
  return { kind, estimate: { label: days(SALE_STEPS), steps: SALE_STEPS } }
}

// ponytail: fixed rule-of-thumb durations (contact 1, quote 1, delivery 2, install 1 per floor); replace with
// measured lead times once won cards record their delivery dates.
export function findGaps(a: Account360, kind: GapKind): Finding {
  const cards = a.open_cards.filter((c) => c.state !== 'suppressed')
  switch (kind) {
    case 'site': {
      const gaps = a.projects
        .map((p) => ({ p, missing: p.coverage.filter((c) => !c.owned).map((c) => c.slot) }))
        .filter((x) => x.missing.length)
        .map(({ p, missing }): Gap => {
          const floors = Number(/(\d+)\s*floors?/i.exec(p.site_desc)?.[1] ?? 1)
          const steps = siteSteps(missing, floors, floors > 1 ? `, ${floors} floors` : '')
          return {
            title: `${p.end_customer}: add ${list(missing.map(label))}`,
            detail: `${p.x_of_n} components today (${p.site_desc}).`,
            gp: gpOf(cards.filter((c) => c.engine === 'solution_gap' && c.project_id === p.project_id)) || undefined,
            estimate: { label: days(steps), steps },
          }
        })
      return {
        kind,
        gaps,
        checked: [`${a.projects.length} registered site${a.projects.length === 1 ? '' : 's'}, ${a.projects.reduce((s, p) => s + p.coverage.length, 0)} components`],
      }
    }
    case 'expansion': {
      const cs = cards.filter((c) => c.engine === 'cross_sell').sort((x, y) => y.est_gp - x.est_gp)
      const steps = SALE_STEPS
      return {
        kind,
        gaps: cs.map((c) => ({
          title: `Offer ${c.product_name ?? label(c.category)}`,
          detail: c.reason_text,
          gp: c.est_gp,
          estimate: { label: days(steps), steps },
        })),
        checked: [`${a.categories.length} product categories, ${a.categories.filter((c) => !c.bought).length} never bought`],
      }
    }
    case 'renewal': {
      const due = a.subscriptions.filter(
        (s) =>
          s.days_to_expiry <= 90 &&
          !a.subscriptions.some((o) => o.product_name === s.product_name && o.expiry_date > s.expiry_date),
      )
      const steps = RENEWAL_STEPS
      return {
        kind,
        gaps: due.map((s) => ({
          title: `Renew ${s.product_name}`,
          detail: s.days_to_expiry < 0 ? `Lapsed ${-s.days_to_expiry} days ago.` : `Expires in ${s.days_to_expiry} days.`,
          gp: gpOf(cards.filter((c) => c.engine === 'renewal' && c.product_name === s.product_name)) || undefined,
          estimate: {
            label: days(steps),
            steps,
            deadline: s.days_to_expiry < 0 ? 'Already lapsed: renew now' : `Must finish within ${s.days_to_expiry} days`,
          },
        })),
        checked: [`${a.subscriptions.length} licences, AMCs and subscriptions`],
      }
    }
    case 'records': {
      const waiting = a.source_accounts.filter((s) => !s.match_method)
      return {
        kind,
        gaps: waiting.map((s) => {
          const steps: Step[] = s.gstin_fix
            ? [{ what: 'Finance approves the suggested fix in the steward queue', days: 10 / 480 }]
            : [{ what: 'Finance checks the record by hand', days: 1 }]
          return {
            title: `${s.division.charAt(0).toUpperCase()}${s.division.slice(1).replace(/_/g, ' ')} division record not joined`,
            detail: s.gstin_fix
              ? `"${s.raw_name}" has GSTIN ${s.raw_gstin}; the suggested fix is ${s.gstin_fix}.`
              : `"${s.raw_name}" could not be matched by PAN or GSTIN.`,
            estimate: { label: days(steps), steps },
          }
        }),
        checked: [`${a.source_accounts.length} division records (Market Entry, Enterprise, Brand)`],
      }
    }
    case 'payment': {
      const c = a.credit
      const held = c && c.status !== 'ok'
      const steps: Step[] =
        c?.status === 'kill_switch'
          ? [{ what: 'Finance reviews and lifts the hold', days: 1 }]
          : [
              { what: 'Payment follow-up with the customer', days: 2 },
              { what: 'Finance confirms receipt', days: 1 },
            ]
      return {
        kind,
        gaps: held
          ? [
              {
                title: c.status === 'kill_switch' ? 'Finance hold on new cards' : c.status === 'over_limit' ? 'Credit limit used up' : `Payment ${c.overdue_days} days overdue`,
                detail: 'New recommendations for this account are held until this clears.',
                estimate: { label: days(steps), steps },
              },
            ]
          : [],
        checked: [c ? `Credit: ${c.status === 'ok' ? 'in good standing' : c.status.replace(/_/g, ' ')}` : 'Credit: not visible to this role'],
      }
    }
  }
}

/** The note's main kind, or, when the words name none, the kind with the most gaps in the data. */
export function diagnose(a: Account360, text: string) {
  const words = classify(text)
  const all = (Object.keys(KINDS) as GapKind[]).map((k) => findGaps(a, k))
  const main = words[0]?.kind ?? [...all].sort((x, y) => y.gaps.length - x.gaps.length)[0].kind
  return {
    main: all.find((f) => f.kind === main) ?? all[0],
    matched: words[0]?.matched ?? [],
    fromWords: words.length > 0,
    others: all.filter((f) => f.kind !== main && f.gaps.length),
    checked: [...all.flatMap((f) => f.checked), `${a.open_cards.length} open recommendation cards`],
  }
}
