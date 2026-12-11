# GapSense: how everything works (team guide)

Written 11 Dec 2026 from the code and files as they are on disk. Numbers come from `5 Final presentation/work/facts.md`.
The CNL world is **synthetic**. UCI is real public UK data.

---

## 1. The idea in one paragraph

CNL sells through three silos: Market Entry (channel), Brand, and Enterprise. Each keeps its own customer records, so one company looks like three customers, and nobody sees the whole wallet.

GapSense works in five steps, each answering one of the problem statement's five asks:

| Step | What it does |
|---|---|
| **Join** | Joins those records into one account per company (keyed on PAN). |
| **Spot** | Finds what each account should buy next, using three engines. |
| **Rank** | Ranks the findings by profit per day of cash tied up, after safety checks. |
| **Route** | Gives every card one owner and a business-day deadline. |
| **Prove** | Proves it on real data (UCI) and a sealed blind test, then sizes a pilot with a control group. |

---

## 2. Folder map

```
GapSense - CNL Innovation Challenge/
├── README.md                    index of folders + how to run the prototype
├── HOW_IT_WORKS.md              this file
├── REVIEW_BRIEF.md              long brief written for an outside reviewer agent (+ 10 Dec fixes at the top)
├── 1 Problem statement/         the hackathon PDF (PS1 is ours)
├── 2 Deck/                      detailed 23-slide deck (Round-1 lineage), fact-checked
├── 3 Research/
│   ├── reports/                 3 long reports: engine mechanisms & security, CNL facts (v6), wallet-share research
│   └── notes/                   the research notes behind them (formulas, citations)
├── 4 Prototype/                 the working software
│   ├── SPEC.md                  build contract: what each module must do, demo script
│   ├── backend/                 Python 3.12 · FastAPI · SQLite · numpy
│   └── frontend/                React 19 · Vite · Tailwind · shadcn/radix · React Query · Recharts
├── 5 Final presentation/        everything for 12–13 Dec
│   ├── GapSense_Panel_Aurelius.pptx/.pdf          ← THE deck (14 slides, notes inside the pptx)
│   ├── GapSense_Rehearsal_Script.md               ← who says what, 9:22
│   ├── GapSense_Cheat_Sheet.md/.pdf               ← numbers + judge Q&A
│   ├── GapSense_Backup_Detailed_Aurelius.pptx/.pdf← 19-slide backup for questions
│   ├── screens/                 27 real screenshots of the prototype (frontend frozen 10 Dec)
│   └── work/                    how the deck was made (see §7)
└── Archive/                     Round-1 submission and older drafts (do not edit)
```

### 3 Research/notes (what each note is for)

| Note | Feeds |
|---|---|
| `identity_resolution.md` | `ids.py`: GSTIN/PAN rules, checksum, Fellegi–Sunter matching |
| `crosssell_algorithms_and_eval.md` | `engines.py` Engine 1, UCI backtest protocol |
| `bom_sizing_and_templates.md` | `bom.py`, the 9-slot surveillance template, STQC |
| `renewals_ranking_routing.md` | `rank.py`, `routing.py`: guardrails, priority, SLA ladder |
| `security_and_compliance.md` | `auth.py`, `audit.py`, `security_headers.py` |
| `CNL wallet share research/*` | company facts, market, DPDP and regulatory context, pilot design |

---

## 3. Backend: one file per job (`4 Prototype/backend/`)

### `gapsense/` (the package)

