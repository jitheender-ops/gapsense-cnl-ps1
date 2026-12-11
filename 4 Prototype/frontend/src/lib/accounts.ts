import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { api, asList, qs } from './api'
import type { AccountHit } from './types'

/** Party search, shared by the Accounts screen and the command palette. */
export function useAccountSearch(q: string, { minLength = 0 } = {}) {
  const term = q.trim()
  return useQuery<AccountHit[]>({
    queryKey: ['accounts', term],
    queryFn: ({ signal }) => api<unknown>(`/accounts${qs({ q: term, limit: 25 })}`, { signal }).then((d) => asList<AccountHit>(d, 'accounts')),
    enabled: term.length >= minLength,
    placeholderData: (prev) => keepPreviousData(prev),
    staleTime: 60_000,
  })
}
