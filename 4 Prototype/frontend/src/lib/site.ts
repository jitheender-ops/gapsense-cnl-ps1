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
  return m ? Number(m[1]) : null
}

export function parseSite(text: string): SiteFields {
  const s = text.toLowerCase()
  return {
    site_type: SITE_TYPES.find((t) => new RegExp(`\\b${t}`).test(s)) ?? '',
    floors: num(/(\d+)\s*(?:floors?|storeys?|stories|levels?)\b/, s),
    cameras: num(/(\d+)\s*(?:cameras?|cams?|cctv)\b/, s),
    retention_days: num(/(\d+)\s*-?\s*days?\b(?:\s*(?:of\s*)?(?:recording|retention|storage|backup))?/, s),
    government: /\b(govt|government|public sector|psu|municipal|ministry)\b/.test(s),
  }
}
