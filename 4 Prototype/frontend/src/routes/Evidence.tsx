import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { CartesianGrid, Line, LineChart, ReferenceDot, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { ShieldCheck } from '@/lib/icons'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { BusinessCasePanel } from '@/components/BusinessCase'
import { JsonTables, RowsTable } from '@/components/JsonTables'
import { findRows, isObj, isRows, keyLike, type Obj } from '@/lib/json'
import { Prov } from '@/components/Prov'
import { provOf } from '@/lib/prov'
import { useBusinessCase, useSettings } from '@/lib/queries'
import { BlockSkeleton, EmptyState, ErrorState, More, PageHeader, Section } from '@/components/States'
import { api } from '@/lib/api'
import { formatInt, formatPct } from '@/lib/format'
import { minDetectableLift, sampleSizePerGroup } from '@/lib/power'
import type { Eval, Json } from '@/lib/types'

const W_KEY = /^(w|value_weight|weight)$/i
const P10_KEY = /p.?(at)?.?10|precision/i
const METHOD_KEY = /^(method|name|model)$/i

function TradeOff({ data, currentW }: { data: Json; currentW?: number }) {
  const found = findRows(data, (r) => keyLike(r, W_KEY) !== undefined && keyLike(r, P10_KEY) !== undefined)
  if (!found) {
    return (
      <EmptyState title="No value-weight sweep in the backtest file" className="border-0 p-0">
        Run scripts/backtest_uci.py with the value-weight sweep to fill this chart.
      </EmptyState>
    )
  }
  const wk = keyLike(found.rows[0], W_KEY)
  const pk = keyLike(found.rows[0], P10_KEY)
  if (!wk || !pk) return null
  const points = found.rows
    .map((r) => ({ w: Number(r[wk]), pct: Number(r[pk]) * 100 }))
    .filter((r) => Number.isFinite(r.w) && Number.isFinite(r.pct))
    .sort((a, b) => a.w - b.w)
  if (!points.length) return null
  // The API marks "the model's shortlist re-ordered by cash alone" as w = 'pure_cash'; it is not on the w axis.
  const cashRow = found.rows.find((r) => r[wk] === 'pure_cash')
  const cashPct = cashRow ? Number(cashRow[pk]) * 100 : undefined
  const valueOnly = points[points.length - 1]
  const best = points.reduce((m, r) => (r.pct > m.pct ? r : m), points[0])
  return (
    <div>
      <div className="h-72" role="img" aria-label={`Precision at 10 against value weight: ${points.map((r) => `w ${r.w}: ${r.pct.toFixed(2)}%`).join('; ')}`}>
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={points} margin={{ top: 16, right: 24, bottom: 20, left: 0 }}>
            <CartesianGrid stroke="var(--border)" vertical={false} />
            <XAxis
              dataKey="w"
              type="number"
              domain={[0, 'dataMax']}
              tick={{ fontSize: 12, fill: 'var(--muted-foreground)' }}
              label={{ value: 'Value weight w (0 = propensity only)', position: 'insideBottom', offset: -12, fontSize: 12, fill: 'var(--muted-foreground)' }}
            />
            <YAxis tickFormatter={(v: number) => `${v}%`} tick={{ fontSize: 12, fill: 'var(--muted-foreground)' }} width={48} />
            <Tooltip
              contentStyle={{ background: 'var(--popover)', border: '1px solid var(--border)', borderRadius: 8, fontSize: 12 }}
              formatter={(v) => [`${Number(v).toFixed(2)}%`, 'P@10']}
              labelFormatter={(w) => `w = ${w}`}
            />
            {currentW !== undefined ? (
              <ReferenceLine x={currentW} stroke="var(--primary)" strokeDasharray="4 3" label={{ value: `current w ${currentW}`, position: 'top', fontSize: 11, fill: 'var(--primary)' }} />
            ) : null}
            <Line dataKey="pct" stroke="var(--chart-1)" strokeWidth={2} dot={{ r: 3 }} isAnimationActive={false} />
            <ReferenceDot x={valueOnly.w} y={valueOnly.pct} r={5} fill="var(--warning)" stroke="none" label={{ value: `value only ${valueOnly.pct.toFixed(2)}%`, position: 'left', fontSize: 11, fill: 'var(--warning)' }} />
            {cashPct !== undefined ? (
              <ReferenceLine y={cashPct} stroke="var(--warning)" strokeDasharray="6 4" label={{ value: `shortlist re-ordered by cash ${cashPct.toFixed(2)}%`, position: 'insideBottomLeft', fontSize: 11, fill: 'var(--warning)' }} />
            ) : null}
          </LineChart>
        </ResponsiveContainer>
      </div>
      <p className="mt-2 max-w-prose text-sm text-muted-foreground">
        Best P@10 is {best.pct.toFixed(2)}% at w = {best.w}.{' '}
        {cashPct !== undefined ? <>Re-ordering the model&apos;s own shortlist by cash value alone drops it to {cashPct.toFixed(2)}%; </> : null}
        weighting fully by value (w = {valueOnly.w}) drops it to {valueOnly.pct.toFixed(2)}%. That is why the rank multiplies likelihood by profit net of
        funding, and why w is a slider rather than a constant.
      </p>
    </div>
  )
}

function UciSection({ uci, provKind }: { uci: Json; provKind: ReturnType<typeof provOf> }) {
  const methods = findRows(uci, (r) => keyLike(r, METHOD_KEY) !== undefined && keyLike(r, P10_KEY) !== undefined && keyLike(r, W_KEY) === undefined)
  return (
    <div className="flex flex-col gap-4">
      {methods ? (
        <RowsTable
          rows={methods.rows}
          caption="Paired bootstrap, 95% confidence interval. Highlighted: the shipped method, shown on deck slide 9 (EASE)."
          highlight={(r) => r.shipped === true || r.shipped === 'Yes'}
        />
      ) : null}
      <details className="group">
        <summary className="cursor-pointer text-sm font-medium text-primary">
          Full backtest output <Prov kind={provKind} />
        </summary>
        <div className="mt-3">
          <JsonTables data={uci} />
        </div>
      </details>
    </div>
  )
}

const rowsOf = (v: Json | undefined) => (isRows(v) ? v : null)

/** P@10 given up by the value weight: plain item-kNN against the shipped value-weighted version. */
function shippedCaption(rows: Obj[]): string {
  const p = (id: string) => {
    const r = rows.find((x) => x.method === id)
    return r && typeof r.p_at_10 === 'number' ? r.p_at_10 : undefined
  }
  const plain = p('itemknn')
  const weighted = p('itemknn_value_weighted')
  const cost = plain !== undefined && weighted !== undefined ? Math.max(0, (plain - weighted) * 100).toFixed(1) : '0.1'
  return `Shipped: item-kNN with value weight 0.25. It gives up about ${cost} point of P@10 to put higher-value gaps first.`
}

function MetricKey() {
  return (
    <More label="What P@10, lift and CI mean" className="mt-0">
      <p className="max-w-prose">
        P@10 is the share of the top 10 suggestions that the account went on to buy. Lift is how much higher P@10 is than plain popularity (suggesting
        what sells most). The 95% CI (confidence interval) is the range the true lift very likely sits in.
      </p>
    </More>
  )
}

function SyntheticSection({ synthetic, sealed }: { synthetic: Json; sealed?: string | null }) {
  const s = isObj(synthetic) ? synthetic : {}
  const truth = isObj(s.truth) ? s.truth : {}
  const hash = sealed ?? (typeof truth.sha256 === 'string' ? truth.sha256 : null)
  const matches = truth.sealed_hash_matches === true
  const methods = rowsOf(s.methods)
  const planted = rowsOf(s.planted)
  const gaps = isObj(s.solution_gaps) ? Object.values(s.solution_gaps).find(isObj) : undefined
  return (
    <div className="flex flex-col gap-4">
      {hash ? (
        <div className="flex items-start gap-3 rounded-lg bg-success-panel p-3 text-success-ink">
          <ShieldCheck className="mt-0.5 size-5 shrink-0" aria-hidden />
          <div className="min-w-0">
            <p className="text-sm font-medium">
              Truth file sealed before modelling (SHA-256){matches ? ': re-hashed at scoring time and it matches' : ''}
            </p>
            <p className="font-mono text-xs break-all">{hash}</p>
          </div>
        </div>
      ) : null}
      {methods ? (
        <div className="flex flex-col gap-2">
          <RowsTable rows={methods} caption={shippedCaption(methods)} highlight={(r) => r.shipped === true} />
          <MetricKey />
          <p className="max-w-prose text-xs text-muted-foreground">
            This is a synthetic world, so it shows the method finds the patterns we planted. It does not measure uplift for CNL. Suggestions are made at{' '}
            {String(s.shipped_level ?? 'category')} level.
          </p>
        </div>
      ) : null}
      {planted ? <RowsTable rows={planted} caption="Planted patterns: share of target accounts whose top 10 contained the planted category (higher is better)." /> : null}
      {gaps && typeof gaps.projects === 'number' ? (
        <p className="text-sm">
          Engine 2 found <span className="num font-medium">{formatInt(Number(gaps.found_by_engine2))}</span> of the{' '}
          <span className="num font-medium">{formatInt(gaps.projects)}</span> planted 40+ camera projects without an AMC.
        </p>
      ) : null}
      <details className="group">
        <summary className="cursor-pointer text-sm font-medium text-primary">Full blind-test output</summary>
        <div className="mt-3">
          <JsonTables data={synthetic} skip={['truth', 'methods', 'planted', 'decoy_rows', 'levels', 'planted_recall', 'decoys', 'decoy_slot_share', 'tradeoff']} />
        </div>
      </details>
    </div>
  )
}

function PowerCalculator({ sampleSize }: { sampleSize?: number }) {
  const [baseline, setBaseline] = useState(20)
  const [lift, setLift] = useState(15)
  const [n, setN] = useState(sampleSize ?? 2943)
  const valid = baseline > 0 && baseline < 100 && lift > 0 && baseline * (1 + lift / 100) < 100
  const needed = valid ? sampleSizePerGroup(baseline / 100, lift / 100) : null
  const mde = baseline > 0 && baseline < 100 && n > 1 ? minDetectableLift(n, baseline / 100) : NaN
  return (
    <div className="grid gap-6 md:grid-cols-2">
      <form className="flex flex-col gap-3" onSubmit={(e) => e.preventDefault()} aria-label="Sample size for a given lift">
        <p className="text-sm font-medium">Accounts needed per arm</p>
        <div className="grid grid-cols-2 gap-3">
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="pw-base">Baseline conversion, %</Label>
            <Input id="pw-base" type="number" min={0.1} max={99} step={0.1} value={baseline} onChange={(e) => setBaseline(e.target.valueAsNumber)} />
          </div>
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="pw-lift">Relative lift, %</Label>
            <Input id="pw-lift" type="number" min={0.5} max={300} step={0.5} value={lift} onChange={(e) => setLift(e.target.valueAsNumber)} />
          </div>
        </div>
        <div className="flex flex-wrap gap-2">
          {[15, 10, 5].map((l) => (
            <Button key={l} type="button" size="sm" variant={lift === l && baseline === 20 ? 'default' : 'secondary'} onClick={() => {
                setBaseline(20)
                setLift(l)
              }}>
              20% → {20 + l / 5}% ({l}% relative)
            </Button>
          ))}
        </div>
        <output className="rounded-lg bg-muted px-4 py-3" htmlFor="pw-base pw-lift" aria-live="polite">
          {needed !== null ? (
            <>
              <span className="num text-2xl font-semibold">{formatInt(needed)}</span> <span className="text-sm text-muted-foreground">accounts per arm</span>
              <span className="block text-xs text-muted-foreground">
                to detect {baseline}% → {Number((baseline * (1 + lift / 100)).toFixed(2))}% at 5% significance, 80% power
              </span>
            </>
          ) : (
            <span className="text-sm text-muted-foreground">Enter a baseline between 0 and 100% and a positive lift.</span>
          )}
        </output>
      </form>
      <form className="flex flex-col gap-3" onSubmit={(e) => e.preventDefault()} aria-label="Smallest lift a given test can detect">
        <p className="text-sm font-medium">Smallest lift this test can detect</p>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="pw-n">Accounts per arm</Label>
          <Input id="pw-n" type="number" min={2} step={1} value={n} onChange={(e) => setN(e.target.valueAsNumber)} />
        </div>
        <output className="rounded-lg bg-muted px-4 py-3" htmlFor="pw-n pw-base" aria-live="polite">
          {Number.isFinite(mde) ? (
            <>
              <span className="num text-2xl font-semibold">{formatPct(mde, 1)}</span> <span className="text-sm text-muted-foreground">relative lift</span>
              <span className="block text-xs text-muted-foreground">
                from a {baseline}% baseline: {baseline}% → {(baseline * (1 + mde)).toFixed(1)}%. Smaller effects need a bigger test.
              </span>
            </>
          ) : (
            <span className="text-sm text-muted-foreground">Too few accounts to detect any realistic lift.</span>
          )}
        </output>
      </form>
    </div>
  )
}

export default function EvidencePage() {
  const q = useQuery({ queryKey: ['eval'], queryFn: ({ signal }) => api<Eval>('/eval', { signal }), staleTime: 5 * 60_000 })
  const settings = useSettings()
  const bc = useBusinessCase()
  const w = settings.data?.value_weight ?? 0.25

  const data = q.data
  const uciProv = provOf(data?.provenance, 'uci', 'real')
  const synProv = provOf(data?.provenance, 'synthetic', 'synthetic')
  const synthetic = data?.synthetic
  const syntheticTradeoff = isObj(synthetic) ? synthetic.tradeoff : undefined
  const uciSection = data?.uci ? (
    <Section
      title="Backtest on real sales data: UCI Online Retail II"
      nav="Real-data backtest"
      aside={
        <span className="inline-flex items-center gap-1">
          Train before 1 Sep 2011, test to 9 Dec 2011 <Prov kind={uciProv} />
        </span>
      }
    >
      <UciSection uci={data.uci} provKind={uciProv} />
    </Section>
  ) : null
  const tradeOffSection = (
    <Section
      title="Trade-off: precision against value weight"
      nav="Trade-off"
      aside={
        <span className="inline-flex items-center gap-1">
          {data?.uci ? 'Real sales data' : 'Synthetic CNL world'} <Prov kind={data?.uci ? uciProv : synProv} />
        </span>
      }
    >
      {data?.uci ? (
        <TradeOff data={data.uci} currentW={w} />
      ) : syntheticTradeoff !== undefined ? (
        <TradeOff data={syntheticTradeoff} currentW={w} />
      ) : (
        <p className="text-sm text-muted-foreground">Needs the UCI backtest or the synthetic blind test.</p>
      )}
    </Section>
  )
  const syntheticSection = (
    <Section
      title="Blind test on the synthetic CNL world"
      nav="Blind test"
      aside={
        <span className="inline-flex items-center gap-1">
          Planted patterns, reported once <Prov kind={synProv} />
        </span>
      }
    >
      {synthetic ? (
        <SyntheticSection synthetic={synthetic} sealed={data?.truth_sha256} />
      ) : (
        <EmptyState title="Blind test not run yet" className="border-0 p-0">
          Run the evaluation after building the world; the truth file stays sealed until then.
        </EmptyState>
      )}
    </Section>
  )

  return (
    <div className="flex flex-col gap-5">
      <PageHeader title="Evidence">
        What was tested, how, and how big a field test must be. Real data is marked real; the CNL world is synthetic.
      </PageHeader>

      {q.isPending ? (
        <BlockSkeleton rows={3} />
      ) : q.isError ? (
        <ErrorState error={q.error} onRetry={() => q.refetch()} />
      ) : (
        <>
          {q.data.uci ? (
            <>
              {uciSection}
              {tradeOffSection}
              {syntheticSection}
            </>
          ) : (
            <>
              {syntheticSection}
              {tradeOffSection}
              <p className="rounded-lg border border-dashed px-4 py-3 text-sm text-muted-foreground">
                The real-data backtest (UCI Online Retail II) isn&apos;t loaded on this laptop. Put online_retail_II.xlsx in Downloads or backend/data/uci/ and run ./run_demo.sh again.
              </p>
            </>
          )}
        </>
      )}

      <Section title="How big must the field test be?" nav="Test size" aside={<span className="inline-flex items-center gap-1">Two-sided test, 5% significance, 80% power <Prov kind="assumption" /></span>}>
        <PowerCalculator key={bc.data?.sample_size} sampleSize={bc.data?.sample_size} />
      </Section>

      <BusinessCasePanel detailed />
    </div>
  )
}
