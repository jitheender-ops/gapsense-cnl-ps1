import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { SlidersHorizontal } from '@/lib/icons'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Sheet, SheetContent, SheetDescription, SheetFooter, SheetHeader, SheetTitle, SheetTrigger } from '@/components/ui/sheet'
import { Slider } from '@/components/ui/slider'
import { BlockSkeleton, ErrorState } from '@/components/States'
import { api } from '@/lib/api'
import { formatPct, humanize } from '@/lib/format'
import { useSettings } from '@/lib/queries'
import type { Settings } from '@/lib/types'

const AUTO_W = 0.25 // validated default (eval: shipped value_weight)

type Known = { label: string; help: string; min: number; max: number; step: number; show: (v: number) => string }

// Ranking settings the sales head tunes. Unknown numeric keys still render as plain inputs.
const KNOWN: Record<string, Known> = {
  value_weight: {
    label: 'Value weight (w)',
    help: '0 ranks purely on how likely the account is to buy; 1 purely on cash value. P@10 is the share of the top 10 suggestions that the account went on to buy. In the UCI backtest it falls to about 1.32% when ranked by cash alone, so validation sets the default near 0.25.',
    min: 0,
    max: 1,
    step: 0.05,
    show: (v) => v.toFixed(2),
  },
  cost_of_funds: {
    label: 'Cost of funds',
    help: 'Charged on value × credit days ÷ 365. Management cites 8–9% on vendor financing.',
    min: 0,
    max: 0.2,
    step: 0.005,
    show: (v) => formatPct(v, 1),
  },
  exploration_share: {
    label: 'Exploration share',
    help: "Chance an account's lead card is swapped for a lower-ranked one so the model keeps learning (about 2% of cards end up swapped).",
    min: 0,
    max: 0.3,
    step: 0.01,
    show: (v) => formatPct(v, 0),
  },
}


function Form({ initial, onDone }: { initial: Settings; onDone: () => void }) {
  const qc = useQueryClient()
  const [draft, setDraft] = useState<Settings>(initial)
  const save = useMutation({
    mutationFn: (s: Settings) => api<Settings>('/settings', { method: 'PUT', body: s }),
    onSuccess: (saved) => {
      qc.setQueryData(['settings'], saved ?? draft)
      qc.invalidateQueries({ queryKey: ['dashboard'] })
      toast.success('Settings saved. They apply at the next engine run.')
      onDone()
    },
    onError: (err) => toast.error(`Not saved: ${err.message}`),
  })
  // value_weight null means 'the weight validation picked' (0.25 today): show the slider at that value
  const keys = Object.keys(draft).filter((k) => typeof draft[k] === 'number' || (k === 'value_weight' && draft[k] == null))
  const known = Object.keys(KNOWN).filter((k) => keys.includes(k))
  const advanced = keys.filter((k) => !KNOWN[k])

  return (
    <form
      className="flex flex-1 flex-col"
      onSubmit={(e) => {
        e.preventDefault()
        save.mutate(draft)
      }}
    >
      <div className="flex flex-1 flex-col gap-6 overflow-y-auto px-4">
        {known.map((k) => {
          const meta = KNOWN[k]
          const v = draft[k] ?? AUTO_W
          const id = `setting-${k}`
          if (!meta) return null
          return (
            <div key={k} className="flex flex-col gap-2">
              <div className="flex items-baseline justify-between">
                <Label htmlFor={id}>{meta.label}</Label>
                <span className="num text-sm font-medium">{draft[k] == null ? `auto (${meta.show(v)})` : meta.show(v)}</span>
              </div>
              <Slider
                id={id}
                min={meta.min}
                max={meta.max}
                step={meta.step}
                value={[v]}
                onValueChange={([n]) => setDraft((d) => ({ ...d, [k]: n }))}
                aria-label={meta.label}
              />
              <p className="text-xs text-muted-foreground">{meta.help}</p>
            </div>
          )
        })}
        {advanced.length ? (
          <details className="group rounded-lg border px-3 py-2">
            <summary className="cursor-pointer text-sm font-medium">Advanced engine tuning ({advanced.length})</summary>
            <div className="mt-3 flex flex-col gap-4">
              {advanced.map((k) => {
                const v = draft[k] ?? AUTO_W
                const id = `setting-${k}`
                return (
                  <div key={k} className="flex flex-col gap-1.5">
                    <Label htmlFor={id}>{humanize(k)}</Label>
                    <Input
                      id={id}
                      type="number"
                      step="any"
                      value={Number.isFinite(v) ? v : ''}
                      onChange={(e) => setDraft((d) => ({ ...d, [k]: e.target.valueAsNumber }))}
                    />
                  </div>
                )
              })}
            </div>
          </details>
        ) : null}
      </div>
      <SheetFooter className="flex-row justify-end gap-2">
        <Button type="button" variant="ghost" onClick={() => setDraft(initial)}>
          Undo changes
        </Button>
        <Button type="submit" disabled={save.isPending || Object.values(draft).some((x) => typeof x === 'number' && !Number.isFinite(x))}>
          Save settings
        </Button>
      </SheetFooter>
    </form>
  )
}

export function SettingsSheet() {
  const [open, setOpen] = useState(false)
  const q = useSettings()
  return (
    <Sheet open={open} onOpenChange={setOpen}>
      <SheetTrigger asChild>
        <Button variant="outline">
          <SlidersHorizontal aria-hidden /> Ranking settings
        </Button>
      </SheetTrigger>
      <SheetContent className="flex w-full flex-col sm:max-w-md">
        <SheetHeader>
          <SheetTitle>Ranking settings</SheetTitle>
          <SheetDescription>
            Priority = p × (gross profit − value × days ÷ 365 × cost of funds) ÷ days. p = chance the account buys.
          </SheetDescription>
        </SheetHeader>
        {q.isPending ? (
          <BlockSkeleton rows={3} className="px-4" />
        ) : q.isError ? (
          <ErrorState error={q.error} onRetry={() => q.refetch()} className="mx-4" />
        ) : (
          <Form key={JSON.stringify(q.data)} initial={q.data} onDone={() => setOpen(false)} />
        )}
      </SheetContent>
    </Sheet>
  )
}
