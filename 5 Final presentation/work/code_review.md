# GapSense code review: independent pass, 10 Dec 2026 (night)

> **Status 11 Dec, midday:** findings 1–9, 11, 12, 14, 15, 16 and 18 are FIXED in the backend, with a regression test each (238 tests pass); the world was rebuilt and the screenshots retaken. Not fixed: #10 (decoy metric, not claimed anywhere), #13 and #17 (frontend, frozen). New numbers: `facts.md`, "Bug-fix corrections".

Scope: backend `4 Prototype/backend/gapsense/*.py`, `scripts/backtest_uci.py`, tests, and the frontend where it shows numbers.
Method: read-only. All experiments ran on copies of `data/gapsense.db` in a scratch folder. `build_world.py` was not run, and the credentials file was not opened.
Baseline: `.venv/bin/python -m pytest -q` gives **225 passed**.
Out of scope: the priority formula change in `rank.priority`, which another session is doing. It was already live in the DB I copied (Andheri ₹1,046/day = 0.6003 × (40,460 − 1,253) / 27 × 1.2 ageing boost).

Paths below are relative to `4 Prototype/backend/` unless they start with `frontend/`.
"DB" means a copy of `data/gapsense.db` taken at 22:07 on 10 Dec, truth hash `a8b58c9d…320baef`.

---

## Findings, most severe first

### 1. HIGH: gross profit is overstated 24–48% for mid and key partners (767 shown cards)
- **Where:**
  - `gapsense/rank.py:107`: `est_gp = est_value × (gm_pct + rebate)/100`.
  - `gapsense/engines.py:394`: cross-sell `est_value = list_price × qty`.
- **What is wrong:** the ledger defines margin as `value − qty × unitCost`, with `unitCost = list × (1 − gm)` (`erp._line:94`, `synth.bc_documents:774`). The segment discount (mid 2%, key 4%, `catalog.partner_price`) therefore comes straight out of margin. The engines instead:
  - apply `gm_pct` to the discounted value (Engine 2, renewals);
  - or to the undiscounted list price (cross-sell, which also overstates value by 2–4%).
  
  Andheri / Sai is `long_tail`, so the demo card itself is right (₹40,460 checks out line by line). Every mid or key card is not. This also feeds priority, the exposure-cap order and dashboard pipeline GP.
- **Reproduction:** on the ledger, the engine formula against the ledger's own margin:
  ```sql
  SELECT pa.segment, SUM(t.gross_margin), SUM(t.value*p.gm_pct/100) FROM transaction_line t
  JOIN product p ON p.sku=t.sku JOIN party pa ON pa.party_id=t.party_id GROUP BY 1;
  -- key +41.3%, mid +23.9%, long_tail 0.0%
  ```
  On shown cross-sell cards (`state='created'`):

  | Segment | Cards | Card GP | Ledger-consistent GP | Overstatement |
  |---|---|---|---|---|
  | key | 51 | ₹18.96 lakh | ₹12.77 lakh | +48% |
  | mid | 619 | ₹1.57 Cr | ₹1.22 Cr | +29% |

  Shown mid/key cards across all engines: 767 of 3,854.
- **Minimal fix:**
  - value = `partner_price(sku, segment) × qty` for every engine;
  - `est_gp = qty × (partner_price − list × (1 − gm)) + value × rebate`.
  
  Also make `tests/conftest.add_line` use the ledger definition, because the tests currently encode the wrong one.

### 2. HIGH: every warranty-AMC card quotes the UPS battery contract × device count
- **Where:** `gapsense/engines.py:614` (`_warranty_amc`).
- **What is wrong:**
  - `pick_sku` over all four AMC SKUs falls through to "most peers bought", which is `AMC-UPS-BATT-12`: "UPS battery-replacement contract, per kVA", ₹2,200.
  - qty = number of devices. So a surveillance site with 129 devices is offered 129 kVA of UPS battery contract (₹2.84 lakh). Workstation projects get the same.
  - The right SKU is `AMC-CCTV-COMP-12` per ₹1 lakh of hardware (`bom.quote` already does `ceil(hardware/1e5)`), `-NONCOMP` per device, or `AMC-DC-COMP-12` for server rooms.
  - Side bug: when the warranty has already ended, the text says "warranty ends 2026-11-30 (-8 days)".
