# GapSense prototype: build spec (shared contract for all build agents)

Source of truth for the product: the Round 1 deck `../2 Deck/CNL_GapSense_PS1_Aurelius.pdf` (23 slides; engines on slides 5–10, data model A1, guardrails A3, regulatory A4, risks A5, assumptions A7).
Research notes (read the ones your module needs; they hold the formulas and citations):
`../3 Research/notes/GapSense engine mechanisms and security/`
- `identity_resolution.md` – GSTIN/PAN rules, checksum, fuzzy linkage
- `crosssell_algorithms_and_eval.md` – Engine 1 method, UCI backtest protocol
- `bom_sizing_and_templates.md` – Engine 2 templates, BOM sizing formulas, STQC
- `renewals_ranking_routing.md` – Engine 3, guardrails, priority score, SLA, reason text
- `security_and_compliance.md` – threat model and controls
Older background: `../3 Research/notes/CNL wallet share research/`, `../3 Research/reports/CNL account brain v6.md`.

**Quality bar (user instruction): don't hold back. Best-in-segment choices for quality, ease of use and performance.** Still: no dead code, no speculative abstractions, every non-trivial module has tests.

## Deadline and demo story (from the team's Grok build plan, 8 Dec)
Numbers freeze Fri 11 Dec 12:00 IST; code freeze Fri 11 Dec 18:00 IST; final demo 12–13 Dec, run **offline on a laptop** (no live dependencies).
The prototype must play this 5-minute script end to end:
1. Problem (33.2% vs 3.8%). 2. **Join**: search "Sai Secure Systems" — three division records (Market Entry, Brand, Enterprise) and one **mistyped GSTIN** collapse into one PAN-keyed golden account; the typo is caught by the check character and sits in the steward queue with the suggested fix.
3. **Partner designs a site**: "office, 3 floors, 40 cameras, 30-day recording, government" → certified BOM, recurring share → register, protected 90 days.
4. **Spot and rank**: Andheri project shows 6 of 9 (cabling, AMC, monitoring missing); ₹ per working-capital day explained; an **overdue partner beside it is held as "collect first"**.
5. **Route**: digest card lands (phone-frame WhatsApp mock); Accept is logged; advance the clock 7 business days on another card → reassigned to the Solution Lead, visible to the sales head.
6. **Prove**: Evidence screen (below). 7. Close.

### Evidence screen (must)
- UCI Online Retail II backtest table with paired-bootstrap 95% CI. The deck's "GapSense method" is **item-kNN on party × item** (P@10 5.75% vs popularity 4.00%, +44%, CI +34.2% to +55.0% per the Grok re-run); EASE is evaluated alongside; report every method honestly, ship whichever wins validation.
- **Trade-off chart**: P@10 vs value weight w (0 = pure propensity … pure cash re-rank collapses to ~1.32%). This is why rank = p × (GP − funding) ÷ days and the value weight is a slider (default from validation, ~0.25).
- Add a **segment-popularity baseline** (stronger than global popularity).
- Blind synthetic test: truth file sealed with a SHA-256 hash recorded before modelling; planted-pattern recall and decoy hits reported once.
- Power calculator showing minimum detectable effect: 2,943/group detects 20%→23% (15% relative); 5% relative needs 25,582. Business case with the **annuity line visible** (₹0.64 Cr of the ₹1.15 Cr base is 800 annuity contracts) and two distinct labels: "scenario worst case" vs "maximum loss if stopped at month 6 ≈ ₹0.9 Cr".

### Honesty layer (must)
A persistent **SYNTHETIC DATA** banner; every displayed figure carries a provenance tag `real` (public filings/UCI), `synthetic`, or `assumption`, shown as a tooltip. API responses that include headline figures add `provenance: {field: "real"|"synthetic"|"assumption"}`.

