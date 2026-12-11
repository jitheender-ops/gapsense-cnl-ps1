// Route chunk loaders, shared by the router (React.lazy) and the app shell, which warms the signed-in
// role's screens while the browser is idle so the first click on a nav item does not wait for a download.

export const loadRoute = {
  Login: () => import('@/routes/Login'),
  Digest: () => import('@/routes/Digest'),
  Accounts: () => import('@/routes/Accounts'),
  Account: () => import('@/routes/Account'),
  Dashboard: () => import('@/routes/Dashboard'),
  Evidence: () => import('@/routes/Evidence'),
  Finance: () => import('@/routes/Finance'),
  Build: () => import('@/routes/Build'),
  Projects: () => import('@/routes/Projects'),
}

/** Nav path to the screens it can open (an account list leads to the account 360). */
const BY_PATH: Record<string, (() => Promise<unknown>)[]> = {
  '/today': [loadRoute.Digest, loadRoute.Account],
  '/dashboard': [loadRoute.Dashboard],
  '/evidence': [loadRoute.Evidence],
  '/finance': [loadRoute.Finance],
  '/build': [loadRoute.Build],
  '/projects': [loadRoute.Projects],
  '/accounts': [loadRoute.Accounts, loadRoute.Account],
}

/** Fetch the chunks behind these nav paths when the browser is idle. Failures are ignored: the route retries on click. */
export function prefetchRoutes(paths: string[]): () => void {
  const run = () => {
    for (const p of paths) for (const load of BY_PATH[p] ?? []) load().catch(() => {})
  }
  if (typeof window.requestIdleCallback === 'function') {
    const id = window.requestIdleCallback(run, { timeout: 3000 })
    return () => window.cancelIdleCallback(id)
  }
  const id = window.setTimeout(run, 1500)
  return () => window.clearTimeout(id)
}
