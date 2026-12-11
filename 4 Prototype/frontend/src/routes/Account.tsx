import { useNavigate, useParams } from 'react-router'
import { useQuery } from '@tanstack/react-query'
import { CardRow } from '@/components/CardBits'
import { CreditChip, CreditFacts, KillSwitch } from '@/components/Credit'
import { Diagnose } from '@/components/Diagnose'
import { JoinView } from '@/components/JoinView'
import { Prov } from '@/components/Prov'
import { provOf } from '@/lib/prov'
import { SlotList, SolutionGrid } from '@/components/Signature'
import { BlockSkeleton, EmptyState, ErrorState, Section } from '@/components/States'
import { Tooltip, TooltipContent, TooltipTrigger } from '@/components/ui/tooltip'
import { api } from '@/lib/api'
import { formatDate, formatINRShort, humanize } from '@/lib/format'
import { usePrefs } from '@/lib/prefs'
import { homeFor, ROLE_LABEL, useDemoUsers, useUser } from '@/lib/session'
import { ArrowLeft } from '@/lib/icons'
import { Button } from '@/components/ui/button'
import type { Account360 } from '@/lib/types'
import { cn } from '@/lib/utils'

function CategoryStrip({ categories }: { categories: Account360['categories'] }) {
  const max = Math.max(1, ...categories.map((c) => c.value_12m))
  return (
    <div>
      <ul className="flex flex-wrap gap-1" aria-label="Category coverage, last 12 months">
        {categories.map((c) => (
          <li key={c.category}>
            <Tooltip>
              <TooltipTrigger asChild>
                <span
                  tabIndex={0}
                  aria-label={`${humanize(c.category)}: ${c.bought ? `bought, ${formatINRShort(c.value_12m)}` : 'not bought'}`}
                  className={cn('block h-8 w-7 cursor-help rounded-sm', c.bought ? 'bg-success' : 'border-2 border-warning bg-warning-panel')}
                  style={c.bought ? { opacity: 0.35 + 0.65 * (c.value_12m / max) } : undefined}
                />
              </TooltipTrigger>
              <TooltipContent>
                {humanize(c.category)}: {c.bought ? formatINRShort(c.value_12m) : 'not bought'}
              </TooltipContent>
            </Tooltip>
          </li>
        ))}
      </ul>
      <p className="mt-2 flex gap-4 text-xs text-muted-foreground">
        <span className="flex items-center gap-1.5">
          <span className="size-2.5 rounded-sm bg-success" aria-hidden /> Bought (darker = more)
        </span>
        <span className="flex items-center gap-1.5">
          <span className="size-2.5 rounded-sm border-2 border-warning" aria-hidden /> Never bought
        </span>
      </p>
    </div>
  )
}

function ExpiryChip({ days, renewed }: { days: number; renewed?: boolean }) {
  if (renewed) return <span className="rounded-md bg-muted px-2 py-0.5 text-xs font-medium text-muted-foreground">Renewed</span>
  const tone = days < 0 ? 'bg-destructive/10 text-destructive' : days <= 15 ? 'bg-warning-panel text-warning-ink' : days <= 60 ? 'bg-info-panel text-info-ink' : 'bg-muted text-muted-foreground'
  return <span className={cn('num rounded-md px-2 py-0.5 text-xs font-medium', tone)}>{days < 0 ? `${-days} days ago` : `${days} days`}</span>
}

// Held cards (collect first, caps) come back with the open ones; count them apart so "3 open" never means "3 held".
function openLabel(cards: Account360['open_cards']): string {
  const held = cards.filter((c) => c.state === 'suppressed').length
  const open = cards.length - held
  return held ? `${open} open, ${held} held` : `${open} open`
}

/** Goes back where the user came from; opened from a link with no history, it goes to the role's home screen. */
function BackButton() {
  const navigate = useNavigate()
  const home = homeFor(useUser().role)
  const canGoBack = ((window.history.state as { idx?: number } | null)?.idx ?? 0) > 0
  return (
    <Button variant="ghost" size="sm" className="-ml-2 self-start text-muted-foreground" onClick={() => (canGoBack ? navigate(-1) : navigate(home))}>
      <ArrowLeft aria-hidden /> Back
    </Button>
  )
}

