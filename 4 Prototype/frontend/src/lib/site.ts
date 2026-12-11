// Live preview of what the BOM builder will read from a free-text site description.
// The server parses again authoritatively (bom.py); this only shows the partner what was understood.

export type SiteFields = {
  site_type: string
  floors: number | null
  cameras: number | null
  retention_days: number | null
  government: boolean
}

export const SITE_TYPES = ['office', 'warehouse', 'retail', 'school', 'hospital', 'factory', 'hotel', 'bank', 'residential'] as const

const num = (re: RegExp, s: string) => {
  const m = re.exec(s)
  return m ? Number(m[1].replace(/,/g, '')) : null
}
const N = '(\\d{1,3}(?:,\\d{2,3})+|\\d+)' // 1200, 1,200 and Indian 1,20,000

export function parseSite(text: string): SiteFields {
  const s = text.toLowerCase()
  return {
    site_type: SITE_TYPES.find((t) => new RegExp(`\\b${t}`).test(s)) ?? '',
    floors: num(new RegExp(`${N}\\s*(?:floors?|flors?|storeys?|stories|levels?)\\b`), s),
    cameras: num(new RegExp(`${N}\\s*(?:cameras?|camras?|cams?|cctv)\\b`), s),
    retention_days: num(/(\d+)\s*-?\s*days?\b(?:\s*(?:of\s*)?(?:recording|retention|storage|backup))?/, s),
    government: /\b(govt|government|psu|municipal\w*|ministry|public sector|railways?|defen[cs]e|police|smart city|critical)\b/.test(s),
  }
}
