import { QueryCache, QueryClient, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, ApiError, setCsrfToken } from './api'
import type { Me, Role } from './types'

export const queryClient = new QueryClient({
  queryCache: new QueryCache({
    // A session that expires mid-use sends the user back to login, wherever it is noticed.
    onError: (err, query) => {
      if (err instanceof ApiError && err.status === 401 && query.queryKey[0] !== 'me') {
        setCsrfToken(null)
        queryClient.setQueryData(['me'], null)
      }
    },
  }),
  defaultOptions: {
    queries: {
      staleTime: 30_000,
      retry: (count, err) => !(err instanceof ApiError && err.status > 0 && err.status < 500) && count < 2,
    },
  },
})

async function fetchMe(): Promise<Me | null> {
  try {
    const me = await api<Me>('/me')
    setCsrfToken(me.csrf_token)
    return me
  } catch (err) {
    if (err instanceof ApiError && err.status === 401) return null
    throw err
  }
}

/** Forget the previous user's data. Keeps the ['me'] query itself: clear() would orphan its observers. */
function dropUserData(qc: QueryClient) {
  qc.removeQueries({ predicate: (q) => q.queryKey[0] !== 'me' })
}

export const useMe = () => useQuery({ queryKey: ['me'], queryFn: fetchMe, staleTime: Infinity })

/** The signed-in user inside authenticated routes (the router renders them only with a session). */
export function useUser(): Me {
  const me = useMe().data
  if (!me) throw new Error('useUser called outside an authenticated route')
  return me
}

export function useLogin() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (body: { user_id: string; password: string }) => api<Me>('/login', { method: 'POST', body }),
    onSuccess: (me) => {
      setCsrfToken(me.csrf_token)
      dropUserData(qc)
      qc.setQueryData(['me'], me)
    },
  })
}

/** Local demo build only: sign in as a seeded user with one click. */
export function useDemoLogin() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (user_id: string) => api<Me>('/demo-login', { method: 'POST', body: { user_id } }),
    onSuccess: (me) => {
      setCsrfToken(me.csrf_token)
      dropUserData(qc)
      qc.setQueryData(['me'], me)
    },
  })
}

export function useDemoUsers() {
  return useQuery({
    queryKey: ['demo-login'],
    queryFn: ({ signal }) => api<{ enabled: boolean; users: { user_id: string; name: string; role: string }[] }>('/demo-login', { signal }),
    staleTime: Infinity,
    retry: false,
  })
}

/** A person's name for a user ID (the demo user list); falls back to the ID when the list isn't served. */
export function usePersonName() {
  const users = useDemoUsers().data?.users
  return (id: string) => users?.find((u) => u.user_id === id)?.name ?? id
}

export function useLogout() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: () => api<unknown>('/logout', { method: 'POST' }),
    onSettled: () => {
      setCsrfToken(null)
      qc.setQueryData(['me'], null)
      dropUserData(qc)
    },
  })
}

export type NavItem = { to: string; label: string; roles: Role[] }

/** One list drives the sidebar, the phone tab bar, the command palette and the role guard. */
// A role's first item is its home screen (homeFor): Dashboard for the sales head, Today for sellers and leads.
export const NAV: NavItem[] = [
  { to: '/dashboard', label: 'Dashboard', roles: ['sales_head'] },
  { to: '/today', label: 'Today', roles: ['seller', 'solution_lead', 'sales_head'] },
  { to: '/evidence', label: 'Evidence', roles: ['sales_head'] },
  { to: '/finance', label: 'Finance', roles: ['finance'] },
  { to: '/build', label: 'Design a site', roles: ['partner'] },
  { to: '/projects', label: 'My projects', roles: ['partner'] },
  { to: '/accounts', label: 'Accounts', roles: ['seller', 'sales_head', 'finance'] },
]

export const homeFor = (role: Role) => NAV.find((n) => n.roles.includes(role))?.to ?? '/accounts'

export const ROLE_LABEL: Record<Role, string> = {
  seller: 'Seller',
  solution_lead: 'Solution Lead',
  sales_head: 'Sales head',
  finance: 'Finance',
  partner: 'Partner',
}
