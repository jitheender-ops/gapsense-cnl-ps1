import { Link } from 'react-router'
import { Compass, ShieldAlert } from '@/lib/icons'
import { Badge } from '@/components/ui/badge'
import { Tooltip, TooltipContent, TooltipTrigger } from '@/components/ui/tooltip'
import { SlaPill } from '@/components/Signature'
import { actionTitle, contextTitle, ENGINE_LABEL, FLAG_LABEL, flagHint, stripExplorationTag } from '@/lib/cards'
import { formatINR, formatShortDate, humanize } from '@/lib/format'
import { usePrefs } from '@/lib/prefs'
import { usePersonName } from '@/lib/session'
import type { Card } from '@/lib/types'
import { cn } from '@/lib/utils'

const HOLD = /collect|credit|over_limit|kill|overdue|stock_out|blocked/i

export function GuardrailChips({ card }: { card: Card }) {
  if (!card.guardrail_flags.length && !card.exploration) return null
  return (
    <ul className="flex flex-wrap gap-1.5" aria-label="Safety checks">
      {card.guardrail_flags.map((f) => {
        const hint = flagHint(f, card)
        const badge = (
          <Badge
            variant="outline"
            tabIndex={hint ? 0 : undefined}
            className={cn(
              'rounded-md font-normal',
              hint && 'cursor-help',
              HOLD.test(f) ? 'border-warning/40 bg-warning-panel text-warning-ink' : 'bg-muted/60 text-muted-foreground',
            )}
          >
            {HOLD.test(f) ? <ShieldAlert aria-hidden /> : null}
            {FLAG_LABEL[f] ?? humanize(f)}
          </Badge>
        )
        return (
          <li key={f}>
            {hint ? (
              <Tooltip>
                <TooltipTrigger asChild>{badge}</TooltipTrigger>
                <TooltipContent className="max-w-64">{hint}</TooltipContent>
              </Tooltip>
            ) : (
              badge
            )}
          </li>
        )
      })}
      {card.exploration ? (
        <li>
          <Tooltip>
            <TooltipTrigger asChild>
              <Badge variant="outline" tabIndex={0} className="cursor-help rounded-md border-primary/30 bg-info-panel font-normal text-info-ink">
                <Compass aria-hidden /> Exploration (not ranked)
              </Badge>
            </TooltipTrigger>
            <TooltipContent className="max-w-64">
              Picked to learn about an untested account, not by rank. Its ₹ per day is expected profit after likelihood.
            </TooltipContent>
          </Tooltip>
        </li>
      ) : null}
    </ul>
  )
}

/** Reason text is always rendered as text. Hindi and Telugu templates await native review. */
export function ReasonText({ text, className, exploration }: { text: string; className?: string; exploration?: boolean }) {
  const { lang } = usePrefs()
  const shown = exploration ? stripExplorationTag(text) : text
  return (
    <p className={cn('text-sm leading-relaxed text-muted-foreground', className)} lang={lang}>
      <span className="font-medium text-foreground/80">Why: </span>
      {shown}
      {lang !== 'en' ? <span className="ml-1.5 text-xs italic">(translation pending native-speaker review)</span> : null}
    </p>
  )
}

export function DueLine({ card }: { card: Card }) {
  return (
    <div className="flex items-center gap-2 text-xs">
      <SlaPill stage={card.sla_stage} overdue={card.overdue} />
      <span className={cn(card.overdue ? 'font-medium text-destructive' : 'text-muted-foreground')}>
        {card.overdue ? 'Was due' : 'Due'} {formatShortDate(card.due_at)}
      </span>
    </div>
  )
}

/** Read-only row for account pages and the escalations list. */
export function CardRow({ card, showOwner }: { card: Card; showOwner?: boolean }) {
  const nameOf = usePersonName()
  return (
    <li className="flex flex-col gap-2 rounded-lg border bg-card p-3 sm:flex-row sm:items-start sm:justify-between">
      <div className="min-w-0 space-y-1">
        <Link to={`/accounts/${encodeURIComponent(card.party_id)}`} className="text-sm font-medium hover:underline">
          {contextTitle(card)}
        </Link>
        <p className="text-sm">
          {actionTitle(card)} <span className="text-muted-foreground">· est. gross profit</span>{' '}
          <span className="num font-medium">{formatINR(card.est_gp)}</span>
        </p>
        <ReasonText text={card.reason_text} exploration={card.exploration} className="line-clamp-2 text-xs" />
        <GuardrailChips card={card} />
      </div>
      <div className="flex shrink-0 flex-col items-start gap-1 sm:items-end">
        <DueLine card={card} />
        {showOwner ? (
          <span className="text-xs text-muted-foreground">
            {card.state === 'reassigned' ? `With ${nameOf(card.owner_user)}` : nameOf(card.owner_user)}
            {card.solution_lead && card.solution_lead !== card.owner_user ? ` → ${nameOf(card.solution_lead)}` : ''}
          </span>
        ) : null}
        <span className="text-xs text-muted-foreground">{ENGINE_LABEL[card.engine] ?? card.engine} · {humanize(card.state)}</span>
      </div>
    </li>
  )
}
