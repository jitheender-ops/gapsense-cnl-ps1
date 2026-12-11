import { useQuery } from '@tanstack/react-query'
import { api } from './api'
import type { BusinessCase, Settings } from './types'

export const useBusinessCase = () =>
  useQuery({ queryKey: ['business-case'], queryFn: ({ signal }) => api<BusinessCase>('/business-case', { signal }), staleTime: 5 * 60_000 })

export const useSettings = () => useQuery({ queryKey: ['settings'], queryFn: ({ signal }) => api<Settings>('/settings', { signal }) })
