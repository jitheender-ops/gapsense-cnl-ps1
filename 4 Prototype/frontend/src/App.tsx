import { lazy, Suspense, type ReactNode } from 'react'
import { QueryClientProvider } from '@tanstack/react-query'
import { createBrowserRouter, Navigate, Outlet, RouterProvider, useLocation } from 'react-router'
import { Toaster } from 'sonner'
import { AppShell } from '@/components/AppShell'
import { BlockSkeleton, ErrorState } from '@/components/States'
import { TooltipProvider } from '@/components/ui/tooltip'
import { usePrefs } from '@/lib/prefs'
import { loadRoute } from '@/lib/routes'
import { homeFor, NAV, queryClient, useMe } from '@/lib/session'
import type { Role } from '@/lib/types'

// Route-level code splitting: each screen is its own chunk; Recharts lives only in the
// dashboard/evidence chunks. The loaders are shared with the app shell, which prefetches them.
const Login = lazy(loadRoute.Login)
const Digest = lazy(loadRoute.Digest)
const Accounts = lazy(loadRoute.Accounts)
const Account = lazy(loadRoute.Account)
const Dashboard = lazy(loadRoute.Dashboard)
const Evidence = lazy(loadRoute.Evidence)
const Finance = lazy(loadRoute.Finance)
const Build = lazy(loadRoute.Build)
const Projects = lazy(loadRoute.Projects)

const rolesFor = (path: string): Role[] => NAV.find((n) => n.to === path)?.roles ?? []

function Page({ children }: { children: ReactNode }) {
  return <Suspense fallback={<BlockSkeleton rows={4} />}>{children}</Suspense>
}

function Authed() {
  const me = useMe()
  const location = useLocation()
  if (me.isPending) return <BlockSkeleton rows={4} className="mx-auto max-w-3xl p-6" />
  if (me.isError) return <ErrorState error={me.error} onRetry={() => me.refetch()} className="m-6" />
  if (!me.data) return <Navigate to="/login" replace state={{ from: location.pathname }} />
  return <AppShell me={me.data} />
}

function RoleGate({ path, roles, children }: { path: string; roles?: Role[]; children: ReactNode }) {
  const me = useMe().data
  if (!me) return null
  if (!(roles ?? rolesFor(path)).includes(me.role)) return <Navigate to={homeFor(me.role)} replace />
  return <Page>{children}</Page>
}

function Home() {
  const me = useMe().data
  return me ? <Navigate to={homeFor(me.role)} replace /> : null
}

const router = createBrowserRouter([
  {
    path: '/login',
    element: (
      <Page>
        <Login />
      </Page>
    ),
  },
  {
    element: <Authed />,
    children: [
      { index: true, element: <Home /> },
      { path: 'today', element: <RoleGate path="/today"><Digest /></RoleGate> },
      { path: 'dashboard', element: <RoleGate path="/dashboard"><Dashboard /></RoleGate> },
      { path: 'evidence', element: <RoleGate path="/evidence"><Evidence /></RoleGate> },
      { path: 'finance', element: <RoleGate path="/finance"><Finance /></RoleGate> },
      { path: 'build', element: <RoleGate path="/build"><Build /></RoleGate> },
      { path: 'projects', element: <RoleGate path="/projects"><Projects /></RoleGate> },
      {
        path: 'accounts',
        element: <Outlet />,
        children: [
          { index: true, element: <RoleGate path="/accounts"><Accounts /></RoleGate> },
          // A Solution Lead has no account list but opens the 360 from a card
          { path: ':partyId', element: <RoleGate path="/accounts" roles={['seller', 'solution_lead', 'sales_head', 'finance']}><Account /></RoleGate> },
        ],
      },
      { path: '*', element: <Home /> },
    ],
  },
])

export function App() {
  const { theme } = usePrefs()
  return (
    <QueryClientProvider client={queryClient}>
      <TooltipProvider delayDuration={200}>
        <RouterProvider router={router} />
        <Toaster theme={theme} position="top-center" richColors closeButton />
      </TooltipProvider>
    </QueryClientProvider>
  )
}
