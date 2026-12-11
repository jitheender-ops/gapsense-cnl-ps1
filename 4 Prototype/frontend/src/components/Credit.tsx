import { useState } from 'react'
import { More } from '@/components/States'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from '@/components/ui/alert-dialog'
import { Switch } from '@/components/ui/switch'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { api } from '@/lib/api'
import { formatINRShort, formatInt, humanize } from '@/lib/format'
import type { Account360 } from '@/lib/types'
import { cn } from '@/lib/utils'

type Credit = NonNullable<Account360['credit']>

const STATUS: Record<Credit['status'], { label: string; tone: string }> = {
  ok: { label: 'Credit OK', tone: 'bg-success-panel text-success-ink' },
  collect_first: { label: 'Collect first', tone: 'bg-warning-panel text-warning-ink' },
  over_limit: { label: 'Over limit', tone: 'bg-warning-panel text-warning-ink' },
  kill_switch: { label: 'Kill switch on', tone: 'bg-destructive/10 text-destructive' },
}

/** Why the safety checks held a card, in plain words. Codes come from the backend guardrails (rank.py, routing.py). */
const HOLD_REASON: Record<string, string> = {
  exposure_cap: "would go over the account's unused credit limit",
  collect_first: 'an invoice is more than 30 days overdue',
  over_limit: 'the account already uses more than its credit limit',
  not_authorised: "the partner isn't authorised for that brand",
  below_cost_of_cash: "the profit doesn't cover the cost of the credit days",
  competing_brand: 'the partner usually buys the same product from another brand',
  kill_switch: 'finance has put the account on credit hold',
  discount_floor: 'the margin is below the lowest allowed discount',
  out_of_stock: 'the item is out of stock',
  stqc_required: 'the camera has no STQC certificate, which new CCTV sales need from 1 April 2026',
}

const CHIP_HELP: Record<Credit['status'], string> = {
  ok: 'Within the credit limit and nothing more than 30 days overdue.',
  collect_first: `Collect first: ${HOLD_REASON.collect_first}. New cards for this account are held.`,
  over_limit: `Over limit: ${HOLD_REASON.over_limit}. New cards for this account are held.`,
  kill_switch: `Kill switch on: ${HOLD_REASON.kill_switch}. New cards for this account are held. Cards a seller already accepted or contacted stay.`,
}

export function CreditChip({ credit }: { credit: Credit }) {
  const s = STATUS[credit.status] ?? STATUS.ok
  const help = CHIP_HELP[credit.status] ?? CHIP_HELP.ok
  return (
    <span title={help} aria-label={`${s.label}. ${help}`} className={cn('inline-flex cursor-help items-center rounded-md px-2 py-0.5 text-xs font-medium', s.tone)}>
      {s.label}
    </span>
  )
}

/** One plain line per hold reason, for the dashboard's "Held by safety checks" chart. */
export function HoldReasons({ reasons }: { reasons: string[] }) {
  const known = reasons.filter((r) => HOLD_REASON[r])
  if (!known.length) return null
  return (
    <More label="What each reason means">
      <ul className="flex flex-col gap-1">
        {known.map((r) => (
          <li key={r}>
            <span className="font-medium text-foreground">{humanize(r)}:</span> {HOLD_REASON[r]}.
          </li>
        ))}
      </ul>
    </More>
  )
}

export function CreditFacts({ credit }: { credit: Credit }) {
  return (
    <dl className="grid grid-cols-2 gap-3 text-sm">
      <div>
        <dt className="text-xs text-muted-foreground">Unused limit</dt>
        <dd className="num font-medium">{formatINRShort(credit.unused_limit)}</dd>
      </div>
      <div>
        <dt className="text-xs text-muted-foreground">Oldest overdue</dt>
        <dd className={cn('num font-medium', credit.overdue_days > 30 && 'text-warning')}>
          {credit.overdue_days > 0 ? `${credit.overdue_days} days` : 'None'}
        </dd>
      </div>
    </dl>
  )
}

