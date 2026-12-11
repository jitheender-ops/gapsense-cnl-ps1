// Mirrors backend ids.py: GSTIN check character (Luhn mod 36) and PAN shape. Used to show,
// in the join view and the registration form, exactly where a mistyped GSTIN fails.

const ALPHABET = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
const GSTIN_RE = /^\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z][A-Z][0-9A-Z]$/
export const PAN_RE = /^[A-Z]{3}[ABCFGHJLPT][A-Z]\d{4}[A-Z]$/

export function gstinCheckChar(first14: string): string {
  let total = 0
  for (let i = 0; i < first14.length; i++) {
    const p = ALPHABET.indexOf(first14[i].toUpperCase()) * (i % 2 === 0 ? 1 : 2)
    total += Math.floor(p / 36) + (p % 36)
  }
  return ALPHABET[(36 - (total % 36)) % 36]
}

export type GstinCheck = { ok: true } | { ok: false; reason: 'format' | 'checksum'; expected?: string }

export function checkGstin(raw: string): GstinCheck {
  const g = raw.toUpperCase().replace(/[\s.\-/]/g, '')
  if (!GSTIN_RE.test(g)) return { ok: false, reason: 'format' }
  const expected = gstinCheckChar(g.slice(0, 14))
  return expected === g[14] ? { ok: true } : { ok: false, reason: 'checksum', expected }
}

export const panFromGstin = (g: string) => g.trim().toUpperCase().slice(2, 12)

/** Proprietor and HUF PANs (4th char P/H) are natural persons: pseudonymised in lists. */
export const isNaturalPerson = (pan: string) => 'PH'.includes(pan.toUpperCase()[3] ?? '')

/** Index of the first character that differs, so the UI can underline the typo. */
export function firstDiff(a: string, b: string): number {
  for (let i = 0; i < Math.max(a.length, b.length); i++) if (a[i] !== b[i]) return i
  return -1
}
