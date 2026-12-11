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

// The five people a gap passes through, in the order the demo script walks them. Each has its own colour,
// carried by its icon tile, hover ring and glow (class strings kept whole so Tailwind sees them).
const FEATURED = [
  {
    id: 'sai', title: 'Partner', who: 'Design a site and register it', Icon: PencilRuler,
    tile: 'from-emerald-400 to-teal-600 shadow-emerald-500/30', hover: 'hover:ring-emerald-500/35 hover:shadow-emerald-500/15', arrow: 'group-hover:bg-emerald-500',
  },
  {
    id: 's.rao', title: 'Seller', who: "Today's ranked cards, WhatsApp, Hindi and Telugu", Icon: Inbox,
    tile: 'from-indigo-400 to-indigo-600 shadow-indigo-500/30', hover: 'hover:ring-indigo-500/35 hover:shadow-indigo-500/15', arrow: 'group-hover:bg-indigo-500',
  },
  {
    id: 'sl.surveillance', title: 'Solution Lead', who: 'Cards escalated after 7 business days', Icon: UserRoundCog,
    tile: 'from-violet-400 to-fuchsia-600 shadow-fuchsia-500/30', hover: 'hover:ring-fuchsia-500/35 hover:shadow-fuchsia-500/15', arrow: 'group-hover:bg-fuchsia-500',
  },
  {
    id: 'head', title: 'Sales head', who: 'Dashboard, advance time, evidence', Icon: LayoutDashboard,
    tile: 'from-sky-400 to-blue-600 shadow-sky-500/30', hover: 'hover:ring-sky-500/35 hover:shadow-sky-500/15', arrow: 'group-hover:bg-sky-500',
  },
  {
    id: 'fin', title: 'Finance', who: 'Steward queue and audit chain', Icon: Landmark,
    tile: 'from-amber-300 to-orange-500 shadow-orange-500/30', hover: 'hover:ring-orange-500/35 hover:shadow-orange-500/15', arrow: 'group-hover:bg-orange-500',
  },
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
  { figure: '11.1%', vs: 'vs 9.0%', ink: 'from-emerald-300 to-teal-400', text: 'P@10 on a blind test; the truth file was sealed with SHA-256 before modelling' },
  { figure: '2.0×', vs: 'popularity', ink: 'from-indigo-300 to-violet-300', text: 'on real sales: UCI Online Retail II, 5,852 customers, 95% CI 1.9× to 2.2×' },
  { figure: '13', vs: 'lines', ink: 'from-amber-200 to-orange-400', text: 'bill of materials from one sentence describing a 40-camera office' },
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

  // One person in the flow: a coloured tile on the rail, the role, and what they do in the demo.
  const person = ({ Icon, tile, hover, arrow, ...d }: (typeof FEATURED)[number]) => {
    const busy = demo.isPending && demo.variables === d.id
    return (
      <li key={d.id} className="relative">
        <button
          type="button"
          aria-label={`Sign in as ${d.title}, ${d.who}`}
          disabled={demo.isPending}
          onClick={() => demo.mutate(d.id, { onSuccess: (u) => navigate(from ?? homeFor(u.role), { replace: true }) })}
          className={cn(
            'group flex w-full cursor-pointer items-center gap-4 rounded-2xl border border-black/[0.06] bg-white/80 p-3 text-left shadow-sm ring-1 ring-transparent backdrop-blur-sm transition-[transform,box-shadow,background-color] duration-200 hover:-translate-y-0.5 hover:bg-white hover:shadow-lg focus-visible:-translate-y-0.5 disabled:cursor-wait disabled:opacity-60 motion-reduce:hover:translate-y-0 dark:border-white/[0.08] dark:bg-white/[0.04] dark:hover:bg-white/[0.07]',
            hover,
          )}
        >
          <span
            aria-hidden
            className={cn('grid size-11 shrink-0 place-items-center rounded-xl bg-linear-to-br text-white shadow-lg ring-1 ring-white/30 ring-inset', tile)}
          >
            {busy ? <Loader2 className="size-5 animate-spin" /> : <Icon className="size-5" />}
          </span>
          <span className="flex min-w-0 flex-1 flex-col">
            <span className="text-base font-semibold tracking-tight">{d.title}</span>
            <span className="text-sm text-muted-foreground">{d.who}</span>
          </span>
          <span
            aria-hidden
            className={cn(
              'grid size-8 shrink-0 place-items-center rounded-full bg-muted text-muted-foreground transition-colors duration-200 group-hover:text-white',
              arrow,
            )}
          >
            <ArrowRight className="size-4 transition-transform duration-200 group-hover:translate-x-0.5" />
          </span>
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
      <div className="grid flex-1 lg:grid-cols-[minmax(460px,1fr)_1.2fr]">
        <main className="relative isolate flex flex-col justify-center overflow-hidden px-5 py-10 sm:px-12 lg:py-14">
          {/* Soft emerald and indigo light behind the role list. */}
          <div
            aria-hidden
            className="pointer-events-none absolute inset-0 -z-10 bg-[radial-gradient(40rem_28rem_at_0%_0%,rgb(16_185_129/0.14),transparent_70%),radial-gradient(36rem_30rem_at_100%_100%,rgb(99_102_241/0.14),transparent_70%)]"
          />
          <div className="mx-auto w-full max-w-md">
            <div className="flex items-center justify-between gap-3">
              <div className="flex items-center gap-2.5">
                <Mark className="scale-125" />
                <span className="text-lg font-semibold tracking-tight">GapSense</span>
              </div>
              <span className="inline-flex items-center gap-2 rounded-full border border-emerald-500/25 bg-emerald-500/10 px-3 py-1 text-xs font-medium text-emerald-800 dark:text-emerald-300">
                <span className="relative flex size-2" aria-hidden>
                  <span className="absolute inline-flex size-full rounded-full bg-emerald-500 opacity-60 motion-safe:animate-ping" />
                  <span className="relative inline-flex size-2 rounded-full bg-emerald-500" />
                </span>
                Live demo for CNL
              </span>
            </div>
            <h1 className="mt-12 text-4xl leading-[1.05] font-bold tracking-tight sm:text-5xl">
              {oneClick ? 'Who are you today?' : 'Sign in'}
            </h1>
            <p className="mt-4 text-base leading-relaxed text-muted-foreground">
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
                <ol className="relative flex flex-col gap-3 before:absolute before:top-8 before:bottom-8 before:left-[34px] before:w-0.5 before:rounded-full before:bg-linear-to-b before:from-emerald-400 before:via-fuchsia-400 before:to-orange-400 before:opacity-50">
                  {FEATURED.map(person)}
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

/** The right panel: one real card from the demo world, lit like a stage. Always dark, in either theme. */
function Story() {
  return (
    <aside
      aria-label="What GapSense does"
      className="relative isolate flex flex-col justify-center overflow-hidden bg-[#0a0d24] px-5 py-10 lg:py-6 text-slate-300 sm:px-12 lg:px-14"
    >
      {/* Mesh light: indigo above, emerald (owned) to the right, saffron (gap) below. */}
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 -z-10 bg-[radial-gradient(42rem_30rem_at_15%_0%,rgb(79_70_229/0.55),transparent_70%),radial-gradient(30rem_26rem_at_100%_35%,rgb(16_185_129/0.28),transparent_70%),radial-gradient(36rem_24rem_at_55%_110%,rgb(245_158_11/0.30),transparent_70%)]"
      />
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 -z-10 opacity-[0.08] [background-image:linear-gradient(to_right,white_1px,transparent_1px),linear-gradient(to_bottom,white_1px,transparent_1px)] [background-size:44px_44px] [mask-image:radial-gradient(ellipse_at_60%_45%,black,transparent_72%)]"
      />
      <div className="mx-auto w-full max-w-xl">
        <p className="max-w-lg text-[28px] leading-tight font-semibold tracking-tight text-balance text-white sm:text-[30px]">
          Three divisions&rsquo; records become one account. Every gap is ranked by profit per day of cash, with one owner and a
          deadline.
        </p>

        <ul className="mt-5 flex flex-wrap gap-2 text-xs" aria-label="Division records for Sai Secure Systems">
          {DIVISIONS.map((d) => (
            <li
              key={d.name}
              className={cn(
                'flex items-center gap-2 rounded-full border px-3 py-1.5 backdrop-blur-md',
                d.joined ? 'border-white/15 bg-white/[0.06] text-white/90' : 'border-dashed border-amber-300/60 bg-amber-400/10 text-amber-100',
              )}
            >
              <span
                className={cn('size-1.5 rounded-full', d.joined ? 'bg-emerald-400 shadow-[0_0_8px] shadow-emerald-400' : 'bg-amber-400 shadow-[0_0_8px] shadow-amber-400')}
                aria-hidden
              />
              <span className="font-medium">{d.name}</span>
              <span className={d.joined ? 'text-white/55' : 'text-amber-100/75'}>{d.joined ? `joined by ${d.key}` : d.key}</span>
            </li>
          ))}
        </ul>

        {/* Gradient hairline border around the card: emerald (owned) through indigo to saffron (gap). */}
        <div className="mt-5 rounded-[22px] bg-linear-to-br from-emerald-300/80 via-indigo-300/40 to-amber-300/80 p-px shadow-[0_40px_100px_-30px_rgb(79_70_229/0.7)]">
          <article
            aria-label="Example card: Sai Secure Systems, Andheri office"
            className="rounded-[21px] bg-card p-5 text-card-foreground sm:p-6"
          >
            <header className="flex items-start justify-between gap-4">
              <div className="min-w-0">
                <span className="inline-flex items-center gap-1.5 rounded-full bg-indigo-500/10 px-2.5 py-0.5 text-xs font-medium text-indigo-700 dark:text-indigo-300">
                  #2 in the seller&rsquo;s Today list
                </span>
                <h2 className="mt-2.5 text-xl leading-snug font-semibold tracking-tight">Sai Secure Systems</h2>
                <p className="text-sm text-muted-foreground">Andheri office, Mumbai</p>
              </div>
              <span className="shrink-0 rounded-lg bg-linear-to-br from-amber-300 to-orange-400 px-2.5 py-1 text-xs font-semibold text-amber-950 shadow-md shadow-orange-500/20">
                Add cabling + AMC
              </span>
            </header>

            <div className="mt-4 flex flex-wrap items-end justify-between gap-x-6 gap-y-5">
              <SolutionGrid coverage={ANDHERI} xOfN="6 of 9" size="md" />
              <div className="sm:text-right">
                <p className="num bg-linear-to-br from-emerald-500 to-teal-600 bg-clip-text text-5xl leading-none font-bold tracking-tight text-transparent dark:from-emerald-300 dark:to-teal-400">
                  ₹1,046
                </p>
                <p className="mt-2 text-xs text-muted-foreground">profit per day of working capital</p>
              </div>
            </div>

            <dl className="mt-4 grid grid-cols-2 gap-2 text-sm">
              <div className="rounded-xl bg-muted/70 px-3 py-2.5">
                <dt className="text-xs text-muted-foreground">Order</dt>
                <dd className="num mt-0.5 font-semibold">₹1,88,200</dd>
              </div>
              <div className="rounded-xl bg-muted/70 px-3 py-2.5">
                <dt className="text-xs text-muted-foreground">Gross profit</dt>
                <dd className="num mt-0.5 font-semibold">₹40,460</dd>
              </div>
            </dl>

            <footer className="mt-4">
              <div className="flex items-center justify-between gap-3 text-xs">
                <span className="flex items-center gap-2">
                  <span className="grid size-6 place-items-center rounded-full bg-linear-to-br from-indigo-400 to-indigo-600 text-white" aria-hidden>
                    <Inbox className="size-3.5" />
                  </span>
                  <span>
                    <span className="text-muted-foreground">Owner </span>
                    <span className="font-medium">Seller, Mumbai</span>
                  </span>
                </span>
                <span className="text-muted-foreground">Business days to escalation</span>
              </div>
              <ol className="mt-2.5 flex" aria-label="Deadline: T+0 today, moves to the Solution Lead at T+7">
                {SLA.map((s, i) => (
                  <li
                    key={s}
                    aria-current={i === 0 ? 'step' : undefined}
                    className={cn(
                      'chevron -mr-1 flex h-8 flex-1 items-center justify-center text-[11px] font-semibold',
                      i === 0 && 'bg-linear-to-r from-indigo-500 to-indigo-600 text-white',
                      i > 0 && i < 4 && 'bg-muted text-muted-foreground',
                      i === 4 && 'bg-linear-to-r from-amber-300 to-orange-400 text-amber-950',
                    )}
                  >
                    {s}
                  </li>
                ))}
              </ol>
            </footer>
          </article>
        </div>

        <ul className="mt-4 grid gap-3 sm:grid-cols-3" aria-label="Evidence">
          {PROOF.map((p) => (
            <li key={p.figure} className="rounded-2xl border border-white/10 bg-white/[0.05] p-4 backdrop-blur-md">
              <p className="flex items-baseline gap-1.5">
                <span className={cn('num bg-linear-to-br bg-clip-text text-3xl font-bold tracking-tight text-transparent', p.ink)}>{p.figure}</span>
                <span className="text-xs text-white/60">{p.vs}</span>
              </p>
              <p className="mt-1.5 text-xs leading-relaxed text-white/70">{p.text}</p>
            </li>
          ))}
        </ul>
      </div>
    </aside>
  )
}
