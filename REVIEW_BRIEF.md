# GapSense: independent review brief

**Who this is for:** a reviewer agent with no prior context.
**Your job:** find what is wrong in the code, the numbers, the deck and the claims. Assume nothing here is correct until you have checked it.

**How the brief was built:**
- Written 10 Dec 2026 from the live files.
- Every number below was re-read from `backend/data/eval_*.json`, the database or the code, not from memory.
- Line numbers are as of writing. Another session is editing `business_case.py`, `api.py` (`business_case_view`), `frontend/src/components/BusinessCase.tsx` and the deck at the same time, so those lines may have shifted.

**Paths:**
- **Root:** `~/Documents/GapSense - CNL Innovation Challenge/`. Every path below is relative to it.
- **Prototype shorthand:**
  - `B/` = `4 Prototype/backend/`
  - `F/` = `4 Prototype/frontend/`


## Update, late 10 Dec 2026: fixed after this brief was written

(Also fixed: the Evidence page highlighted item-kNN as "the method the deck reports"; it now highlights the shipped EASE row. The steward queue said "50 waiting" for one page of a 116-item queue; it now shows the real total. The account page said "Golden account, keyed on PAN"; it now says "one per PAN".)

Treat the rest of this brief as the state *before* these fixes. Re-check each one; line numbers below have moved.
After the fixes: 223 backend tests pass, the frontend type-checks and its tests pass, and the world was rebuilt.
The new truth hash is `a8b58c9d…320baef`.

1. **PAN as party_id (§6):**
   - `party_id` is now an opaque surrogate `P000001…`, assigned at the database boundary in `synth.generate` via `sid` / `remap`; the sealed truth is remapped too.
   - The PAN is read only from GSTIN characters 3–12: `ids.resolve` (`by_pan`), `api._pans`, and `account_360.party.pan`.
   - New test: `test_synth.test_no_party_id_is_a_pan`.
   - Still open, by design: the steward queue shows `raw_name` and `raw_gstin` to Finance.
2. **Small-clash leak (§7.11):**
   - Status now depends only on value: above ₹10 lakh → `pending_verification`, otherwise `registered`.
   - A clash is stored in the new table `project_clash` (`db.py`). The clashing row is never protected: it is excluded from clash checks and from `routing` `protected_until`. It is never sent to the partner, is shown on the internal 360 (`clash_with`), and is audited.
   - The partner screen states the first-come rule for everyone (`Build.tsx`).
   - Tests: `test_bom.test_duplicate_end_customer_first_come` and the `test_api` registration test.
3. **Steward merge left lines unlinked (§6):**
   - `ids.steward_decide` now also sets `transaction_line.party_id` for the merged record.
   - Test: `test_api.test_steward_merge_links_the_records_past_purchases_at_once`.
   - Cards still refresh on the next engine run.
4. **Decoys that could not discriminate (§4.2, §7.2):**
   - Whale and region decoys now point to rare categories: `storage_ssd` and `server` (`synth.WHALE_PAIR` / `REGION_PAIR`).
   - `evaluate._decoys` reports `control_share` and `excess` (shown share minus the share among accounts without the antecedent), and the API and Evidence page show `excess_*`.
   - Result: no decoy fools the shipped model; its excess is at most +4.9 pts, and −30 / −5 pts on the other two.
   - The old "one seasonal decoy still fools it" was wrong. The model shows `cooling` to 62% of UPS holders, but also to 67% of non-holders.
   - New suspicion to check: the 0.25 value weight pushes high-price categories (server shown to ~92% of eligible accounts, cooling to ~65%) into most lists.
5. **STQC (§7.6, slide 7):**
   - Every new camera quote is now STQC-certified (`bom.pick`), not only government ones.
   - The guardrail `stqc_required` applies to every non-certified camera card (`rank._check`).
   - Synth history switches Dahua cameras to Matrix from 1 Apr 2026 (`synth.STQC_FROM`). The Andheri fixture is now 40 × `MTX-CAM-D4`.
   - Test: `test_synth.test_no_non_certified_camera_sold_after_the_stqc_ban`.
6. **Exposure cap order (§7.8):**
   - Unused credit is now allocated greedily by annualised return on capital (`rank.priority(...)[2]`), not by p × GP.
   - Reason: after the rebuild, a ₹15 lakh, 5.5%-probability Ruark card used Sai's whole limit and held the Andheri card.
   - Test: `test_rank.test_a_large_slow_card_cannot_crowd_a_better_one_out_of_the_limit`.
   - Still open: lines are capped before `merge`, and utilised vs card values mixes GST bases.
7. **Synthetic numbers after the rebuild:**
   - P@10 0.1113 vs 0.0902, +23% (95% range +18% to +29%), down from +24%.
   - No-AMC sites: 65 planted, 65 found (was 63). Cabling recall 100% vs best-sellers 58%.
   - Andheri card: cabling + AMC ₹1,88,200, gross profit **₹40,460** (was ₹41,704); 4th for `s.rao`.
   - Exploration: 98 of 3,782 shown cards.
8. **Deck (v. 10 Dec, evening):**
   - Slide 2: "at most ₹0.9 Cr lost if stopped at month 6" (no longer "worst-case loss").
   - Slide 9: synthetic panel updated to +23%, 65 sites, and decoys "≤5 pts over a control group".
   - A1: party keyed on an internal ID.
   - A3: certification now covers every new CCTV sale; the exploration row is reworded to "ε-greedy (10%)", about 5% of accounts and 2% of cards.
   - A6: −₹0.61 Cr. Slide 12 and A7: the worst-case definition is stated.
9. **Value weight vs SKU choice:**
   - The value weight (0.25) was not the cause of the oversized cards. In the top 10 the evaluation scores, servers are shown to ~50% of accounts even at w = 0. That is because the top 10 is drawn from ~16 never-bought categories out of 22, so the lists are nearly exhaustive and "exposure" there means little. In the top 3 that become live cards, servers do not appear in the top six categories at either weight.
   - The real defect was `engines.pick_sku`: for a partner new to a category it chose the highest-margin SKU, then the alphabetically last code.
   - Examples: a ₹3 lakh Ruark console for consumer electronics (cards averaged ₹12.96 lakh); a 6 kVA UPS because every UPS ties at 10% margin; a Kaspersky pack only 27 accounts bought.
   - Now: partner preference → stock → scheme → **SKU bought by the most peers** (`shelf["buyers"]`) → margin. Cameras are filtered to STQC-certified first.
   - Consumer electronics cards now average ₹58.5k. Test: `test_engines.test_a_partner_new_to_a_category_gets_what_peers_buy_not_the_dearest_sku`. Deck A3 and slide 8 updated.
   - Still open, worth a look:
     - In the synthetic world the most-bought PC is a ₹3.1 lakh CAD workstation and the most-bought switch a ₹4.2 lakh 10G unit, about 9 and 3.5 per order. PC and switch cards therefore average ₹16–20 lakh. That comes from the generator's Zipf pools, not the engine.
     - FIXED later on 10 Dec: priority is now `p × (GP − funding) / days` (`rank.priority`); funding only counts if the deal happens, no shown card has negative priority, and deck slide 8's formula was updated. Test: `test_rank.test_funding_counts_only_if_the_deal_happens`.

---

## 1. What GapSense is

### The project

- **What it is:** Team Aurelius's answer to **Problem Statement 1** of the **Creative Newtech (CNL) Innovation Challenge 2026** (E-Cell IIT Bombay). CNL is an Indian IT/surveillance distributor.
- **The thesis:** CNL earns a 33.2% segment result on Brand Business against 3.8% on Market Entry (boxes). GapSense raises mix and margin account by account:
  1. **Join** CNL's division records into one account per company (PAN-keyed).
  2. **Spot** three kinds of opportunity:
     - Engine 1: cross-sell;
     - Engine 2: missing parts of a solution, for example a camera site with no cabling or AMC;
     - Engine 3: renewals.
  3. **Rank** opportunities by profit per day of cash tied up, after credit and stock guardrails.
  4. **Route** each one to an owner with a business-day SLA.
  5. **Prove** the result with a randomised holdout.

### Deadlines

- **Numbers freeze:** Fri 11 Dec 2026, 12:00 IST.
- **Code freeze:** Fri 11 Dec 2026, 18:00 IST.
- **Final:** 12–13 Dec 2026.
- **Demo conditions:** offline, on a laptop.

