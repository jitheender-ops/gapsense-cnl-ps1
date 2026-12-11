import { useMemo, useState, type ReactNode } from 'react'
import { Link } from 'react-router'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import {
  flexRender,
  getCoreRowModel,
  getFilteredRowModel,
  getSortedRowModel,
  useReactTable,
  type ColumnDef,
  type SortingState,
} from '@tanstack/react-table'
import { Bar, BarChart, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { toast } from 'sonner'
import { ArrowDown, ArrowUp, ArrowUpDown, Clock, FlaskConical, Loader2, Play } from '@/lib/icons'
import { Button } from '@/components/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import CountUp from '@/components/reactbits/CountUp'
import { BusinessCasePanel } from '@/components/BusinessCase'
import { CardRow } from '@/components/CardBits'
import { HoldReasons } from '@/components/Credit'
import { ENGINE_LABEL } from '@/lib/cards'
import { Prov } from '@/components/Prov'
import { provOf } from '@/lib/prov'
import { SettingsSheet } from '@/components/SettingsSheet'
import { SlaChevrons } from '@/components/Signature'
import { BlockSkeleton, EmptyState, ErrorState, PageHeader, Section } from '@/components/States'
import { api } from '@/lib/api'
import { addBusinessDays, formatDate, formatINRShort, formatInt, formatPct, humanize, parseDate, toISODate } from '@/lib/format'
import { useToday } from '@/lib/queries'
import type { Dashboard as DashboardData, ProvKind } from '@/lib/types'
import { cn } from '@/lib/utils'

const tooltipStyle = { background: 'var(--popover)', border: '1px solid var(--border)', borderRadius: 8, fontSize: 12, color: 'var(--popover-foreground)' }

function Kpi({ label, children, prov, tone, href }: { label: string; children: ReactNode; prov: ProvKind; tone?: 'warn'; href?: string }) {
  return (
    <div className="relative flex flex-col gap-1 rounded-xl border bg-card px-4 py-3 has-[a:hover]:border-primary/50">
      <dt className="text-xs text-muted-foreground">
        {href ? (
          <a href={href} className="after:absolute after:inset-0 after:rounded-xl hover:text-foreground hover:underline focus-visible:outline-none focus-visible:after:ring-2 focus-visible:after:ring-ring">
            {label}
          </a>
        ) : (
          label
        )}
      </dt>
      <dd className={cn('num flex items-center gap-1 text-2xl font-semibold tracking-tight', tone === 'warn' && 'text-warning')}>
        {children}
        <Prov kind={prov} className={href ? 'relative z-10' : undefined} />
      </dd>
    </div>
  )
}

/** Money KPIs count up in lakh or crore so the animation never shows a 9-digit blur. */
function MoneyCount({ value }: { value: number }) {
  if (value === 0) return <>₹0</>
  const cr = Math.abs(value) >= 1e7
  return <CountUp to={value / (cr ? 1e7 : 1e5)} decimals={2} prefix="₹" suffix={cr ? ' Cr' : ' lakh'} duration={1.2} trigger="load" />
}

function useAction(path: string, done: (data: unknown) => string) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (body?: unknown) => api<unknown>(path, { method: 'POST', body: body ?? {} }),
    onSuccess: (data) => {
      toast.success(done(data))
      qc.invalidateQueries({ queryKey: ['clock'] })
      qc.invalidateQueries({ queryKey: ['dashboard'] })
      qc.invalidateQueries({ queryKey: ['digest'] })
      qc.invalidateQueries({ queryKey: ['whatsapp'] })
      qc.invalidateQueries({ queryKey: ['account'] })
    },
    onError: (err) => toast.error(err.message),
  })
}

/** SLA ladder actions from routing.tick, as words. */
const TICK_LABEL: Record<string, string> = {
  'sla.t1_reminder': 'reminded at T+1',
  'sla.t2_contact_due': 'told contact is due at T+2',
  'sla.t3_nudge': 'nudged at T+3',
  'sla.t7_reassign': 'reassigned at T+7',
  'sla.t30_stale': 'marked stale at T+30',
}

function tickSummary(data: unknown): string {
  if (!data || typeof data !== 'object') return ''
  const parts = Object.entries(data as Record<string, unknown>)
    .filter(([, v]) => typeof v === 'number' && v > 0)
    .map(([k, v]) => `${formatInt(v as number)} card${v === 1 ? '' : 's'} ${TICK_LABEL[k] ?? humanize(k.replace(/^sla\./, '')).toLowerCase()}`)
  return parts.length ? `${parts.join(', ')}.` : 'Nothing was due.'
}

