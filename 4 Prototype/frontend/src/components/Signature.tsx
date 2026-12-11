import { Check, Plus } from '@/lib/icons'
import type { Coverage, SlaStage } from '@/lib/types'
import { humanize } from '@/lib/format'
import { cn } from '@/lib/utils'

// The two shapes the deck is remembered by: the 3×3 solution grid (slide 7) and the
// SLA chevrons (slide 10). They recur across screens so a glance reads the same everywhere.

const STAGES: { stage: SlaStage; label: string; tone: 'early' | 'mid' | 'late' }[] = [
  { stage: 'T+0', label: 'Created with reason and owner', tone: 'early' },
  { stage: 'T+1', label: 'Accept, or reject with a reason', tone: 'early' },
  { stage: 'T+2', label: 'First contact logged', tone: 'mid' },
  { stage: 'T+3', label: 'Nudge, copied to branch head', tone: 'mid' },
  { stage: 'T+7', label: 'Moved to Solution Lead or sales head', tone: 'late' },
  { stage: 'T+30', label: 'Stale: weekly pipeline review', tone: 'late' },
]

const TONE = {
  early: 'bg-[var(--stage-early)] text-white',
  mid: 'bg-[var(--stage-mid)] text-[#0b1a36] dark:text-white',
  late: 'bg-[var(--stage-late)] text-white',
}

/** Full pipeline strip; counts optional. */
export function SlaChevrons({ counts, current }: { counts?: Record<string, number>; current?: SlaStage }) {
  return (
    <ol className="grid grid-cols-3 gap-y-3 sm:grid-cols-6" aria-label="SLA stages, business days">
      {STAGES.map((s) => (
        <li key={s.stage} className="flex min-w-0 flex-col gap-1.5">
          <div
            className={cn(
              'chevron -mr-1 flex h-11 items-center justify-center gap-2 text-sm font-semibold',
              TONE[s.tone],
              current && current !== s.stage && 'opacity-35',
            )}
            aria-current={current === s.stage ? 'step' : undefined}
          >
            <span>{s.stage}</span>
            {counts ? <span className="num rounded bg-black/15 px-1.5 text-xs">{counts[s.stage] ?? 0}</span> : null}
          </div>
          <span className="px-2 text-xs leading-snug text-muted-foreground">{s.label}</span>
        </li>
      ))}
    </ol>
  )
}

/** Compact inline marker for a card's stage. */
export function SlaPill({ stage, overdue }: { stage: SlaStage; overdue?: boolean }) {
  const info = STAGES.find((s) => s.stage === stage)
  const tone = info?.tone ?? 'early'
  const label = info ? `Stage ${stage} (business days): ${info.label}${overdue ? '. Overdue.' : ''}` : undefined
  return (
    <span
      className={cn('chevron inline-flex h-6 items-center pr-4 pl-2 text-xs font-semibold', TONE[tone])}
      title={label}
      aria-label={label}
      role={label ? 'img' : undefined}
    >
      {stage}
      {overdue ? <span className="ml-1 font-normal">overdue</span> : null}
    </span>
  )
}

/** 3×3 grid: owned green, missing amber. The count is the headline. */
export function SolutionGrid({ coverage, xOfN, size = 'md' }: { coverage: Coverage[]; xOfN: string; size?: 'sm' | 'md' }) {
  const owned = coverage.filter((c) => c.owned).length
  const cells = [...coverage.filter((c) => c.owned), ...coverage.filter((c) => !c.owned)]
  return (
    <figure className="flex items-center gap-4">
      <div
        className={cn('grid grid-cols-3', size === 'sm' ? 'gap-1' : 'gap-1.5')}
        role="img"
        aria-label={`${owned} of ${coverage.length} components owned. Missing: ${coverage.filter((c) => !c.owned).map((c) => humanize(c.slot)).join(', ') || 'none'}`}
      >
        {cells.map((c) => (
          <span
            key={c.slot}
            title={`${humanize(c.slot)}: ${c.owned ? 'owned' : 'missing'}`}
            className={cn(
              'rounded-[4px]',
              size === 'sm' ? 'size-3.5' : 'size-7 sm:size-8',
              c.owned ? 'bg-success' : 'border-2 border-warning bg-warning-panel',
            )}
          />
        ))}
      </div>
      <figcaption className="flex flex-col">
        <span className={cn('num font-semibold text-success', size === 'sm' ? 'text-sm' : 'text-3xl leading-none')}>{xOfN}</span>
        {size === 'md' ? <span className="text-xs text-muted-foreground">components</span> : null}
      </figcaption>
    </figure>
  )
}

/** The slide-7 slot list: ✓ owned in green panels, + missing in amber. */
export function SlotList({ coverage }: { coverage: Coverage[] }) {
  return (
    <ul className="grid gap-1.5 sm:grid-cols-2">
      {[...coverage].sort((a, b) => Number(b.owned) - Number(a.owned)).map((c) => (
        <li
          key={c.slot}
          className={cn(
            'flex items-center gap-2 rounded-md px-3 py-2 text-sm',
            c.owned ? 'bg-success-panel text-success-ink' : 'bg-warning-panel font-medium text-warning-ink',
          )}
        >
          {c.owned ? <Check className="size-4 shrink-0" aria-label="Owned" /> : <Plus className="size-4 shrink-0" aria-label="Missing" />}
          {humanize(c.slot)}
        </li>
      ))}
    </ul>
  )
}

/** The brand mark: six owned, three to go. */
export function Mark({ className }: { className?: string }) {
  return (
    <span className={cn('grid grid-cols-3 gap-[2px]', className)} aria-hidden>
      {Array.from({ length: 9 }, (_, i) => (
        <span key={i} className={cn('size-[5px] rounded-[1px]', i < 6 ? 'bg-success' : 'bg-warning')} />
      ))}
    </span>
  )
}
