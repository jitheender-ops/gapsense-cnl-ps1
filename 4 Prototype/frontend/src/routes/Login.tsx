import { useState, type FormEvent } from 'react'
import { Navigate, useLocation, useNavigate } from 'react-router'
import { ArrowRight, Inbox, Landmark, LayoutDashboard, Loader2, PencilRuler, UserRoundCog } from '@/lib/icons'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Mark, SolutionGrid } from '@/components/Signature'
import { SyntheticBanner } from '@/components/Prov'
import { safePath } from '@/lib/api'
import { homeFor, useDemoLogin, useDemoUsers, useLogin, useMe } from '@/lib/session'
import { cn } from '@/lib/utils'

// The five people a gap passes through, in the order the demo script walks them.
const FEATURED = [
  { id: 'sai', title: 'Partner', who: 'Design a site and register it', Icon: PencilRuler },
  { id: 's.rao', title: 'Seller', who: "Today's ranked cards, WhatsApp, Hindi and Telugu", Icon: Inbox },
  { id: 'sl.surveillance', title: 'Solution Lead', who: 'Cards escalated after 7 business days', Icon: UserRoundCog },
  { id: 'head', title: 'Sales head', who: 'Dashboard, advance time, evidence', Icon: LayoutDashboard },
  { id: 'fin', title: 'Finance', who: 'Steward queue and audit chain', Icon: Landmark },
]

const DEMO = [
  { id: 's.rao', title: 'Seller', who: 'Mumbai' },
  { id: 'a.khan', title: 'Seller', who: 'Bengaluru' },
  { id: 'sl.surveillance', title: 'Solution Lead', who: 'Surveillance' },
  { id: 'head', title: 'Sales head', who: 'All sellers' },
  { id: 'fin', title: 'Finance', who: 'Steward queue' },
  { id: 'sai', title: 'Partner', who: 'Sai Secure Systems' },
]

// The Andheri office card from the demo world (JUDGE_WALKTHROUGH step 3): 6 of 9 surveillance components.
const ANDHERI = ['ip_camera', 'nvr', 'storage_hdd', 'poe_switch', 'display', 'ups', 'cabling', 'amc', 'monitoring'].map(
  (slot, i) => ({ slot, owned: i < 6 }),
)

const DIVISIONS = [
  { name: 'Market Entry', key: 'GSTIN', joined: true },
  { name: 'Enterprise', key: 'PAN', joined: true },
  { name: 'Brand', key: 'GSTIN typo, sent to Finance', joined: false },
]

const SLA = ['T+0', 'T+1', 'T+2', 'T+3', 'T+7']

// Numbers the Evidence screen shows (backend/data/eval_*.json).
const PROOF = [
  { figure: '11.1%', vs: 'vs 9.0%', text: 'P@10 on a blind test; the truth file was sealed with SHA-256 before modelling' },
  { figure: '2.0×', vs: 'popularity', text: 'on real sales: UCI Online Retail II, 5,852 customers, 95% CI 1.9× to 2.2×' },
  { figure: '13', vs: 'lines', text: 'bill of materials from one sentence describing a 40-camera office' },
]