- **Reproduction:**
  ```sql
  SELECT sku, state, COUNT(*), SUM(est_value) FROM recommendation_log
  WHERE json_extract(facts_json,'$.why')='warranty_amc' GROUP BY 1,2;
  -- AMC-UPS-BATT-12 | created 24 | ₹21.34 lakh ; suppressed 22 ; holdout 1  (no other SKU)
  ```
  Sample text: "Offer AMC on 129 devices at Begumpet warehouse … Est. profit ₹56,760 on ₹2,83,800".
- **Minimal fix:**
  - choose the AMC SKU by template (`surveillance` → `AMC-CCTV-COMP-12`, `server_room` → `AMC-DC-COMP-12`);
  - qty = `ceil(installed hardware value / 1e5)`, or use NONCOMP × devices;
  - the template should say "ended N days ago" when `days_left < 0`.

### 3. HIGH (demo, if engines run after step 3): registering Andheri in the BOM builder creates a second "Andheri office" card that outranks the story card
- **Where:** `gapsense/engines.py:517` (`solution_gaps` takes every `registered` project, including a design with nothing bought). Interacts with `rank.py:161-166` (finding 4) and the exposure cap.
- **What is wrong:** the partner registers a 40-camera, 3-floor Andheri site. Its est. value is ₹8.11 lakh, which is ≤ ₹10 lakh, so the status is `registered`. The next engine run then produces, for Sai:
  - a new top card, REG-000001: "Add Generic NVR ×1 + Generic storage ×6 + … for Andheri office. Why: 40-camera site has **0 of 9** components". It is worth ₹4.94 lakh at **₹1,863/day**, ahead of the story card (PRJ-000001, cabling + AMC, ₹1,043/day);
  - a **duplicate monitoring card** for "Andheri office";
  - the 40 Sparsh cameras for the new site **held as `competing_brand`**;
  - the PC cross-sell **capped from 3 units to 1** by the exposure limit.
- **Reproduction:** on a DB copy, with the same `_quote` call the API makes:
  ```python
  q = api._quote(con, "P000001", bom.parse_site("Andheri office, 3 floors, 40 cameras, 30-day recording"))
  bom.register_project(con, "P000001", q["site"], q["lines"], "Andheri office", <valid GSTIN>, "2026-12-20", "2026-12-08")
  routing.run_all(con, "2026-12-08")
  # Sai's cards by priority: REG-000001 gap ₹1,863/day > PRJ-000001 ₹1,043/day; REG ip_camera suppressed competing_brand; pc qty 1
  ```
- **Minimal fix:** needs a decision.
  - Simplest for the demo: do not run engines between step 3 and step 4, or register under a different site name.
  - In code: skip registered projects with `owned_n == 0`. The partner's own BOM is already the quote, so a "gap" on a design nobody has bought is noise.

### 4. MEDIUM: the `competing_brand` guardrail ignores spec, stock and placeholder brands
- **Where:** `gapsense/rank.py:161-166`.
- **What is wrong:** a line is held if the party has ever bought another brand in the category and *any* SKU of that brand in the category is in stock. Two consequences:
  - Generic conduit (`GEN-CND25-100`, brand "Generic (to validate)", which is in `UNRESTRICTED_BRANDS`) is held whenever the partner buys Honeywell cable.
  - Sai's Sparsh 4MP dome is held because some Matrix camera is in stock, even though the equivalent `MTX-CAM-D4` has 0 on hand and 0 inbound. This is why the BOM builder offers Sparsh in the first place.
  - It also counts non-STQC Dahua as a "usual" camera brand.
- **Reproduction:**
  ```sql
  SELECT r.sku, p.brand, COUNT(*) FROM recommendation_log r JOIN product p ON p.sku=r.sku
  WHERE decision_reason='competing_brand' GROUP BY 1,2;
  -- GEN-CND25-100 Generic 13 ; AOC-MON-24F 7 ; SPR-CAM-D4 1
  SELECT * FROM inventory WHERE sku IN ('SPR-CAM-D4','MTX-CAM-D4');  -- MTX 0/0, SPR 45/0
  ```
