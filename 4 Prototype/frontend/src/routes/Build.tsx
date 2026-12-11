import { useEffect, useState, type CSSProperties } from 'react'
import { Link } from 'react-router'
import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { AlertTriangle, ChevronLeft, ChevronRight, Copy, Info, Loader2, ShieldCheck } from '@/lib/icons'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Switch } from '@/components/ui/switch'
import { Textarea } from '@/components/ui/textarea'
import { Table, TableBody, TableCell, TableFooter, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Tooltip, TooltipContent, TooltipTrigger } from '@/components/ui/tooltip'
import Stepper, { Step } from '@/components/reactbits/Stepper'
import { ErrorState, PageHeader } from '@/components/States'
import { api } from '@/lib/api'
import { addBusinessDays, formatDate, formatINR, humanize, parseDate, toISODate } from '@/lib/format'
import { useToday } from '@/lib/queries'
import { checkGstin, PAN_RE } from '@/lib/gstin'
import { parseSite, SITE_TYPES, type SiteFields } from '@/lib/site'
import type { BomLine, BomResponse, Project } from '@/lib/types'
import { cn } from '@/lib/utils'

const VERIFY_ABOVE = 10_00_000 // ₹10 lakh
const PROTECTION_DAYS = 90

// React Bits Stepper, themed from the app's tokens so it follows light and dark.
const STEPPER_VARS = {
  '--stepper-frame': 'var(--card)',
  '--stepper-frame-edge': 'var(--border)',
  '--stepper-frame-highlight': 'transparent',
  '--stepper-frame-shadow': 'none',
  '--stepper-tile': 'var(--card)',
  '--stepper-tile-edge': 'var(--border)',
  '--stepper-tile-highlight': 'transparent',
  '--stepper-tile-shadow': '0 1px 2px rgb(0 0 0 / 0.08)',
  '--stepper-well': 'var(--muted)',
  '--stepper-track': 'var(--border)',
  '--stepper-ink': 'var(--foreground)',
  '--stepper-muted': 'var(--muted-foreground)',
  '--stepper-faint': 'var(--input)',
  '--stepper-ring': 'var(--ring)',
  '--stepper-solid': 'var(--primary)',
  '--stepper-solid-ink': 'var(--primary-foreground)',
  '--stepper-hover-fill': 'var(--accent)',
} as CSSProperties

const EXAMPLE = 'Office, 3 floors, 40 cameras, 30-day recording, government site'

type Overrides = Partial<SiteFields>

type SiteRead = Partial<SiteFields> & { assumed?: string; error?: string }

/** Server reading -> preview fields; anything the text didn't say (assumed defaults) stays blank to show it wasn't read. */
function serverFields(r: SiteRead): SiteFields {
  const assumed = new Set((r.assumed ?? '').split(',').map((x) => x.trim()))
  const said = <T,>(key: string, v: T | undefined, blank: T) => (assumed.has(key) || v === undefined ? blank : v)
  return {
    site_type: said('site_type', r.site_type, ''),
    cameras: said('cameras', r.cameras, null),
    floors: said('floors', r.floors, null),
    retention_days: said('retention_days', r.retention_days, null),
    government: r.government ?? false,
  }
}