const summary = (data: unknown) =>
  data && typeof data === 'object'
    ? Object.entries(data as Record<string, unknown>)
        .filter(([, v]) => typeof v === 'number')
        .map(([k, v]) => `${humanize(k).toLowerCase()} ${formatInt(v as number)}`)
        .join(', ')
    : ''

function TickDialog() {
  const [open, setOpen] = useState(false)
  const today = useToday()
  const after = (n: number) => toISODate(addBusinessDays(parseDate(today), n))
  const [asOf, setAsOf] = useState('')
  const tick = useAction('/sla/tick', (d) => `Clock advanced to ${formatDate(asOf)}. ${tickSummary(d)}`.trim())
  return (
    <Dialog
      open={open}
      onOpenChange={(o) => {
        if (o) setAsOf(after(7))
        setOpen(o)
      }}
    >
      <DialogTrigger asChild>
        <Button variant="outline">
          <Clock aria-hidden /> Advance time
        </Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Advance the SLA clock</DialogTitle>
          <DialogDescription>
            Runs every escalation due up to the chosen date: nudges at T+3, reassignment at T+7 (to the Solution Lead, or the sales head where none is assigned), stale at T+30. Up to 60 business days ahead. For demos only.
            The clock only moves forward. ./run_demo.sh --fresh resets it.
          </DialogDescription>
        </DialogHeader>
        <form
          id="tick-form"
          className="flex flex-col gap-3"
          onSubmit={(e) => {
            e.preventDefault()
            tick.mutate({ as_of: asOf }, { onSuccess: () => setOpen(false) })
          }}
        >
          <p className="text-sm text-muted-foreground">Demo clock today: {formatDate(today)}</p>
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="as-of">Run escalations up to</Label>
            <Input id="as-of" type="date" required min={today} max={after(60)} value={asOf} onChange={(e) => setAsOf(e.target.value)} />
          </div>
          <div className="flex flex-wrap gap-2">
            {[1, 3, 7].map((n) => (
              <Button key={n} type="button" variant="secondary" size="sm" onClick={() => setAsOf(after(n))}>
                +{n} business day{n > 1 ? 's' : ''}
              </Button>
            ))}
          </div>
        </form>
        <DialogFooter>
          <Button type="submit" form="tick-form" disabled={tick.isPending || !asOf}>
            {tick.isPending ? <Loader2 className="animate-spin" aria-hidden /> : null}
            Run escalations
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}

type SellerRow = DashboardData['sellers'][number]

function SortIcon({ dir }: { dir: false | 'asc' | 'desc' }) {
  if (dir === 'asc') return <ArrowUp className="size-3.5" aria-hidden />
  if (dir === 'desc') return <ArrowDown className="size-3.5" aria-hidden />
  return <ArrowUpDown className="size-3.5 opacity-40" aria-hidden />
}

const sellerColumns: ColumnDef<SellerRow>[] = [
  { accessorKey: 'name', header: 'Seller' },
  { accessorKey: 'open', header: 'Open', meta: { num: true } },
  {
    accessorKey: 'overdue',
    header: 'Overdue',
    meta: { num: true },
    cell: (c) => <span className={cn(c.getValue<number>() > 0 && 'font-medium text-warning')}>{formatInt(c.getValue<number>())}</span>,
  },
  { accessorKey: 'accept_rate', header: 'Accept rate', meta: { num: true }, cell: (c) => (c.row.original.decided ? formatPct(c.getValue<number>(), 0) : '–') },
]

function SellerTable({ rows }: { rows: SellerRow[] }) {
  const [sorting, setSorting] = useState<SortingState>([{ id: 'overdue', desc: true }])
  const [filter, setFilter] = useState('')
  // eslint-disable-next-line react-hooks/incompatible-library -- TanStack Table returns fresh functions by design
  const table = useReactTable({
    data: rows,
    columns: sellerColumns,
    state: { sorting, globalFilter: filter },
    onSortingChange: setSorting,
    onGlobalFilterChange: setFilter,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
    getFilteredRowModel: getFilteredRowModel(),
  })
  return (
    <div className="flex flex-col gap-3">
      <Input value={filter} onChange={(e) => setFilter(e.target.value)} placeholder="Filter sellers" aria-label="Filter sellers" className="max-w-xs" />
      <Table>
        <TableHeader>
          {table.getHeaderGroups().map((hg) => (
            <TableRow key={hg.id}>
              {hg.headers.map((h) => {
                const num = (h.column.columnDef.meta as { num?: boolean } | undefined)?.num
                const dir = h.column.getIsSorted()
                return (
                  <TableHead key={h.id} className={cn(num && 'text-right')} aria-sort={dir === 'asc' ? 'ascending' : dir === 'desc' ? 'descending' : 'none'}>
                    <button className={cn('inline-flex items-center gap-1 hover:text-foreground', num && 'flex-row-reverse')} onClick={h.column.getToggleSortingHandler()}>
                      {flexRender(h.column.columnDef.header, h.getContext())}
                      <SortIcon dir={dir} />
                    </button>
                  </TableHead>
                )
              })}
            </TableRow>
          ))}
        </TableHeader>
        <TableBody>
          {table.getRowModel().rows.length ? (
            table.getRowModel().rows.map((r) => (
              <TableRow key={r.id}>
                {r.getVisibleCells().map((c) => (
                  <TableCell key={c.id} className={cn((c.column.columnDef.meta as { num?: boolean } | undefined)?.num && 'num text-right')}>
                    {flexRender(c.column.columnDef.cell, c.getContext())}
                  </TableCell>
                ))}
              </TableRow>
            ))
          ) : (
            <TableRow>
              <TableCell colSpan={sellerColumns.length} className="text-muted-foreground">
                No seller matches.
              </TableCell>
            </TableRow>
          )}
        </TableBody>
      </Table>
    </div>
  )
}

export default function DashboardPage() {
  const q = useQuery({ queryKey: ['dashboard'], queryFn: ({ signal }) => api<DashboardData>('/dashboard', { signal }) })
  const run = useAction('/engines/run', (d) => `Engines ran. ${summary(d)}`.trim())
  const today = useToday()
  const stageCounts = useMemo(() => Object.fromEntries((q.data?.by_stage ?? []).map((s) => [s.stage, s.count])), [q.data])

  const actions = (
    <>
      <Button
        variant="outline"
        onClick={() => {
          if (window.confirm('Run all engines now? This rebuilds every open recommendation and changes the counts on this page.')) run.mutate(undefined)
        }}
        disabled={run.isPending}
      >
        {run.isPending ? <Loader2 className="animate-spin" aria-hidden /> : <Play aria-hidden />}
        {run.isPending ? 'Running engines…' : 'Run engines'}
      </Button>
      <TickDialog />
      <SettingsSheet />
    </>
  )

  if (q.isPending)
    return (
      <>
        <PageHeader title="Dashboard" actions={actions} />
        <BlockSkeleton rows={4} />
      </>
    )
  if (q.isError)
    return (
      <>
        <PageHeader title="Dashboard" actions={actions} />
        <ErrorState error={q.error} onRetry={() => q.refetch()} />
      </>
    )

  const d = q.data
  const prov = (f: string) => provOf(d.provenance, f, 'synthetic')
  const maxEngineGp = Math.max(...d.by_engine.map((x) => x.gp), 1)
  const k = d.kpis

  return (
    <div className="flex flex-col gap-5">
      <PageHeader title="Dashboard" actions={actions}>
        Demo clock: {formatDate(today)}.{' '}
        <Link to="/evidence" className="inline-flex items-center gap-1 font-medium text-primary hover:underline">
          <FlaskConical className="size-3.5" aria-hidden /> See the evidence
        </Link>
      </PageHeader>

      <dl className="grid grid-cols-2 gap-3 sm:grid-cols-4 2xl:grid-cols-7">
        <Kpi label="Open cards" prov={prov('open')}>
          <CountUp to={k.open} separator="," duration={1} trigger="load" />
        </Kpi>
        <Kpi label={k.decided ? `Accept rate, ${k.decided} decided` : 'Accept rate'} prov={prov('accepted_rate')}>
          {k.decided ? (
            <CountUp to={(k.accepted_rate <= 1 ? k.accepted_rate * 100 : k.accepted_rate)} decimals={0} suffix="%" duration={1} trigger="load" />
          ) : (
            '–'
          )}
        </Kpi>
        <Kpi label="Pipeline gross profit" prov={prov('pipeline_gp')}>
          <MoneyCount value={k.pipeline_gp} />
        </Kpi>
        <Kpi label="Won gross profit" prov={prov('won_gp')}>
          <MoneyCount value={k.won_gp} />
        </Kpi>
        <Kpi label="Overdue" href="#sellers" prov={prov('overdue')} tone={k.overdue ? 'warn' : undefined}>
          <CountUp to={k.overdue} separator="," duration={1} trigger="load" />
        </Kpi>
        <Kpi label="Escalated" href="#escalations" prov={prov('escalated')}>
          <CountUp to={k.escalated} separator="," duration={1} trigger="load" />
        </Kpi>
        <Kpi label="Held by safety checks" href="#held" prov={prov('suppressed')}>
          <CountUp to={k.suppressed} separator="," duration={1} trigger="load" />
        </Kpi>
      </dl>

      <Section title="Pipeline by SLA stage" nav="Pipeline" aside="Business days since the card was created">
        <SlaChevrons counts={stageCounts} />
      </Section>

      <div className="grid gap-5 lg:grid-cols-2">
        <Section title="By engine">
          {d.by_engine.length ? (
            <ul className="flex flex-col gap-3">
              {d.by_engine.map((e) => {
                return (
                  <li key={e.engine} className="grid grid-cols-[110px_1fr_auto] items-center gap-3 text-sm">
                    <span>{ENGINE_LABEL[e.engine] ?? humanize(e.engine)}</span>
                    <span className="h-2.5 rounded-full bg-muted">
                      <span className="block h-full rounded-full bg-primary" style={{ width: `${(e.gp / maxEngineGp) * 100}%` }} />
                    </span>
                    <span className="num text-right text-xs text-muted-foreground">
                      <span className="font-medium text-foreground">{formatINRShort(e.gp)}</span> in {formatInt(e.count)} cards
                    </span>
                  </li>
                )
              })}
            </ul>
          ) : (
            <p className="text-sm text-muted-foreground">No cards yet. Run the engines.</p>
          )}
        </Section>

        <Section id="held" title="Held by safety checks" nav="Held" aside="Logged with a reason code">
          {d.suppressions.length ? (
            <div className="h-56" role="img" aria-label={d.suppressions.map((s) => `${humanize(s.reason)} ${s.count}`).join(', ')}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={d.suppressions.map((s) => ({ ...s, label: humanize(s.reason) }))} layout="vertical" margin={{ left: 8, right: 40 }}>
                  <XAxis type="number" hide />
                  <YAxis type="category" dataKey="label" width={150} tick={{ fontSize: 12, fill: 'var(--muted-foreground)' }} tickLine={false} axisLine={false} />
                  <Tooltip cursor={{ fill: 'var(--muted)' }} contentStyle={tooltipStyle} formatter={(v) => [formatInt(Number(v)), 'Held']} />
                  <Bar dataKey="count" fill="var(--warning)" radius={[0, 3, 3, 0]} maxBarSize={22} isAnimationActive={false}>
                    <LabelList dataKey="count" position="right" style={{ fontSize: 12, fill: 'var(--foreground)' }} />
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <p className="text-sm text-muted-foreground">Nothing held at the last run.</p>
          )}
          <HoldReasons reasons={d.suppressions.map((s) => s.reason)} />
        </Section>
      </div>

      <div className="grid gap-5 lg:grid-cols-[minmax(0,1.4fr)_minmax(0,1fr)]">
        <Section id="sellers" title="Sellers" aside="Overdue: open cards past their due date">
          {d.sellers.length ? <SellerTable rows={d.sellers} /> : <p className="text-sm text-muted-foreground">No sellers with cards.</p>}
        </Section>
        <Section title="Randomised test arms" nav="Test arms" aside="Accounts are assigned before any card is shown">
          {d.arms.length ? (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Arm</TableHead>
                  <TableHead className="text-right">Accounts</TableHead>
                  <TableHead className="text-right">Converted</TableHead>
                  <TableHead className="text-right">Rate</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {d.arms.map((a) => (
                  <TableRow key={a.arm}>
                    <TableCell>{humanize(a.arm)}</TableCell>
                    <TableCell className="num text-right">{formatInt(a.accounts)}</TableCell>
                    <TableCell className="num text-right">{formatInt(a.converted)}</TableCell>
                    <TableCell className="num text-right">{a.accounts ? formatPct(a.converted / a.accounts, 1) : '–'}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          ) : (
            <p className="text-sm text-muted-foreground">No arms assigned yet.</p>
          )}
        </Section>
      </div>

      <Section
        id="escalations"
        title="Escalations"
        aside={
          <>
            {k.escalated
              ? `Latest ${formatInt(d.escalations.length)} of ${formatInt(k.escalated)}. Cards with no Solution Lead come to you.`
              : 'Cards with no Solution Lead come to you.'}{' '}
            <Link to="/today" className="font-medium text-primary hover:underline">
              Act on these in Today
            </Link>
          </>
        }
      >
        {d.escalations.length ? (
          <ul className="flex flex-col gap-2">
            {d.escalations.map((c) => (
              <CardRow key={c.rec_id} card={c} showOwner />
            ))}
          </ul>
        ) : (
          <EmptyState title="No escalations" className="border-0 p-0">
            Use Advance time to move the clock and watch cards reassign at T+7.
          </EmptyState>
        )}
      </Section>

      <BusinessCasePanel />
    </div>
  )
}