### ERP adapter (must)
`synth.py` also writes Business Central API v2.0-shaped JSON (`customers`, `items`, `salesInvoices` with `salesInvoiceLines`); `erp.py` ingests that shape into `source_account` + `transaction_line`, and the API serves the mock read-only at `/bc/v2.0/companies({id})/...` (sales_head/finance only). Production story: same adapter against live BC OData.

### Reasons in three languages (should)
Reason templates in English, Hindi and Telugu with identical placeholders (so the number check holds by construction); UI language toggle. Mark Hindi/Telugu "pending native-speaker review".

## Layout

```
gapsense/
  backend/                 Python 3.12, venv at backend/.venv (uv), run from backend/
    gapsense/
      db.py                SCHEMA CONTRACT – do not change columns without telling the coordinator
      ids.py               PAN/GSTIN validation + checksum, name normalisation, resolution, steward queue
      synth.py             seeded synthetic CNL world (3,000 partners, ~420 SKUs, 600 projects) + sealed truth
      engines.py           Engine 1 cross-sell, Engine 2 solution gaps, Engine 3 renewals -> candidates
      rank.py              guardrails (7 checks), priority score, 10% exploration, reason text + number check
      routing.py           owner/Solution Lead assignment, business-day SLA state machine, registration protection
      bom.py               site-description parser, sizing rules, partner-safe BOM, project registration
      business_case.py     A7 scenarios + power calculation
      audit.py             hash-chained append-only audit log
      auth.py              argon2id passwords, sessions, roles, rate limiting
      api.py               FastAPI app (all endpoints below), serves frontend/dist in production
      evaluate.py          blind test on the synthetic world (recall, decoy hits, vs popularity)
    scripts/
      build_world.py       python -m scripts.build_world -> data/gapsense.db + data/truth.sealed.json
      backtest_uci.py      UCI Online Retail II backtest (path to xlsx/csv as argument)
    tests/                 pytest; test_<module>.py
    data/                  generated; gitignored
  frontend/                Vite + React 19 + TypeScript + Tailwind v4 + shadcn/ui + React Bits
```

## Engine pipeline (deck slide 5)

`ids.resolve()` -> party graph  ->  `engines.cross_sell()`, `engines.solution_gaps()`, `engines.renewals()` each yield **Candidate** dicts
-> `rank.apply_guardrails()` (drops or flags with a reason code) -> `rank.score()` -> `rank.explore()` -> `rank.reason()`
-> `routing.assign()` -> rows in `recommendation_log`.

Candidate dict (the only cross-module data shape):
```python
{"party_id": str, "project_id": str|None, "engine": "cross_sell"|"solution_gap"|"renewal",
 "category": str, "sku": str|None, "qty": int, "est_value": float, "probability": float,
 "credit_days": int, "facts": dict}   # facts: every number the reason text may mention
```
rank adds: est_gp (incl. OEM scheme), funding_cost, priority, guardrail_flags, exploration, reason_text.

Priority (slide 8): `priority = (p * GP_incl_scheme - value * credit_days/365 * 0.09) / credit_days`; cost of funds and weights live in one `SETTINGS` dict tunable by the sales head. Worked check: ₹1 lakh cabling at 28% / 30 days -> ₹909/day; ₹5 lakh box at 2% / 65 days -> ₹31/day. These two are mandatory unit tests.

Guardrails (A3): credit (over limit or >30 days past due -> suppressed, routed "collect first"; added exposure capped at unused limit; kill switch), stock (no out-of-stock without inbound; boost ageing >120 days), partner authorisation (brand + territory), STQC (government/critical sites -> certified cameras only), OEM scheme income counted, competing brands by rule, discount floor. Each suppression is logged with a reason code (the sales-head dashboard shows counts).

SLA (slide 10, business days): T+0 created -> T+1 accept/reject with reason -> T+2 first contact logged -> T+3 nudge copied to branch head -> T+7 auto-reassign to Solution Lead or pool -> T+30 stale. Registered project: that partner first (48–72 h), then another partner, then CNL. Renewals: reseller of record first; CNL desk acts after a 15-day grace window.