### Folder layout

| Folder | Contents |
|---|---|
| `1 Problem statement/` | Hackathon PS PDF |
| `2 Deck/` | `CNL_GapSense_PS1_Aurelius.pptx` (source) + `.pdf` (Keynote export). 23 slides: main 1–12, appendix A0–A10 = slides 13–23 |
| `3 Research/reports/` | `GapSense engine mechanisms and security.md`, `CNL account brain v6.md`, `CNL wallet share research.md` |
| `3 Research/notes/` | Notes behind the reports (formulas, citations) |
| `4 Prototype/` | `SPEC.md` (build contract, read it), `backend/`, `frontend/` |
| `Archive/` | Round 1 deck as submitted, older drafts |
| `README.md` | Folder index, run steps, old→new path table |

### How to run it

All backend commands run from `B/`. The venv is `B/.venv`, created with uv on Python 3.12.

```bash
.venv/bin/python -m scripts.build_world            # ~11 s: fresh data/gapsense.db, BC mock, sealed truth, eval_synthetic.json, NEW demo passwords
GAPSENSE_DEV=1 .venv/bin/python -m uvicorn gapsense.api:app --host 127.0.0.1 --port 8765
.venv/bin/python -m scripts.backtest_uci data/uci/online_retail_II.xlsx   # ~63 s, writes data/eval_uci.json
.venv/bin/python -m pytest -q                       # 219 passed at last run (164 test functions, some parametrised)
```

The frontend runs from `F/` (Vite proxies `/api` to :8765):

```bash
npm run dev -- --port 5179 --strictPort
npm test            # node --test tests/ (8 tests, tests/lib.test.ts)
npx tsc --noEmit -p .
```

**Launch configs:** `~/claude implementations/.claude/launch.json` has entries `gapsense-api` and `gapsense-frontend` with the same commands.

**`GAPSENSE_DEV=1`:**
- drops the `__Host-` cookie prefix and the `Secure` flag, because dev runs over plain http;
- turns off HSTS;
- exposes `/api/docs`.

### Demo users

- **Passwords:** generated at build time and written to `B/data/demo_credentials.txt` (mode 600). Do **not** print or copy them anywhere.
- **Sellers:** `s.rao` (Mumbai), `a.khan` (Bengaluru), plus 10 more, listed in `B/gapsense/synth.py:47`.
- **Solution lead:** `sl.surveillance`.
- **Sales head:** `head`.
- **Finance:** `fin`.
- **Partner:** `sai`, which is Sai Secure Systems, PAN `AABCS4826M`, Mumbai.

### Demo script (SPEC.md)

1. Problem.
2. Join: Sai's 3 division records, one with a mistyped GSTIN that goes to the steward.
3. Partner designs the Andheri 40-camera site in the BOM builder and registers it.
4. Spot: the Andheri project shows 6 of 9 components; an overdue partner is held as "collect first".
5. Route: WhatsApp mock; Accept; clock advanced 7 business days, then the card is reassigned.
6. Evidence screen.
7. Close.

---

## 2. Architecture and data flow

### Pipeline

```
synth.generate ──► BC v2.0-shaped JSON (data/bc/) ──► erp.ingest_bc ──► source_account + transaction_line (party_id NULL)
                                                       └─► ids.resolve ──► erp.propagate_party_ids
routing.run_all(as_of):
  engines.cross_sell + engines.solution_gaps + engines.renewals      -> Candidate dicts
  rank.apply_guardrails  -> (kept, held)
  routing.merge          -> one opportunity per (party, project) etc.
  rank.score             -> funding_cost, priority, annualised_roc
  below_cost_of_cash     -> moved to held
  rank.explore           -> epsilon-greedy lead card per account
  rank.reason            -> EN template text (+ optional LLM rephrase under number check)
  routing.assign         -> recommendation_log (holdout rows logged, not shown); audit
api.py (FastAPI) serves JSON under /api and /bc/v2.0, and the built SPA.
```

- **Candidate dict:** the only cross-module shape (SPEC.md "Engine pipeline").
- **Storage:** one SQLite file, `B/data/gapsense.db`, in WAL mode. The schema is in `B/gapsense/db.py:7`, with 17 tables.
- **Concurrency:** a hand-rolled connection pool, `api.py:46`.
- **Demo clock:** in memory, persisted as `clock.set` audit rows. The default is `DEFAULT_CLOCK = "2026-12-08"` (`api.py:33`).

### World size at last build

Sizes come from `sqlite3 B/data/gapsense.db`.

**Master data:**
- 3,000 parties: 2,547 partners and 453 enterprises; 754 proprietors.
- 420 SKUs in **22 categories**.

**Transactions and projects:**
- 161,562 transaction lines.
- 600 projects: won 474, registered 57, pending 17, expired 52.

**Identity resolution:**
- 6,734 source accounts.
- 113 open steward items.

**recommendation_log:**
- 4,211 created;
- 1,031 holdout;
- 4,755 suppressed: collect_first 2,852, exposure_cap 1,838, not_authorised 38, competing_brand 23, out_of_stock 4.

### 2.1 Identity resolution: `B/gapsense/ids.py`

**PAN and GSTIN checks:**
- **PAN:** regex `[A-Z]{3}[ABCFGHJLPT][A-Z]\d{4}[A-Z]` (`ids.py:36`). The 4th character is the holder type; P and H are natural persons (`is_natural_person`, `:68`).
- **GSTIN:** the format is 2-digit state + PAN + entity number + one more character + check character.
  - The check character is Luhn mod-36 (`gstin_check_char`, `:75`); `valid_gstin` is at `:84`.
  - The state code must be in `STATES`.
  - The 14th character is deliberately not pinned to `Z`.
- **`suggest_gstin_fix`** (`:101`): returns every valid GSTIN one substitution or one adjacent swap away. It is shown to the steward and never auto-applied.

**`resolve()`** (`:190`) is idempotent and runs in tiers:
- **T0 (GSTIN):** a valid GSTIN already in `registration` links with score 1.0.
- **T1 (PAN):** the PAN comes from `raw_pan`, or from a valid GSTIN.
  - It links to `party[PAN]` if the name agrees: Jaro-Winkler ≥ 0.6 or a shared distinctive token (`_names_agree`, `PAN_NAME_FLOOR`).
  - Otherwise the record is forced to the steward (pan_conflict).