/** Finance only. Confirmation spells out the consequence before anything changes. */
export function KillSwitch({ partyId, partyName, credit }: { partyId: string; partyName: string; credit: Credit }) {
  const qc = useQueryClient()
  const on = credit.status === 'kill_switch'
  const [pending, setPending] = useState<boolean | null>(null)
  const [reason, setReason] = useState('')
  const reasonOk = reason.trim().length >= 3 && reason.length <= 500
  const toggle = useMutation({
    mutationFn: ({ next, why }: { next: boolean; why: string }) =>
      api(`/credit/${encodeURIComponent(partyId)}/kill-switch`, { method: 'POST', body: { on: next, reason: why } }),
    onSuccess: (d, { next }) => {
      const count = (key: 'held' | 'kept') => {
        const v = d && typeof d === 'object' ? (d as Record<string, unknown>)[key] : undefined
        return typeof v === 'number' ? v : null
      }
      const held = count('held')
      const kept = count('kept')
      const heldText = held !== null ? ` ${formatInt(held)} new card${held === 1 ? '' : 's'} held.` : ''
      const keptText = kept
        ? ` ${formatInt(kept)} card${kept === 1 ? '' : 's'} a seller already took on ${kept === 1 ? 'stays' : 'stay'}, so check ${kept === 1 ? 'it' : 'them'} with the seller.`
        : ''
      toast.success(next ? `Kill switch on for ${partyName}.${heldText}${keptText}` : `Kill switch off for ${partyName}. Cards come back at the next engine run.`)
      qc.invalidateQueries({ queryKey: ['account', partyId] })
      qc.invalidateQueries({ queryKey: ['digest'] })
      qc.invalidateQueries({ queryKey: ['dashboard'] })
    },
    onError: (err) => toast.error(`Not changed: ${err.message}`),
  })
  const id = `kill-${partyId}`
  return (
    <div className="flex items-center justify-between gap-4 rounded-lg border p-3">
      <div>
        <Label htmlFor={id} className="font-medium">
          Credit kill switch
        </Label>
        <p className="text-xs text-muted-foreground">Holds every open card for this account, including accepted ones.</p>
      </div>
      <Switch id={id} checked={on} disabled={toggle.isPending} onCheckedChange={(next) => setPending(next)} />
      <AlertDialog
        open={pending !== null}
        onOpenChange={(o) => {
          if (!o) {
            setPending(null)
            setReason('')
          }
        }}
      >
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>{pending ? `Turn on the kill switch for ${partyName}?` : `Turn off the kill switch for ${partyName}?`}</AlertDialogTitle>
            <AlertDialogDescription>
              {pending
                ? 'New cards for this account are held now, and the engine holds any new ones while the switch is on. Cards a seller has already accepted or contacted stay, so check them with the seller. Held cards come back only after finance turns the switch off and the next engine run happens. Existing orders are not affected. The change is written to the audit log.'
                : 'Cards for this account come back at the next engine run, as new cards, subject to the usual credit checks. The change is written to the audit log.'}
            </AlertDialogDescription>
          </AlertDialogHeader>
          <div className="grid gap-1.5">
            <Label htmlFor={`${id}-reason`}>Reason (written to the audit log)</Label>
            <Textarea
              id={`${id}-reason`}
              value={reason}
              maxLength={500}
              onChange={(e) => setReason(e.target.value)}
              placeholder="e.g. Cheque bounced on 4 Dec; hold until cleared"
            />
          </div>
          <AlertDialogFooter>
            <AlertDialogCancel>Cancel</AlertDialogCancel>
            <AlertDialogAction
              className={pending ? 'bg-destructive text-white hover:bg-destructive/90' : undefined}
              disabled={!reasonOk}
              onClick={() => {
                if (pending !== null) toggle.mutate({ next: pending, why: reason.trim() })
                setPending(null)
                setReason('')
              }}
            >
              {pending ? 'Turn on kill switch' : 'Turn off kill switch'}
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  )
}