export default function AccountPage() {
  const { partyId = '' } = useParams()
  const { lang } = usePrefs()
  const me = useUser()
  const people = useDemoUsers().data?.users
  const q = useQuery({
    queryKey: ['account', partyId, lang],
    queryFn: ({ signal }) => api<Account360>(`/accounts/${encodeURIComponent(partyId)}?lang=${lang}`, { signal }),
  })

  if (q.isPending) return <BlockSkeleton rows={5} />
  if (q.isError)
    return (
      <div className="flex flex-col gap-3">
        <BackButton />
        <ErrorState error={q.error} onRetry={() => q.refetch()} />
      </div>
    )
  const a = q.data
  const p = a.party
  const prov = (f: string) => provOf(a.provenance, f, 'synthetic')
  const ownerRole = p.owner_user === me.user_id ? me.role : people?.find((u) => u.user_id === p.owner_user)?.role
  const ownerLabel = ownerRole ? (ROLE_LABEL[ownerRole as keyof typeof ROLE_LABEL] ?? humanize(ownerRole)).toLowerCase() : null

  return (
    <div className="flex flex-col gap-5">
      <BackButton />
      <header className="-mt-3 flex flex-wrap items-end justify-between gap-4">
        <div className="min-w-0">
          <h1 className="text-2xl font-semibold tracking-tight sm:text-[28px]">{p.legal_name}</h1>
          <p className="mt-1 text-sm text-muted-foreground">
            {[humanize(p.constitution), humanize(p.segment), humanize(p.kind), p.city].filter(Boolean).join(', ')}. Owner: {people?.find((u) => u.user_id === p.owner_user)?.name ?? (p.owner_user === me.user_id ? me.name : p.owner_user)}
            {ownerLabel ? ` (${ownerLabel})` : ''}.
            {p.opted_in ? ' Opted in to messages.' : ''}
          </p>
        </div>
        {a.credit ? <CreditChip credit={a.credit} /> : null}
      </header>

      <Diagnose account={a} />

      <Section title="One account, joined across divisions" nav="Divisions" aside="Same PAN = same company; same GSTIN = same registration">
        <JoinView account={a} />
      </Section>

      <div className="grid grid-cols-[minmax(0,1fr)] gap-5 xl:grid-cols-[minmax(0,1fr)_380px]">
        <div className="flex min-w-0 flex-col gap-5">
          <Section title="Projects" aside={a.projects.length ? 'Solution components owned per site' : undefined}>
            {a.projects.length === 0 ? (
              <p className="text-sm text-muted-foreground">No registered projects. Partners register sites from Design a site.</p>
            ) : (
              <ul className="flex flex-col gap-4">
                {a.projects.map((pr) => (
                  <li key={pr.project_id} className="grid gap-4 rounded-lg border p-4 md:grid-cols-[auto_1fr]">
                    <SolutionGrid coverage={pr.coverage} xOfN={pr.x_of_n} />
                    <div className="min-w-0 space-y-3">
                      <div>
                        <p className="font-medium">{pr.end_customer}</p>
                        <p className="text-sm text-muted-foreground">
                          {pr.site_desc}. {humanize(pr.template)} template, {humanize(pr.status).toLowerCase()}
                          {pr.clash_with
                            ? `, not protected: ${pr.clash_with} registered this end customer first`
                            : pr.status === 'registered' || pr.status === 'pending_verification'
                              ? `, protected until ${formatDate(pr.expires_at)}`
                              : ''}
                          .
                        </p>
                      </div>
                      <SlotList coverage={pr.coverage} />
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </Section>

          <Section title="Open recommendations" nav="Recommendations" aside={openLabel(a.open_cards)}>
            {a.open_cards.length ? (
              <ul className="flex flex-col gap-2">
                {a.open_cards.map((c) => (
                  <CardRow key={c.rec_id} card={c} showOwner />
                ))}
              </ul>
            ) : (
              <EmptyState title="No open cards for this account" className="border-0 p-0" />
            )}
          </Section>
        </div>

        <div className="flex flex-col gap-5">
          {a.credit ? (
            <Section title="Credit" aside={<Prov kind={prov('credit')} />}>
              <div className="flex flex-col gap-3">
                <CreditFacts credit={a.credit} />
                {a.credit.status === 'collect_first' || a.credit.status === 'over_limit' ? (
                  <p className="rounded-md bg-warning-panel px-3 py-2 text-xs text-warning-ink">
                    New recommendations are held: the seller is routed to collect first.
                  </p>
                ) : null}
                {me.role === 'finance' ? <KillSwitch partyId={p.party_id} partyName={p.legal_name} credit={a.credit} /> : null}
              </div>
            </Section>
          ) : null}

          <Section title="Category coverage" nav="Coverage" aside="Last 12 months">
            {a.categories.length ? <CategoryStrip categories={a.categories} /> : <p className="text-sm text-muted-foreground">No purchases on record.</p>}
          </Section>

          <Section title="Subscriptions and renewals" nav="Renewals">
            {a.subscriptions.length === 0 ? (
              <p className="text-sm text-muted-foreground">No AMCs, licences or monitoring on record.</p>
            ) : (
              <ul className="flex flex-col divide-y">
                {[...a.subscriptions]
                  .map((s) => ({
                    ...s,
                    // a lapsed licence with a later one for the same product is history, not an overdue renewal
                    renewed: s.days_to_expiry < 0 && a.subscriptions.some((o) => o.product_name === s.product_name && o.expiry_date > s.expiry_date),
                  }))
                  .sort((x, y) => Number(x.renewed) - Number(y.renewed) || x.days_to_expiry - y.days_to_expiry)
                  .map((s) => (
                  <li key={s.sub_id} className="flex items-start justify-between gap-3 py-2.5">
                    <div className="min-w-0">
                      <p className="truncate text-sm font-medium">{s.product_name}</p>
                      <p className="text-xs text-muted-foreground">
                        {humanize(s.kind)}, {s.days_to_expiry < 0 ? 'expired' : 'expires'} {formatDate(s.expiry_date)}
                        {s.reseller_id === p.party_id ? ', reseller: this account' : ''}
                      </p>
                    </div>
                    <div className="flex shrink-0 flex-col items-end gap-1">
                      <ExpiryChip days={s.days_to_expiry} renewed={s.renewed} />
                      <span className="num text-xs text-muted-foreground">{formatINRShort(s.value)}</span>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </Section>
        </div>
      </div>
    </div>
  )
}
