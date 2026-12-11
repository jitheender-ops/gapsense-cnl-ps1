import { useCallback, useEffect, useMemo, useRef, useState, type CSSProperties } from 'react'
import { Link, useNavigate } from 'react-router'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { Check, Flag, Keyboard, MessageCircle, PhoneCall, Trophy, UserRoundCog } from '@/lib/icons'
import { Button } from '@/components/ui/button'
import { Popover, PopoverContent, PopoverTrigger } from '@/components/ui/popover'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle, SheetTrigger } from '@/components/ui/sheet'
import { Textarea } from '@/components/ui/textarea'
import { Label } from '@/components/ui/label'
import ClickSpark, { type ClickSparkHandle } from '@/components/reactbits/ClickSpark'
import SpotlightCard from '@/components/reactbits/SpotlightCard'
import { DueLine, GuardrailChips, ReasonText } from '@/components/CardBits'
import { CardTimeToClose } from '@/components/Diagnose'
import { actionTitle, contextTitle, ENGINE_LABEL } from '@/lib/cards'
import { LangToggle } from '@/components/AppShell'
import { Prov } from '@/components/Prov'
import { provOf } from '@/lib/prov'
import { BlockSkeleton, EmptyState, ErrorState, PageHeader } from '@/components/States'
import { api, qs } from '@/lib/api'
import { formatINR, formatINRShort } from '@/lib/format'
import { usePrefs } from '@/lib/prefs'
import { NAV, usePersonName, useUser } from '@/lib/session'
import type { Card, Digest, Lang } from '@/lib/types'
import { cn } from '@/lib/utils'

type Decision = 'accept' | 'not_now' | 'need_lead' | 'contacted' | 'won'
type DecisionVars = { card: Card; decision: Decision; reason?: string }

const NOT_NOW_REASONS = [
  'Customer already has it',
  'Budget frozen this quarter',
  'Wrong timing: site not ready',
  'Lost to a competitor',
  'Wrong contact or account',
]

const DONE: Record<Decision, string> = {
  accept: 'Accepted. First contact due in one business day.',
  not_now: 'Snoozed with your reason.',
  need_lead: 'Sent for help.', // replaced by who it went to, below
  contacted: 'First contact logged.',
  won: 'Marked as won.',
}

const NEXT_STATE: Partial<Record<Decision, string>> = { accept: 'accepted', need_lead: 'reassigned', contacted: 'contacted' }

/** Optimistic view of a decision; the server's answer replaces it on settle. */
function applyDecision(d: Digest, { card, decision }: DecisionVars): Digest {
  const leaves = decision === 'not_now' || decision === 'won'
  if (leaves) {
    return { ...d, cards: d.cards.filter((c) => c.rec_id !== card.rec_id), total: d.total - 1, gp_total: d.gp_total - card.est_gp }
  }
  return { ...d, cards: d.cards.map((c) => (c.rec_id === card.rec_id ? { ...c, state: NEXT_STATE[decision] ?? c.state } : c)) }
}

const digestKey = (lang: Lang) => ['digest', lang] as const
const TODAY_N = 5

/** Who "get help" reaches: the card's Solution Lead, or the sales head when no Solution Lead covers it (as the server routes it). */
const helpFrom = (card: Card, nameOf: (id: string) => string) => (card.solution_lead ? nameOf(card.solution_lead) : 'the sales head')