- **Minimal fix:**
  - skip the check for `catalog.UNRESTRICTED_BRANDS`;
  - require the alternative to be the same component and spec (mp/form for cameras), in stock, and sellable (STQC for cameras).

### 5. MEDIUM: rec_id collisions overwrite a shown project card with a held line
- **Where:** `gapsense/routing.py:138` (`rec_id` = party|project|engine|category|sub_id). Writes happen in `assign`, `routing.py:173-185`.
- **What is wrong:** kept and held candidates are merged separately (`run_all`). A project whose cabling line is kept but whose conduit line is held yields two rows with category `cabling` and the **same rec_id**. The upsert takes the last row (held), so the real card is replaced by a suppressed conduit line. The brief listed this as a suspicion (§7.14); it does happen.
- **Reproduction:** replaying `run_all` up to `assign` on a DB copy: 9,970 rows, 9,967 distinct rec_ids.
  ```
  PRJ-000114 (P000902, treatment): kept cabling HON-C6U305 ₹49,600  vs  held GEN-CND25-100 competing_brand ₹24,000
  DB now: Red363c2e62195282 | cabling | GEN-CND25-100 | 24000 | suppressed | competing_brand | treatment
  ```
  PRJ-000218 and PRJ-000025 are the same case (holdout arm).
- **Minimal fix:** add `"held" if c.get("suppressed") else ""` (or the sku) to the rec_id key. Better still, merge kept and held lines of one project into one card.

### 6. MEDIUM: 1,746 cards read "Held: collect first, 0 days overdue."
- **Where:**
  - `gapsense/rank.py:145` (over limit → `collect_first`);
  - `rank.py:49` (template);
  - `gapsense/synth.py:697` (credit limit).
- **What is wrong:**
  - Over-limit is lumped into `collect_first`, so the text contradicts itself. The 360 credit chip says `over_limit` (`api._credit_status`), while the card says "collect first, 0 days overdue".
  - The cause in the data: limit = 1.5 × monthly gross, but open AR at 30–60-day terms plus up to 25 days' payment delay is often more than 1.5 months of sales. 839 of 3,000 parties (28%) are over limit; the comment at `synth.py:700` intends ~2%. 644 of them are not > 30 days overdue. This inflates the collect-first holds (2,889) and the dashboard "suppressed" count.
- **Reproduction:**
  ```sql
  SELECT r.reason_text, COUNT(*) FROM recommendation_log r JOIN credit c USING(party_id)
  WHERE r.decision_reason='collect_first' AND c.overdue_days<=30 GROUP BY 1 ORDER BY 2 DESC LIMIT 1;
  -- Held: collect first, 0 days overdue. | 1746
  SELECT COUNT(*), SUM(utilised>limit_amt), SUM(utilised>limit_amt AND overdue_days<=30) FROM credit;  -- 3000|839|644
  ```
- **Minimal fix:**
  - return a separate `over_limit` code with its own text ("Held: over credit limit by ₹X");
  - in synth, size the limit on AR (e.g. ≥ 1.1 × utilised for good payers).