- **T2 (Fellegi-Sunter)** handles records with no usable tax ID:
  - **Blocking:** same PIN, or same (first distinctive token, state).
  - **Weights:** log2(m/u) from the hand-set `M_U` table (`:44`). The levels are name exact/close/near/else and PIN exact/district/else.
  - **Prior:** −log2(#candidates).
  - **Auto-link (`fuzzy`)** requires all of:
    - w1 ≥ 7 (`AUTO_LINK`);
    - runner-up < 2;
    - no valid PAN;
    - no forced evidence.
  - **Steward queue** for scores 2 ≤ w < 7, or forced candidates.
  - GSTIN typo candidates come from `suggest_gstin_fix`.
- **`steward_decide`** (`:305`): `merge` links the record and rejects its other open pairs; `reject` stores the pair so it is never re-asked.

**Assumptions:**
- The m/u values are guesses, not estimated (the comment at `:41` says so).
- `party_id` **is the PAN**.
- Name normalisation (`normalise_name`, `:134`) strips legal forms, M/S and trailing cities.

### 2.2 Engine 1, cross-sell: `B/gapsense/engines.py`

**The temporal fold** (`Fold`, `make_fold` `:51/:79`):
- Train = lines before the cutoff. Targets = groups *first* bought inside [cutoff, end) by accounts that had history before the cutoff.
- **Owned groups are excluded from targets.**
- `value` = median train line value per group, normalised by the median.
- `eligible` = accounts with any train history. `active` = eligible accounts with ≥ 1 new-group purchase in the window.

**Models:**
- **Interactions** (`:109`): X = min(1, Σ 2^(−age/T_half)), binary when T_half is None.
- **EASE** (`:116`): B = −P/diag(P) with P = (XᵀX + λI)⁻¹ and diag(B) = 0 (Steck 2019).
- **item-kNN** (`:126`): cosine on binary co-counts, with shrink in the denominator, keeping the top-k neighbours per column.
- **Baselines:**
  - `popularity`: diagonal of the co-count matrix;
  - `segment_popularity`: per-segment counts plus 1e-6 × global popularity as a tie-break.

**Re-rank and evaluation:**
- **Re-rank** (`rerank`, `:173`): rel_minmax × value^w; w = 0 is pure relevance.
- **`evaluate`** (`:192`) returns top-k never-owned, non-cold groups, hits and captured value.
  - With `pure_cash=True`, it takes the model's top **`CASH_SHORTLIST = 50`** (`:25`) and re-sorts that shortlist by value alone.
- **Metrics** (`:210`):
  - `precision` = mean hits/k over **active** accounts;
  - `hit_rate` = share of **active** accounts with ≥ 1 hit;
  - `hit_rate_all` = the same over all eligible accounts;
  - `captured_value` = target value of the hit groups.
- **`paired_bootstrap`** (`:229`): relative lift mean(model)/mean(base) − 1. It resamples accounts in pairs (2,000 resamples, seed 42) and gives a percentile CI.

**Tuning** (`tune_fold`, `:241`) uses the validation fold only:
1. Baselines first.
2. item-kNN grid (`KNN_GRID`: k ∈ {20…500} × shrink ∈ {0…500}) and EASE grid (λ ∈ {10…5000}), all at T_half = 180.
3. T_half is then tuned in {90, 180, 365, None}.
4. The winner on P@10 ships; ties go to the simpler method, because `max` keeps the first.
5. **Value weight** = the largest captured value among w ∈ {0, .1, .25, .5, .75, 1} whose P@10 is ≥ 90% of the w = 0 value.
6. `p_by_rank` = hit rate by rank on all eligible accounts, made monotone, floored at 0.001. It is used as the card's **probability**.

**In production** (`tune`/`train`/`cross_sell`, `:424–:489`):
- The fold is CNL's own lines: the 90 days before as_of are used for validation (`VAL_DAYS`).
- Category level and SKU level (rolled up to category) are both tuned; the better level ships, and in the current world that is **category**.
- The model is refit with cutoff = as_of.
- Each account gets the top `SETTINGS["cross_sell_k"] = 3` categories (`rank.py:27`).
- For each category, `pick_sku` (`:353`) chooses the SKU by, in order:
  1. authorised;
  2. partner's brand preference in the category;
  3. any past brand;
  4. in stock;
  5. rebate;
  6. GM.
- `qty` = median train qty for the category.
- **Credit days** (`party_terms`, `:369`) = value-weighted observed days-to-pay over the last 180 days, else the average nominal terms, else 30.
- **Reason text:** an association rule (support ≥ 3, highest confidence among owned categories) supplies `because` and `peer_pct`. This is for the reason text only.
- **Cache:** the model is held in memory per (connection id, as_of, data fingerprint), at most 4 entries (`model`, `:444`).

### 2.3 Engine 2, solution gaps and the BOM: `engines.solution_gaps` (`:503`) and `B/gapsense/bom.py`

**Templates** (`B/gapsense/catalog.py:19`):
- `surveillance`, 9 slots: ip_camera, nvr, storage_hdd, poe_switch, display, ups, cabling, amc (recurring), monitoring (recurring).
- `server_room`, 9 slots.
- `workstation`, 6 slots.

**Coverage** (`bom.solution_coverage`, `:424`): a slot is owned if its category appears in the project's installed_base, transaction_line or subscription. `x_of_n` = owned of total.

**Gap lines** are produced for every `registered`/`won` project with missing slots:
- **Surveillance projects:** the missing slots are sized by the same `bom.size_bom` the partner uses, with that partner's brands and stock.
- **Other templates:** one unit per slot. The schema has no user or rack counts, so this is a `ponytail` simplification.
- **Probability:** the smoothed peer attach rate, (owners + 0.5×5)/(n + 5).

**BOM sizing** (`bom.quote`, `:171`; constants at `:14–:28`):
- **Bitrate:** MP × 0.75 Mbps for H.265, doubled for H.264 (4MP = 3 Mbps).
- **Storage TB:** cams × Mbps × 10.8 GB/day × retention days × hours/24 × 1.10 / 1000.
- **NVR:**
  - channels ≥ ceil(cams × 1.2);
  - throughput ≥ cams × Mbps × 1.25;
  - bays × max disk ≥ TB;
  - split across n NVRs if needed.
  - HDD count is chosen to minimise total price.
- **PoE:** per floor = ceil(cams/floors). Budget = per_floor × max PoE class W (15.4 if unknown) × 1.25. The number of switches = max(ports, budget) × lit floors. There is one aggregation switch per 8 floors.
- **Cabling:**
  - metres = cams × avg_run (40 m default) × 1.10;
  - Cat6 305 m boxes;
  - RJ45 = cams × 2 × 1.1;
  - one 9U rack per floor;
  - conduit ≈ metres/100;
  - inter-floor uplinks are a **warning only**.
- **UPS:**
  - load W = cameras + switches + aggregation + NVR 25 W + disks 7 W + monitor 30 W;
  - VA = W / 0.8 × 1.25;
  - Wh = W × minutes/60 / (0.85 × 0.8);
  - external battery packs top up the internal Wh.
- **AMC:** ceil(hardware ₹ / 1 lakh) blocks of `AMC-CCTV-COMP-12` at ₹10,000 each, so 10% of hardware a year (`catalog.py:161`).
- **Monitoring:** cams × `ZIC-MON-12` (₹1,500 per camera-year).
- **Government sites:** cameras must be `stqc=1`.
- **Partner price** (`catalog.partner_price`, `:410`): list × (1 − segment discount), with the discount capped at gm − discount_floor.

**Site parsing** (`parse_site`, `:57`): regex on free text, with `LIMITS` at `:32`. Missing fields take `DEFAULTS` and are listed as "assumed".

**Registration** (`register_project`, `:373`):
- End-customer ID must be a valid GSTIN or PAN; matching is PAN-level.
- Install date ≥ the demo clock.
- At most 10 open registrations per partner.
- Protection lasts 90 days from registration.
- Status is `pending_verification` if est_value > ₹10 lakh **or there is a clash**; otherwise `registered`.
- **Clash:** another partner holds a protected registration for the same PAN. Protected means registered, or pending with est_value > ₹10 lakh. A clash no longer returns 409; see the change log.

### 2.4 Engine 3, renewals: `engines.renewals` (`:565`)

**Subscriptions:**
- **Windows:** days before expiry at which a renewal is raised (first entry = detect point; `RENEWAL_WINDOWS`, `:34`):
  - amc 120/90/60/30;
  - licence 90/60/30/7;
  - monitoring 90/45/15;
  - filter 60/30/7 (the filter ladder is an assumption).
- **Eligibility:** a subscription is a candidate when −30 ≤ days_left ≤ detect point, it is the latest in its (party, project, kind) chain, and its SKU exists.
- **Routing:** the reseller of record gets it first. After `GRACE_DAYS = 15` past expiry, the card goes to the CNL desk (`channel=cnl_desk`, owner `cnl_desk`).
- **Probability:** smoothed historical renewal rate per kind (`_renewal_rates`, `:548`; prior 0.75, weight 10).
- **qty** = `max(1, round(value / list_price))` (packs). The value is the contract's own value.

**Warranty AMC** (`_warranty_amc`, `:596`):
- **Trigger:** the warranty ends within −30…+90 days of as_of, the device was installed within the last 36 months, and the site has no live AMC.
- **qty:** the device count; the price is the AMC SKU list price × devices.
- **p:** 0.35.

**STQC replacement** (`_stqc_replacements`, `:618`):
- **Trigger:** the project has uncertified installed cameras **and** one of:
  - it is government;
  - the site grows (`cameras > installed`);
  - it is re-tendering (another registration of the same end customer in the last 90 days).
- **qty:** the uncertified count.
- **p:** 0.20.

### 2.5 Ranking and guardrails: `B/gapsense/rank.py`

**Settings and GP:**
- **`SETTINGS`** (`:17`): cost_of_funds 0.09, min_days 7, exploration 0.10, explore_top 20, ageing boost 1.2 above 120 days, overdue suppress > 30 days, warn > 15 days, cross_sell_k 3, rephrase_top 20.
- **GP** = est_value × (gm_pct + max active OEM rebate for brand/category)/100 (`apply_guardrails`, `:94`).

**`_check`** (`:135`) runs in this order; the first hit holds the candidate:
1. kill_switch;
2. collect_first (overdue > 30 **or utilised > limit**);
3. (flag) overdue_warning;
4. discount_floor (`gm_pct < discount_floor_pct`);
5. out_of_stock (no on-hand **and** no inbound);
6. (flags) awaiting_inbound, ageing_stock;
7. not_authorised (partner × brand × GST-state or `*`);
8. stqc_required (government + camera + not STQC);
9. competing_brand (party already buys another authorised, in-stock brand in the category).

**Exposure cap:**
- Kept candidates are sorted by p × GP, descending, and use up `limit − utilised`.
- If a candidate does not fit, its qty is scaled down. If qty would be below 1, it is held as `exposure_cap`.

**`priority`** (`:169`):
- funding = value × days/365 × cof;
- priority = (p × GP − funding) / max(days, 7) [₹/day];
- `annualised_roc` = p × (GP − funding) / (value × max(days, 7)/365).
- The result is multiplied by the engine weight, and by 1.2 for ageing stock.
- **Worked unit tests:**
  - ₹1 lakh at 28%, 30 days, p = 1 → ₹908.68/day, shown as ₹909;
  - ₹5 lakh at 2%, 65 days → ₹30.56/day, shown as ₹31.

**`below_cost_of_cash`** (`routing.run_all`, `routing.py:271`): after scoring, any opportunity with est_gp ≤ funding_cost is held.

**`explore`** (`:193`), per account:
- With probability ε = 0.1, the lead card is a uniform draw among the top-M (M ≤ 20) instead of #1.
- Every top-M card logs its propensity: (1 − ε)·[i = 0] + ε/M.
- `exploration=True` only when the draw picked a non-greedy card.

**`reason`** (`:230`):
- The template comes from `TEMPLATES[lang]` (`:35`). EN, HI and TE have the same placeholders; HI and TE are marked "pending native-speaker review".
- Optional LLM rephrase (`_rephrase`, `:251`; `_llm`, `:274`):
  - runs only when `ANTHROPIC_API_KEY` is set;
  - model `claude-haiku-5-5`, 10 s timeout, no retries;
  - partner-typed `site` is replaced by a placeholder before the call;
  - the output is accepted only if `number_check` (`:338`) matches every number and date to a trusted fact, within the shown precision and ±5% for lakh/crore units, and there are no URLs or braces.
  - Any failure falls back to the template.

### 2.6 Routing and SLA: `B/gapsense/routing.py`

**Business-day calendar:**
- Mon–Fri, minus the `HOLIDAYS` list (`:21`); the 2027 dates are provisional.
- `add_business_days` uses roll="backward" (`:49`).
- `business_days_between` counts (a, b] (`:54`).

**`sla_stage`** (`:60`): the stage is the largest of {0, 1, 2, 3, 7, 30} ≤ elapsed business days. A card is overdue if its state is open and as_of > due_at.

**`merge`** (`:69`):
- one line per (party, project, SKU), keeping the strongest and crediting the other engines;
- a cross-sell in a category already on a project line folds into that line;
- a project's non-subscription gap lines (AMC included) become **one** opportunity (`_combine`, `:102`): value and GP summed, p and days value-weighted.

**`holdout_parties`** (`:124`): 20% per segment, chosen as the lowest SHA-256(`"gapsense-holdout-v1|" + party_id`). The salt is a constant in the source.

**`assign`** (`:143`):
- Owner = the party's owner_user, or `cnl_desk` for renewals past grace.
- Solution Lead = `sl.<template>` if that user exists.
- Holdout rows are written with state `holdout`.
- `rec_id` = SHA-256 over party|project|engine|category|sub_id.
- An upsert refreshes untouched system rows and keeps their SLA clock. Rows that disappear from a re-run become `stale/withdrawn`.

**`decide`** (`:198`):
- allowed transitions are in `DECISIONS` (`:34`);
- `not_now` needs a reason;
- accept/need_lead set due = +1 business day; contacted sets +30;
- every decision is audited.

**`tick`** (`:223`) handles treatment rows only and is idempotent per (rec, action) through the audit log:
- ≥ 30 business days since the last decision or creation → `stale`;
- created and ≥ 7 → `reassigned` to the Solution Lead or `pool`;
- created/accepted and ≥ 3 → nudge, cc to the branch's sales head;
- accepted and ≥ 2 → contact due;
- created and ≥ 1 → reminder.

### 2.7 Reasons in three languages

- **Templates:** `rank.TEMPLATES` (`rank.py:35`) for card text, and `api.WA` (`api.py` near `:735`) for the WhatsApp digest.
- **Language selection:** `GET /api/digest?lang=` and `/api/whatsapp/{id}?lang=` re-render from `facts`. Stored `reason_text` is English.
- **WhatsApp body:** capped at 1,024 characters (`WA_MAX_CHARS`, `api.py:36`); since 11 Dec it lists the same top 5 cards as Today, each with its account name; sole proprietors keep their coded name, as on Today.

### 2.8 ERP mock: `B/gapsense/erp.py`

**Ingest** (`ingest_bc`):
- reads Business Central API v2.0-shaped `customers`, `items` and `salesInvoices` with lines, per company GUID folder in `data/bc/`;
- validates each field;
- rejects bad records;
- writes `source_account` and `transaction_line`.

**`propagate_party_ids`** (`:199`) copies the resolved party onto the lines. Its docstring says "re-run after steward decisions".

**Read-only API:** `/bc/v2.0/companies` and `/bc/v2.0/companies({guid})/{customers|items|salesInvoices}`, sales_head/finance only, with `$top` ≤ 200 and `$skip`.

### 2.9 Synthetic world and sealed truth: `B/gapsense/synth.py`

**Generation** (`generate`, `:826`):
- seed 42, `AS_OF = "2026-12-08"`, 730 days of history;
- 3,000 parties, 600 projects;
- lognormal lines per segment;
- Zipf SKU popularity.

**Planted truth:**
- **Planted pairs** (`PATTERNS`, `:98`), each with its P(B | A) and lag:
  - camera → Honeywell cabling, 0.5;
  - camera → NVR, 0.6;
  - PC → Kaspersky, 0.45;
  - PC → Lexar/PNY flash, 0.40.
- **Decoys:**
  - whale (air purifier + peripherals, one account, 400 orders);
  - March-only pair (UPS + split AC);
  - region-only pair (EIZO monitor + Lenco, state 19).
- **Duplicate source cards:** 6% (GSTIN in another state, PAN only, no tax ID, GSTIN typo).
- **Slow payers:** they leave invoices unpaid past 35 days (`pay`, `:664`).
- **Credit limit** (`:679`): 1.5 × monthly gross, rounded up to ₹10,000.

**Fixtures:**
- **Sai:** `SAI_PAN`. Three cards: exact GSTIN; a one-digit typo GSTIN (`SAI_TYPO`); PAN only. Credit limit ₹15 lakh.
- **Andheri** (`PRJ-000001`): 40 cameras, 3 floors, 30 days. The cabling, AMC and monitoring lines are removed (`:449–:470`).
- **Truth:** `truth.sealed.json` + `truth.sha256` are written **before** the world is read (`_seal`, `:803`). Its SHA-256 is `e2f185377669fbdd5a00310f935e42857283498bf664f0863780773646180e8a` (verified with `shasum -a 256`).

### 2.10 Evaluation

**UCI backtest** (`B/scripts/backtest_uci.py`):
- **Data cleaning:** both workbook sheets. The ledger drops:
  - C/A invoices;
  - rows with no customer;
  - qty or price ≤ 0;
  - non-product StockCodes (hand-listed regex, `:22`);
  - exact duplicates.
- **Folds:**
  - validation: train < 2011-06-01, targets Jun–Aug 2011;
  - test: train < 2011-09-01, targets 2011-09-01..2011-12-09.
- **Granularity:** item level (4,616 StockCodes). The segment is Country.
- **Process:** methods are tuned on validation only, then scored once on test. The paired bootstrap is computed on active customers for precision and hit rate, and on all eligible customers for captured value.

**Synthetic blind test** (`B/gapsense/evaluate.py:119`): same protocol. The test window comes from the truth file, with validation the 90 days before it.
- **Levels:** category and SKU→category; the level that ships is chosen on validation.
- **Also reported:**
  - planted-pair recall@10 on target parties (`_planted`, `:89`);
  - decoy exposure (`_decoys`, `:102`);
  - Engine 2's recall on the planted "40+ camera won projects without AMC".

---

## 3. Security model

**Sessions** (`B/gapsense/auth.py`):
- **Passwords:** pwdlib argon2id, with rehash on login. Hashing runs in bounded slots.
- **Session ids:** server-side, in-memory, `secrets.token_urlsafe(32)`.
- **Cookie:** `__Host-gs_session` (dev: `gs_session`), HttpOnly, SameSite=Strict, Secure when not in dev.
- **Timeouts:** idle 30 min, absolute 8 h.
- **On login:** the session is rotated and the old one dropped.
- **Lockout:** 5 failures per user in 15 minutes, 20 per IP. Counters are in memory.
- **Timing:** an unknown user goes through `_DUMMY_HASH` verification, so the timing matches a wrong password.

**CSRF** (`current_user`, `:203`):
- Unsafe methods need `X-CSRF-Token` to equal the per-session token (`hmac.compare_digest`).
- They also need `Sec-Fetch-Site ∈ {same-origin, none}`, or, when that header is absent, Origin host == Host (`_check_same_origin`, `:136`).
- The token is returned by `/api/login` and `/api/me`. The SPA keeps it in memory only (`F/src/lib/api.ts`) and re-fetches it from `/api/me` when it is lost.

**Authorisation:**
- **Function level:** every route uses `_role(...)` (`api.py:87`). Denials are audited as `authz.deny`.
- **Role map** (`api.py:102–108`):
  - `Internal` = seller, solution_lead, sales_head, finance;
  - `Head` = sales_head;
  - `HeadOrFinance` = sales_head, finance;
  - `Finance` = finance;
  - `Partner` = partner;
  - `Deciders` = seller, solution_lead, sales_head;
  - `DigestHolders` = seller, solution_lead.
- **Object level (BOLA):** `assert_party_access` (`auth.py:241`) and `assert_project_access` (`:258`), plus `_visible_rec` (`api.py:596`) for cards. These answer **404**, never 403, and audit the denial.
  - Sellers can see parties they own or parties where they are a card's Solution Lead.
  - Partners can see only themselves.
- **Property level:** partners get their own response models (`PartnerBom`, `PartnerProject`, `PartnerRenewal`) with no GM, rebate, floor or priority fields. Inputs use `extra="forbid"`.

**Headers and limits** (`B/gapsense/security_headers.py`, pure ASGI):
- **API CSP:** `default-src 'self'`, `frame-ancestors 'none'` and so on.
- **SPA CSP:** adds `style-src 'unsafe-inline'` (`api.py:39`).
- **Other headers:** nosniff, no-referrer, Permissions-Policy, COOP/CORP. HSTS outside dev. `Cache-Control: no-store` on `/api` and `/bc`.
- **Body cap:** 64 KiB, enforced on both declared and chunked bodies.
- **Validation errors:** rendered without echoing input (`_validation_error`).

**Audit log** (`B/gapsense/audit.py`, `db.py:200–213`):
- Each row's hash = SHA-256 of the canonical JSON (ts, actor, action, object, detail, prev_hash). The chain is verified by `GET /api/audit/verify`.
- SQLite triggers block UPDATE and DELETE.
- `_FORBIDDEN_KEYS` rejects secret-looking detail keys.
- Appends are serialised by a process lock.

**Files:**
- `build_world.py` sets `os.umask(0o077)`, and `demo_credentials.txt` is opened with mode 600.
- All of `B/data` was `chmod -R go-rwx`'d; the current listing shows `drwx------`/`-rw-------`.

**LLM path:** described in §2.5. Partner text never reaches the model, and no tool use is allowed.

**What was tested** (`B/tests/`):
- `test_auth.py`: cookie flags, uniform failure, rehash, lockout, IP limit, idle and absolute timeouts, rotation and logout, CSRF and Fetch Metadata, cross-site login, role matrix, party/project BOLA matrices, BOLA audit over HTTP, headers, body limit.
- `test_security.py`:
  - number-check tokeniser gaps;
  - digit-flood DoS;
  - partner-typed number laundering through the LLM;
  - LLM failure fallback;
  - BFLA audit;
  - no reflection of unknown keys;
  - partner renewals isolation;
  - out-of-range ids → 422;
  - BC errors not cacheable;
  - bounded concurrent hashing.
- `test_audit.py`: the chain, the triggers, forbidden keys.
- Neither a DAST tool nor a dependency/CVE scan has been run.

---

## 4. Every result and number we claim

Reproduce the backend numbers from `B/` with:

```bash
.venv/bin/python -c "from gapsense import business_case as bc; print(bc.scenarios(), bc.worst_case(), bc.max_loss_if_stopped(), bc.mde_table())"
```

Read the evaluation numbers straight from `data/eval_uci.json` / `data/eval_synthetic.json`.

### 4.1 UCI Online Retail II, real data

Source: `data/eval_uci.json`; rerun with `scripts.backtest_uci`. Deck slides 1, 9 and A6 (slide 19).

| Claim (deck) | Value in JSON | Where |
|---|---|---|
| "+105% more correct suggestions" (slides 1, 9, A6) | `lift_vs_popularity.ease.precision.lift` = 1.0485 (CI 0.9078–1.2121 → "+91% to +121%") | EASE at **w = 0** |
| "+72% for item-kNN" (slides 9, A6) | `lift_vs_popularity.itemknn.precision.lift` = 0.7247 (CI +58% to +89%) | |
| Bars on slide 9: "Customers with ≥ 1 correct of 10": 29.8% vs 46.6% | `test.popularity.hit_rate` 0.2978, `test.ease.hit_rate` 0.4660 | on the **2,253 active** customers only; over all 5,224 eligible it is 12.8% vs 20.1% (`hit_rate_all`) |
| Bars "share of suggestions bought": 4.21% vs 8.62% | `precision` 0.04208 vs 0.08620 | active customers |
| "A 0.25 value weight keeps 98% of the hits and lifts captured sales to £54,034" | `test.ease_value_weighted.precision` 0.08469 / 0.08620 = 0.982; `captured_value` 54,033.63 vs 53,634.80 at w = 0 (+0.7%) | w chosen on validation (`validation.value_weight` 0.25); on test, w = 0.1 captures more (54,257.5) |
| "Ranking by cash alone cuts hits by 27%" | `tradeoff_curve[6].p_at_k` 0.06289 / 0.08620 = 0.730 | depends on `CASH_SHORTLIST = 50` |
| "1,067,371 lines → 775,543 clean; 2,253 customers; 4,616 items" | `dataset.ledger`, `test_accounts_active_new`, `items` | |
| Shipped config | `validation.shipped` = "ease", λ = 1000, T_half = 90; value-weighted precision lift = **+101%** (CI +87% to +117%) | the headline +105% is the unweighted model |

### 4.2 Synthetic blind test

Source: `data/eval_synthetic.json`; rerun with `build_world` or `evaluate.run`. Deck slide 9, right panel.

| Claim | Value | Note |
|---|---|---|
| "+24% correct suggestions vs best-sellers (95% range +19% to +29%)" | `levels.category.lift_vs_popularity.itemknn_value_weighted.precision` 0.2418 (0.1943–0.2926) | shipped = category / itemknn_value_weighted (w = 0.1); P@10 0.1129 vs 0.0909 |
| "Planted cameras → cabling found for 100% of buyers (best-sellers: 58%)" | `planted_recall.camera_to_honeywell_cabling.recall_at_k`: model 1.0, popularity 0.5844, **segment_popularity 0.8961** | 77 scored targets |
| "Flagged all 63 planted no-AMC camera sites" | `solution_gaps.camera_projects_40plus_no_amc` 63/63 | recall only; precision not measured |
| "one seasonal decoy still fools it" | `decoys.march_only_pair.shown_share.itemknn_value_weighted` 0.4967 (popularity 0.0033) | whale and region decoys are shown to 99–100% of eligible accounts by **every** method, popularity included |
| "3,000 partners, 420 SKUs, 600 projects" | 3,000 **parties** (2,547 partners + 453 enterprises) | wording mismatch |
| truth sealed by SHA-256 | `truth.sealed_hash_matches: true` | |

### 4.3 Business case

Source: `B/gapsense/business_case.py`. Deck slide 12, A7 (slide 20), slide 2 and A6.

**Formula:** result = R × blended GM − R × 55/365 × 9% − 0.5% × solution revenue + contracts × ₹40,000 × 20% − ₹0.8 Cr, where R = ₹500 Cr × lift.

| Scenario | Inputs | Computes to | Deck shows |
|---|---|---|---|
| worst | 2% lift, **100% enterprise box mix at 2.5%**, 100 contracts | −0.6056 | −₹0.61 (slide 12, A7); "−₹0.6 Cr" (A6) |
| conservative | 2%, standard mix, 300 contracts | −0.0356 | −₹0.04; "≈ breakeven" (A7) |
| base | 5%, 800 contracts | 1.1510 (annuity 0.64) | ₹1.15 |
| upside | 10%, 1,500 contracts | 3.0219 | ₹3.02 |
| base, solution GM 7% / 13% | | 0.9260 / 1.3760 | +₹0.93 / **+₹1.38** (decks corrected from the truncated 1.37 on 11 Dec) |
| max loss if stopped at month 6 | build midpoint ₹50 lakh + 6 months × ₹0.8 Cr/yr | 0.90 | "≈ ₹0.9 Cr (≈1.3% of FY26 PAT)" (slides 2, 12, A5) |

**Worst case, status at writing:** until today the code claimed −0.61 was "not reproducible". It now reproduces it from the definition in `3 Research/reports/CNL account brain v6.md:163`. It was added as a fourth scenario (`SCENARIOS`, `:41`). Slide 12 and A7 were relabelled to state that definition.

**Not computed in code** (check them against the filings):
- Slide 12 levers: "1 pp of revenue moved to brands ≈ ₹7.9 Cr segment result"; "one working-capital day ≈ ₹7.4 Cr, ≈ ₹0.67 Cr a year at 9%".
- "1.3% of FY26 PAT".

### 4.4 Power

Source: `business_case.sample_size` / `mde_table`; frontend duplicate in `F/src/lib/power.ts`. Deck slide 11.

- **2,943 per arm** detects 20% → 23% (two-sided α 0.05, 80% power, pooled variance), rounded to the nearest account.
- **6,509** detects 20% → 22%.
- **25,582** detects 20% → 21%.
- Clustering (×1.5) is mentioned in the deck but not computed.

### 4.5 Andheri card

Source: `recommendation_log` where project = `PRJ-000001`. Deck slide 8 and A0 (slide 13).

- **Prototype, card 1:**
  - "Add Honeywell cabling ×6 + CNL service AMC ×7 for Andheri office…";
  - est. profit **₹41,704** on ₹1,88,200;
  - **27-day** terms (observed days-to-pay);
  - **₹885/day**;
  - owner s.rao, SL sl.surveillance.
- **Prototype, card 2:** separate monitoring card, ₹12,000 GP, ₹72/day.
- **Deck slide 8:** labelled ILLUSTRATIVE, "est. gross profit ₹48,000 · **45-day** terms".
- **Deck A0:** "₹48,000"; "Sai pays in **30 days**".
- **Camera brand:** the Andheri installed cameras are **Dahua, not STQC** (`DAH-CAM-D4`). Slide 7's checklist says "Cameras (Matrix, Sparsh; STQC-certified)".

### 4.6 Other operational numbers

- **Exploration:** 90 of 4,211 shown cards are exploration (2.1%), plus 25 of the holdout rows. The deck (A3) says "10% exploration".
- **Open cards per seller:** s.rao has 514. The frontend shows the top 5 "today" (`TODAY_N = 5`, `F/src/routes/Digest.tsx`).
- **Credit:** 825 of 3,000 parties have utilised > limit, and 242 are > 30 days overdue. That drives the 2,852 collect_first holds. Note that `synth.credit` comments that only "2%" are made over-limit.

---

## 5. Change log of the last session (8–10 Dec 2026)

### Build

- **How it was built:** the backend modules, synthetic world, frontend and security pass were written by parallel agents against `SPEC.md`.
- **Plan input:** the Grok build plan was folded into SPEC.md.
- **Data download:** the UCI dataset was downloaded (user approved) to `B/data/uci/`.

### Bugs found and fixed

- **pure_cash scored 0.0%:**
  - Cause: it ranked the whole catalogue by price.
  - Fix: re-rank the model's own top-50 shortlist by value (`engines.evaluate`, `CASH_SHORTLIST`).
- **EASE lift displayed as "1.05%":**
  - Cause: `formatPct` guessed "percent if > 1".
  - Fix: it is now fraction-only (`F/src/lib/format.ts`). `F/src/lib/json.ts` also formats whole 0/1 rates as percentages, with a RATE guard ≤ 50.
- **Synthetic eval rendered as raw JSON / "[object Object]":** `_eval_shape` (`api.py:965`) now normalises it (shipped level, `planted`, `decoy_rows`), and Evidence.tsx renders tables. A `truth_sha256` field was added.
- **Logout 403 after a Vite hot reload:** the CSRF token was lost from memory. `api.ts` now recovers it from `/api/me`.
- **Bulk licence renewal said "Renew 1 × …":** qty is now packs (`round(value/list_price)`), and the card value is the contract value (`engines.renewals`). The templates start "Renew {qty} × {product}". Test: `test_bulk_licence_renewal_counts_packs_not_one`.
- **Money-losing deals were shown:** opportunities with est_gp ≤ funding cost are now held as `below_cost_of_cash` (`routing.run_all`). Test: `test_deals_that_lose_money_after_the_cost_of_cash_are_never_shown`.
- **Soft guardrail flags were lost:** they are now stored as a comma string in `facts.guardrail_flags`, and `_card` splits them back.
- **Registration clash returned 409:**
  - Why that was a problem: it let a partner probe whether a rival held a deal.
  - Fix: a clash now creates `pending_verification`. Only protected rows count as clashes (registered, or pending > ₹10 lakh) (`bom.register_project`). `test_bom.py` and `test_api.py` were updated.
- **Data file permissions:** files in `data/` were 644. `os.umask(0o077)` was added to `build_world.main`, plus a one-off `chmod -R go-rwx data`.
- **Kill switch:** it now requires a written reason in the UI (`F/src/components/Credit.tsx`).
- **Frontend polish:**
  - Digest: today's top 5 plus a backlog toggle.
  - Build: SITE_LABEL, brand dedupe, honest "pending verification" text.
  - JoinView: "joined" vs "with the data steward" counts.
  - Dashboard: ₹0 and number separators.
  - Login: aria-labels.
  - Account: "protected until" only for registered/pending projects.
- **Business case, 10 Dec:** the worst case is now reproduced and exposed as a fourth scenario. The API note was rewritten and the frontend label changed; this work was in progress during the writing of this brief.

### Deck edits

These went into `2 Deck/` (pptx edited with python-pptx run by run, PDF exported via Keynote). The Round 1 originals are in `Archive/`.

- **Slide 1:** stat +44% → **+105%**; footer "updated for the final on 9 December 2026".
- **Slide 9:**
  - new title;
  - bars rescaled to 29.8/46.6 and 4.21/8.62;
  - "GapSense (EASE)" labels;
  - summary box;
  - synthetic panel "SYNTHETIC · DONE" with 4 bullets;
  - new source line.
- **Slide 12, 10 Dec:** the worst-case bar label became "Worst case (2% lift, box only)", and the definition was added to the source line.
- **A6 (slide 19):** "+105% on real data; +72% for item-kNN".
- **A7 (slide 20), 10 Dec:** the scenario row now starts with the worst-case definition.

### Reorganisation

- **What moved:** everything was moved from `~/claude implementations/{gapsense,reports,research_notes}` and `~/Downloads` into this folder. The old → new paths are in README.md.
- **What was updated:** launch.json, the SPEC.md paths and the memory note now point here.
- **Checks:** all tests pass from the new location.

---

## 6. Known gaps and open risks

**Privacy:**
- **PAN is the `party_id`:**
  - It is a personal identifier for 754 proprietors under the DPDP Act.
  - It appears in URLs (`/accounts/{party_id}`), in every card's `party_id`, in `Account360.party.pan` and in the audit log.
  - The list-view pseudonym `Proprietor XXXXXX` (`api._display_name`, `:575`) is an unsalted SHA-256 of that same PAN. It is shown in the same payload as the raw `party_id`, so it hides nothing.
  - Fix: a surrogate id.
- **The steward queue shows the raw name:** `steward_queue` returns `raw_name` unpseudonymised (`api.py:1061`).
- **No retention job** for the audit log or recommendation_log. The deck (A4) promises "one-year logs".

**Robustness:**
- **WhatsApp link** is built from the request Host header (`api.whatsapp`, `ponytail` comment). That allows host-header poisoning of the link.
- **In-memory state:** sessions, lockout counters, settings (`rank.SETTINGS`) and the demo clock live in process memory. A restart logs everyone out and resets settings; more than one worker breaks them.

**Unfinished flows:**
- **Steward merge leaves transactions unlinked:** a merge through the API does **not** call `erp.propagate_party_ids` or re-run engines, so merged accounts' lines stay unlinked until the next build.
- **Kill switch off** does not restore held cards until the next engine run.

**Evidence weaknesses:**
- **Seasonal decoy:** it fools item-kNN (49.7% exposure).
- **UCI** is UK retail gift wholesale, at item level. Its results are propensity, not uplift.
- **One seed:** all synthetic results come from seed 42; there is no variance across seeds.
- **Synthetic circularity:** the patterns were designed by the same team that built the models.

**Deck and illustration:**
- **₹48,000 / 45-day:** the illustrative card on slide 8 and A0 does not match the prototype (₹41,704 / 27-day).
- **Hindi/Telugu templates:** not reviewed by native speakers.
- **2027 holiday dates:** provisional.

---

## 7. Review checklist: where we are most likely wrong

For each item: what to check, and how.

### 7.1 Data leakage across the temporal split

- **`make_fold`** (`engines.py:79`): train is `day < cutoff`, test is `[cutoff, end)`, owned groups are removed from the targets, and `value` uses train lines only. Confirm that **no** test-window line reaches X, the item median or `candidate`.
- **UCI segment** (`backtest_uci.folds`, `:55`): the segment is `df.groupby(acc)["Country"].first()` over the **whole** dataset, test window included. Is that a leak? Probably a minor one; quantify it.
- **Production tuning** (`engines._cnl_fold`): it filters `inv_date < as_of` and validates on the last 90 days. Then `train` refits with cutoff = as_of. Check that `p_by_rank` (validation) is not on a different scale from the refit model.
- **Synthetic:** `evaluate._arrays` loads **all** lines, including the test window, and relies on `make_fold` to split them. Check that `engines.solution_gaps(con, truth["as_of"])` in `evaluate.run` uses the full world, including the period after train_end. Engine 2's "63/63" is not a temporal test.
- **Truth seal:** it proves the file is unchanged since build. It does **not** prove blindness, because the generator code (patterns, decoys) is readable by the modeller.
- **Command:**

```bash
.venv/bin/python -c "import json;u=json.load(open('data/eval_uci.json'));print(u['protocol'],u['dataset']['cold_target_share'])"
```

### 7.2 Metric definitions

- **Active-only denominators:** `precision` and `hit_rate` are averaged over **active** accounts, those with a never-bought purchase in the window (`engines.metrics`, `:210`). That conditions on the future. The slide 9 bars say "Customers with at least one correct suggestion" without saying "among customers who bought something new". Compare `hit_rate_all`.
- **Synthetic category level is almost trivial:** there are only 22 categories and k = 10, so popularity already gets a hit rate of 81% (`levels.category.test.popularity.hit_rate` 0.8099).
- **Mixed populations in the bootstrap:** it pairs precision on active accounts with `captured` on all eligible accounts (`backtest_uci.run`, `:76–79`).
- **Choice of the "+105%":** the deck shows EASE at w = 0, but the "shipped" config is value-weighted (+101%). Decide which is honest for the headline.
- **Pure cash:** the −27% "cash alone" depends on `CASH_SHORTLIST = 50`. Re-run with 20 or 100 to see how fragile it is.
- **Planted recall** is measured on the planted *targets*. Segment popularity gets 90% on the cabling pattern, which the deck omits.
- **Decoys:** the whale and region decoys are shown to ~100% of accounts by every method, so they cannot discriminate. "One seasonal decoy still fools it" understates the problem.

### 7.3 Off-by-one in business days

- **Calendar functions:** `routing.add_business_days` (roll backward from a weekend start), `business_days_between` ((a, b]), and `sla_stage`, which marks a card overdue when `as_of > due_at`. Compare them with the deck (slide 10: T+1 accept, T+3 nudge, T+7 reassign).
- **Tick ladder:**
  - `tick` measures age from `created_at` for the nudge and reassign, but stale from `decided_at or created_at`.
  - An *accepted* card is never reassigned at T+7.
  - The T+3 nudge for accepted cards uses age since creation, not since acceptance.
- **Frontend calendar:** `F/src/lib/format.ts:addBusinessDays` ignores holidays, unlike the backend. `Dashboard.tsx:80,110` and `Build.tsx:223,254,281` use the real `new Date()` while the backend uses the demo clock (`2026-12-08`; today is 2026-12-10). The install-date `min` and the time-travel buttons can disagree with the server.
- **Tests to run:** `B/tests/test_routing.py`. Add cases for a Friday start, a holiday start, and 25-12-2026.

### 7.4 Money units (₹ vs lakh vs Cr)

- **Business case:** values are in Cr (`CR = 1e7`). The annuity is contracts × ₹40,000 × 20% / 1e7.
- **AMC price:** "per ₹1 lakh of hardware" at ₹10,000. `bom.quote` blocks = ceil(hardware/1e5).
- **Warranty AMC mismatch:** `_warranty_amc` prices the AMC SKU × **devices**. The AMC SKU is per ₹1 lakh, not per device, so check `pick_sku(by_component["amc"])`, which may pick the per-device NONCOMP SKU or the per-lakh SKU.
- **number_check** (`rank.py:338`): lakh/crore with a 5% tolerance. Fuzz it, for example with "₹4.8 lakh" against 4,82,130, and "₹1 crore" against 51,00,000.
- **Frontend formatters:** `formatINRShort`, `formatCr`, `rank.inr` (Indian grouping). Synthetic `credit.utilised` includes 18% GST while card values exclude GST, so the exposure-cap comparison mixes gross and net.
- **UCI captured value** is £ revenue; CNL captured value is gross margin. Do not compare them.

### 7.5 Rounding claims in the deck

- **1.376 → "+₹1.38":** now rounded in every deck and in the app (was truncated to 1.37 before 11 Dec).
- **−0.6056:** "−₹0.61" on slide 12 vs "−₹0.6 Cr" on A6.
- **Conservative −0.0356:** "−₹0.04" vs "≈ breakeven".
- **Sample size:** rounded to the nearest account rather than up (2,942.6 → 2,943). The conventional ceiling is the same here, but ceil would give 6,510 at 22%.
- **Slide 9:** "98% of the hits" (98.25%); "27%" (27.0%).

### 7.6 Deck text vs code mismatches

To search the deck text:

```bash
uv run -q --with python-pptx python <pptx skill>/scripts/slide_text.py "2 Deck/CNL_GapSense_PS1_Aurelius.pptx"
```

Mismatches already found:
- **Slide 2 vs slide 12:** slide 2 says "worst-case loss about ₹0.9 Cr", conflating it with the "maximum loss if stopped", while slide 12's worst case is −₹0.61 Cr.
- **Slide 7:** "Cameras (Matrix, Sparsh; STQC-certified)", but the Andheri fixture uses Dahua (non-STQC).
- **Slide 8 / A0:** ₹48,000 at 45-day terms (slide 8), "pays in 30 days" (A0), vs the prototype's ₹41,704 at 27 days.
- **Slide 9:** "3,000 partners", but there are 3,000 parties.
- **Slide 10:** "Registered project → that partner first (48–72 h), then another partner, then CNL". Not implemented: engines only offer the registrant, with no time-boxed hand-over.
- **A3:** "90-day expiry **without activity**"; the code expires 90 days after registration regardless of activity.
- **A3:** "10% exploration"; the realised share of shown cards is 2.1%, because ε applies only to the lead card per account and then only when the draw picks a non-greedy card.
- **A4:** "proprietors pseudonymised", but see §6.
- **A4:** "one-year logs built now"; there is no retention job.
- **Slide 8:** "Seven safety checks"; the code has nine hold codes, plus below_cost_of_cash.
- **Slides 1 and 9:** "more correct cross-sells … on real data" is SKU-level UK retail, while the CNL engine ships at **category** level (22 categories).

### 7.7 BOM formulas vs real-world sizing

- **Bitrate:** 0.75 Mbps/MP for H.265 at 15 fps; continuous 24 h recording, no motion-based reduction. Andheri gives 40 × 3 × 10.8 × 30 × 1.1 / 1000 ≈ 42.8 TB. Is that realistic, or is the storage oversized?
- **PoE:** the budget reserves class W (15.4) per port, not actual draw, which is conservative.
- **UPS:** a 1 kVA online UPS for 40 cameras over 3 floors; check that `load_w` includes every switch.
- **Cabling:** the 90 m permanent-link warning exists; uplinks are excluded from the count.
- **NVR split:** loop bound `ceil(need_ch/128)+2`.
- **Engine 2 coverage:** owning *any* SKU of a category fills a slot. One spare HDD counts as storage done.
- **STQC replacement:** quotes qty = **all** uncertified cameras even when the trigger is "site expands", while the template says "Installed cameras stay in service". Is that self-contradictory? Should qty be cameras − installed?
- **Gap probability:** the attach rate is computed over registered/won projects of the same template, so it is the same p for every project.

### 7.8 Guardrail order

- **Ordering:** `_check` returns the first failing code. So a kill-switched, out-of-stock, unauthorised card is counted only as `kill_switch`, and the dashboard's suppression counts are first-cause only.
- **Exposure cap** runs after the checks, greedy by p × GP. It mixes GST-inclusive utilised with GST-exclusive card values. Merged project lines are capped *before* `merge`, so one opportunity may be partly capped.
- **below_cost_of_cash** runs after `merge` and `score`, so a merged opportunity can hide a losing line inside a winning bundle.
- **Competing brand** fires when the party already buys another authorised, in-stock brand in the category. A pick that **is** the usual brand passes. Confirm `pick_sku` can still choose a non-usual brand.
- **Sources:** `rank.py:94–166`, `routing.py:264–285`, `test_rank.py`.

### 7.9 Holdout salt

- **Predictability:** `HOLDOUT_SALT = "gapsense-holdout-v1"` is a constant in source (`routing.py:33`), so anyone with the code can compute the arms.
- **Fixture placement:** `build_world.resolve` exits if Sai lands in the holdout.
- **Unstable arms:** arm membership can change if parties are added (ponytail note at `:127`).
- **Dashboard arm comparison bias** (`api.dashboard`, `:867`): it counts `won OR purchase after card creation` with no end date. Holdout cards can never be `won`, so treatment is favoured.
- **Exploration in the holdout:** `explore` also runs on holdout rows (25 flagged).

### 7.10 Exploration rate and the evaluation

- **Offline:** exploration is not in the backtests. The tuned model's P@10 assumes greedy ranking.
- **Live:** the digest pins exploration cards at slots 3, 13, 23, … (`_digest_rows`, `api.py:610`). The seller's 3rd card is therefore a random pick, which can lower measured acceptance.
- **Propensities** are logged per card (`facts.propensity`) but no IPS/DR estimator exists yet.
- **Settings:** the `exploration_share` setting changes ε only for the next run, and only in memory.

### 7.11 Authorisation on every endpoint

Enumerate routes:

```bash
grep -n "^@api\.\|^@bc\." B/gapsense/api.py
```

Then test each role × each route with the fixtures in `B/tests/conftest.py` / `test_api.py`. Specific suspicions:
- **`GET /api/projects/{id}`** takes `AnyUser` + `assert_project_access`. A seller who is SL on *any* card of a partner gets that partner's whole account.
- **`GET /api/accounts`:** solution_lead is not allowed, but the 360 view is.
- **`POST /api/recs/{id}/decision`:** sales_head may act on any treatment card. Should finance be blocked? It is now.
- **Kill switch:** it updates every open card for the party; is it audited even when 404? (It is not: the 404 comes before the audit.)
- **BC mock:** only the role is checked; there is no company scoping.
- **Partner response models:** confirm `PartnerBom` cannot leak `gm_pct` via `site` passthrough (`_site` copies parsed fields).
- **Clash leak:** the `pending_verification` status for a ≤ ₹10 lakh registration reveals a clash to the registering partner, because without a clash it would be `registered`. That defeats the reason the 409 was removed (`bom.py:396–410`; message in `F/src/routes/Build.tsx:348`).

### 7.12 Accessibility

- **Charts:** Recharts charts need `role="img"` and `aria-label`; BusinessCase has them, Evidence should be checked.
- **Colour:** colour-only state (warning bars, SLA overdue).
- **Keyboard:** cmdk palette, the digest's Accept / Not now / Need lead buttons, the WhatsApp phone mock.
- **Theming:** dark-mode contrast.
- **Hindi/Telugu:** `lang` attributes on the reason text.
- **How to check:** run the dev server and check with the browser accessibility tree. There are no automated axe tests.

### 7.13 Performance with a large world

**Hot spots:**
- `itemknn`/`ease` build dense n_items × n_items matrices. At SKU level that is 420²; at UCI 4,616² float64 inverted for every grid point.
- `group_scores` rolls SKUs up to categories with a Python loop over groups.
- `tune` runs ~2 × (25 + 8 + 4 + 4) fits per level on every cold `model()` call.
- Python loops:
  - `ids.resolve`: `suggest_gstin_fix` generates 15 × 36 candidates per bad GSTIN;
  - `engines.cross_sell`: per account, per rank;
  - `routing.merge`.
- SQLite queries:
  - `_coverage` uses `json_each`;
  - the dashboard `EXISTS` subquery runs per (arm, party, category);
  - `party_terms` uses julianday over all lines.
- `/api/engines/run` holds a global lock and runs synchronously in the request thread.

**How to measure:** time `routing.run_all` (its summary prints `seconds`) and `/api/dashboard` at `synth.generate(scale=…)` above 1, for example 3× or 10×. Profile with `python -X importtime` or `cProfile`.

### 7.14 Other suspicions worth a look

- **`rec_id` collisions:** the id excludes `sku`. Two cross-sell cards in the same category for one party would collide; possible after merge?
- **Registration ids:** `register_project` numbers projects by `COUNT(*)` of `REG-%`, so it is racy and collides if any row is ever deleted.
- **Audit chain:** it has no external anchor. Rewriting the whole file, or dropping the triggers, is undetectable; truncating the tail is undetectable.
- **`audit.append`** joins the caller's open transaction. `Pool.put` rolls back on return, so an audit row written inside a request that then raises can be lost.
- **`resolve` T1** links any record whose PAN exists, if the name floor passes. Check sister companies with similar names. JW ≥ 0.6 is a low bar.
- **`number_check`** accepts any number that appears inside any string fact, including product names such as "Air Touch V1" or "504 Wh". The LLM can therefore reuse such numbers.
- **Product catalogue:** contains Honeywell air purifiers, Corsair peripherals and so on. Check that these brands are only the ones the deck lists in A8 (`catalog.py`).

---

## 8. How to report findings

Return one list, most severe first. For each finding:

- **Severity:**
  - `critical`: wrong headline number, security hole, or demo-breaking;
  - `high`: wrong claim or logic bug a judge could hit;
  - `medium`: misleading or fragile;
  - `low`: polish.
- **Where:** `file:line` (paths relative to this folder), or `deck slide N` (main slides 1–12; A0–A10 = slides 13–23).
- **What is wrong:** one or two sentences, stating the claimed value and the actual value.
- **How to reproduce:** the exact command, request or input, and the output you saw.
- **Suggested fix:** one line, or "needs a decision".

**Rules:**
- Do not edit files unless asked.
- Do not print the demo passwords.
- Keep everything offline: no uploads of code or data.
- Separate *verified* findings, which you reproduced, from *suspected* ones.