function useDecide(lang: Lang) {
  const qc = useQueryClient()
  const nameOf = usePersonName()
  return useMutation({
    mutationFn: ({ card, decision, reason }: DecisionVars) =>
      api(`/recs/${encodeURIComponent(card.rec_id)}/decision`, { method: 'POST', body: reason ? { decision, reason } : { decision } }),
    onMutate: async (vars) => {
      await qc.cancelQueries({ queryKey: ['digest'] })
      const prev = qc.getQueryData<Digest>(digestKey(lang))
      qc.setQueryData<Digest>(digestKey(lang), (d) => (d ? applyDecision(d, vars) : d))
      return { prev }
    },
    onError: (err, _vars, ctx) => {
      if (ctx?.prev) qc.setQueryData(digestKey(lang), ctx.prev)
      toast.error(`Not saved: ${err.message}`)
    },
    onSuccess: (_d, vars) =>
      toast.success(
        vars.decision === 'need_lead'
          ? `Sent to ${helpFrom(vars.card, nameOf)}.${vars.card.solution_lead ? '' : ' No Solution Lead covers this kind of card, so the sales head picks it up.'}`
          : DONE[vars.decision],
      ),
    onSettled: () => {
      qc.invalidateQueries({ queryKey: ['digest'] })
      qc.invalidateQueries({ queryKey: ['whatsapp'] })
      qc.invalidateQueries({ queryKey: ['dashboard'] }) // the head's escalation list and counts
    },
  })
}

function NotNowForm({ onSubmit, onCancel }: { onSubmit: (reason: string) => void; onCancel: () => void }) {
  const [picked, setPicked] = useState<string | null>(null)
  const [other, setOther] = useState('')
  const reason = (other.trim() || picked) ?? ''
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault()
        if (reason) onSubmit(reason)
      }}
      className="flex flex-col gap-3"
    >
      <fieldset>
        <legend className="mb-2 text-sm font-medium">Why not now? (required)</legend>
        <div className="flex flex-wrap gap-1.5">
          {NOT_NOW_REASONS.map((r) => (
            <button
              key={r}
              type="button"
              aria-pressed={picked === r}
              onClick={() => setPicked(picked === r ? null : r)}
              className={cn(
                'rounded-full border px-3 py-1.5 text-xs transition-colors',
                picked === r ? 'border-primary bg-primary text-primary-foreground' : 'hover:border-primary/50',
              )}
            >
              {r}
            </button>
          ))}
        </div>
      </fieldset>
      <div className="flex flex-col gap-1.5">
        <Label htmlFor="other-reason" className="text-xs text-muted-foreground">
          Or in your words
        </Label>
        <Textarea id="other-reason" rows={2} maxLength={300} value={other} onChange={(e) => setOther(e.target.value)} />
      </div>
      <div className="flex justify-end gap-2">
        <Button type="button" variant="ghost" size="sm" onClick={onCancel}>
          Cancel
        </Button>
        <Button type="submit" size="sm" disabled={!reason}>
          Snooze card
        </Button>
      </div>
    </form>
  )
}

type CardProps = {
  card: Card
  selected: boolean
  onSelect: () => void
  onDecide: (decision: Decision, reason?: string) => void
  notNowOpen: boolean
  setNotNowOpen: (o: boolean) => void
  onFlag: () => void
  sparkRef: (h: ClickSparkHandle | null) => void
  provGp: ReturnType<typeof provOf>
}