function SiteStep({ text, setText, fields, setOverride, error }: { text: string; setText: (s: string) => void; fields: SiteFields; setOverride: (o: Overrides) => void; error?: string }) {
  const numberField = (key: 'cameras' | 'floors' | 'retention_days', label: string, max: number) => (
    <div className="flex flex-col gap-1.5">
      <Label htmlFor={`f-${key}`}>{label}</Label>
      <Input
        id={`f-${key}`}
        type="number"
        inputMode="numeric"
        min={1}
        max={max}
        value={fields[key] ?? ''}
        onChange={(e) => setOverride({ [key]: Number.isFinite(e.target.valueAsNumber) ? e.target.valueAsNumber : null })}
      />
    </div>
  )
  return (
    <div className="grid gap-6 lg:grid-cols-[minmax(0,1.2fr)_minmax(0,1fr)]">
      <div className="flex flex-col gap-2">
        <Label htmlFor="site-desc">Describe the site in your own words</Label>
        <Textarea id="site-desc" rows={5} value={text} onChange={(e) => setText(e.target.value)} placeholder="Type the site here, or use the example below" maxLength={2000} className="text-base" />
        <button type="button" onClick={() => setText(EXAMPLE)} className="self-start text-left text-xs text-primary hover:underline">
          Use the example: {EXAMPLE}
        </button>
        {error ? (
          <p role="status" className="flex items-start gap-1.5 text-sm text-destructive">
            <AlertTriangle className="mt-0.5 size-4 shrink-0" aria-hidden /> {error}
          </p>
        ) : null}
      </div>
      <fieldset className="flex flex-col gap-3 rounded-lg bg-muted/60 p-4">
        <legend className="sr-only">What we understood</legend>
        <p className="text-sm font-medium">What we understood</p>
        <p className="-mt-2 text-xs text-muted-foreground">
          What the builder read from your words (number words, Hindi and typos included). Edit a field only to override it.
        </p>
        <div className="grid grid-cols-2 gap-3">
          <div className="col-span-2 flex flex-col gap-1.5">
            <Label htmlFor="f-type">Site type</Label>
            <select
              id="f-type"
              value={fields.site_type}
              onChange={(e) => setOverride({ site_type: e.target.value })}
              className="h-9 rounded-md border border-input bg-card px-3 text-sm"
            >
              <option value="">Choose…</option>
              {SITE_TYPES.map((t) => (
                <option key={t} value={t}>
                  {humanize(t)}
                </option>
              ))}
            </select>
          </div>
          {numberField('cameras', 'Cameras', 2000)}
          {numberField('floors', 'Floors', 100)}
          {numberField('retention_days', 'Recording days', 365)}
          <div className="flex flex-col justify-end gap-1.5">
            <Label htmlFor="f-gov" className="flex items-center justify-between gap-2 rounded-md border bg-card px-3 py-2">
              Government site
              <Switch id="f-gov" checked={fields.government} onCheckedChange={(v) => setOverride({ government: v })} />
            </Label>
          </div>
        </div>
        {fields.government ? (
          <p className="flex items-start gap-1.5 text-xs text-muted-foreground">
            <ShieldCheck className="mt-0.5 size-3.5 shrink-0 text-success" aria-hidden />
            Government sites get STQC-certified cameras only.
          </p>
        ) : null}
      </fieldset>
    </div>
  )
}

const SITE_LABEL: Record<string, string> = {
  resolution_mp: 'Resolution (MP)', avg_run_m: 'Average cable run (m)', backup_min: 'UPS backup (min)', hours_per_day: 'Hours per day',
  retention_days: 'Recording days', is_government: 'Government site', outdoor_cameras: 'Outdoor cameras', assumed: 'Assumed defaults',
  codec: 'Codec', site_type: 'Site type', floors: 'Floors', cameras: 'Cameras',
}

/** The server lists assumed fields as raw names ("hours_per_day, codec"); show their labels instead. */
const fieldLabels = (v: unknown) =>
  (Array.isArray(v) ? v.map(String) : String(v).split(','))
    .map((x) => x.trim())
    .filter(Boolean)
    .map((x) => SITE_LABEL[x] ?? humanize(x))
    .join(', ')

const ASSUMED_WARNING = /^assumed defaults:/i

const lineName = (l: BomLine) => (l.name.startsWith(l.brand) ? l.name : `${l.brand} ${l.name}`)

/** The quote as plain text, ready to paste into WhatsApp or an email to the end customer. */
function quoteText(bom: BomResponse) {
  const row = (l: BomLine) => `- ${lineName(l)} × ${l.qty}: ${formatINR(l.line_value)}`
  const once = bom.lines.filter((l) => !l.recurring)
  const yearly = bom.lines.filter((l) => l.recurring)
  return [
    `Site: ${String(bom.site.desc ?? '')}`.trim(),
    '',
    'One-time (hardware and cabling, installation not included):',
    ...once.map(row),
    `Total: ${formatINR(bom.hardware_total)}`,
    ...(yearly.length ? ['', 'Every year:', ...yearly.map(row), `Total: ${formatINR(bom.recurring_total)} a year`] : []),
  ].join('\n')
}

