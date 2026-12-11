import { CheckCircle2, CircleAlert, MapPin } from 'lucide-react'
import { Tooltip, TooltipContent, TooltipTrigger } from '@/components/ui/tooltip'
import { checkGstin, firstDiff, panFromGstin } from '@/lib/gstin'
import { humanize } from '@/lib/format'
import type { Account360, SourceAccount } from '@/lib/types'
import { cn } from '@/lib/utils'

// Demo step 2, "Join": division records (and one mistyped GSTIN) collapse into one PAN-keyed
// golden account. Left: what each division's ERP holds. Right: the one record GapSense keeps.

const DIVISION: Record<string, string> = {
  market_entry: 'Market Entry',
  brand: 'Brand Business',
  enterprise: 'Enterprise',
}

const METHOD: Record<string, { label: string; tone: string; help: string }> = {
  gstin: { label: 'GSTIN exact', tone: 'bg-success-panel text-success-ink', help: 'Same GSTIN as the registration: same company, same state.' },
  pan: { label: 'Same PAN', tone: 'bg-success-panel text-success-ink', help: 'GSTIN characters 3–12 are the PAN: same legal entity.' },
  fuzzy: { label: 'Name + PIN match', tone: 'bg-info-panel text-info-ink', help: 'No usable tax ID; linked on normalised name and PIN code above the auto-link threshold.' },
  steward: { label: 'Steward approved', tone: 'bg-info-panel text-info-ink', help: 'A finance data steward confirmed this link.' },
}

/** Registered GSTIN that a typo most plausibly meant: same length, one or two characters apart. */
function nearestRegistered(raw: string, gstins: string[]): string | null {
  let best: string | null = null
  let bestD = 3
  for (const g of gstins) {
    if (g.length !== raw.length || g.slice(0, 2) !== raw.slice(0, 2)) continue // same state only
    let d = 0
    for (let i = 0; i < g.length; i++) if (g[i] !== raw[i]) d++
    if (d > 0 && d < bestD) {
      best = g
      bestD = d
    }
  }
  return best
}

export function Gstin({ value, fix }: { value: string; fix: string | null }) {
  const check = checkGstin(value)
  if (check.ok) {
    return (
      <span className="inline-flex items-center gap-1.5 text-xs">
        <span className="num tracking-wide">{value}</span>
        <CheckCircle2 className="size-3.5 text-success" aria-label="Check character valid" />
      </span>
    )
  }
  const at = fix ? firstDiff(value, fix) : 14
  return (
    <div className="flex flex-col gap-1 text-xs">
      <span className="inline-flex items-center gap-1.5">
        <span className="num tracking-wide" aria-label={`GSTIN as typed: ${value}`}>
          {value.split('').map((ch, i) => (
            <span key={i} className={cn(fix && value[i] !== fix[i] && 'rounded-sm bg-destructive/15 font-semibold text-destructive underline decoration-2')}>
              {ch}
            </span>
          ))}
        </span>
        <CircleAlert className="size-3.5 text-destructive" aria-hidden />
      </span>
      <span className="text-destructive">
        {check.reason === 'checksum' ? `Check character fails (position 15 should be ${check.expected})` : 'Not a valid GSTIN format'}
        {at >= 0 && at !== 14 ? `; typo at position ${at + 1}` : ''}
      </span>
      {fix ? (
        <span className="text-muted-foreground">
          Suggested fix <span className="num font-medium tracking-wide text-foreground">{fix}</span>
        </span>
      ) : null}
    </div>
  )
}

