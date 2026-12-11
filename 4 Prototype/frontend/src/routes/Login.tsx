import { lazy, Suspense, useState, type FormEvent } from 'react'
import { Navigate, useLocation, useNavigate } from 'react-router'
import { Loader2 } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Mark } from '@/components/Signature'
import { SyntheticBanner } from '@/components/Prov'
import { safePath } from '@/lib/api'
import { homeFor, ROLE_LABEL, useDemoLogin, useDemoUsers, useLogin, useMe } from '@/lib/session'

const Aurora = lazy(() => import('@/components/reactbits/Aurora'))

const DEMO = [
  { id: 's.rao', who: 'Seller, Mumbai' },
  { id: 'a.khan', who: 'Seller, Bengaluru' },
  { id: 'sl.surveillance', who: 'Solution Lead' },
  { id: 'head', who: 'Sales head' },
  { id: 'fin', who: 'Finance' },
  { id: 'sai', who: 'Partner: Sai Secure Systems' },
]

const reduced = typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches
const wide = typeof window !== 'undefined' && window.matchMedia('(min-width: 1024px)').matches

export default function Login() {
  const me = useMe()
  const login = useLogin()
  const demo = useDemoLogin()
  const demoUsers = useDemoUsers().data
  const oneClick = demoUsers?.enabled === true
  // The six demo-script accounts first, then every other seeded user, so a judge can sign in as anyone.
  const accounts = oneClick
    ? [...DEMO, ...demoUsers.users.filter((u) => !DEMO.some((d) => d.id === u.user_id)).map((u) => ({ id: u.user_id, who: `${ROLE_LABEL[u.role as keyof typeof ROLE_LABEL] ?? u.role}: ${u.name}` }))]
    : DEMO
  const navigate = useNavigate()
  const from = safePath((useLocation().state as { from?: string } | null)?.from)
  const [userId, setUserId] = useState('')
  const [password, setPassword] = useState('')

  if (me.data) return <Navigate to={from ?? homeFor(me.data.role)} replace />

  const submit = (e: FormEvent) => {
    e.preventDefault()
    login.mutate(
      { user_id: userId.trim(), password },
      {
        onSuccess: (u) => navigate(from ?? homeFor(u.role), { replace: true }),
        onSettled: () => setPassword(''),
      },
    )
  }

  return (
    <div className="flex min-h-dvh flex-col">
      <SyntheticBanner />
      <div className="grid flex-1 lg:grid-cols-[minmax(420px,1fr)_1.2fr]">
        <main className="flex flex-col justify-center px-6 py-10 sm:px-12">
          <div className="mx-auto w-full max-w-sm">
            <div className="mb-10 flex items-center gap-2.5">
              <Mark className="scale-125" />
              <span className="text-lg font-semibold tracking-tight">GapSense</span>
            </div>
            <h1 className="text-[28px] leading-tight font-semibold tracking-tight">Sign in</h1>
            <p className="mt-2 text-sm text-muted-foreground">Use the account your branch admin gave you.</p>

            <form onSubmit={submit} className="mt-8 flex flex-col gap-4" noValidate>
              <div className="flex flex-col gap-1.5">
                <Label htmlFor="user">User ID</Label>
                <Input
                  id="user"
                  autoComplete="username"
                  autoCapitalize="none"
                  spellCheck={false}
                  required
                  value={userId}
                  onChange={(e) => setUserId(e.target.value)}
                  className="h-11"
                />
              </div>
              <div className="flex flex-col gap-1.5">
                <Label htmlFor="pw">Password</Label>
                <Input
                  id="pw"
                  type="password"
                  autoComplete="current-password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  aria-invalid={login.isError || undefined}
                  aria-describedby={login.isError ? 'login-error' : undefined}
                  className="h-11"
                />
              </div>
              {login.isError ? (
                <p id="login-error" role="alert" className="text-sm text-destructive">
                  {login.error.message}
                </p>
              ) : null}
              <Button type="submit" size="lg" className="h-11" disabled={login.isPending || !userId.trim() || !password}>
                {login.isPending ? <Loader2 className="animate-spin" aria-hidden /> : null}
                Sign in
              </Button>
            </form>

            <section className="mt-10 border-t pt-6" aria-labelledby="demo-users">
              <h2 id="demo-users" className="text-sm font-medium">
                Demo accounts
              </h2>
              <p className="mt-1 text-xs text-muted-foreground">
                {oneClick
                  ? 'Demo build: click an account to sign in. No password needed.'
                  : 'Pick one to fill the user ID. Passwords are in backend/data/demo_credentials.txt on the demo laptop.'}
              </p>
              {demo.isError ? (
                <p role="alert" className="mt-2 text-sm text-destructive">
                  {demo.error.message}
                </p>
              ) : null}
              <ul className="mt-3 grid grid-cols-2 gap-1.5">
                {accounts.map((d) => (
                  <li key={d.id}>
                    <button
                      type="button"
                      aria-label={oneClick ? `Sign in as ${d.id}, ${d.who}` : `Use demo account ${d.id}, ${d.who}`}
                      disabled={demo.isPending}
                      onClick={() => {
                        if (oneClick) {
                          demo.mutate(d.id, { onSuccess: (u) => navigate(from ?? homeFor(u.role), { replace: true }) })
                          return
                        }
                        setUserId(d.id)
                        document.getElementById('pw')?.focus()
                      }}
                      className="flex w-full flex-col items-start rounded-md border bg-card px-3 py-2 text-left transition-colors hover:border-primary/50"
                    >
                      <span className="flex items-center gap-1.5 text-sm font-medium">
                        {demo.isPending && demo.variables === d.id ? <Loader2 className="size-3.5 animate-spin" aria-hidden /> : null}
                        {d.id}
                      </span>
                      <span className="text-xs text-muted-foreground">{d.who}</span>
                    </button>
                  </li>
                ))}
              </ul>
            </section>
          </div>
        </main>

        <aside className="relative hidden overflow-hidden bg-nav lg:flex lg:flex-col lg:justify-end" aria-hidden>
          {wide && !reduced ? (
            <Suspense fallback={null}>
              <Aurora
                className="absolute inset-0"
                colorStops={['#1d4ed8', '#15803d', '#1d4ed8']}
                amplitude={0.8}
                blend={0.6}
                speed={0.4}
                height={0.5}
                opacity={0.55}
                mouseInteraction={false}
              />
            </Suspense>
          ) : null}
          <div className="relative p-12 text-white/90">
            <p className="max-w-md text-[26px] leading-snug font-medium tracking-tight text-white">
              One account per company. Every gap ranked by profit per day of cash. One owner and a deadline for each.
            </p>
          </div>
        </aside>
      </div>
    </div>
  )
}
