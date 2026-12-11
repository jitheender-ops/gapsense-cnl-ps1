// Live preview of what the site builder will read from a free-text site description.
// The server parses again authoritatively (bom.py); this only shows the partner what was understood.

export type SiteFields = {
  site_type: string
  floors: number | null
  cameras: number | null
  retention_days: number | null
  government: boolean
}

export const SITE_TYPES = ['office', 'warehouse', 'retail', 'school', 'hospital', 'factory', 'hotel', 'bank', 'residential'] as const

// Same words and order as bom.py's _SITE_TYPES, so "godown" previews as a warehouse just as the server reads it.
const SITE_WORDS: [string, string][] = [
  ['hospital', 'hospital|clinic'],
  ['school', 'school|college|university|campus'],
  ['warehouse', 'warehouse|godown|logistics'],
  ['factory', 'factory|plant|manufactur\\w*'],
  ['retail', 'retail|shop|store|mall|showroom'],
  ['bank', 'bank'],
  ['hotel', 'hotel'],
  ['residential', 'residential|apartment|society'],
  ['office', 'office'],
]

const UNITS = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(' ')
const TENS = 'twenty thirty forty fifty sixty seventy eighty ninety'.split(' ')
const NUMBER: Record<string, number> = {
  ...Object.fromEntries(UNITS.map((w, i) => [w, i])),
  ...Object.fromEntries(TENS.map((w, i) => [w, 20 + 10 * i])),
  fourty: 40,
}
const NUM_WORD = [...Object.keys(NUMBER), 'hundred'].join('|')
const NUM_RUN = new RegExp(`\\b(?:${NUM_WORD})(?:(?:\\s+|-)(?:and\\s+)?(?:${NUM_WORD}))*\\b`, 'g')

/** "forty five" -> "45", "one hundred and twenty" -> "120", "two three" -> "2 3". English only; the server reads more. */
export function wordsToDigits(text: string): string {
  return text.replace(NUM_RUN, (run) => {
    const out: string[] = []
    let cur = 0
    let last: string | null = null
    for (const w of run.split(/[\s-]+/)) {
      if (w === 'and') continue
      if (w === 'hundred') {
        cur = Math.max(cur, 1) * 100
      } else {
        const n = NUMBER[w]
        // Two numbers side by side ("two three") stay two numbers; "forty five" and "hundred twenty" join.
        if (last !== null && !(TENS.includes(last) && n < 10) && last !== 'hundred') {
          out.push(String(cur))
          cur = 0
        }
        cur += n
      }
      last = w
    }
    return [...out, String(cur)].join(' ')
  })
}

const num = (re: RegExp, s: string) => {
  const m = re.exec(s)
  return m ? Number(m[1].replace(/,/g, '')) : null
}
const N = '(\\d{1,3}(?:,\\d{2,3})+|\\d+)' // 1200, 1,200 and Indian 1,20,000

export function parseSite(text: string): SiteFields {
  const s = wordsToDigits(text.toLowerCase())
  return {
    site_type: SITE_WORDS.find(([, pat]) => new RegExp(`\\b(?:${pat})`).test(s))?.[0] ?? '',
    floors: num(new RegExp(`${N}\\s*(?:floors?|flors?|storeys?|stories|levels?)\\b`), s),
    cameras: num(new RegExp(`${N}\\s*(?:cam(?!p)[a-z]*|cctvs?)\\b`), s),
    retention_days: num(/(\d+)\s*-?\s*days?\b(?:\s*(?:of\s*)?(?:recording|retention|storage|backup))?/, s),
    government: /\b(govt|government|psu|municipal\w*|ministry|public sector|railways?|defen[cs]e|police|smart city|critical)\b/.test(s),
  }
}