function RecordCard({ rec, gstins, index }: { rec: SourceAccount; gstins: string[]; index: number }) {
  const m = rec.match_method ? METHOD[rec.match_method] : null
  const fix = rec.gstin_fix ?? (rec.raw_gstin && !checkGstin(rec.raw_gstin).ok ? nearestRegistered(rec.raw_gstin.toUpperCase(), gstins) : null)
  return (
    <li
      className="rounded-lg border bg-card p-3 motion-safe:animate-in motion-safe:fade-in motion-safe:slide-in-from-left-6"
      style={{ animationDelay: `${index * 90}ms`, animationDuration: '420ms', animationFillMode: 'both' }}
    >
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0">
          <p className="text-xs font-medium text-muted-foreground">{DIVISION[rec.division] ?? humanize(rec.division)} account</p>
          <p className="truncate text-sm font-medium" title={rec.raw_name}>
            {rec.raw_name}
          </p>
        </div>
        {m ? (
          <Tooltip>
            <TooltipTrigger asChild>
              <span tabIndex={0} className={cn('shrink-0 cursor-help rounded-md px-2 py-0.5 text-[11px] font-medium', m.tone)}>
                {m.label}
                {rec.match_score !== null && rec.match_method === 'fuzzy' ? ` ${rec.match_score.toFixed(2)}` : ''}
              </span>
            </TooltipTrigger>
            <TooltipContent className="max-w-60">{m.help}</TooltipContent>
          </Tooltip>
        ) : (
          <span className="shrink-0 rounded-md bg-warning-panel px-2 py-0.5 text-[11px] font-medium text-warning-ink">In steward queue</span>
        )}
      </div>
      {rec.raw_gstin ? (
        <div className="mt-2">
          <Gstin value={rec.raw_gstin.toUpperCase()} fix={fix} />
        </div>
      ) : (
        <p className="mt-2 text-xs text-muted-foreground">No GSTIN on file</p>
      )}
    </li>
  )
}

export function JoinView({ account }: { account: Account360 }) {
  const gstins = account.registrations.map((r) => r.gstin.toUpperCase())
  const pan = account.party.pan ?? (gstins[0] ? panFromGstin(gstins[0]) : null)
  const n = account.source_accounts.length
  const joined = account.source_accounts.filter((s) => s.match_method).length
  return (
    <div className="grid items-stretch gap-4 md:grid-cols-[minmax(0,1fr)_40px_minmax(0,1fr)]">
      <ol className="flex flex-col gap-2" aria-label="Division records">
        {account.source_accounts.map((s, i) => (
          <RecordCard key={s.src_id} rec={s} gstins={gstins} index={i} />
        ))}
        {n === 0 ? <li className="text-sm text-muted-foreground">No division records linked yet.</li> : null}
      </ol>

      {/* The bracket: many records, one account */}
      <div className="relative hidden md:block" aria-hidden>
        <div className="absolute inset-y-6 left-0 w-4 rounded-r-lg border-y-2 border-r-2 border-primary/50" />
        <div className="absolute top-1/2 left-4 h-0.5 w-5 -translate-y-1/2 bg-primary/50" />
        <div className="absolute top-1/2 right-0 size-0 -translate-y-1/2 border-y-[6px] border-l-[8px] border-y-transparent border-l-primary/60" />
      </div>
      <p className="text-center text-xs text-muted-foreground md:hidden" aria-hidden>
        ↓ joins into one account
      </p>

      <div className="flex flex-col gap-2 motion-safe:animate-in motion-safe:fade-in motion-safe:zoom-in-95" style={{ animationDelay: `${n * 90 + 120}ms`, animationDuration: '420ms', animationFillMode: 'both' }}>
        <div className="rounded-lg bg-primary px-4 py-3 text-primary-foreground">
          <p className="text-xs opacity-85">Golden account, one per PAN</p>
          <p className="num text-lg font-semibold tracking-wide">{pan ?? 'PAN not on file'}</p>
          <p className="text-xs opacity-85">
            {joined} division record{joined === 1 ? '' : 's'} joined{n > joined ? `, ${n - joined} with the data steward` : ''}, {account.registrations.length} state
            registration{account.registrations.length === 1 ? '' : 's'}
          </p>
        </div>
        <ul className="flex flex-col gap-2" aria-label="GSTIN per state">
          {account.registrations.map((r) => (
            <li key={r.gstin} className="rounded-lg bg-info-panel px-3 py-2 text-info-ink">
              <p className="flex flex-wrap items-baseline justify-between gap-x-2 text-sm font-medium">
                <span>GSTIN, {r.state}</span>
                <span className="num text-xs tracking-wide">{r.gstin}</span>
              </p>
              {r.sites.length ? (
                <ul className="mt-1.5 flex flex-col gap-1 border-l border-info-ink/25 pl-3" aria-label={`Sites in ${r.state}`}>
                  {r.sites.map((s) => (
                    <li key={s.site_id} className="flex items-center gap-1.5 text-xs">
                      <MapPin className="size-3 shrink-0" aria-hidden />
                      <span className="truncate">{s.name}</span>
                      <span className="ml-auto shrink-0 opacity-75">
                        {s.city} {s.pin}
                      </span>
                    </li>
                  ))}
                </ul>
              ) : null}
            </li>
          ))}
        </ul>
      </div>
    </div>
  )
}
