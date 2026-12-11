import { useState, type FormEvent } from 'react'
import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'
import { More } from '@/components/States'
import { cardGap, diagnose, findGaps, KINDS, type GapKind } from '@/lib/diagnose'
import { formatINRShort } from '@/lib/format'
import { FileX, PhoneCall, RefreshCw, ScanSearch, Timer, TrendingUp, Wallet, Wrench, type LucideIcon } from '@/lib/icons'
import type { Account360, Card } from '@/lib/types'
import { cn } from '@/lib/utils'

// Each kind of gap keeps one colour and icon wherever it shows (class strings kept whole for Tailwind).
const LOOK: Record<GapKind, { Icon: LucideIcon; tile: string; pill: string }> = {
  site: { Icon: Wrench, tile: 'from-amber-300 to-orange-500', pill: 'border-orange-500/30 bg-orange-500/10 text-orange-800 dark:text-orange-300' },
  expansion: { Icon: TrendingUp, tile: 'from-indigo-400 to-indigo-600', pill: 'border-indigo-500/30 bg-indigo-500/10 text-indigo-800 dark:text-indigo-300' },
  renewal: { Icon: RefreshCw, tile: 'from-violet-400 to-fuchsia-600', pill: 'border-fuchsia-500/30 bg-fuchsia-500/10 text-fuchsia-800 dark:text-fuchsia-300' },
  records: { Icon: FileX, tile: 'from-sky-400 to-blue-600', pill: 'border-sky-500/30 bg-sky-500/10 text-sky-800 dark:text-sky-300' },
  payment: { Icon: Wallet, tile: 'from-rose-400 to-rose-600', pill: 'border-rose-500/30 bg-rose-500/10 text-rose-800 dark:text-rose-300' },
  reach: { Icon: PhoneCall, tile: 'from-teal-400 to-emerald-600', pill: 'border-teal-500/30 bg-teal-500/10 text-teal-800 dark:text-teal-300' },
}

const EXAMPLES = [
  'Cameras at one site stopped recording at night',
  'Their antivirus licence runs out soon',
  'Invoices from one division show a different GSTIN',
  'Opening a new branch, hiring 20 people',
  'Customer says nobody follows up',
]

const stepDays = (d: number) =>
  d === 0 ? 'alongside' : d < 1 / 8 ? `${Math.round(d * 480)} min` : d < 1 ? `${Math.round(d * 8)} hours` : `${d} day${d === 1 ? '' : 's'}`