function DigestCard({ card, selected, onSelect, onDecide, notNowOpen, setNotNowOpen, onFlag, sparkRef, provGp }: CardProps) {
  const { theme } = usePrefs()
  const accepted = card.state === 'accepted'
  const contacted = card.state === 'contacted'
  const isSeller = useUser().role === 'seller' // the Solution Lead is who this asks for, so only sellers ask
  const nameOf = usePersonName()
  return (
    <SpotlightCard
      theme={theme}
      proximity={0}
      intensity={0.1}
      borderGlow={0.4}
      spotlightColor="var(--primary)"
      className={cn(
        'rounded-xl border-2 transition-colors',
        selected ? 'border-success' : 'border-transparent',
        accepted && 'bg-success-panel/40',
      )}
      style={{ '--spotlight-card-surface': 'var(--card)', '--spotlight-card-border': 'var(--border)', '--spotlight-card-shadow': 'none' } as CSSProperties}
    >
      <article
        id={`card-${card.rec_id}`}
        tabIndex={selected ? 0 : -1}
        onFocus={onSelect}
        onClick={onSelect}
        aria-label={`${contextTitle(card)}: ${actionTitle(card)}`}
        className="flex flex-col gap-3 p-4 outline-none sm:p-5"
      >
        <div className="flex flex-wrap items-start justify-between gap-2">
          <div className="min-w-0">
            <Link
              to={`/accounts/${encodeURIComponent(card.party_id)}`}
              className="text-[15px] font-semibold hover:underline"
              onClick={(e) => e.stopPropagation()}
            >
              {contextTitle(card)}
            </Link>
            <p className="mt-0.5 text-[15px] leading-snug">
              {actionTitle(card)}
              <span className="text-muted-foreground"> · est. gross profit </span>
              <span className="num font-semibold">{formatINR(card.est_gp)}</span>
              <Prov kind={provGp} />
              <span className="text-muted-foreground"> · {card.credit_days}-day terms</span>
            </p>
          </div>
          <div className="flex flex-col items-end gap-0.5 text-right">
            <span className="num text-lg leading-none font-semibold text-success">{formatINR(card.priority)}</span>
            <span className="text-[11px] text-muted-foreground">profit per day of cash</span>
          </div>
        </div>

        <ReasonText text={card.reason_text} exploration={card.exploration} />
        <GuardrailChips card={card} />
        <CardTimeToClose card={card} />

        <div className="flex flex-wrap items-center justify-between gap-3 border-t pt-3">
          <div className="flex items-center gap-3">
            <DueLine card={card} />
            <span className="hidden text-xs text-muted-foreground sm:inline">{ENGINE_LABEL[card.engine]}</span>
          </div>
          <div className="grid w-full grid-cols-2 gap-2 sm:flex sm:w-auto sm:flex-wrap">
            {contacted ? (
              <Button className="h-11 bg-success text-success-foreground hover:bg-success/90 sm:h-9" onClick={() => onDecide('won')}>
                <Trophy aria-hidden /> Mark won
              </Button>
            ) : accepted ? (
              <Button className="h-11 sm:h-9" onClick={() => onDecide('contacted')}>
                <PhoneCall aria-hidden /> Log first contact
              </Button>
            ) : (
              <>
                <div>
                  <ClickSpark ref={sparkRef} sparkColor={['#15803d', '#4fcf7f']} sparkCount={10} sparkRadius={26}>
                    <Button
                      className="h-11 w-full bg-success text-success-foreground hover:bg-success/90 sm:h-9 sm:w-auto"
                      onClick={() => onDecide('accept')}
                      aria-keyshortcuts="a"
                    >
                      <Check aria-hidden /> Accept
                    </Button>
                  </ClickSpark>
                </div>
                <Popover open={notNowOpen} onOpenChange={setNotNowOpen}>
                  <PopoverTrigger asChild>
                    <Button variant="outline" className="h-11 sm:h-9" aria-keyshortcuts="n">
                      Not now + reason
                    </Button>
                  </PopoverTrigger>
                  <PopoverContent className="w-80" align="end">
                    <NotNowForm
                      onCancel={() => setNotNowOpen(false)}
                      onSubmit={(reason) => {
                        setNotNowOpen(false)
                        onDecide('not_now', reason)
                      }}
                    />
                  </PopoverContent>
                </Popover>
                {!isSeller ? null : card.state !== 'reassigned' ? (
                  <Button variant="outline" className="h-11 sm:h-9" onClick={() => onDecide('need_lead')} aria-keyshortcuts="l">
                    <UserRoundCog aria-hidden /> {card.solution_lead ? 'Need Solution Lead' : 'Ask the sales head'}
                  </Button>
                ) : (
                  <span className="self-center text-xs text-muted-foreground">With {card.solution_lead ? nameOf(card.solution_lead) : 'the sales head'}</span>
                )}
              </>
            )}
            <Button variant="ghost" className="h-11 sm:h-9" onClick={onFlag} aria-label="Flag bad recommendation" aria-keyshortcuts="f">
              <Flag aria-hidden />
              <span className="sm:hidden">Flag</span>
            </Button>
          </div>
        </div>
      </article>
    </SpotlightCard>
  )
}

/** WhatsApp marks *bold*; we render that as <strong>, everything else as plain text. */
function WaLine({ line }: { line: string }) {
  const parts = line.split(/(\*[^*\n]+\*)/g)
  return (
    <>
      {parts.map((p, i) => (p.length > 2 && p.startsWith('*') && p.endsWith('*') ? <strong key={i}>{p.slice(1, -1)}</strong> : <span key={i}>{p}</span>))}
    </>
  )
}

