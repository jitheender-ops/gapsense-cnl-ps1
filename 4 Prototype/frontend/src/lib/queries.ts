import { useQuery } from '@tanstack/react-query'
import { api } from './api'
import { toISODate } from './format'
import type { BusinessCase, Settings } from './types'

/** The demo clock: the server's "today". Cards, SLA ages and project protection all count from it, so date
 *  controls must too; the browser's date drifts from it as soon as the demo runs on another day. */
export function useToday(): string {
  const q = useQuery({ queryKey: ['clock'], queryFn: ({ signal }) => api<{ as_of: string }>('/clock', { signal }), staleTime: 30_000 })
  return q.data?.as_of ?? toISODate(new Date())
}

export const useBusinessCase = () =>
  useQuery({ queryKey: ['business-case'], queryFn: ({ signal }) => api<BusinessCase>('/business-case', { signal }), staleTime: 5 * 60_000 })

export const useSettings = () => useQuery({ queryKey: ['settings'], queryFn: ({ signal }) => api<Settings>('/settings', { signal }) })
