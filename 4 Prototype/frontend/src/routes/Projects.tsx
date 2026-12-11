import { Link } from 'react-router'
import { useQuery } from '@tanstack/react-query'
import { PencilRuler } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { BlockSkeleton, EmptyState, ErrorState, PageHeader, Section } from '@/components/States'
import { api, asList } from '@/lib/api'
import { daysUntil, formatDate, formatINRShort, humanize, parseDate } from '@/lib/format'
import { useToday } from '@/lib/queries'
import type { Project, Renewal } from '@/lib/types'
import { cn } from '@/lib/utils'

function Countdown({ from, to }: { from: string; to: string }) {
  const left = daysUntil(to, parseDate(useToday()))
  const span = Math.max(1, (parseDate(to).getTime() - parseDate(from).getTime()) / 86_400_000)
  const pct = Math.min(100, Math.max(0, (left / span) * 100))
  const tone = left < 0 ? 'bg-destructive' : left <= 14 ? 'bg-warning' : 'bg-success'
  return (
    <div className="flex min-w-36 flex-col gap-1">
      <span className={cn('num text-sm font-medium', left <= 14 && 'text-warning', left < 0 && 'text-destructive')}>
        {left < 0 ? `Expired ${-left} days ago` : left === 0 ? 'Expires today' : `${left} days of protection left`}
      </span>
      <span className="h-1.5 rounded-full bg-muted" role="progressbar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(pct)} aria-label="Protection remaining">
        <span className={cn('block h-full rounded-full', tone)} style={{ width: `${pct}%` }} />
      </span>
    </div>
  )
}

function MyProjects() {
  const q = useQuery({
    queryKey: ['projects'],
    queryFn: ({ signal }) => api<unknown>('/projects', { signal }).then((d) => asList<Project>(d, 'projects')),
  })
  if (q.isPending) return <BlockSkeleton rows={3} />
  if (q.isError) return <ErrorState error={q.error} onRetry={() => q.refetch()} />
  if (!q.data.length)
    return (
      <EmptyState
        title="No registered projects yet"
        action={
          <Button asChild size="sm">
            <Link to="/build">
              <PencilRuler aria-hidden /> Design a site
            </Link>
          </Button>
        }
      >
        Register a site from the BOM builder to protect it for 90 days.
      </EmptyState>
    )
  return (
    <ul className="flex flex-col divide-y">
      {[...q.data].sort((a, b) => a.expires_at.localeCompare(b.expires_at)).map((p) => (
        <li key={p.project_id} className="flex flex-col gap-3 py-3 sm:flex-row sm:items-center sm:justify-between">
          <div className="min-w-0">
            <p className="font-medium">{p.end_customer}</p>
            <p className="text-sm text-muted-foreground">
              {p.site_desc}. {humanize(p.template)}, {humanize(p.status).toLowerCase()}, registered {formatDate(p.registered_at)}.
            </p>
            <p className="text-xs text-muted-foreground">
              <span className="num font-medium text-foreground">{formatINRShort(p.est_value)}</span> estimated,{' '}
              <span className="num">{p.x_of_n}</span> components supplied
            </p>
          </div>
          {p.status === 'registered' || p.status === 'pending_verification' ? (
            <Countdown from={p.registered_at} to={p.expires_at} />
          ) : (
            <span className={cn('text-sm font-medium', p.status === 'won' ? 'text-success' : 'text-muted-foreground')}>
              {p.status === 'won' ? 'Won' : 'Protection ended'}
            </span>
          )}
        </li>
      ))}
    </ul>
  )
}

function MyRenewals() {
  const q = useQuery({
    queryKey: ['partner-renewals'],
    queryFn: ({ signal }) => api<unknown>('/partner/renewals', { signal }).then((d) => asList<Renewal>(d, 'renewals')),
  })
  if (q.isPending) return <BlockSkeleton rows={2} />
  if (q.isError) return <ErrorState error={q.error} onRetry={() => q.refetch()} />
  if (!q.data.length) return <EmptyState title="No renewals due">AMCs, licences and monitoring you sold appear here before they expire.</EmptyState>
  return (
    <ul className="flex flex-col divide-y">
      {[...q.data].sort((a, b) => a.days_to_expiry - b.days_to_expiry).map((r) => (
        <li key={r.sub_id} className="flex items-start justify-between gap-3 py-3">
          <div className="min-w-0">
            <p className="text-sm font-medium">{r.product_name}</p>
            <p className="text-xs text-muted-foreground">
              {humanize(r.kind)}
              {r.end_customer ? ` for ${r.end_customer}` : ''}, expires {formatDate(r.expiry_date)}
            </p>
          </div>
          <div className="flex shrink-0 flex-col items-end gap-1">
            <span
              className={cn(
                'num rounded-md px-2 py-0.5 text-xs font-medium',
                r.days_to_expiry < 0 ? 'bg-destructive/10 text-destructive' : r.days_to_expiry <= 30 ? 'bg-warning-panel text-warning-ink' : 'bg-muted text-muted-foreground',
              )}
            >
              {r.days_to_expiry < 0 ? `${-r.days_to_expiry} days overdue` : `${r.days_to_expiry} days`}
            </span>
            <span className="num text-xs text-muted-foreground">{formatINRShort(r.value)}</span>
          </div>
        </li>
      ))}
    </ul>
  )
}

export default function ProjectsPage() {
  return (
    <div className="flex flex-col gap-5">
      <PageHeader title="My projects">Registered sites with their protection window, and renewals where you are the reseller of record.</PageHeader>
      <div className="grid gap-5 xl:grid-cols-[minmax(0,1.4fr)_minmax(0,1fr)]">
        <Section title="Registered projects">
          <MyProjects />
        </Section>
        <Section title="My renewals" aside="You act first; CNL's desk only after a 15-day grace window">
          <MyRenewals />
        </Section>
      </div>
    </div>
  )
}
