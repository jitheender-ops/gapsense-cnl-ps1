// Response shapes from SPEC.md "API contract". Optional fields marked "assumed" are not in the
// contract table yet; the UI degrades gracefully when they are absent.

export type Role = 'seller' | 'solution_lead' | 'sales_head' | 'finance' | 'partner'
export type Lang = 'en' | 'hi' | 'te'
export type ProvKind = 'real' | 'synthetic' | 'assumption'
export type Provenance = Record<string, ProvKind>

export type Me = {
  user_id: string
  name: string
  role: Role
  party_id: string | null
  branch?: string | null
  csrf_token?: string
}

export type SlaStage = 'T+0' | 'T+1' | 'T+2' | 'T+3' | 'T+7' | 'T+30'
export type Engine = 'cross_sell' | 'solution_gap' | 'renewal'

export type Card = {
  rec_id: string
  party_id: string
  party_name: string
  project_id: string | null
  project_name: string | null
  engine: Engine
  category: string
  sku: string | null
  product_name: string | null
  brand: string | null
  qty: number
  est_value: number
  est_gp: number
  credit_days: number
  priority: number
  annualised_roc: number
  reason_text: string
  facts: Record<string, string | number | boolean>
  guardrail_flags: string[]
  exploration: boolean
  state: string
  created_at: string
  due_at: string
  sla_stage: SlaStage
  overdue: boolean
  owner_user: string
  solution_lead: string | null
}

export type Digest = { cards: Card[]; total: number; gp_total: number; provenance?: Provenance }

export type SourceAccount = {
  src_id: string
  division: string
  raw_name: string
  match_method: string | null
  match_score: number | null
  raw_gstin?: string | null // assumed: needed to show the mistyped GSTIN in the join view
  gstin_fix?: string | null // assumed
}

export type Coverage = { slot: string; owned: boolean }

export type Account360 = {
  party: {
    party_id: string
    legal_name: string
    constitution: string
    kind: string
    segment: string
    city: string
    owner_user: string
    opted_in: boolean
    pan?: string // assumed; otherwise derived from the first GSTIN
  }
  registrations: { gstin: string; state_code: string; state: string; sites: { site_id: string; name: string; city: string; pin: string }[] }[]
  source_accounts: SourceAccount[]
  categories: { category: string; bought: boolean; value_12m: number }[]
  projects: {
    project_id: string
    end_customer: string
    site_desc: string
    template: string
    status: string
    expires_at: string
    clash_with?: string | null
    coverage: Coverage[]
    x_of_n: string
  }[]
  subscriptions: {
    sub_id: string
    kind: string
    product_name: string
    expiry_date: string
    days_to_expiry: number
    reseller_id: string | null
    value: number
  }[]
  credit: { status: 'ok' | 'collect_first' | 'over_limit' | 'kill_switch'; unused_limit: number; overdue_days: number } | null
  open_cards: Card[]
  provenance?: Provenance
}

// Not specified in the contract; we read these fields and tolerate a bare array or {items}.
export type AccountHit = {
  party_id: string
  legal_name: string
  city?: string
  segment?: string
  kind?: string
  source_count?: number
}

export type Dashboard = {
  kpis: { open: number; decided: number; accepted_rate: number; won_gp: number; pipeline_gp: number; overdue: number; escalated: number; suppressed: number }
  by_stage: { stage: string; count: number }[]
  by_engine: { engine: string; count: number; gp: number }[]
  suppressions: { reason: string; count: number }[]
  arms: { arm: string; accounts: number; converted: number }[]
  sellers: { user_id: string; name: string; open: number; overdue: number; decided: number; accept_rate: number }[]
  escalations: Card[]
  provenance?: Provenance
}

export type Settings = Record<string, number>

export type BomLine = {
  slot: string
  category: string
  sku: string
  brand: string
  name: string
  qty: number
  unit_price: number
  line_value: number
  recurring: boolean
  why: string
}
export type BomResponse = {
  site: Record<string, string | number | boolean>
  lines: BomLine[]
  hardware_total: number
  recurring_total: number
  partner_recurring_share: number
  warnings: string[]
}

export type Project = {
  project_id: string
  end_customer: string
  site_desc: string
  template: string
  status: string
  registered_at: string
  expires_at: string
  est_value: number
  x_of_n: string
}

export type Renewal = {
  sub_id: string
  kind: string
  product_name: string
  expiry_date: string
  days_to_expiry: number
  value: number
  end_customer?: string
}

export type StewardItem = {
  id: number
  src_id: string
  raw_name: string
  division: string
  raw_gstin: string | null
  pin: string | null
  candidate_party_id: string
  candidate_name: string
  score: number
  gstin_fix: string | null
}

export type BusinessCase = {
  scenarios: { name: string; lift_pct: number; result_cr: number; parts: Record<string, number> }[]
  sample_size: number
  notes: string[]
  max_loss_if_stopped_cr?: number // assumed: "maximum loss if stopped at month 6"
  provenance?: Provenance
}

export type Json = string | number | boolean | null | Json[] | { [key: string]: Json }
export type Eval = { synthetic: Json; uci: Json; truth_sha256?: string | null; provenance?: Provenance }
