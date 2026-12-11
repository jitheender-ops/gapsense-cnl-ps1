// Indian number formatting: en-IN grouping (1,00,000), lakh and crore.

const inr = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 })
const int = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 })
const dateFmt = new Intl.DateTimeFormat('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
const shortDate = new Intl.DateTimeFormat('en-IN', { day: 'numeric', month: 'short' })

const trim = (n: number, digits: number) => String(Number(n.toFixed(digits)))

/** ₹48,000 · ₹1,00,000 */
export const formatINR = (n: number) => inr.format(Math.round(n))

/** ₹48,000 · ₹4.8 lakh · ₹1.15 Cr (keeps sign) */
export function formatINRShort(n: number): string {
  const sign = n < 0 ? '−' : ''
  const a = Math.abs(n)
  if (a >= 1e7) return `${sign}₹${trim(a / 1e7, 2)} Cr`
  if (a >= 1e5) return `${sign}₹${trim(a / 1e5, 2)} lakh`
  return `${sign}${inr.format(Math.round(a))}`
}

/** Crore figures from the business case: −0.04 → −₹0.04 Cr */
export const formatCr = (cr: number) => `${cr < 0 ? '−' : ''}₹${Math.abs(cr).toFixed(2)} Cr`

export const formatInt = (n: number) => int.format(n)

/** Fractions only (the API sends rates and lifts as fractions): 0.34 → 34%, 1.05 → 105%. Guessing
 *  "percent if above 1" broke lifts over 100%. */
export function formatPct(x: number, digits = 1): string {
  return `${trim(x * 100, digits)}%`
}

/** Parses YYYY-MM-DD (or a full ISO timestamp) as a local calendar date. */
export function parseDate(iso: string): Date {
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso)
  return m ? new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3])) : new Date(iso)
}

export const formatDate = (iso: string) => dateFmt.format(parseDate(iso))
export const formatShortDate = (iso: string) => shortDate.format(parseDate(iso))

/** Whole calendar days from today to iso (negative when past). */
export function daysUntil(iso: string, today = new Date()): number {
  const t = new Date(today.getFullYear(), today.getMonth(), today.getDate())
  return Math.round((parseDate(iso).getTime() - t.getTime()) / 86_400_000)
}

export const toISODate = (d: Date) =>
  `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`

/** Adds n business days (Mon–Fri), matching the SLA clock. */
export function addBusinessDays(d: Date, n: number): Date {
  const out = new Date(d.getFullYear(), d.getMonth(), d.getDate())
  let left = n
  while (left > 0) {
    out.setDate(out.getDate() + 1)
    const day = out.getDay()
    if (day !== 0 && day !== 6) left--
  }
  return out
}

const ACRONYMS: Record<string, string> = {
  amc: 'AMC', ups: 'UPS', poe: 'PoE', cctv: 'CCTV', nvr: 'NVR', dvr: 'DVR', gst: 'GST', gstin: 'GSTIN', pan: 'PAN',
  stqc: 'STQC', sla: 'SLA', it: 'IT', oem: 'OEM', si: 'SI', gp: 'GP', bom: 'BOM', psu: 'PSU', ci: 'CI', uci: 'UCI',
  knn: 'kNN', ease: 'EASE', mde: 'MDE', sku: 'SKU', id: 'ID', roc: 'ROC', ip: 'IP', hdd: 'HDD', ssd: 'SSD',
  kvm: 'KVM', vms: 'VMS', mp: 'MP', h265: 'H.265', h264: 'H.264', ir: 'IR',
}

/** snake_case or kebab-case → "Sentence case", keeping trade acronyms (AMC, UPS, PoE). */
export function humanize(s: string): string {
  const words = s.replace(/[_-]+/g, ' ').trim().split(/\s+/)
  return words
    .map((w, i) => ACRONYMS[w.toLowerCase()] ?? (i === 0 ? w.charAt(0).toUpperCase() + w.slice(1) : w))
    .join(' ')
}
