import { Bar, BarChart, Cell, LabelList, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Prov } from '@/components/Prov'
import { BlockSkeleton, ErrorState, More, Section } from '@/components/States'
import { formatCr, formatInt, humanize } from '@/lib/format'
import { provOf } from '@/lib/prov'
import { useBusinessCase } from '@/lib/queries'
import { cn } from '@/lib/utils'

// Deck slide 12 / A7. Two different downside numbers are kept apart on purpose: the worst
// *scenario* is a full-year outcome; the committed cost if CNL stops at month 6 is build + running cost, no gain assumed.

const DECK_MAX_LOSS_CR = 0.9 // deck slide 12, used only when the API does not send it

type Scenario = { name: string; lift_pct: number; result_cr: number; annuity_contracts?: number }

const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1)

/** "2% lift, 100 AMCs": worst and conservative share a lift, so the AMC count tells them apart. */
function scenarioDetail(s: Scenario): string {
  const bits = [s.lift_pct ? `${s.lift_pct}% lift` : null, s.annuity_contracts !== undefined ? `${formatInt(s.annuity_contracts)} AMCs` : null]
  return bits.filter(Boolean).join(', ')
}

function ScenarioTick({ x, y, payload }: { x?: number; y?: number; payload?: { value?: string } }) {
  const [name, detail] = String(payload?.value ?? '').split(' · ')
  return (
    <text x={x} y={y} textAnchor="middle" fontSize={12} fill="var(--muted-foreground)">
      <tspan x={x} dy={12} fontWeight={500} fill="var(--foreground)">
        {name}
      </tspan>
      {detail ? (
        <tspan x={x} dy={15}>
          {detail}
        </tspan>
      ) : null}
    </text>
  )
}