function BomStep({ bom }: { bom: BomResponse }) {
  const share = bom.partner_recurring_share
  const once = bom.lines.filter((l) => !l.recurring)
  const yearly = bom.lines.filter((l) => l.recurring)
  const yourShare = share <= 1 ? bom.recurring_total * share : share
  const copy = () =>
    navigator.clipboard.writeText(quoteText(bom)).then(
      () => toast.success('Quote copied. Paste it into WhatsApp or an email.'),
      () => toast.error('Could not copy. Select the table and copy it instead.'),
    )
  // The "Assumed defaults" chip above already lists these, so the matching warning line would repeat it.
  const warnings = bom.warnings.filter((w) => !ASSUMED_WARNING.test(w))
  return (
    <div className="flex flex-col gap-4">
      <dl className="grid grid-cols-2 gap-2 sm:grid-cols-4">
        {[
          ['Order value', formatINR(bom.hardware_total + bom.recurring_total), `${bom.lines.length} lines`],
          ['One-time', formatINR(bom.hardware_total), `${once.length} hardware and cabling lines`],
          ['Every year', formatINR(bom.recurring_total), yearly.length ? 'AMC and monitoring' : 'No yearly services'],
          ['Yours each year', formatINR(yourShare), 'Renews through you first'],
        ].map(([k, v, note], i) => (
          <div key={k} className={cn('rounded-lg border p-3', i === 3 && 'border-success/30 bg-success-panel text-success-ink')}>
            <dt className={cn('text-xs', i === 3 ? '' : 'text-muted-foreground')}>{k}</dt>
            <dd className="num text-lg font-semibold">{v}</dd>
            <dd className={cn('text-xs', i === 3 ? '' : 'text-muted-foreground')}>{note}</dd>
          </div>
        ))}
      </dl>
      <ul className="flex flex-wrap gap-1.5" aria-label="Site as read by the builder">
        {Object.entries(bom.site)
          .filter(([k, v]) => k !== 'desc' && !(k === 'assumed' && !fieldLabels(v)))
          .map(([k, v]) => (
            <li key={k} className="rounded-md bg-muted px-2 py-1 text-xs">
              {SITE_LABEL[k] ?? humanize(k)}:{' '}
              <span className="font-medium">
                {typeof v === 'boolean' ? (v ? 'yes' : 'no') : k === 'assumed' || Array.isArray(v) ? fieldLabels(v) : String(v)}
              </span>
            </li>
          ))}
      </ul>
      {warnings.length ? (
        <ul className="flex flex-col gap-1.5" aria-label="Warnings">
          {warnings.map((w) => (
            <li key={w} className="flex items-start gap-2 rounded-md bg-warning-panel px-3 py-2 text-sm text-warning-ink">
              <AlertTriangle className="mt-0.5 size-4 shrink-0" aria-hidden /> {w}
            </li>
          ))}
        </ul>
      ) : null}
      <div className="overflow-x-auto rounded-lg border">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Item</TableHead>
              <TableHead className="text-right">Qty</TableHead>
              <TableHead className="text-right">Your price</TableHead>
              <TableHead className="text-right">Line total</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {(
              [
                ['One-time: hardware and cabling', once],
                ['Every year: services', yearly],
              ] as const
            ).flatMap(([title, ls]) =>
              ls.length
                ? [
                    <TableRow key={title} className="bg-muted/50 hover:bg-muted/50">
                      <TableCell colSpan={4} className="py-1.5 text-xs font-medium text-muted-foreground">
                        {title}
                      </TableCell>
                    </TableRow>,
                    ...ls.map((l) => (
                  <TableRow key={`${l.slot}-${l.sku}`}>
                    <TableCell className="max-w-[340px] whitespace-normal">
                      <div className="flex items-start gap-1.5">
                        <div className="min-w-0">
                          <p className="font-medium">
                            {lineName(l)}
                          </p>
                          <p className="text-xs text-muted-foreground">
                            {humanize(l.slot)}{' '}
                            {l.recurring ? <span className="ml-1.5 rounded bg-info-panel px-1.5 py-px text-info-ink">yearly</span> : null}
                          </p>
                        </div>
                        <Tooltip>
                          <TooltipTrigger asChild>
                            <button type="button" className="mt-0.5 shrink-0 rounded text-muted-foreground hover:text-foreground" aria-label={`Why ${l.name}: ${l.why}`}>
                              <Info className="size-4" aria-hidden />
                            </button>
                          </TooltipTrigger>
                          <TooltipContent className="max-w-72">{l.why}</TooltipContent>
                        </Tooltip>
                      </div>
                    </TableCell>
                    <TableCell className="num text-right">{l.qty}</TableCell>
                    <TableCell className="num text-right">{formatINR(l.unit_price)}</TableCell>
                    <TableCell className="num text-right font-medium">{formatINR(l.line_value)}</TableCell>
                  </TableRow>
                    )),
                  ]
                : [],
            )}
          </TableBody>
          <TableFooter>
            <TableRow>
              <TableCell colSpan={3}>One-time: hardware and cabling (installation not included)</TableCell>
              <TableCell className="num text-right">{formatINR(bom.hardware_total)}</TableCell>
            </TableRow>
            <TableRow>
              <TableCell colSpan={3}>Recurring, per year</TableCell>
              <TableCell className="num text-right">{formatINR(bom.recurring_total)}</TableCell>
            </TableRow>
          </TableFooter>
        </Table>
      </div>
      <div className="flex flex-wrap items-center justify-between gap-2">
        <p className="text-xs text-muted-foreground">Prices are your partner prices. Hover the i for why each line is there.</p>
        <Button type="button" variant="outline" onClick={copy}>
          <Copy aria-hidden /> Copy quote
        </Button>
      </div>
    </div>
  )
}

