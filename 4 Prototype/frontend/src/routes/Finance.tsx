import { useDeferredValue, useState } from 'react'
import { Link } from 'react-router'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { ArrowRight, Check, Loader2, Search, ShieldCheck, X } from '@/lib/icons'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { CreditChip, CreditFacts, KillSwitch } from '@/components/Credit'
import { Gstin } from '@/components/JoinView'
import { BlockSkeleton, EmptyState, ErrorState, PageHeader, Section } from '@/components/States'
import { useAccountSearch } from '@/lib/accounts'
import { api, asList } from '@/lib/api'
import { formatPct, humanize } from '@/lib/format'
import type { Account360, StewardItem } from '@/lib/types'
import { cn } from '@/lib/utils'

/** The API masks sole proprietors' names (a person's name) as "Proprietor" plus a short hash. */
const MASKED = /^Proprietor [0-9A-F]{6}$/

const DEMO_ACCOUNT = { id: 'P000001', name: 'Sai Secure Systems' }

const DIVISION: Record<string, string> = { market_entry: 'Market Entry', brand: 'Brand Business', enterprise: 'Enterprise' }

function StewardCard({ item, onDecide, busy }: { item: StewardItem; onDecide: (action: 'merge' | 'reject') => void; busy: boolean }) {
  return (
    <li className="rounded-xl border bg-card p-4">
      <div className="grid items-stretch gap-3 md:grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)]">
        <div className="rounded-lg border border-dashed p-3">
          <p className="text-xs text-muted-foreground">Raw record, {DIVISION[item.division] ?? humanize(item.division)}</p>
          <p className="mt-0.5 font-medium">{item.raw_name}</p>
          <div className="mt-2 flex flex-col gap-1 text-xs text-muted-foreground">
            {item.raw_gstin ? <Gstin value={item.raw_gstin.toUpperCase()} fix={item.gstin_fix} /> : <span>No GSTIN on file</span>}
            <span>PIN {item.pin ?? 'missing'}</span>
            <span>Source {item.src_id}</span>
          </div>
        </div>
        <div className="flex flex-row items-center justify-center gap-2 md:flex-col">
          <span className={cn('num rounded-md px-2 py-1 text-sm font-semibold', item.score >= 0.9 ? 'bg-success-panel text-success-ink' : 'bg-warning-panel text-warning-ink')}>
            {formatPct(item.score, 0)}
          </span>
          <span className="text-xs text-muted-foreground">match</span>
          <ArrowRight className="size-4 text-muted-foreground max-md:rotate-90" aria-hidden />
        </div>
        <div className="rounded-lg bg-info-panel p-3 text-info-ink">
          <p className="text-xs">Candidate account</p>
          <Link to={`/accounts/${encodeURIComponent(item.candidate_party_id)}`} className="mt-0.5 block font-medium hover:underline">
            {item.candidate_name}
          </Link>
          <p className="mt-2 text-xs">{item.candidate_party_id}</p>
          {MASKED.test(item.candidate_name) ? <p className="mt-1 text-xs">Sole proprietor: name shown here only to check the match; sellers' lists show a code.</p> : null}
          {item.gstin_fix ? <p className="mt-1 text-xs">Merging applies the GSTIN fix shown on the left.</p> : null}
        </div>
      </div>
      <div className="mt-3 flex justify-end gap-2">
        <Button variant="outline" disabled={busy} onClick={() => onDecide('reject')}>
          <X aria-hidden /> Not the same company
        </Button>
        <Button disabled={busy} onClick={() => onDecide('merge')}>
          <Check aria-hidden /> Merge into account
        </Button>
      </div>
    </li>
  )
}

function StewardQueue() {
  const qc = useQueryClient()
  const q = useQuery({
    queryKey: ['steward'],
    queryFn: ({ signal }) => api<unknown>('/steward/queue', { signal }).then((d) => asList<StewardItem>(d, 'queue')),
  })
  // the list is one page; the count is the queue's real total (same key prefix, so decisions refresh it)
  const total = useQuery({
    queryKey: ['steward', 'total'],
    queryFn: ({ signal }) => api<{ total?: number }>('/steward/queue?limit=1', { signal }).then((d) => d.total),
  })
  const decide = useMutation({
    mutationFn: ({ item, action }: { item: StewardItem; action: 'merge' | 'reject' }) =>
      api(`/steward/${item.id}`, { method: 'POST', body: { action } }),
    onMutate: async ({ item }) => {
      await qc.cancelQueries({ queryKey: ['steward'] })
      const prev = qc.getQueryData<StewardItem[]>(['steward'])
      qc.setQueryData<StewardItem[]>(['steward'], (list) => list?.filter((i) => i.id !== item.id))
      return { prev }
    },
    onError: (err, _v, ctx) => {
      if (ctx?.prev) qc.setQueryData(['steward'], ctx.prev)
      toast.error(`Not saved: ${err.message}`)
    },
    onSuccess: (_d, { item, action }) => {
      toast.success(action === 'merge' ? `${item.raw_name} merged into ${item.candidate_name}.` : `Kept ${item.raw_name} separate.`)
      qc.invalidateQueries({ queryKey: ['account', item.candidate_party_id] })
    },
    onSettled: () => qc.invalidateQueries({ queryKey: ['steward'] }),
  })

  return (
    <Section title="Data steward queue" nav="Steward queue" aside={total.data !== undefined ? `${total.data.toLocaleString('en-IN')} waiting${q.data && q.data.length < total.data ? `, top ${q.data.length} shown` : ''}` : undefined}>
      <p className="mb-4 max-w-prose text-sm text-muted-foreground">
        Records without a usable tax ID, or with a GSTIN that fails its check character, wait here instead of being merged automatically.
      </p>
      {q.isPending ? (
        <BlockSkeleton rows={2} />
      ) : q.isError ? (
        <ErrorState error={q.error} onRetry={() => q.refetch()} />
      ) : q.data.length === 0 ? (
        <EmptyState title="Queue is clear">New uncertain matches appear here after the next resolution run.</EmptyState>
      ) : (
        <ul className="flex flex-col gap-3">
          {q.data.map((item) => (
            <StewardCard
              key={item.id}
              item={item}
              busy={decide.isPending && decide.variables?.item.id === item.id}
              onDecide={(action) => decide.mutate({ item, action })}
            />
          ))}
        </ul>
      )}
    </Section>
  )
}

function CreditPanel({ partyId }: { partyId: string }) {
  const q = useQuery({ queryKey: ['account', partyId], queryFn: ({ signal }) => api<Account360>(`/accounts/${encodeURIComponent(partyId)}`, { signal }) })
  if (q.isPending) return <BlockSkeleton rows={1} />
  if (q.isError) return <ErrorState error={q.error} onRetry={() => q.refetch()} />
  const a = q.data
  if (!a.credit) return <p className="text-sm text-muted-foreground">No credit record for this account.</p>
  return (
    <div className="flex flex-col gap-3 rounded-lg border p-4">
      <div className="flex items-center justify-between gap-2">
        <Link to={`/accounts/${encodeURIComponent(partyId)}`} className="font-medium hover:underline">
          {a.party.legal_name}
        </Link>
        <CreditChip credit={a.credit} />
      </div>
      <CreditFacts credit={a.credit} />
      <KillSwitch partyId={partyId} partyName={a.party.legal_name} credit={a.credit} />
    </div>
  )
}

function CreditControls() {
  const [q, setQ] = useState('')
  const [picked, setPicked] = useState<string | null>(null)
  const deferred = useDeferredValue(q)
  const results = useAccountSearch(deferred, { minLength: 2 })
  return (
    <Section title="Credit controls">
      <div className="relative mb-3">
        <Search className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground" aria-hidden />
        <Input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Find an account" aria-label="Find an account for credit controls" className="pl-9" />
      </div>
      {deferred.trim().length >= 2 && results.data?.length ? (
        <ul className="mb-4 flex max-h-56 flex-col overflow-y-auto rounded-lg border" role="listbox" aria-label="Matching accounts">
          {results.data.map((a) => (
            <li key={a.party_id} role="option" aria-selected={picked === a.party_id}>
              <button
                onClick={() => setPicked(a.party_id)}
                className={cn('w-full px-3 py-2 text-left text-sm hover:bg-accent', picked === a.party_id && 'bg-accent font-medium')}
              >
                {a.legal_name}
                {a.city ? <span className="ml-2 text-xs text-muted-foreground">{a.city}</span> : null}
              </button>
            </li>
          ))}
        </ul>
      ) : null}
      {picked !== DEMO_ACCOUNT.id ? (
        <Button
          variant="secondary"
          size="sm"
          className="mb-3"
          onClick={() => {
            setQ('')
            setPicked(DEMO_ACCOUNT.id)
          }}
        >
          Try {DEMO_ACCOUNT.name}
        </Button>
      ) : null}
      {picked ? <CreditPanel partyId={picked} /> : <p className="text-sm text-muted-foreground">Pick an account to see its credit and the kill switch.</p>}
    </Section>
  )
}

const CHAIN_HELP = 'Each entry stores the hash of the one before, so changing any past entry breaks the chain.'

function AuditCheck() {
  const check = useMutation({
    mutationFn: () => api<Record<string, unknown>>('/audit/verify'),
    onSuccess: (d) => {
      if (chainOk(d) === false) toast.error(chainLine(d))
      else toast.success(chainLine(d))
    },
    onError: (err) => toast.error(err.message),
  })
  return (
    <div className="flex flex-col items-start gap-1 sm:items-end">
      <Button variant="outline" title={CHAIN_HELP} onClick={() => check.mutate()} disabled={check.isPending}>
        {check.isPending ? <Loader2 className="animate-spin" aria-hidden /> : <ShieldCheck aria-hidden />} Verify audit chain
      </Button>
      <p role="status" className="max-w-xs text-xs text-muted-foreground sm:text-right">
        {check.data ? (
          <span className={cn('block font-medium', chainOk(check.data) === false ? 'text-destructive' : 'text-success-ink')}>{chainLine(check.data)}</span>
        ) : null}
        {CHAIN_HELP}
      </p>
    </div>
  )
}

function chainOk(d: Record<string, unknown>) {
  return d.ok ?? d.valid ?? d.intact
}

function chainLine(d: Record<string, unknown>) {
  if (chainOk(d) === false) return `Chain broken${d.first_bad_id != null ? ` at entry ${String(d.first_bad_id)}` : ''}.`
  return `Chain intact${typeof d.rows === 'number' ? `: ${d.rows.toLocaleString('en-IN')} entries checked` : ''}.`
}

export default function FinancePage() {
  return (
    <div className="flex flex-col gap-5">
      <PageHeader title="Finance" actions={<AuditCheck />}>
        Approve uncertain account matches and hold credit where it is needed.
      </PageHeader>
      <div className="grid gap-5 xl:grid-cols-[minmax(0,1.5fr)_minmax(0,1fr)]">
        <StewardQueue />
        <CreditControls />
      </div>
    </div>
  )
}
