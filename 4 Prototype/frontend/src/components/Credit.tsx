import { useState } from 'react'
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
import { formatINRShort } from '@/lib/format'
import type { Account360 } from '@/lib/types'
import { cn } from '@/lib/utils'

type Credit = NonNullable<Account360['credit']>

const STATUS: Record<Credit['status'], { label: string; tone: string }> = {
  ok: { label: 'Credit OK', tone: 'bg-success-panel text-success-ink' },
  collect_first: { label: 'Collect first', tone: 'bg-warning-panel text-warning-ink' },
  over_limit: { label: 'Over limit', tone: 'bg-warning-panel text-warning-ink' },
  kill_switch: { label: 'Kill switch on', tone: 'bg-destructive/10 text-destructive' },
}

export function CreditChip({ credit }: { credit: Credit }) {
  const s = STATUS[credit.status] ?? STATUS.ok
  return <span className={cn('inline-flex items-center rounded-md px-2 py-0.5 text-xs font-medium', s.tone)}>{s.label}</span>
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
    onSuccess: (_d, { next }) => {
      toast.success(next ? `Kill switch on for ${partyName}.` : `Kill switch off for ${partyName}.`)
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
        <p className="text-xs text-muted-foreground">Stops every recommendation that adds exposure for this account.</p>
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
                ? 'Sellers stop seeing cards that add credit exposure for this account until finance turns it off. Existing orders are not affected. The change is written to the audit log.'
                : 'Recommendations for this account resume at the next engine run, subject to the usual credit checks. The change is written to the audit log.'}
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