## API contract (JSON, all under /api, session cookie auth, every route role-checked server-side)

| Method + path | Roles | Purpose |
|---|---|---|
| POST /api/login {user_id,password} | public, rate-limited | sets HttpOnly SameSite=Strict cookie; returns {user_id,name,role,party_id} |
| POST /api/logout, GET /api/me | any | |
| GET /api/digest?limit= | seller, solution_lead | my open recommendation cards, priority-sorted |
| POST /api/recs/{rec_id}/decision {decision: accept\|not_now\|need_lead\|contacted\|won, reason?} | owner of rec / solution_lead / sales_head | not_now requires a reason |
| POST /api/recs/{rec_id}/flag {reason} | seller, solution_lead, sales_head | "flag bad recommendation" |
| GET /api/accounts?q= | seller (own), sales_head, finance | search parties |
| GET /api/accounts/{party_id} | owner seller, sales_head, finance | account 360: registrations, sites, source accounts by division, category coverage, projects with solution grid (x of 9), subscriptions, credit status |
| GET /api/whatsapp/{user_id} | that seller, sales_head | rendered WhatsApp digest text (preview; no real send) |
| GET /api/dashboard | sales_head | KPIs, pipeline by SLA stage, overdue, escalations, guardrail suppressions, by engine, arm split, GP pipeline |
| POST /api/sla/tick {as_of} | sales_head | run escalations up to a date (demo time travel) |
| POST /api/engines/run | sales_head | regenerate recommendations |
| GET/PUT /api/settings | sales_head | ranking weights, cost of funds, exploration share |
| GET /api/business-case?... | sales_head, finance | A7 scenarios |
| GET /api/steward/queue, POST /api/steward/{id} {action: merge\|reject} | finance | data steward |
| POST /api/credit/{party_id}/kill-switch {on} | finance | |
| POST /api/bom {site_desc? , structured fields} | partner | partner-safe BOM (partner price list; never gm_pct, rebates or OEM-confidential fields) |
| POST /api/projects, GET /api/projects | partner (own only) | register (90-day protection, cap per partner, verification above ₹10 lakh) |
| GET /api/partner/renewals | partner (own reseller-of-record subs) | |
| GET /api/eval | sales_head | synthetic blind-test + UCI backtest results (from data/*.json) |
| GET /api/audit/verify | sales_head, finance | verifies the hash chain |

Error shape: `{"detail": str}` with proper status codes. Pagination: `limit` (max 200) + `offset`.
CSRF: login returns `csrf_token`; the client sends it as `X-CSRF-Token` on every POST/PUT/DELETE. Cookies: `credentials: "include"`.

### Response shapes (TypeScript notation; money in INR as numbers; dates ISO `YYYY-MM-DD`)
```ts
type Me = { user_id: string; name: string; role: "seller"|"solution_lead"|"sales_head"|"finance"|"partner"; party_id: string|null; csrf_token?: string };
type Card = { rec_id: string; party_id: string; party_name: string; project_id: string|null; project_name: string|null;
  engine: "cross_sell"|"solution_gap"|"renewal"; category: string; sku: string|null; product_name: string|null; brand: string|null;
  qty: number; est_value: number; est_gp: number; credit_days: number; priority: number; annualised_roc: number;
  reason_text: string; facts: Record<string, string|number|boolean>; guardrail_flags: string[]; exploration: boolean;
  state: string; created_at: string; due_at: string; sla_stage: "T+0"|"T+1"|"T+2"|"T+3"|"T+7"|"T+30"; overdue: boolean;
  owner_user: string; solution_lead: string|null };
type Digest = { cards: Card[]; total: number; gp_total: number };
type Account360 = { party: { party_id: string; legal_name: string; constitution: string; kind: string; segment: string; city: string; owner_user: string; opted_in: boolean };
  registrations: { gstin: string; state_code: string; state: string; sites: { site_id: string; name: string; city: string; pin: string }[] }[];
  source_accounts: { src_id: string; division: string; raw_name: string; match_method: string|null; match_score: number|null }[];
  categories: { category: string; bought: boolean; value_12m: number }[];
  projects: { project_id: string; end_customer: string; site_desc: string; template: string; status: string; expires_at: string;
              coverage: { slot: string; owned: boolean }[]; x_of_n: string }[];
  subscriptions: { sub_id: string; kind: string; product_name: string; expiry_date: string; days_to_expiry: number; reseller_id: string|null; value: number }[];
  credit: { status: "ok"|"collect_first"|"over_limit"|"kill_switch"; unused_limit: number; overdue_days: number } | null;  // finance/sales_head/owner only
  open_cards: Card[] };
type Dashboard = { kpis: { open: number; accepted_rate: number; won_gp: number; pipeline_gp: number; overdue: number; escalated: number; suppressed: number };
  by_stage: { stage: string; count: number }[]; by_engine: { engine: string; count: number; gp: number }[];
  suppressions: { reason: string; count: number }[]; arms: { arm: string; accounts: number; converted: number }[];
  sellers: { user_id: string; name: string; open: number; overdue: number; accept_rate: number }[]; escalations: Card[] };
type BomLine = { slot: string; category: string; sku: string; brand: string; name: string; qty: number; unit_price: number; line_value: number; recurring: boolean; why: string };
type BomResponse = { site: Record<string, string|number|boolean>; lines: BomLine[]; hardware_total: number; recurring_total: number; partner_recurring_share: number; warnings: string[] };
type Project = { project_id: string; end_customer: string; site_desc: string; template: string; status: string; registered_at: string; expires_at: string; est_value: number; x_of_n: string };
type StewardItem = { id: number; src_id: string; raw_name: string; division: string; raw_gstin: string|null; pin: string|null; candidate_party_id: string; candidate_name: string; score: number; gstin_fix: string|null };
type BusinessCase = { scenarios: { name: string; lift_pct: number; result_cr: number; parts: Record<string, number> }[]; sample_size: number; notes: string[] };
type Eval = { synthetic: object|null; uci: object|null };  // free-form JSON from data/eval_*.json, rendered as tables
```

Demo users (passwords generated at build time, written to `backend/data/demo_credentials.txt`, chmod 600, gitignored; never printed in chat): seller `s.rao` (Mumbai), seller `a.khan` (Bengaluru), solution lead `sl.surveillance`, sales head `head`, finance `fin`, partner `sai` (Sai Secure Systems, Mumbai – the deck's A0 story must be reproducible end to end: 40-camera Andheri office with cabling, AMC and monitoring missing -> ~₹48,000 GP card).

## Brands
Only CNL's verified vendors (deck A8): AOC, Dahua, Cricut, Cooler Master, Honeywell, Lexar, Zion, Instax Fujifilm, Super Micro, Ruark, Lenco, OM Systems, CyberPower PC, PNY, BRYT, Samsung (monitors), Colorful, ViewSonic, Sparsh, Matrix, Kaspersky, EIZO, PDRL, Corsair. Recorder/storage/switch/UPS brands are placeholders labelled "Generic (to validate)". Zicom monitoring = brand "Zicom (proposed)", product "Monitoring subscription". Dahua is not STQC-certified for government templates (research note).

## Non-negotiables
- Every number on a card or WhatsApp text is traceable to `facts`; LLM rephrase (only if ANTHROPIC_API_KEY set; model claude-haiku-5-5) must pass the number check or the template text is sent.
- Partners never see margins, rebates, other partners' data or competitor terms.
- Proprietor parties (PAN 4th char 'P') are pseudonymised in all list views.
- Seeded and deterministic: `seed=42` everywhere.