export function BusinessCasePanel({ detailed = false }: { detailed?: boolean }) {
  const q = useBusinessCase()
  if (q.isPending) return <BlockSkeleton rows={2} />
  if (q.isError) return <ErrorState error={q.error} onRetry={() => q.refetch()} />
  const bc = q.data
  const prov = (f: string) => provOf(bc.provenance, f, 'assumption')
  const worst = bc.scenarios.reduce((m, s) => (s.result_cr < m.result_cr ? s : m), bc.scenarios[0])
  const best = bc.scenarios.reduce((m, s) => (s.result_cr > m.result_cr ? s : m), bc.scenarios[0])
  const data = bc.scenarios.map((s) => {
    const detail = scenarioDetail(s)
    return { ...s, label: detail ? `${cap(s.name)} · ${detail}` : cap(s.name) }
  })
  const sensitivity = (bc as { solution_margin_sensitivity?: Record<string, number> }).solution_margin_sensitivity
  const sens = sensitivity ? Object.entries(sensitivity).filter(([, v]) => typeof v === 'number') : []
  // incremental_revenue is the revenue the margin is earned on, not a term of the sum, so it stays out of the add-up table
  const partKeys = [...new Set(bc.scenarios.flatMap((s) => Object.keys(s.parts)))].filter((k) => k !== 'incremental_revenue')
  const maxLoss = bc.max_loss_if_stopped_cr ?? DECK_MAX_LOSS_CR

  return (
    <Section title="Business case" aside={<span className="inline-flex items-center gap-1">Annual profit after running cost, ₹ Cr <Prov kind={prov('scenarios')} /></span>}>
      <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_260px]">
        <div className="h-64" role="img" aria-label={`Scenarios: ${data.map((s) => `${s.label} ${formatCr(s.result_cr)}`).join('; ')}`}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data} margin={{ top: 24, right: 8, bottom: 16, left: 8 }}>
              <XAxis dataKey="label" tick={<ScenarioTick />} height={36} tickLine={false} axisLine={false} interval={0} />
              {/* Headroom below the lowest bar so a negative bar's label clears the axis labels. */}
              <YAxis hide domain={[(min: number) => Math.min(0, min * 1.6), (max: number) => Math.max(0, max)]} />
              <ReferenceLine y={0} stroke="var(--border)" />
              <Tooltip
                cursor={{ fill: 'var(--muted)' }}
                contentStyle={{ background: 'var(--popover)', border: '1px solid var(--border)', borderRadius: 8, fontSize: 12 }}
                formatter={(v) => [formatCr(Number(v)), 'Result']}
                labelFormatter={(l) => String(l)}
              />
              <Bar dataKey="result_cr" radius={[3, 3, 3, 3]} maxBarSize={72} isAnimationActive={false}>
                {data.map((s) => (
                  <Cell key={s.name} fill={s.result_cr < 0 ? 'var(--warning)' : s.name === best.name ? 'var(--success)' : 'var(--primary)'} />
                ))}
                <LabelList
                  dataKey="result_cr"
                  content={(p) => {
                    const v = Number(p.value)
                    const top = Math.min(Number(p.y), Number(p.y) + Number(p.height))
                    const bottom = Math.max(Number(p.y), Number(p.y) + Number(p.height))
                    return (
                      <text x={Number(p.x) + Number(p.width) / 2} y={v < 0 ? bottom + 15 : top - 7} textAnchor="middle" fontSize={12} fontWeight={600} fill="var(--foreground)">
                        {formatCr(v)}
                      </text>
                    )
                  }}
                />
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
        <dl className="flex flex-col gap-3 text-sm">
          <div className="rounded-lg border p-3">
            <dt className="text-xs text-muted-foreground">Scenario worst case ({scenarioDetail(worst)})</dt>
            <dd className="num text-lg font-semibold">
              {formatCr(worst.result_cr)} <Prov kind={prov('scenarios')} />
            </dd>
            <dd className="text-xs text-muted-foreground">A full year if every assumption goes against us.</dd>
          </div>
          <div className="rounded-lg border border-warning/40 bg-warning-panel p-3 text-warning-ink">
            <dt className="text-xs">Committed cost if stopped at month 6</dt>
            <dd className="num text-lg font-semibold">
              ≈ −₹{maxLoss.toFixed(1)} Cr <Prov kind={prov('max_loss_if_stopped_cr')} />
            </dd>
            <dd className="text-xs">Build plus six months' running cost, with no gain assumed.</dd>
          </div>
          <div className="rounded-lg border p-3">
            <dt className="text-xs text-muted-foreground">Test size per arm</dt>
            <dd className="num text-lg font-semibold">
              {formatInt(bc.sample_size)} accounts <Prov kind={prov('sample_size')} />
            </dd>
          </div>
        </dl>
      </div>

      {detailed && partKeys.length ? (
        <div className="mt-5 overflow-x-auto">
          <table className="w-full text-sm">
            <caption className="mb-2 text-left text-xs text-muted-foreground">How each scenario adds up, ₹ Cr</caption>
            <thead>
              <tr className="border-b text-left text-xs text-muted-foreground">
                <th scope="col" className="py-2 pr-4 font-medium">Line</th>
                {bc.scenarios.map((s) => (
                  <th key={s.name} scope="col" className="py-2 pr-4 text-right font-medium">
                    {cap(s.name)}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {partKeys.map((k) => {
                const annuity = /annuit/i.test(k)
                return (
                  <tr key={k} className={cn('border-b last:border-0', annuity && 'bg-info-panel font-medium text-info-ink')}>
                    <th scope="row" className="py-2 pr-4 text-left font-normal">
                      {humanize(k)}
                      {annuity ? <span className="ml-2 text-xs">recurring AMC and monitoring contracts</span> : null}
                    </th>
                    {bc.scenarios.map((s) => (
                      <td key={s.name} className="num py-2 pr-4 text-right">
                        {s.parts[k] === undefined ? '–' : formatCr(s.parts[k])}
                      </td>
                    ))}
                  </tr>
                )
              })}
              <tr className="font-semibold">
                <th scope="row" className="py-2 pr-4 text-left">
                  Result
                </th>
                {bc.scenarios.map((s) => (
                  <td key={s.name} className="num py-2 pr-4 text-right">
                    {formatCr(s.result_cr)}
                  </td>
                ))}
              </tr>
            </tbody>
          </table>
        </div>
      ) : null}

      {detailed && sens.length ? (
        <p className="mt-4 text-sm">
          Solution margin check: the base case assumes a 10% margin on solution sales. At{' '}
          {sens.map(([m, v], i) => (
            <span key={m}>
              {i > 0 ? (i === sens.length - 1 ? ' and at ' : ', at ') : null}
              {m} it gives <span className="num font-medium">{formatCr(v)}</span>
            </span>
          ))}
          . <Prov kind={prov('scenarios')} />
        </p>
      ) : null}

      {bc.notes.length ? (
        <More label="How these figures are worked out" className="mt-4">
          <ul className="list-disc space-y-1 pl-5">
            {bc.notes.map((n) => (
              <li key={n}>{n}</li>
            ))}
          </ul>
        </More>
      ) : null}
    </Section>
  )
}
