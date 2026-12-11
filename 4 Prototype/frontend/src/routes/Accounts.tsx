import { useDeferredValue, useState } from 'react'
import { Link, useSearchParams } from 'react-router'
import { keepPreviousData, useQuery, useQueryClient } from '@tanstack/react-query'
import { ChevronRight, Search } from '@/lib/icons'
import { Input } from '@/components/ui/input'
import { BlockSkeleton, EmptyState, ErrorState, PageHeader } from '@/components/States'
import { api, asList, qs } from '@/lib/api'
import { humanize } from '@/lib/format'
import type { Account360, AccountHit } from '@/lib/types'

const PAGE = 25

/** Same search as the command palette, but this screen also keeps the total so it can say how many match. */
function useAccountPage(q: string) {
  const term = q.trim()
  return useQuery({
    queryKey: ['accounts', term, 'with-total'],
    queryFn: ({ signal }) =>
      api<unknown>(`/accounts${qs({ q: term, limit: PAGE })}`, { signal }).then((d) => {
        const items = asList<AccountHit>(d, 'accounts')
        const total = d && typeof d === 'object' && 'total' in d && typeof d.total === 'number' ? d.total : items.length
        return { items, total }
      }),
    placeholderData: (prev) => keepPreviousData(prev),
    staleTime: 60_000,
  })
}

export default function Accounts() {
  const [params, setParams] = useSearchParams()
  // The box keeps its own text: binding it to the URL dropped keystrokes, because the URL updates a beat later.
  const [q, setQ] = useState(() => params.get('q') ?? '')
  const deferred = useDeferredValue(q)
  const results = useAccountPage(deferred)
  const hits = results.data?.items ?? []
  const total = results.data?.total ?? 0
  const qc = useQueryClient()

  // Warm the account 360 on hover/focus so opening it feels instant.
  const prefetch = (id: string) =>
    qc.prefetchQuery({ queryKey: ['account', id], queryFn: ({ signal }) => api<Account360>(`/accounts/${encodeURIComponent(id)}`, { signal }), staleTime: 30_000 })

  return (
    <div className="mx-auto max-w-3xl">
      <PageHeader title="Accounts">One record per company, joined across Market Entry, Brand Business and Enterprise.</PageHeader>
      <div className="relative mb-5">
        <Search className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground" aria-hidden />
        <Input
          type="search"
          autoFocus
          value={q}
          onChange={(e) => {
            setQ(e.target.value)
            setParams(e.target.value ? { q: e.target.value } : {}, { replace: true })
          }}
          placeholder="Company name, GSTIN or PAN, e.g. Sai Secure Systems"
          aria-label="Search accounts"
          className="h-12 pl-9 text-base"
        />
      </div>

      {results.isPending ? (
        <BlockSkeleton rows={3} />
      ) : results.isError ? (
        <ErrorState error={results.error} onRetry={() => results.refetch()} />
      ) : hits.length === 0 ? (
        <EmptyState title={q ? `No account matches “${q}”` : 'No accounts yet'}>
          {q ? 'Try the GSTIN or PAN; names differ between divisions.' : 'Accounts appear once the data is loaded.'}
        </EmptyState>
      ) : (
        <>
          {total > hits.length ? (
            <p className="mb-2 text-xs text-muted-foreground">
              Showing <span className="num">{hits.length}</span> of <span className="num">{total}</span>. Type to narrow.
            </p>
          ) : null}
        <ul className={`flex flex-col divide-y rounded-xl border bg-card transition-opacity ${results.isPlaceholderData ? 'opacity-60' : ''}`} aria-busy={results.isFetching}>
          {hits.map((a) => (
            <li key={a.party_id}>
              <Link
                to={`/accounts/${encodeURIComponent(a.party_id)}`}
                onMouseEnter={() => prefetch(a.party_id)}
                onFocus={() => prefetch(a.party_id)}
                className="flex items-center gap-3 px-4 py-3 hover:bg-accent/60"
              >
                <div className="min-w-0 flex-1">
                  <p className="truncate font-medium">{a.legal_name}</p>
                  <p className="text-xs text-muted-foreground">
                    {[a.city, a.segment && humanize(a.segment), a.kind && humanize(a.kind)].filter(Boolean).join(', ')}
                  </p>
                </div>
                {a.source_count && a.source_count > 1 ? (
                  <span className="shrink-0 rounded-md bg-info-panel px-2 py-0.5 text-xs text-info-ink">
                    {a.source_count} records joined
                  </span>
                ) : null}
                <ChevronRight className="size-4 shrink-0 text-muted-foreground" aria-hidden />
              </Link>
            </li>
          ))}
        </ul>
        </>
      )}
    </div>
  )
}