/** "What is the customer facing?": the seller's words → the kind of gap → this account's gaps of that kind, each with a time to close. */
export function Diagnose({ account }: { account: Account360 }) {
  const [text, setText] = useState('')
  const [asked, setAsked] = useState<string | null>(null)
  const [kind, setKind] = useState<GapKind | null>(null) // a kind picked from "Also on this account"

  const run = (t: string) => {
    setText(t)
    setAsked(t.trim())
    setKind(null)
  }
  const submit = (e: FormEvent) => {
    e.preventDefault()
    if (text.trim()) run(text)
  }

  const d = asked === null ? null : diagnose(account, asked)
  const shown = d ? (kind ? findGaps(account, kind) : d.main) : null
  const look = shown ? LOOK[shown.kind] : null

  return (
    <section id="gaps" data-nav="Find gaps" tabIndex={-1} aria-labelledby="diagnose-title" className="scroll-mt-44 rounded-xl border bg-card p-4 outline-none sm:p-5">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 id="diagnose-title" className="text-base font-semibold">
          What is the customer facing?
        </h2>
        <p className="text-xs text-muted-foreground">Checks this account&rsquo;s own records; nothing leaves the laptop</p>
      </div>

      <form onSubmit={submit} className="mt-3 flex flex-col gap-2 sm:flex-row sm:items-start">
        <label htmlFor="facing" className="sr-only">
          The customer&rsquo;s situation, in plain words
        </label>
        <Textarea
          id="facing"
          rows={2}
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault()
              if (text.trim()) run(text)
            }
          }}
          placeholder="In the customer's words, e.g. cameras stopped recording at night"
          className="min-h-11 flex-1 resize-none"
        />
        <Button type="submit" className="h-11 shrink-0 sm:w-auto" disabled={!text.trim()}>
          <ScanSearch aria-hidden />
          Find the gaps
        </Button>
      </form>
      <div className="mt-2 flex flex-wrap items-center gap-1.5">
        <span className="text-xs text-muted-foreground">Try:</span>
        {EXAMPLES.map((x) => (
          <button
            key={x}
            type="button"
            onClick={() => run(x)}
            className="cursor-pointer rounded-full border bg-background px-2.5 py-1 text-xs text-muted-foreground transition-colors hover:border-primary/40 hover:text-foreground"
          >
            {x}
          </button>
        ))}
      </div>

      <div aria-live="polite">
        {d && shown && look ? (
          <div className="mt-5 flex flex-col gap-4 border-t pt-5">
            <div className="flex items-start gap-3">
              <span aria-hidden className={cn('grid size-11 shrink-0 place-items-center rounded-xl bg-linear-to-br text-white shadow-md', look.tile)}>
                <look.Icon className="size-5" />
              </span>
              <div className="min-w-0">
                <p className="text-xs text-muted-foreground">{kind ? 'Showing' : 'Main problem'}</p>
                <p className="text-lg leading-snug font-semibold tracking-tight">{KINDS[shown.kind].label}</p>
                <p className="mt-0.5 text-sm text-muted-foreground">{KINDS[shown.kind].means}</p>
                {!kind ? (
                  <p className="mt-1.5 text-xs text-muted-foreground">
                    {d.fromWords
                      ? `From your words: ${d.matched.join(', ')}.`
                      : 'Your words did not name a problem, so this is the kind with the most gaps in the account data.'}
                  </p>
                ) : null}
              </div>
            </div>

            {shown.gaps.length ? (
              <ul className="flex flex-col gap-2.5">
                {shown.gaps.map((g) => (
                  <li key={g.title} className="rounded-lg border p-3.5">
                    <div className="flex flex-wrap items-start justify-between gap-x-4 gap-y-2">
                      <div className="min-w-0 flex-1 basis-full sm:basis-0">
                        <p className="font-medium">{g.title}</p>
                        <p className="mt-0.5 line-clamp-2 text-sm text-muted-foreground">{g.detail}</p>
                      </div>
                      <div className="shrink-0 sm:text-right">
                        <p className="flex items-center gap-1.5 font-semibold sm:justify-end">
                          <Timer className="size-4 text-primary" aria-hidden />
                          {g.estimate.label}
                        </p>
                        {g.gp ? <p className="num text-xs text-muted-foreground">{formatINRShort(g.gp)} gross profit on the card</p> : null}
                      </div>
                    </div>
                    <ol className="mt-3 flex flex-wrap items-center gap-1.5 text-xs" aria-label="Steps to close">
                      {g.estimate.steps.map((s, i) => (
                        <li key={s.what} className="flex items-center gap-1.5">
                          {i > 0 ? <span aria-hidden className="text-muted-foreground">→</span> : null}
                          <span className="rounded-md bg-muted px-2 py-1">
                            {s.what} <span className="num font-medium">{stepDays(s.days)}</span>
                          </span>
                        </li>
                      ))}
                    </ol>
                    {g.estimate.deadline ? (
                      <p className="mt-2 inline-block rounded-md bg-warning-panel px-2 py-1 text-xs font-medium text-warning-ink">{g.estimate.deadline}</p>
                    ) : null}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="rounded-lg bg-muted/60 px-3 py-2.5 text-sm text-muted-foreground">
                No gaps of this kind on this account. {d.others.length ? 'The account does have the ones below.' : ''}
              </p>
            )}

            {[d.main, ...d.others].filter((f) => f.kind !== shown.kind && f.gaps.length).length ? (
              <div className="flex flex-wrap items-center gap-1.5">
                <span className="text-xs text-muted-foreground">Also on this account:</span>
                {[d.main, ...d.others]
                  .filter((f) => f.kind !== shown.kind && f.gaps.length)
                  .map((f) => (
                    <button
                      key={f.kind}
                      type="button"
                      onClick={() => setKind(f.kind === d.main.kind ? null : f.kind)}
                      className={cn('cursor-pointer rounded-full border px-2.5 py-1 text-xs font-medium transition-opacity hover:opacity-80', LOOK[f.kind].pill)}
                    >
                      {KINDS[f.kind].label} ({f.gaps.length})
                    </button>
                  ))}
              </div>
            ) : null}

            <More label="What GapSense checked" className="mt-0">
              <ul className="list-disc space-y-0.5 pl-5">
                {d.checked.map((c) => (
                  <li key={c}>{c}</li>
                ))}
              </ul>
              <p className="mt-2">Times are rules of thumb in business days: contact 1, quote 1, delivery from stock 2, cabling 1 per floor.</p>
            </More>
          </div>
        ) : null}
      </div>
    </section>
  )
}

/** On a Today card: which kind of gap it fills and how long it takes to close, with the steps. */
export function CardTimeToClose({ card }: { card: Card }) {
  const { kind, estimate } = cardGap(card)
  const { Icon, pill } = LOOK[kind]
  return (
    <div className="flex flex-wrap items-center gap-x-2.5 gap-y-1.5 text-xs">
      <span className={cn('inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 font-medium', pill)}>
        <Icon className="size-3.5" aria-hidden />
        {KINDS[kind].label}
      </span>
      <span className="inline-flex items-center gap-1 font-semibold">
        <Timer className="size-3.5 text-primary" aria-hidden />
        {estimate.label} to close
      </span>
      <span className="text-muted-foreground">
        {estimate.steps
          .filter((s) => s.days > 0)
          .map((s) => `${s.what.charAt(0).toLowerCase()}${s.what.slice(1)} ${stepDays(s.days)}`)
          .join(', ')}
      </span>
      {estimate.deadline ? (
        <span className="rounded-md bg-warning-panel px-2 py-0.5 font-medium text-warning-ink">{estimate.deadline}</span>
      ) : null}
    </div>
  )
}