type Reg = { end_customer: string; tax_id: string; install_date: string }

const normTaxId = (v: string) => v.toUpperCase().replace(/[\s.\-/]/g, '')

function taxIdError(v: string): string | null {
  const t = normTaxId(v)
  if (!t) return 'Enter the end customer’s GSTIN or PAN.'
  if (t.length === 15) {
    const c = checkGstin(t)
    if (c.ok) return null
    return c.reason === 'checksum' ? `This GSTIN fails its check character (last character should be ${c.expected}). Check for a typo.` : 'This is not a valid GSTIN.'
  }
  if (t.length === 10) return PAN_RE.test(t) ? null : 'This is not a valid PAN.'
  return 'A GSTIN has 15 characters, a PAN 10.'
}

function RegisterStep({ reg, setReg, total, showErrors, today }: { reg: Reg; setReg: (r: Reg) => void; total: number; showErrors: boolean; today: string }) {
  const taxErr = taxIdError(reg.tax_id)
  const until = (() => {
    const d = parseDate(today)
    d.setDate(d.getDate() + PROTECTION_DAYS)
    return formatDate(toISODate(d))
  })()
  return (
    <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,0.9fr)]">
      <div className="flex flex-col gap-4">
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="r-name">End customer name</Label>
          <Input id="r-name" required autoComplete="organization" value={reg.end_customer} onChange={(e) => setReg({ ...reg, end_customer: e.target.value })} aria-invalid={showErrors && !reg.end_customer.trim()} />
          {showErrors && !reg.end_customer.trim() ? <p className="text-xs text-destructive">Enter the end customer’s name.</p> : null}
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="r-tax">GSTIN or PAN</Label>
          <Input
            id="r-tax"
            required
            autoCapitalize="characters"
            spellCheck={false}
            value={reg.tax_id}
            onChange={(e) => setReg({ ...reg, tax_id: e.target.value.toUpperCase() })}
            aria-invalid={(showErrors || reg.tax_id.length >= 10) && !!taxErr}
            aria-describedby="r-tax-help"
            className="num tracking-wide"
          />
          <p id="r-tax-help" className={cn('text-xs', (showErrors || reg.tax_id.length >= 10) && taxErr ? 'text-destructive' : 'text-muted-foreground')}>
            {(showErrors || reg.tax_id.length >= 10) && taxErr ? taxErr : 'We check the GSTIN’s last character, so typos are caught here.'}
          </p>
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="r-date">Planned install date</Label>
          <Input id="r-date" type="date" required min={today} value={reg.install_date} onChange={(e) => setReg({ ...reg, install_date: e.target.value })} />
        </div>
      </div>
      <div className="flex flex-col gap-3">
        <div className="rounded-lg bg-success-panel p-4 text-success-ink">
          <p className="flex items-center gap-2 font-medium">
            <ShieldCheck className="size-4" aria-hidden /> Protected for {PROTECTION_DAYS} days
          </p>
          <p className="mt-1 text-sm">
            Until about {until}. Leads on this site go to you first for 48–72 hours, then to another partner, then to CNL.
          </p>
        </div>
        {total > VERIFY_ABOVE ? (
          <p className="rounded-lg bg-warning-panel p-4 text-sm text-warning-ink">
            This project is above ₹10 lakh, so the end customer is checked. A Solution Lead verifies registrations above ₹10 lakh
            within 2 business days.
          </p>
        ) : null}
      </div>
    </div>
  )
}