function WhatsAppPreview({ userId, lang }: { userId: string; lang: Lang }) {
  const q = useQuery({
    queryKey: ['whatsapp', userId, lang],
    queryFn: ({ signal }) =>
      api<unknown>(`/whatsapp/${encodeURIComponent(userId)}${qs({ lang })}`, { signal }).then((d) =>
        typeof d === 'string' ? d : String((d as { text?: string; message?: string })?.text ?? (d as { message?: string })?.message ?? ''),
      ),
  })
  return (
    <div className="mx-auto w-full max-w-[320px]">
      <div className="rounded-[2.4rem] border-[10px] border-[#1f2937] bg-[#1f2937] shadow-xl dark:border-[#2c3646] dark:bg-[#2c3646]">
        <div className="overflow-hidden rounded-[1.7rem] bg-[#efeae2] dark:bg-[#0b141a]">
          <div className="flex items-center gap-2 bg-[#075e54] px-4 pt-5 pb-3 text-white dark:bg-[#202c33]">
            <span className="grid size-8 place-items-center rounded-full bg-white/20 text-xs font-semibold" aria-hidden>
              GS
            </span>
            <div className="leading-tight">
              <p className="text-sm font-medium">GapSense digest</p>
              <p className="text-[11px] opacity-80">Preview only, nothing is sent</p>
            </div>
          </div>
          <div className="h-[460px] overflow-y-auto p-3">
            {q.isPending ? (
              <BlockSkeleton rows={2} />
            ) : q.isError ? (
              <ErrorState error={q.error} onRetry={() => q.refetch()} />
            ) : (
              <div className="ml-auto max-w-[92%] rounded-lg rounded-tr-none bg-[#d9fdd3] px-3 py-2 text-[13px] leading-relaxed whitespace-pre-wrap text-[#111b21] shadow-sm dark:bg-[#005c4b] dark:text-[#e9edef]" lang={lang}>
                {q.data ? q.data.split('\n').map((l, i) => (
                  <div key={i}>
                    <WaLine line={l} />
                  </div>
                )) : 'No digest today.'}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

function FlagDialog({ card, onClose }: { card: Card | null; onClose: () => void }) {
  const [reason, setReason] = useState('')
  const flag = useMutation({
    mutationFn: (v: { card: Card; reason: string }) => api(`/recs/${encodeURIComponent(v.card.rec_id)}/flag`, { method: 'POST', body: { reason: v.reason } }),
    onSuccess: () => {
      toast.success('Flagged. The sales head reviews flagged cards weekly.')
      setReason('')
      onClose()
    },
    onError: (err) => toast.error(`Not flagged: ${err.message}`),
  })
  return (
    <Dialog open={card !== null} onOpenChange={(o) => !o && onClose()}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Flag a bad recommendation</DialogTitle>
          <DialogDescription>{card ? `${contextTitle(card)}: ${actionTitle(card)}` : ''}</DialogDescription>
        </DialogHeader>
        <form
          id="flag-form"
          onSubmit={(e) => {
            e.preventDefault()
            if (card && reason.trim().length >= 3) flag.mutate({ card, reason: reason.trim() })
          }}
          className="flex flex-col gap-1.5"
        >
          <Label htmlFor="flag-reason">What is wrong with it?</Label>
          <Textarea id="flag-reason" rows={3} maxLength={500} value={reason} onChange={(e) => setReason(e.target.value)} autoFocus />
        </form>
        <DialogFooter>
          <Button variant="ghost" onClick={onClose}>
            Cancel
          </Button>
          <Button type="submit" form="flag-form" disabled={reason.trim().length < 3 || flag.isPending}>
            Flag card
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}

const isTyping = (t: EventTarget | null) =>
  t instanceof HTMLElement && (t.isContentEditable || ['INPUT', 'TEXTAREA', 'SELECT'].includes(t.tagName) || t.closest('[role="dialog"]') !== null)

export default function DigestPage() {
  const me = useUser()
  const { lang } = usePrefs()
  const navigate = useNavigate()
  const digest = useQuery({
    queryKey: digestKey(lang),
    queryFn: ({ signal }) => api<Digest>(`/digest${qs({ limit: 50, lang })}`, { signal }),
  })
  const decide = useDecide(lang)
  const [index, setIndex] = useState(0)
  const [notNowFor, setNotNowFor] = useState<string | null>(null)
  const [flagCard, setFlagCard] = useState<Card | null>(null)
  const sparks = useRef(new Map<string, ClickSparkHandle>())
  const [showBacklog, setShowBacklog] = useState(false)
  const all = useMemo(() => digest.data?.cards ?? [], [digest.data])
  // The deck's digest is the day's top few; the rest is a backlog the seller can open on purpose.
  const cards = useMemo(() => (showBacklog ? all : all.slice(0, TODAY_N)), [all, showBacklog])
  const current = cards[Math.min(index, cards.length - 1)]

  const focusCard = useCallback((i: number, list: Card[]) => {
    const c = list[i]
    if (c) document.getElementById(`card-${c.rec_id}`)?.focus({ preventScroll: false })
  }, [])

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.metaKey || e.ctrlKey || e.altKey || isTyping(e.target) || !cards.length) return
      const i = Math.min(index, cards.length - 1)
      const c = cards[i]
      switch (e.key) {
        case 'j':
          setIndex(Math.min(i + 1, cards.length - 1))
          focusCard(Math.min(i + 1, cards.length - 1), cards)
          break
        case 'k':
          setIndex(Math.max(i - 1, 0))
          focusCard(Math.max(i - 1, 0), cards)
          break
        case 'a':
          if (c.state === 'accepted' || c.state === 'contacted') return
          sparks.current.get(c.rec_id)?.spark()
          decide.mutate({ card: c, decision: 'accept' })
          break
        case 'n':
          if (c.state === 'accepted' || c.state === 'contacted') return
          setNotNowFor(c.rec_id)
          break
        case 'l':
          if (c.state === 'accepted' || c.state === 'contacted' || c.state === 'reassigned' || me.role !== 'seller') return
          decide.mutate({ card: c, decision: 'need_lead' })
          break
        case 'f':
          setFlagCard(c)
          break
        case 'Enter':
          if (e.target === document.getElementById(`card-${c.rec_id}`)) navigate(`/accounts/${encodeURIComponent(c.party_id)}`)
          return
        default:
          return
      }
      e.preventDefault()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [cards, index, decide, focusCard, navigate, me.role])

  const provGp = provOf(digest.data?.provenance, 'est_gp', 'synthetic')
  const isHead = me.role === 'sales_head' // works escalated cards in English, like the rest of the head's screens
  const hasAccounts = NAV.some((n) => n.to === '/accounts' && n.roles.includes(me.role))

  return (
    <div className="grid gap-8 xl:grid-cols-[minmax(0,1fr)_340px]">
      <div className="min-w-0">
        <PageHeader
          title="Today"
          actions={
            <>
              {isHead ? null : <LangToggle className="sm:hidden" />}
              <Sheet>
                <SheetTrigger asChild>
                  <Button variant="outline" className="xl:hidden">
                    <MessageCircle aria-hidden /> WhatsApp preview
                  </Button>
                </SheetTrigger>
                <SheetContent className="w-full overflow-y-auto sm:max-w-md">
                  <SheetHeader>
                    <SheetTitle>WhatsApp digest</SheetTitle>
                    <SheetDescription>What lands on your phone each morning.</SheetDescription>
                    {/* the sheet's overlay covers the header toggle, so the preview carries its own */}
                    <LangToggle className="mt-2 self-start" />
                  </SheetHeader>
                  <div className="px-4 pb-6">
                    <WhatsAppPreview userId={me.user_id} lang={lang} />
                  </div>
                </SheetContent>
              </Sheet>
            </>
          }
        >
          {digest.data && digest.data.total > 0 ? (
            <span>
              Your top <span className="num font-medium text-foreground">{Math.min(TODAY_N, digest.data.total)}</span> today, from{' '}
              <span className="num font-medium text-foreground">{digest.data.total}</span> open, ranked by profit per day of cash tied
              up. Pipeline gross profit <span className="num font-medium text-foreground">{formatINRShort(digest.data.gp_total)}</span>
              <Prov kind={provOf(digest.data.provenance, 'gp_total', 'synthetic')} />
            </span>
          ) : (
            'Ranked by profit per day of cash tied up.'
          )}
        </PageHeader>

        <p className="mb-4 hidden items-center gap-2 text-xs text-muted-foreground md:flex">
          <Keyboard className="size-3.5" aria-hidden />
          <kbd className="rounded border bg-muted px-1">j</kbd>/<kbd className="rounded border bg-muted px-1">k</kbd> move
          <kbd className="rounded border bg-muted px-1">a</kbd> accept
          <kbd className="rounded border bg-muted px-1">n</kbd> not now
          {me.role === 'seller' ? (
            <>
              <kbd className="rounded border bg-muted px-1">l</kbd> get help
            </>
          ) : null}
          <kbd className="rounded border bg-muted px-1">f</kbd> flag
        </p>

        {digest.isPending ? (
          <BlockSkeleton rows={4} />
        ) : digest.isError ? (
          <ErrorState error={digest.error} onRetry={() => digest.refetch()} />
        ) : cards.length === 0 ? (
          isHead ? (
            <EmptyState title="Nothing waiting for you">
              Nothing has reached you yet. Cards no Solution Lead covers come to you when a seller asks for help, or when they sit untouched for 7 business days.
              Press Advance time on the <Link to="/dashboard" className="font-medium text-primary hover:underline">Dashboard</Link> to
              see this.
            </EmptyState>
          ) : me.role === 'solution_lead' ? (
            <EmptyState title="Nothing waiting for you">
              Nothing has reached you yet. Cards come to you when a seller presses Need Solution Lead, or when a card sits untouched
              for 7 business days. To see this in the demo, sign in as head, open Dashboard and press Advance time by 7 days.
            </EmptyState>
          ) : (
            <EmptyState title="Nothing waiting for you">
              New cards arrive after the next engine run.
              {hasAccounts ? ' Accounts you own stay searchable under Accounts.' : ''}
            </EmptyState>
          )
        ) : (
          <ol className="flex flex-col gap-3" aria-label="Recommendation cards, highest priority first">
            {cards.map((c) => (
              <li key={c.rec_id}>
                <DigestCard
                  card={c}
                  selected={c.rec_id === current?.rec_id}
                  onSelect={() => setIndex(cards.indexOf(c))}
                  onDecide={(decision, reason) => decide.mutate({ card: c, decision, reason })}
                  notNowOpen={notNowFor === c.rec_id}
                  setNotNowOpen={(o) => setNotNowFor(o ? c.rec_id : null)}
                  onFlag={() => setFlagCard(c)}
                  sparkRef={(h) => {
                    if (h) sparks.current.set(c.rec_id, h)
                    else sparks.current.delete(c.rec_id)
                  }}
                  provGp={provGp}
                />
              </li>
            ))}
          </ol>
        )}
        {all.length > TODAY_N && (
          <Button variant="ghost" className="mt-3 w-full" onClick={() => setShowBacklog((v) => !v)} aria-expanded={showBacklog}>
            {showBacklog
              ? `Show today's ${TODAY_N} only`
              : `Show backlog (${(digest.data?.total ?? all.length) - TODAY_N} more${all.length < (digest.data?.total ?? 0) ? `, first ${all.length - TODAY_N} loaded` : ''})`}
          </Button>
        )}
      </div>

      <aside className="hidden xl:block" aria-label="WhatsApp digest preview">
        <div className="sticky top-24">
          <h2 className="mb-3 text-sm font-medium">WhatsApp preview</h2>
          <WhatsAppPreview userId={me.user_id} lang={lang} />
        </div>
      </aside>

      <FlagDialog card={flagCard} onClose={() => setFlagCard(null)} />
    </div>
  )
}
