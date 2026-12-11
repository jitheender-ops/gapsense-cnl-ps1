import { useDeferredValue } from 'react'
import { Link, useSearchParams } from 'react-router'
import { useQueryClient } from '@tanstack/react-query'
import { ChevronRight, Search } from 'lucide-react'
import { Input } from '@/components/ui/input'
import { BlockSkeleton, EmptyState, ErrorState, PageHeader } from '@/components/States'
import { useAccountSearch } from '@/lib/accounts'
import { api } from '@/lib/api'
import { humanize } from '@/lib/format'
import type { Account360 } from '@/lib/types'

export default function Accounts() {
  const [params, setParams] = useSearchParams()
  const q = params.get('q') ?? ''
  const deferred = useDeferredValue(q)
  const results = useAccountSearch(deferred)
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
          onChange={(e) => setParams(e.target.value ? { q: e.target.value } : {}, { replace: true })}
          placeholder="Company name, GSTIN or PAN, e.g. Sai Secure Systems"
          aria-label="Search accounts"
          className="h-12 pl-9 text-base"
        />
      </div>

      {results.isPending ? (
        <BlockSkeleton rows={3} />
      ) : results.isError ? (
        <ErrorState error={results.error} onRetry={() => results.refetch()} />
      ) : results.data.length === 0 ? (
        <EmptyState title={q ? `No account matches “${q}”` : 'No accounts yet'}>
          {q ? 'Try the GSTIN or PAN; names differ between divisions.' : 'Accounts appear once the data is loaded.'}
        </EmptyState>
      ) : (
        <ul className={`flex flex-col divide-y rounded-xl border bg-card transition-opacity ${results.isPlaceholderData ? 'opacity-60' : ''}`} aria-busy={results.isFetching}>
          {results.data.map((a) => (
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
                {a.source_count ? (
                  <span className="shrink-0 rounded-md bg-info-panel px-2 py-0.5 text-xs text-info-ink">
                    {a.source_count} records joined
                  </span>
                ) : null}
                <ChevronRight className="size-4 shrink-0 text-muted-foreground" aria-hidden />
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