| File | Job |
|---|---|
| `db.py` | The SQLite schema, in WAL mode. Tables: party, registration (GSTIN per state), site, source_account, steward_queue, product, transaction_line, project, project_clash, installed_base, subscription, credit, inventory, oem_scheme, partner_authorisation, recommendation_log, users, audit_log. |
| `catalog.py` | About 420 SKUs, the solution templates (surveillance = 9 slots), and partner price tiers (mid −2%, key −4%). |
| `synth.py` | Builds the seeded synthetic CNL world (seed 42, as of 8 Dec 2026): 3,000 accounts (2,547 partners + 453 enterprises), 600 projects and 161,615 invoice lines. It plants patterns, decoys, duplicates and GSTIN typos, writes the **sealed truth file** with its SHA-256, and writes Business Central-shaped JSON to `data/bc/`. |
| `erp.py` | Business Central API v2.0 adapter. It reads that BC JSON into source_account and transaction_line. In production it would be the same mapping over live BC OData. |
| `ids.py` | **Join.** GSTIN checksum (Luhn mod-36), PAN taken from GSTIN chars 3–12, name normalisation, then three tiers: T0 same GSTIN → T1 same PAN → T2 Fellegi–Sunter on name and PIN. Uncertain pairs and typos go to the steward queue with a suggested fix, which is never auto-applied. Party IDs are opaque (P000001…) because a proprietor's PAN is personal data. |
| `engines.py` | **Spot.** Engine 1 **cross-sell** finds the next never-bought category (EASE or item-kNN, tuned on a 90-day validation window, value re-rank rel·v^0.25); `pick_sku` then chooses a concrete SKU. Engine 2 **solution gaps** finds the template slots a site is missing, sized from cameras, floors and recording days. Engine 3 **renewals** covers subscriptions due, warranty-end AMC offers and STQC replacement quotes. |
| `rank.py` | **Rank.** Safety checks, priority score, 10% exploration, and reason text in EN/HI/TE with a number check. |
| `routing.py` | **Route.** Merges division clashes into one card, takes out the 20% holdout, assigns an owner, and runs the business-day SLA ladder with the Indian holiday calendar. `run_all()` is the whole pipeline. |
| `bom.py` | The partner BOM builder: site text → sized, certified BOM → project registration (90-day protection, first come first served, a Solution Lead verifies above ₹10 lakh). Clashes go to `project_clash`. |
| `business_case.py` | Scenarios (worst, conservative, base, upside) and the power/sample-size calculation. |
| `evaluate.py` | Blind test on the synthetic world. It is the only module besides `synth` that opens the truth file. |
| `audit.py` | Append-only audit log; each row stores the SHA-256 of the previous one, so `/api/audit/verify` finds any edit. |
| `auth.py` | argon2id passwords, server-side sessions, CSRF checks, login rate limit, roles, object-level access (another party's object returns 404). |
| `security_headers.py` | CSP and the other security headers. |
| `api.py` | The FastAPI app: every endpoint (below). In production it also serves the built frontend. |

### `scripts/`

- `build_world.py` builds the whole world from nothing in about 11 s: fresh DB → catalogue + synthetic world → BC ingest → Join → users (random passwords go to `data/demo_credentials.txt`, mode 600, never printed) → `routing.run_all` (engines → cards) → blind test. It prints a summary.
- `backtest_uci.py` runs the real-data backtest on UCI Online Retail II and writes `data/eval_uci.json`.

### `data/` (generated, owner-only)

`gapsense.db` · `bc/` (the ERP mock) · `truth.sealed.json` + `truth.sha256` · `eval_synthetic.json` · `eval_uci.json` · `uci/` (the public dataset) · `demo_credentials.txt` (private, don't share).

### `tests/`

There are 14 test files plus `conftest.py`, one per module plus the API and security; all 238 tests pass (11 Dec). Run them with `.venv/bin/python -m pytest -q`.

---

## 4. The pipeline, step by step (what happens inside `run_all`)

```
BC JSON ──erp──▶ source_account + transaction_line
                    │
                 ids.resolve  (GSTIN → PAN → probabilistic; doubts → steward queue)
                    ▼
               one party per company
                    │
   ┌────────────────┼────────────────┐
cross_sell     solution_gaps       renewals          (engines.py)
   └────────────────┼────────────────┘
                    ▼
          rank.apply_guardrails  → held cards keep a reason code
                    ▼
     routing.merge  (division clash → one card, credited contributors)
                    ▼
          rank.score  priority = p × (GP − funding) ÷ max(days, 7)
                    ▼
      drop cards that lose money even if they close (GP ≤ funding)
                    ▼
          rank.explore  (10% of accounts: random lead card from their top 20)
                    ▼
          rank.reason   (template EN/HI/TE; optional rephrase must pass number check)
                    ▼
          routing.assign  (owner + T+0; 20% holdout parties get no cards)
                    ▼
            recommendation_log  ──▶ /api/digest, dashboard, WhatsApp mock
```

**Priority formula** (rank.py):
- funding = value × credit days ÷ 365 × 9% cost of funds
- gross profit = billed value (partner price for the account's segment) − qty × list × (1 − margin %) + OEM scheme income, as the ledger defines it
- priority = probability × (gross profit − funding) ÷ max(days, 7), in ₹ per day
- Worked examples at p = 1:
  - ₹1 lakh Honeywell cabling, 28% margin, 30 days → **₹909/day**
  - ₹5 lakh enterprise box, 2% margin, 65 days → **₹31/day**

**Safety checks** (rank.py `_check`, in order). A failed check holds the card with this code:

| Code | When the card is held |
|---|---|
| `kill_switch` | Finance turned the account off. |
| `collect_first` | More than 30 days overdue. Between 15 and 30 days overdue it only gets a warning flag. |
| `over_limit` | Open receivables already above the credit limit (text: "Held: over credit limit by ₹X"). |
| `discount_floor` | The margin is below the floor. |
| `out_of_stock` | No stock and no inbound. |
| `not_authorised` | The partner doesn't hold the brand for its state. |
| `stqc_required` | Any camera that isn't STQC-certified. |
| `competing_brand` | The account buys another brand in this category and that brand has the same model in stock, authorised and sellable. Placeholder brands are never held. |

Then the **exposure cap**: a party's unused credit limit is a budget (compared GST-inclusive, as the limit is on gross receivables), handed out greedily to the cards with the best return on capital. A card that doesn't fit is cut down in quantity or held as `exposure_cap`. OEM scheme rebates are added into gross profit; that is not a check.

**SLA ladder** (business days, routing.py):

| Day | What happens |
|---|---|
| T+0 | Created, with an owner and a reason. |
| T+1 | Accept, or reject with a reason. |
| T+2 | First contact. |
| T+3 | Nudge, copied to the branch head. |
| T+7 | Auto-reassigned to the Solution Lead, or the branch sales head when there is none. |
| T+30 | Stale. |

Legal moves:
- accept
- need_lead
- contacted
- won
- not_now (reject)

Every move is written to the audit log.

**Holdout:** 20% of each segment never sees cards. Assignment uses a salted SHA-256 of the party ID, fixed before any card exists. That control group is how the pilot measures real lift.

---

## 5. API (all under `/api`, in `api.py`)

| Area | Endpoints |
|---|---|
| Session | `POST /login`, `POST /logout`, `GET /me`, `GET /health` |
| Demo clock | `GET/POST /clock` (advance time), `POST /sla/tick` (apply the ladder), `POST /engines/run` (re-run pipeline) |
| Seller | `GET /digest` (today's cards), `POST /recs/{id}/decision`, `POST /recs/{id}/flag`, `GET /whatsapp/{user}` (phone-frame mock) |
| Accounts | `GET /accounts` (search), `GET /accounts/{party_id}` (360 view: records joined, sites, gaps, cards) |
| Head | `GET /dashboard`, `GET/PUT /settings` (formula knobs), `GET /eval`, `GET /business-case`, `GET /power` |
| Finance | `GET /steward/queue`, `POST /steward/{id}` (merge/reject), `POST /credit/{party}/kill-switch`, `GET /audit/verify` |
| Partner | `POST /bom`, `POST/GET /projects`, `GET /projects/{id}`, `GET /partner/renewals` |
| ERP mock | `GET /bc/v2.0/companies`, `GET /bc/v2.0/companies({id})/{entity}` (sales_head/finance only) |

---

## 6. Frontend (`4 Prototype/frontend/src/`)

- `App.tsx` holds the router. Each screen is a lazy-loaded chunk, behind a login check and a role gate.
- `components/AppShell.tsx` is the sidebar, the **SYNTHETIC DATA** banner and the EN/हि/తె language switch.
- `lib/` holds the plumbing:

| File | Purpose |
|---|---|
| `api.ts` | fetch + CSRF |
| `queries.ts` | React Query hooks |
| `types.ts` | API shapes |
| `session.ts` | roles and the NAV table |
| `gstin.ts` | client-side checksum |
| `power.ts` | sample-size maths |
| `prov.ts` | provenance tags real/synthetic/assumption |
| `format.ts` | ₹ lakh/crore formatting |

- `components/ui/` holds shadcn primitives; `components/reactbits/` holds the animated bits (Aurora, CountUp, Stepper…).

**Screens and who sees them** (`lib/session.ts` NAV):

| Route | Screen | Role | Shows |
|---|---|---|---|
| `/login` | Login | all | sign-in |
| `/today` | Digest | seller, solution_lead | today's ranked cards with Why, ₹/day, Accept / Need lead / Contacted / Won / Not now |
| `/accounts`, `/accounts/:id` | Accounts, Account 360 | seller, solution_lead, sales_head, finance | joined records, sites with 9-box gap grid, cards, registrations |
| `/dashboard` | Dashboard | sales_head | pipeline by SLA stage, escalations, clock controls, settings sheet |
| `/evidence` | Evidence | sales_head | UCI backtest, trade-off chart, blind test, power calculator, business case |
| `/finance` | Finance | finance | steward queue (GSTIN fix), credit kill switch, audit verify |
| `/build` | Design a site | partner | describe site → certified BOM → register |
| `/projects` | My projects | partner | registrations, protection countdown, renewals |

Demo users (made by `build_world`):
- the sellers (for example `s.rao`);
- the staff: `sl.surveillance` (Solution Lead), `head` (Sales Head) and `fin` (Finance);
- the partner `sai`.

The passwords live only in `data/demo_credentials.txt`.

---

## 7. How the presentation files were made (`5 Final presentation/work/`)

| File | Role |
|---|---|
| `facts.md` | **The only numbers allowed** in any deck, each with its source. The correction sections at the bottom override everything above them. |
| `fact_check.md` | An independent agent's check of every claim (7 errors and 22 overclaims found, all fixed). |
| `code_review.md` | 18 backend issues found 10 Dec: **the to-do list for the next session**. |
| `build_deck.js` | pptxgenjs script that generates the 14-slide panel deck, notes included. |
| `build_deck_detailed_backup.js` | Generates the 19-slide backup. |
| `render.sh` | build → validate → Keynote PDF export → page PNGs in `render/`. |
| `script.md` | Source of `GapSense_Rehearsal_Script.md`. |
| `panel_deck_text.md` | Text of the panel deck, for checking. |
| `current_deck_text.md` | **Stale**: extracted before corrections, don't quote from it. |
| `img/`, `thumbs*/`, `render/` | Crops and previews. |

To change the deck: edit `build_deck.js`, then run `./render.sh` from `work/`.

**The 14 slides:**

| # | Slide | Content |
|---|---|---|
| 1 | Title | |
| 2 | Problem | one customer, three silos |
| 3 | Five steps | |
| 4 | Join | 98.4% auto |
| 5 | Spot | Andheri 6 of 9, ₹1,88,200, profit ₹40,460 |
| 6 | Real test | 4.21% → 8.62%, +105% |
| 7 | Sealed blind test | 58 / 88 / 100%, 65 of 65 |
| 8 | Rank | ₹909 vs ₹31, safety checks |
| 9 | Route | T+0…T+30, 3,854 escalated |
| 10 | Seller card | |
| 11 | Trust | |
| 12 | Pilot | 80/20, ≈9,200 accounts |
| 13 | Business case | assumptions: ₹1.15 Cr base, ₹0.9 Cr committed if stopped at month 6 |
| 14 | Close | |

---

## 8. Running it

```bash
cd "4 Prototype/backend" && .venv/bin/python -m scripts.build_world     # fresh world, ~11 s, new passwords
GAPSENSE_DEV=1 .venv/bin/python -m uvicorn gapsense.api:app --port 8765
cd "4 Prototype/frontend" && npm run dev -- --port 5179                  # open http://localhost:5179
```

Tests: `pytest -q` in backend (238 pass), `npm test` in frontend (8 pass).

---

## 9. Honest limits and open items

- **Data:** the CNL world is synthetic, and UCI is UK retail. Offline numbers measure propensity, not causal lift; only the pilot's holdout measures lift.
- **Languages:** the Hindi and Telugu reason texts are pending review by native speakers.
- **Unchecked facts:**
  - Whether STQC certification applies to recorders is unconfirmed.
  - "202 permanent employees" is unverified; keep the FY26 annual report page ready.
- **Demo caution:** keep the demo simple: don't register a project or press **Run engines** live (the duplicate-card bug is fixed since 11 Dec, but neither step is needed).
- **Code review (10 Dec, 18 findings):** the 15 backend findings were fixed on 11 Dec, the world rebuilt and the screenshots retaken (see `facts.md`, "Bug-fix corrections"). Not fixed: #10 (decoy metric; decoys are not in the deck), #13 and #17 (frontend, frozen).
- **Frontend:** frozen since 10 Dec.

- **UI labels:** two text-only fixes on 11 Dec (dashboard T+7 label, Evidence "committed cost" card); otherwise the frontend is frozen since 10 Dec.