export default function Login() {
  const me = useMe()
  const login = useLogin()
  const demo = useDemoLogin()
  const demoUsers = useDemoUsers().data
  const oneClick = demoUsers?.enabled === true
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

  // Password build only: a demo account fills the user ID.
  const account = (d: { id: string; title: string; who: string }) => (
    <li key={d.id}>
      <button
        type="button"
        aria-label={`Use the ${d.title} demo account, ${d.who}`}
        onClick={() => {
          setUserId(d.id)
          document.getElementById('pw')?.focus()
        }}
        className="flex w-full flex-col items-start rounded-md border bg-card px-3 py-2 text-left transition-colors hover:border-primary/50"
      >
        <span className="text-sm font-medium">{d.title}</span>
        <span className="text-xs text-muted-foreground">{d.who}</span>
      </button>
    </li>
  )

  const passwordForm = (className: string) => (
    <form onSubmit={submit} className={`${className} flex flex-col gap-4`} noValidate>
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
  )

  // One person in the flow: a node on the rail, the role, and what they do in the demo.
  const person = ({ Icon, ...d }: (typeof FEATURED)[number], i: number) => {
    const busy = demo.isPending && demo.variables === d.id
    return (
      <li key={d.id} className="relative">
        <button
          type="button"
          aria-label={`Sign in as ${d.title}, ${d.who}`}
          disabled={demo.isPending}
          onClick={() => demo.mutate(d.id, { onSuccess: (u) => navigate(from ?? homeFor(u.role), { replace: true }) })}
          className="group flex w-full items-center gap-4 rounded-lg border border-transparent py-2.5 pr-3 pl-1 text-left transition-colors hover:border-border hover:bg-card focus-visible:border-border focus-visible:bg-card disabled:opacity-60"
        >
          <span
            aria-hidden
            className={cn(
              'relative z-10 grid size-[38px] shrink-0 place-items-center rounded-full border bg-background text-sm font-semibold transition-colors group-hover:border-primary group-hover:bg-primary group-hover:text-primary-foreground',
              i === 0 && 'border-success/60 text-success',
              i === 4 && 'border-warning/60 text-warning',
            )}
          >
            {busy ? <Loader2 className="size-4 animate-spin" /> : <Icon className="size-4" />}
          </span>
          <span className="flex min-w-0 flex-1 flex-col">
            <span className="text-base font-semibold">{d.title}</span>
            <span className="text-sm text-muted-foreground">{d.who}</span>
          </span>
          <ArrowRight
            aria-hidden
            className="size-4 shrink-0 text-muted-foreground opacity-0 transition-[opacity,transform] group-hover:translate-x-0.5 group-hover:opacity-100 group-focus-visible:opacity-100"
          />
        </button>
      </li>
    )
  }

  const demoError = demo.isError ? (
    <p role="alert" className="mb-2 text-sm text-destructive">
      {demo.error.message}
    </p>
  ) : null

  return (
    <div className="flex min-h-dvh flex-col">
      <SyntheticBanner />
      <div className="grid flex-1 lg:grid-cols-[minmax(440px,1fr)_1.25fr]">
        <main className="flex flex-col justify-center px-5 py-10 sm:px-12 lg:py-14">
          <div className="mx-auto w-full max-w-md">
            <div className="flex items-center gap-2.5">
              <Mark className="scale-125" />
              <span className="text-lg font-semibold tracking-tight">GapSense</span>
              <span className="text-sm text-muted-foreground">for CNL</span>
            </div>
            <h1 className="mt-10 text-[32px] leading-[1.1] font-semibold tracking-tight sm:text-4xl">
              {oneClick ? 'Who are you today?' : 'Sign in'}
            </h1>
            <p className="mt-3 text-[15px] leading-relaxed text-muted-foreground">
              {oneClick
                ? 'Every gap passes through these five people, from the partner who builds the site to Finance, who keeps the records clean. Pick one to sign in; no password in the demo.'
                : 'Use the account your branch admin gave you.'}
            </p>

            {oneClick ? (
              <section className="mt-8" aria-labelledby="demo-users">
                <h2 id="demo-users" className="sr-only">
                  Demo accounts
                </h2>
                {demoError}
                <ol className="relative flex flex-col gap-2 before:absolute before:top-6 before:bottom-6 before:left-[19px] before:w-px before:bg-border">
                  {FEATURED.map((d, i) => person(d, i))}
                </ol>
              </section>
            ) : (
              <>
                {passwordForm('mt-8')}
                <section className="mt-10 border-t pt-6" aria-labelledby="demo-users">
                  <h2 id="demo-users" className="text-sm font-medium">
                    Demo accounts
                  </h2>
                  <p className="mt-1 text-xs text-muted-foreground">
                    Pick one to fill the user ID. Passwords are in backend/data/demo_credentials.txt on the demo laptop.
                  </p>
                  <ul className="mt-3 grid grid-cols-2 gap-1.5">{DEMO.map(account)}</ul>
                </section>
              </>
            )}
          </div>
        </main>

        <Story />
      </div>
    </div>
  )
}