export default function BuildPage() {
  const qc = useQueryClient()
  const [step, setStep] = useState(1)
  const [text, setText] = useState('')
  const [overrides, setOverrides] = useState<Overrides>({})
  const today = useToday()
  // Empty until the partner picks a date: then it follows the demo clock, which may load after the first render.
  const [regIn, setReg] = useState<Reg>({ end_customer: '', tax_id: '', install_date: '' })
  const reg: Reg = { ...regIn, install_date: regIn.install_date || toISODate(addBusinessDays(parseDate(today), 10)) }
  const [showErrors, setShowErrors] = useState(false)
  const [registered, setRegistered] = useState<Project | null>(null)
  // The preview shows the server's own reading (the same parse the BOM uses), so the two can never disagree;
  // the local parse only fills the ~300 ms while the server reading is on its way.
  const [debounced, setDebounced] = useState('')
  useEffect(() => {
    const id = setTimeout(() => setDebounced(text), 300)
    return () => clearTimeout(id)
  }, [text])
  const read = useQuery({
    queryKey: ['site-read', debounced],
    queryFn: ({ signal }) => api<SiteRead>('/site/read', { method: 'POST', body: { site_desc: debounced }, signal }),
    enabled: debounced.trim().length > 0,
    placeholderData: keepPreviousData,
    staleTime: Infinity,
  })
  const current = text.trim().length > 0 && debounced === text && read.data && !read.isPlaceholderData ? read.data : null
  const readError = current?.error
  const fields: SiteFields = { ...(current && !current.error ? serverFields(current) : parseSite(text)), ...overrides }
  // The server reads the free text itself (bom.py understands more than the preview: number words, Hindi,
  // typos). Send only what the partner edited, so the preview can never overrule the server's reading.
  const edited = Object.fromEntries(Object.entries(overrides).filter(([, v]) => v !== null && v !== ''))
  const site = { ...(text.trim() ? { site_desc: text.trim() } : {}), ...edited }

  const bom = useMutation({
    mutationFn: () => api<BomResponse>('/bom', { method: 'POST', body: site }),
    onSuccess: () => setStep(2),
    onError: (err) => toast.error(err.message),
  })
  const register = useMutation({
    mutationFn: () =>
      api<Project>('/projects', {
        method: 'POST',
        body: {
          end_customer: reg.end_customer.trim(),
          customer_tax_id: normTaxId(reg.tax_id),
          install_date: reg.install_date,
          ...site,
        },
      }),
    onSuccess: (p) => {
      setRegistered(p)
      setStep(4)
      qc.invalidateQueries({ queryKey: ['projects'] })
      toast.success('Project registered.')
    },
    onError: (err) => toast.error(err.message),
  })

  const canBuild = (text.trim().length > 0 && !(readError && !overrides.cameras)) || Boolean(overrides.cameras)
  const total = bom.data ? bom.data.hardware_total + bom.data.recurring_total : 0
  const regValid = reg.end_customer.trim() && !taxIdError(reg.tax_id) && reg.install_date

  const restart = () => {
    setStep(1)
    setText('')
    setOverrides({})
    setRegistered(null)
    setShowErrors(false)
    setReg({ end_customer: '', tax_id: '', install_date: '' })
    bom.reset()
    register.reset()
  }

  return (
    <div className="mx-auto max-w-5xl">
      <PageHeader title="Design a site">Describe the site, get the full bill of materials at your prices, and register the project to protect it.</PageHeader>
      <Stepper
        step={step}
        onStepChange={setStep}
        linear
        showFooter={false}
        width="100%"
        radius={16}
        theme="light"
        style={STEPPER_VARS}
        completedContent={
          registered ? (
            <div className="flex flex-col items-start gap-3 py-4">
              <p className="flex items-center gap-2 text-lg font-semibold">
                <ShieldCheck className="size-5 text-success" aria-hidden /> {registered.end_customer} is registered
              </p>
              <p className="text-sm text-muted-foreground">
                {registered.status === 'registered'
                  ? `Status: registered until ${formatDate(registered.expires_at)}.`
                  : 'Status: pending verification. A Solution Lead verifies registrations above ₹10 lakh within 2 business days.'}{' '}
                First come, first served: if another partner registered this end customer earlier, theirs takes precedence and
                a Solution Lead will contact you.
              </p>
              <div className="flex gap-2">
                <Button asChild>
                  <Link to="/projects">See my projects</Link>
                </Button>
                <Button variant="outline" onClick={restart}>
                  Design another site
                </Button>
              </div>
            </div>
          ) : null
        }
      >
        <Step title="Describe the site">
          <SiteStep text={text} setText={setText} fields={fields} error={overrides.cameras ? undefined : readError} setOverride={(o) => setOverrides((p) => ({ ...p, ...o }))} />
          <div className="mt-5 flex justify-end">
            <Button size="lg" disabled={!canBuild || bom.isPending} onClick={() => bom.mutate()}>
              {bom.isPending ? <Loader2 className="animate-spin" aria-hidden /> : null}
              Get the full BOM <ChevronRight aria-hidden />
            </Button>
          </div>
        </Step>
        <Step title="Full BOM">
          {bom.data ? <BomStep bom={bom.data} /> : bom.isError ? <ErrorState error={bom.error} /> : null}
          <div className="mt-5 flex justify-between">
            <Button variant="ghost" onClick={() => setStep(1)}>
              <ChevronLeft aria-hidden /> Change the site
            </Button>
            <Button size="lg" disabled={!bom.data} onClick={() => setStep(3)}>
              Register this project <ChevronRight aria-hidden />
            </Button>
          </div>
        </Step>
        <Step title="Register">
          <form
            onSubmit={(e) => {
              e.preventDefault()
              setShowErrors(true)
              if (regValid) register.mutate()
            }}
            noValidate
          >
            <RegisterStep reg={reg} setReg={setReg} total={total} showErrors={showErrors} today={today} />
            <div className="mt-5 flex justify-between">
              <Button type="button" variant="ghost" onClick={() => setStep(2)}>
                <ChevronLeft aria-hidden /> Back to BOM
              </Button>
              <Button type="submit" size="lg" disabled={register.isPending}>
                {register.isPending ? <Loader2 className="animate-spin" aria-hidden /> : <ShieldCheck aria-hidden />}
                Register project
              </Button>
            </div>
          </form>
        </Step>
      </Stepper>
    </div>
  )
}