### 7. MEDIUM: the exposure cap compares GST-inclusive `utilised` with GST-exclusive card values
- **Where:** `gapsense/rank.py:110,117`. `credit.utilised` is gross incl. 18% GST (`synth.py:692-693`); `est_value` is net.
- **What is wrong:** every card uses 18% less of the limit than it really would. Folded cross-sell lines also use up budget before `merge` drops them (e.g. Sai's `GEN-CSG25-100`).
- **Reproduction:** Sai, with limit ₹15 lakh and ₹0 utilised. The greedy allocation over Sai's candidates, with values × 1.18, leaves ₹10.83 lakh of room for the PC card, whose gross value is ₹10.97 lakh. The PC card should be **2 units, not 3** (scratch script replaying `apply_guardrails`). The brief lists this as "still open"; this shows it changes a card in the demo account.
- **Minimal fix:** `room` comparisons and decrements on `est_value × (1 + GST)`, or store utilised net. Apply the cap after `merge`.

### 8. MEDIUM: the Engine 1 model cache goes stale after a steward merge
- **Where:** `gapsense/engines.py:453`. The fingerprint is `COUNT(*), MAX(id), SUM(qty)` of `transaction_line` plus the product count, none of which change when `steward_decide` relinks `party_id`.
- **What is wrong:** after the demo's step 2 merge, `/api/engines/run` on the same pooled connection (the LIFO pool makes this likely) reuses the old model. It keeps recommending categories the merged account already buys, with the old `p_by_rank`. The brief's 10 Dec fix #3 says "cards refresh on the next engine run"; for cross-sell they do not.
- **Reproduction:** on a DB copy (scratch `stale_model.py`), before and after `ids.steward_decide(con, 1, "merge", "fin")` for Sai's typo card BR-C00001, which holds two Kaspersky invoices:
  ```
  same cached model object after merge: True
  after merge, same connection : [... 'pc', 'endpoint_security' (p 0.0221), 'rack', ...]
  after merge, fresh connection: [... 'pc', 'rack', 'server', ...]            # endpoint_security gone (now owned)
  ```
  Sai's top 3 are unchanged at k = 3, so the demo card set survives. The other 112 steward records are affected.
- **Minimal fix:** add `SUM(party_id IS NOT NULL), TOTAL(length(party_id))` (or a counter bumped by `steward_decide`) to the fingerprint, or clear `_MODELS` in `steward_decide`.

### 9. MEDIUM: a card withdrawn once can never come back
- **Where:** `gapsense/routing.py:185` (upsert `WHERE recommendation_log.state IN ('created','suppressed','holdout')`) and `:192-194` (withdraw → `stale`).
- **What is wrong:**
  - Any card missing from one run (renewal window moved by a clock change, cross-sell top 3 reshuffled, project briefly fully covered) becomes `stale/withdrawn`.
  - When a later run produces the same `rec_id`, the upsert's `WHERE` is false: the row stays stale and the opportunity is silently never shown again.
  - The same applies to a party whose cards were withdrawn while the kill switch was on.
- **Reproduction:** from the code. ON CONFLICT … DO UPDATE … WHERE excludes `state = 'stale'`, so the new values are discarded.
- **Minimal fix:** include `(state = 'stale' AND decision_reason = 'withdrawn')` in the upsert `WHERE`, so only system withdrawals are revived.

### 10. MEDIUM (evaluation claim): the decoy "excess" metric is confounded, so "≤5 pts over a control group" proves little
- **Where:** `gapsense/evaluate.py:102-125`; Evidence page; deck slide 9.
- **What is wrong:**
  - Popularity has no co-occurrence signal, so it cannot be "fooled" by a pair. Yet its excess on the region pair (+7.1 pts) is **higher** than the shipped model's (+4.9 pts).
  - The exposed and control groups therefore differ systematically. Accounts holding the antecedent own more categories, so their never-bought top 10 is more exhaustive.
  - The model also shows `server` to 92.5% of the control group, so its excess can never exceed 7.5 pts. That is a ceiling, not evidence.
  - The whale pair's −30 pts excess is the same artefact in the other direction.
- **Reproduction:** `data/eval_synthetic.json` → `decoys.region_only_pair.excess`: `popularity 0.0712, segment_popularity 0.0709, itemknn_value_weighted 0.0489`; `control_share.itemknn_value_weighted 0.9249`.
- **Minimal fix:**
  - report model excess minus popularity excess (a difference-in-differences against a pair-blind baseline);
  - measure at k = 3, the cards actually shown, where the ceiling does not bind;
  - soften the deck wording until then.

### 11. MEDIUM: "Need lead" and T+7 reassignment send most cards to a `pool` nobody can open
- **Where:**
  - `gapsense/routing.py:215,253` (`row["solution_lead"] or POOL`);
  - `routing.py:169` (`cnl_desk`).
- **What is wrong:**
  - 3,510 of 3,854 open treatment cards have no Solution Lead: all cross-sell and renewals, plus every server-room or workstation project, because only `sl.surveillance` exists.
  - On T+7 or "Need lead" they move to owner `pool`. No user, digest or screen reads `pool`; the frontend never mentions it except a label in `Signature.tsx:14`. The dashboard shows only 20 escalations.
  - `cnl_desk` renewal cards (2 created) are likewise unowned.
  - After the demo's "+7 days", most of s.rao's untouched cards disappear from every queue.
- **Reproduction:** `SELECT COUNT(*) FROM recommendation_log WHERE state='created' AND arm='treatment' AND solution_lead IS NULL;` returns 3510. `grep -rn pool frontend/src` finds only the Signature label.
- **Minimal fix:** reassign to the branch sales head (already computed in `tick` as `heads`) instead of `pool`. Show `pool` and `cnl_desk` cards on the dashboard.

### 12. LOW-MEDIUM: renewal pack counts are wrong for mid and key resellers (10 shown cards)
- **Where:** `gapsense/engines.py:595`: `packs = round(value / list_price)`. The contract value is at the reseller's **partner price**.
- **What is wrong:** a key reseller's 70-camera monitoring contract (₹1,00,800 = 70 × ₹1,440) reads "Renew 67 × …". Errors are 1–6 units once the qty reaches 25 (mid, 2% off) or 13 (key, 4% off).
- **Reproduction:** join renewal cards to `subscription` and divide by `partner_price` for the reseller's segment, excluding capped cards. 10 created cards are off, e.g. P001055 ZIC-MON-12 67 vs 70, P002106 KAS-PRE-3D1Y 38 vs 40, P001329 57 vs 58. 10 more are off among suppressed and holdout cards.
- **Minimal fix:** divide by `catalog.partner_price(product, segment_of(reseller or party))`, or store qty on `subscription`.

### 13. LOW: the frontend clock disagrees with the server clock
- **Where:**
  - `frontend/src/routes/Dashboard.tsx:80,110`;
  - `frontend/src/routes/Build.tsx:218-222`;
  - `frontend/src/lib/format.ts:addBusinessDays`.
- **What is wrong:**
  - "Advance time +N" counts from the **real** date, ignoring holidays, while cards were created on the demo date 2026-12-08. On 12 Dec, "+7" goes to 22 Dec, which is 10 business days after creation. "+1" lands at age 4, so it shows a T+3 nudge, not a T+1 reminder.
  - Build's "protected until" preview uses real today + 90, while the server uses demo today + 90. On 12 Dec the preview says 12 Mar and the result says 8 Mar.
  - Build also says verification is "usually within one business day" (line 268) and "within 2 business days" (line 348).
- **Reproduction:** read the code. `useState(() => toISODate(addBusinessDays(new Date(), 7)))`.
- **Minimal fix:** base both on `/api/clock` (already exposed), and get dates from the server.

### 14. LOW: the SLA ladder skips "contact due" for accepted cards
- **Where:** `gapsense/routing.py:254-257`.
- **What is wrong:** the `elif` order means an accepted card aged ≥ 3 business days always matches the nudge branch, even after the nudge was sent. So `sla.t2_contact_due` never fires once a tick jumps past T+2. Age is measured from creation, not acceptance. An accepted card is never reassigned at T+7.
- **Reproduction:** read the code.
- **Minimal fix:** compute age from `decided_at` for accepted cards, and test `(rec, action) in sent` before choosing the branch.

### 15. LOW: the STQC replacement engine never fires in the synthetic world
- **Where:** `gapsense/engines.py:_stqc_replacements`; synth installed base.
- **What is wrong:** `installed_base` holds only Matrix (STQC) cameras (12,648 units, back to 2024-06), although 3,565 Dahua (non-STQC) camera lines were invoiced from Dec 2024 to Mar 2026. Zero `stqc_*` cards exist in any state, so deck slide 7's "certified replacement quote" has no live example.
- **Reproduction:**
  ```sql
  SELECT COUNT(*) FROM installed_base i JOIN product p USING(sku) WHERE p.component='ip_camera' AND p.stqc=0;  -- 0
  SELECT COUNT(*) FROM recommendation_log WHERE json_extract(facts_json,'$.why') LIKE 'stqc%';             -- 0
  ```
- **Minimal fix:** have synth build the installed base from the camera SKUs actually invoiced to each project.

### 16. LOW (authorisation): Solution Lead object access comes from rows the lead never sees
- **Where:** `gapsense/auth.py:250-254`.
- **What is wrong:** any `recommendation_log` row naming the SL grants the party's whole 360, including holdout, suppressed and stale rows. `sl.surveillance` can open 332 parties; only 184 of them have a shown treatment card.
- **Reproduction:**
  ```sql
  SELECT COUNT(DISTINCT party_id), COUNT(DISTINCT CASE WHEN arm='treatment' AND state NOT IN ('suppressed','stale') THEN party_id END)
  FROM recommendation_log WHERE solution_lead='sl.surveillance';   -- 332 | 184
  ```
- **Minimal fix:** add `AND arm = 'treatment' AND state IN OPEN` to that query.

### 17. LOW: the Evidence decoy table prints the excess as a raw decimal
- **Where:** `frontend/src/lib/json.ts:10` (RATE regex). `excess_*` keys match none of its alternatives.
- **What is wrong:** the table shows `0.0489` / `-0.3038`, while its caption and the deck talk in percentage points.
- **Minimal fix:** add `excess` to `RATE`.

### 18. LOW: dashboard "suppressed" mixes arms
- **Where:** `gapsense/api.py:883,891-892`.
- **What is wrong:** the KPI and the suppression breakdown include 1,049 holdout-arm suppressed rows, while open, pipeline and overdue are treatment only.
- **Minimal fix:** add `AND arm = 'treatment'`.

---

## Checked and found sound (so you need not re-check)

- **Route authorisation:** I enumerated every route's role dependency from the routers. Each matches the brief's role map; nothing is public except `/api/health` and `/api/login`. Partner-only routes are partner-only. `GET /api/projects/{id}` is any-user plus `assert_project_access`. BC mock is head/finance.

  ```
  logout/me/clock(GET): any user · clock(POST), dashboard, sla/tick, engines/run, settings, eval: sales_head
  digest: seller,SL · decision, flag, whatsapp: seller,SL,head · accounts: seller,head,finance · accounts/{id}: internal
  business-case, power, audit/verify, /bc/*: head,finance · steward/*, kill-switch: finance · bom, projects, partner/renewals: partner
  ```
- **UCI segment leak (brief §7.1):** not a leak. The cleaned rows are chronological (0 out of order). `groupby().first()` therefore takes each customer's earliest row, and for all 5,224 eligible customers the segment equals the one computed from train rows only. Mismatches: 0.
- **Temporal splits:**
  - `make_fold` uses train lines only for X, `value` and `candidate`.
  - `evaluate._level` tunes on [test − 90 d, test) and tests on the sealed window.
  - Production `_cnl_fold` filters `inv_date < as_of`.
  - There are no transaction lines after 2026-12-07.
- **Andheri card numbers:**
  - 6 × ₹11,800 cable + 1 × ₹2,400 RJ45 + 3 × ₹6,000 rack + 18 × ₹1,500 conduit + 7 × ₹10,000 AMC = ₹1,88,200;
  - GP = ₹38,996 margin + ₹1,464 Honeywell rebate (2%) = ₹40,460;
  - 6 of 9 components, 27-day terms;
  - 5th in s.rao's digest: an exploration card sits at slot 3, and today shows 5.
- **`number_check`:**
  - "₹4.8 lakh" matches ₹4,82,130; "₹1 crore" does not match ₹51 lakh; "₹4.6L" is rejected.
  - Still accepted: "1 V1 unit" (a number from a product name) and words like "half".
- **Business-case units:** Cr throughout; the annuity is 800 × ₹40,000 × 20% / 1e7 = 0.64.

## Not done

- No frontend test, `tsc` or browser run (the brief says they pass).
- No performance runs at scale above 1.
- No deck text check.