/** The right panel: one real card from the demo world, shown the way a seller meets it. */
function Story() {
  return (
    <aside
      aria-label="What GapSense does"
      className="relative flex flex-col justify-center gap-8 overflow-hidden bg-nav px-5 py-12 text-nav-foreground sm:px-12 lg:px-14"
    >
      {/* Faint 3×3 tiling: the solution grid the product is built around. */}
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 opacity-[0.07] [background-image:linear-gradient(to_right,white_1px,transparent_1px),linear-gradient(to_bottom,white_1px,transparent_1px)] [background-size:48px_48px] [mask-image:radial-gradient(ellipse_at_70%_40%,black,transparent_75%)]"
      />
      <div className="relative mx-auto w-full max-w-xl">
        <p className="max-w-lg text-2xl leading-snug font-medium tracking-tight text-white sm:text-[28px]">
          Three divisions&rsquo; records become one account. Every gap is ranked by profit per day of cash, with one owner
          and a deadline.
        </p>

        <ul className="mt-8 flex flex-wrap gap-2 text-xs" aria-label="Division records for Sai Secure Systems">
          {DIVISIONS.map((d) => (
            <li
              key={d.name}
              className={cn(
                'flex items-center gap-2 rounded-full border px-3 py-1',
                d.joined ? 'border-white/15 text-white/85' : 'border-dashed border-amber-400/60 text-amber-200',
              )}
            >
              <span className={cn('size-1.5 rounded-full', d.joined ? 'bg-green-400' : 'bg-amber-400')} aria-hidden />
              <span className="font-medium">{d.name}</span>
              <span className={d.joined ? 'text-white/55' : 'text-amber-200/75'}>{d.joined ? `joined by ${d.key}` : d.key}</span>
            </li>
          ))}
        </ul>

        <article
          aria-label="Example card: Sai Secure Systems, Andheri office"
          className="mt-4 rounded-xl bg-card p-5 text-card-foreground shadow-[0_24px_60px_-20px_rgb(0_0_0/0.6)] ring-1 ring-white/10 sm:p-6"
        >
          <header className="flex items-start justify-between gap-4">
            <div className="min-w-0">
              <p className="text-xs text-muted-foreground">Second in the seller&rsquo;s Today list</p>
              <h2 className="mt-1 text-lg leading-snug font-semibold">Sai Secure Systems</h2>
              <p className="text-sm text-muted-foreground">Andheri office, Mumbai</p>
            </div>
            <span className="shrink-0 rounded-md bg-warning-panel px-2 py-1 text-xs font-semibold text-warning-ink">
              Add cabling + AMC
            </span>
          </header>

          <div className="mt-5 flex flex-wrap items-end justify-between gap-x-6 gap-y-5">
            <SolutionGrid coverage={ANDHERI} xOfN="6 of 9" size="md" />
            <div className="sm:text-right">
              <p className="num text-4xl leading-none font-semibold tracking-tight text-primary sm:text-5xl">₹1,046</p>
              <p className="mt-1.5 text-xs text-muted-foreground">profit per day of working capital</p>
            </div>
          </div>

          <dl className="mt-5 grid grid-cols-2 gap-px overflow-hidden rounded-lg border bg-border text-sm">
            <div className="bg-card px-3 py-2">
              <dt className="text-xs text-muted-foreground">Order</dt>
              <dd className="num font-medium">₹1,88,200</dd>
            </div>
            <div className="bg-card px-3 py-2">
              <dt className="text-xs text-muted-foreground">Gross profit</dt>
              <dd className="num font-medium">₹40,460</dd>
            </div>
          </dl>

          <footer className="mt-5">
            <div className="flex items-center justify-between gap-3 text-xs">
              <span>
                <span className="text-muted-foreground">Owner </span>
                <span className="font-medium">Seller, Mumbai</span>
              </span>
              <span className="text-muted-foreground">Business days to escalation</span>
            </div>
            <ol className="mt-2 flex" aria-label="Deadline: T+0 today, moves to the Solution Lead at T+7">
              {SLA.map((s, i) => (
                <li
                  key={s}
                  aria-current={i === 0 ? 'step' : undefined}
                  className={cn(
                    'chevron -mr-1 flex h-7 flex-1 items-center justify-center text-[11px] font-semibold',
                    i === 0 && 'bg-[var(--stage-early)] text-white',
                    i > 0 && i < 4 && 'bg-muted text-muted-foreground',
                    i === 4 && 'bg-warning-panel text-warning-ink',
                  )}
                >
                  {s}
                </li>
              ))}
            </ol>
          </footer>
        </article>

        <ul className="mt-10 grid gap-5 sm:grid-cols-3 sm:gap-6" aria-label="Evidence">
          {PROOF.map((p) => (
            <li key={p.figure} className="border-t border-white/15 pt-3">
              <p className="flex items-baseline gap-1.5">
                <span className="num text-2xl font-semibold tracking-tight text-white">{p.figure}</span>
                <span className="text-xs text-white/60">{p.vs}</span>
              </p>
              <p className="mt-1 text-xs leading-relaxed text-white/65">{p.text}</p>
            </li>
          ))}
        </ul>
      </div>
    </aside>
  )
}
