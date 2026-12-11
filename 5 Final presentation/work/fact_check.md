# GapSense deck: fact check (10 Dec 2026)

**Deck checked:** `5 Final presentation/work/current_deck_text.md`, which is generated from `2 Deck/CNL_GapSense_PS1_Aurelius.pptx` and has 23 slides.

**Method:**
- Prototype numbers were re-read from `backend/data/eval_uci.json`, `eval_synthetic.json` and `gapsense.db` (opened read-only), or recomputed with `gapsense/business_case.py` and `gapsense/rank.py`.
- Company and regulatory facts were checked against primary filings fetched on 10 Dec 2026:
  - FY26 audited results (14 May 2026);
  - Q2 FY27 investor presentation;
  - Q2 FY26 call (12 Nov 2025) and Q4 FY26 call (15 May 2026) transcripts;
  - Zicom (4 Nov 2026) and Infinova (13 Jul 2026) exchange disclosures;
  - Q1 FY26 investor presentation;
  - CRISIL rationale (6 Aug 2026).
- Each source is named in the table below.
- `demo_credentials.txt` was not opened.

## Summary

**Counts (120 rows):**

| Status | Rows |
|---|---|
| VERIFIED | 94 (4 of them from press coverage only) |
| WRONG | 8 (7 distinct issues: slide 8 and A0 are one contradiction) |
| UNVERIFIABLE | 6 (9 items in the list below, which includes some not given their own row) |
| ASSUMPTION | 12 (all reproduce in `business_case.py` or are labelled on their slide) |

A further 22 rows are marked **FLAG**: the figure itself is right, but the wording overclaims or contradicts another slide. These rows are counted under their main status.

### WRONG: fix before the final

1. **Slide 9, synthetic panel: "3,000 partners".**
   - The world has 3,000 **parties**: 2,547 partners and 453 enterprise accounts (`gapsense.db`, `party.kind`).
   - Fix: "3,000 accounts (2,547 partners, 453 enterprises)".
2. **Slide 8 vs A0, Andheri card.**
   - Slide 8 says "₹48,000 · 45-day terms"; A0 says the same ₹48,000 but "Sai pays in 30 days". The two slides contradict each other.
   - The prototype's actual card (`recommendation_log`, `PRJ-000001`): gross profit **₹40,460** on ₹1,88,200, **27-day** terms, ₹1,046/day.
   - Fix: use the prototype figures on both slides, or at least the same terms on both.
3. **A7: "base with solution margin 7%/13%: +₹0.93 / +₹1.37 Cr".**
   - The 13% case computes to 1.376, which is **+₹1.38 Cr** (`business_case.solution_margin_sensitivity`). The deck truncates instead of rounding.
4. **Slide 4: "May 2026 · New Microsoft ERP live".**
   - On the 15 May 2026 call the CMD says "last year, what we did was we moved to a new ERP" (Q4 FY26 transcript p.~16).
   - May 2026 is when this was disclosed, not when the ERP went live (that was during FY26).
   - Fix: "FY26 · moved to Microsoft ERP (disclosed May 2026)".
5. **Slide 3 source line: "Q2 FY27 investor presentation p.8".**
   - The gross-margin figures (11.34% / 7.90%) are on p.8.
   - The brand-share figures (17.37% / 14.20%) are on **p.18**.
   - Fix: cite "pp.8, 18".
6. **A3: "90-day expiry without activity".**
   - The prototype expires a registration 90 days after registration **regardless of activity** (`bom.PROTECTION_DAYS = 90`). All 600 projects have `expires_at = registered_at + 90`.
   - Fix: say "90 days from registration", or build the activity reset.
7. **A4: "security controls and one-year logs built now".**
   - No retention job exists for `audit_log` or `recommendation_log`; a grep of `gapsense/*.py` finds none.
   - Fix: "one-year retention planned".

### UNVERIFIABLE

1. **"202 permanent employees"** (slides 1, 2, 3).
   - The FY26 annual report is the cited source. Its PDF is over 10 MB, so the fetch failed, and web search found no copy.
   - Other public figures differ: the Q1 FY26 investor presentation says "350+ skilled workforce", and StockAnalysis gives 370 employees at Mar 2025.
   - Bring the annual report page reference: a judge may quote 350+.
2. **A8 / slide 7: "Brands from CNL's FY26 annual report vendor table".**
   - The table itself could not be reached.
   - 20 of the 24 brands are confirmed in other CNL filings: the Q1 FY26 investor presentation, the Q4 FY26 call and the Q2 FY27 investor presentation.
   - **Super Micro, OM Systems, BRYT** and **Corsair ("FY26 partnership")** were not found in any document fetched.
3. **Slide 10 source: "seller acceptance figure from the Karlinsky-Shichor and Netzer B2B field experiment".**
   - No acceptance figure appears on the slide.
   - The paper reports +11% profit on treated quotes, not an acceptance rate.
   - Fix: remove the citation, or state the figure and its page.
4. **Slide 10:** "overlay-credit practice per Alexander Group and WorldatWork", and "deal-registration pattern per Dell and Cisco" (48–72 h). These were not checked in this pass, and no figure depends on them.
5. **A4: "AZB and ELP analyses", "SCC Online on s.3(3)".**
   - AZB's DPDP note and SCC Online's DPDP and MeitY posts exist.
   - The ELP note and the SCC Online s.3(3) piece were not opened.
   - The Competition Act characterisation (s.3(3) hub-and-spoke, s.3(4) tie-ins) was not checked against the statute text online.
6. **A9 #13, #15, #19 (IBM MAP / Perlich, Splink, Mordor / MarketsandMarkets).** These were not fetched; they are reference-only and carry no figure on the slides.
7. **Slide 12 / A7: "build ₹40-60 lakh", "running cost ~₹0.8 Cr/yr".** These are team estimates with no external source. They are labelled as assumptions, and the code reproduces them.
8. **A5: "~₹5 lakh/yr even at marketing rates".**
   - This matches the team's note: ₹43,600/month at vendor-reported WhatsApp marketing rates (`renewals_ranking_routing.md:178`).
   - Meta's own rate card was not checked.
9. **Slide 4: "BSNL exchange disclosures".**
   - The BharatNet value (₹3,194.83 Cr, advance work order) is confirmed only by press: Indian Infrastructure, scanx and Whalesbook.
   - The exchange filing itself was not opened.

### Overclaims and internal inconsistencies a judge could catch (FLAG)

- **Slides 1 and 9 headline "+105% … on real data".** The number is right, but:
  - It is UK gift-ware wholesale data (2009–11) at SKU level, while the CNL engine ships **item-kNN at category level**.
  - The configuration the backtest itself "ships" is the value-weighted model: **+101% (CI +87% to +117%)**. +105% is the unweighted w = 0 model.
  - The slide 9 phrase "the deck's item-kNN alone gives +72%" is garbled. It should read "item-kNN, the method GapSense runs on CNL-shaped data, gives +72%".
- **Slide 9 bar label "Customers with at least one correct suggestion (of 10)".**
  - The 29.8% vs 46.6% is measured only among the 2,253 customers who **did** buy something new; this conditions on the future.
  - Over all 5,224 eligible customers it is 12.8% vs 20.1% (`hit_rate_all`).
  - Fix: label it "…among customers who bought a new item".
- **Slide 9: "lifts captured sales to £54,034".**
  - That is +0.7% over w = 0 (£53,635).
  - On the test set, w = 0.1 captures more (£54,258). "Keeps 98% of hits at almost the same value" is the honest phrasing.
- **Slide 9 synthetic panel:**
  - **Cabling:** "best-sellers: 58%" omits that *segment* best-sellers reach 88% on the same pattern.
  - **"No decoy fools it":** the model shows the region-decoy category (server) to 97% of decoy accounts and to 92% of control accounts. The excess is low because it shows servers to nearly everyone.
  - **The 65/65 no-AMC sites:** this is recall only, and Engine 2 just checks whether an AMC line exists.
  - **Category level:** best-sellers already hit 80% of active accounts there, so +23% is on a near-trivial task.
- **Slide 2 "at most ₹0.9 Cr lost" / A5 "loss capped near ₹0.9 Cr".**
  - The figure is the build midpoint (₹0.5 Cr) plus 6 months of running cost (₹0.4 Cr), assuming zero gain.
  - It excludes credit losses, discounting and the working-capital cost of added stock, so "at most" is too strong. Fix: "≈ ₹0.9 Cr committed cost".
- **Slide 12 title "Expected gain is about ₹1.15 Cr a year".**
  - This is the base case of assumed inputs (5% lift on an assumed ₹500 Cr base). Nothing links the offline +105% propensity to a 5% revenue lift.
  - It also excludes the ₹40–60 lakh build cost: first-year base ≈ ₹0.65 Cr.
  - The annuity line (800 contracts, ₹0.64 Cr) is **56%** of the base result.
  - Fix: "Base case (assumptions): ₹1.15 Cr a year".
- **Slide 11 power design is not consistent with the 20% holdout.**
  - 2,943 per arm assumes a 50/50 split.
  - With an 80/20 split, detecting 20% → 23% needs about 1,860 control + 7,442 treated = **~9,300 in-scope accounts**, or ~14,000 with the slide's ×1.5 clustering factor. Recomputed with the same z-test.
  - CNL has "10,000+" partners in total.
  - The scale rule "lift ≥10%" is below the 15% relative lift the test is sized for: a 10% lift (20% → 22%) needs 6,509 per arm.
- **Slide 12 "1 pp of revenue moved to brands ≈ ₹7.9 Cr".**
  - The arithmetic is right (7.94).
  - It assumes the *average* Brand segment-result margin (33.2%) holds for *incremental* brand revenue. Label it "at average segment margins".
- **Slide 8:**
  - **Formula:** the slide reads (p·GP − funding)/days, but `rank.priority` now computes p·(GP − funding)/max(days, 7). They are identical at p = 1, which is the worked example.
  - **"Seven safety checks":** the list includes "OEM scheme income counted", which is a profit adjustment, not a check. The code's seven hold codes include kill_switch instead, plus exposure cap and below-cost-of-cash.
  - **"28% margin … within the brand-segment range":** 33.2% is a segment *result*, not a gross margin, so no "range" is published.
- **Slide 10: "Registered project → that partner first (48–72 h), then another partner, then CNL".** This is not implemented in the prototype: the engines offer only the registrant, with no timed hand-over. Fine as a design statement, but do not demo-claim it.
- **A4: "proprietors pseudonymised".** `party_id` is now an opaque surrogate (`P000001…`), but the steward queue still shows `raw_name` and `raw_gstin` to Finance.
- **Zicom status (slides 4, 7, 12; A2, A8).** "Proposed" is still accurate: no completion was found. But aggregator reports (multibagg.ai, not the exchange filing) say shareholders approved the share-swap issue at the **28 Nov 2026 EGM**. Consider "shareholder-approved, completion pending".
- **A10: "CCTV cameras sold in India must be certified".** Press coverage says the STQC rule applies to **internet-connected** CCTV. Sale of non-certified units was barred from 9 Apr 2025, with inventory sell-through allowed to 31 Mar 2026.
- **A7 "55 net WC days".**
  - This is labelled an assumption. It sits between the 51-day (FY25) and 58-day (H1 FY26) standalone working-capital cycles.
  - CRISIL reports debtor days of **76** at Mar 2026 and gross current assets of 120–125 days. A judge may call 55 optimistic.
- **Slide 1 footer:** "10,000+ partners" and "5,000+ products" come from the **Q1 FY26 investor presentation (Aug 2025)**, which the footer does not list. The footer is also dated 9 Dec while the deck was edited on 10 Dec.

---

## Full table

Main slides are 1–12; appendix slides A0–A10 are slides 13–23.

| # | Slide | Claim | Status | Source | Correction / note |
|---|---|---|---|---|---|
| 1 | 1 | 33.2% vs 3.8% FY26 segment result on revenue (Brand vs Market Entry) | VERIFIED | FY26 audited results, consolidated segment table (OutcomeBM14052026.pdf): Brand result 12,629.19 / revenue 38,085.50 lakh = 33.16%; MES 8,728.72 / 2,31,891.75 = 3.76% | |
| 2 | 1 | 11.34% Q2 FY27 gross margin, up from 7.90% | VERIFIED | Q2 FY27 investor presentation p.8: "Gross margin expanded to 11.34% from 7.90% in Q2 FY26" | |
| 3 | 1 | 202 permanent employees | UNVERIFIABLE | FY26 annual report (cited) not reachable (>10 MB); team note cites it (`CNL wallet share research.md:20`) | Q1 FY26 IP says "350+ skilled workforce"; StockAnalysis 370 (Mar 2025). Bring the annual report page reference |
| 4 | 1 | 10,000+ channel partners | VERIFIED | Q1 FY26 investor presentation (Aug 2025): "10,000+ Happy Channel Partners" | FLAG: footer does not list this source; Aug 2025 figure |
| 5 | 1 | +105% more correct cross-sells than a popularity list on real data | VERIFIED | eval_uci.json `lift_vs_popularity.ease.precision.lift` = 1.0485 | FLAG: UK retail SKU-level, unweighted model (shipped config +101%); propensity, not uplift |
| 6 | 1 | "updated for the final on 9 December 2026" | VERIFIED | Deck metadata (REVIEW_BRIEF §5) | Deck was edited again 10 Dec; update the date |
| 7 | 2 | Brands 33% segment result, boxes 3.8%, most sales are boxes | VERIFIED | FY26 results: MES = 85.9% of revenue | "Boxes" for all of Market Entry is a simplification |
| 8 | 2 | 202 staff serve 10,000+ partners | UNVERIFIABLE | See #3 / #4 | |
| 9 | 2 | About ₹1.15 Cr a year, base case | ASSUMPTION | `business_case.scenarios()` base = 1.1510 | Labelled (slide 12, A7). FLAG: excludes build cost; annuity is 56% of it |
| 10 | 2 | At most ₹0.9 Cr lost if stopped at month 6 | ASSUMPTION | `max_loss_if_stopped()` = 0.50 build + 0.40 running = 0.90 | FLAG: "at most" overclaims; use "≈ committed cost" |
| 11 | 2 | Join by GST number; spot; rank; route; prove | VERIFIED | Prototype modules: ids, engines, rank, routing | Design summary |
| 12 | 3 | Brand share of revenue H1 FY26 14.20% → H1 FY27 17.37% | VERIFIED | Q2 FY27 IP **p.18** (consolidated segmental revenue H1) | Source line cites p.8 only (see WRONG #5) |
| 13 | 3 | Gross margin Q2 FY26 7.90% → Q2 FY27 11.34% | VERIFIED | Q2 FY27 IP p.8 | |
| 14 | 3 | Segment results before ₹111.15 Cr unallocable cost and ₹20.66 Cr finance cost | VERIFIED | FY26 consolidated segment table: unallocable 11,115.28 lakh; finance cost 2,066.43 lakh | |
| 15 | 3 | Margins rise as mix shifts | VERIFIED | Q2 FY27 IP p.8 attributes GM rise to "a better product and business mix" | |
| 16 | 3 | 5,000+ products | VERIFIED | Q1 FY26 IP: "5,000+ Products" | Aug 2025 figure |
| 17 | 3 | Segment result is "not EBITDA" | VERIFIED | Segment table is before unallocable cost and finance cost | |
| 18 | 3 | Source line "Q2 FY27 investor presentation p.8" | WRONG | Brand-share data is on p.18 | Cite pp.8 and 18 |
| 19 | 4 | Nov 2025: surveillance, cabling, data centre via SIs named as growth engines | VERIFIED | Q2 FY26 call (12 Nov 2025): "data centers and surveillance can be our growth engines"; cabling via SIs discussed in the same passage | |
| 20 | 4 | "Foot in the door" | VERIFIED | Q2 FY26 call: "it gives a foot in the door" | |
| 21 | 4 | Apr 2026: STQC certification enforced for CCTV sales, favours Matrix and Sparsh | VERIFIED (press) | The News Minute, 91mobiles, Telangana Today (PTI); Q2 FY27 IP calls Matrix and Sparsh "STQC-approved" | Applies to internet-connected CCTV; non-certified sale barred from 9 Apr 2025, stock sell-through to 31 Mar 2026 |
| 22 | 4 | May 2026: new Microsoft ERP live; CRM and supply chain planned | WRONG (date) | Q4 FY26 call 15 May 2026: "last year … we moved to a new ERP"; "Microsoft Business Center … incorporate CRM and supply chain" | Moved during FY26; disclosed May 2026 |
| 23 | 4 | "Recurring revenue, cross-selling": board's stated reasons for Zicom SaaS | VERIFIED | Zicom disclosure, 4 Nov 2026: "opportunities for recurring revenue, cross-selling" | |
| 24 | 4 | Zicom: security-as-a-service, 24x7 monitoring | VERIFIED | Same disclosure: "Security as a Service (SaaS) … 24×7 centralised monitoring" | |
| 25 | 4 | Jun 2026: BharatNet Odisha consortium work order (~₹3,195 Cr project) | VERIFIED (press) | Indian Infrastructure (9 Jun 2026), scanx: ₹3,194.83 Cr advance work order from BSNL | Conditional AWO; CNL share undisclosed. Exchange filing not opened |
| 26 | 4 | Jul 2026: Infinova India proposed, Make-in-India surveillance | VERIFIED | CNL disclosure 13 Jul 2026: budget up to USD 4M, subject to due diligence and approvals | |
| 27 | 4 | "Market insights, channel automation, and after-sales integration" is a way-ahead pillar | VERIFIED | Q2 FY27 IP p.29, pillar #3 | |
| 28 | 4 | Nov 2026: Zicom SaaS proposed | VERIFIED | Board approval 4 Nov 2026, subject to shareholder and regulatory approvals | FLAG: EGM 28 Nov 2026 reportedly approved the share issue (aggregator only); completion not found |
| 29 | 4 | CRN India 2026 (Redington on recurring services) | VERIFIED | crnasia.com/india/news/2026/redington-says-recurring-services… (fetched) | |
| 30 | 5 | Engine 2: owns 6 of 9 components | VERIFIED | `installed_base` PRJ-000001: 40× MTX-CAM-D4, NVR, HDD, PoE switches, AOC display, UPS = 6 of 9 surveillance slots | |
| 31 | 5 | Business Central Copilot suggests lines from one customer's history | VERIFIED | Microsoft Learn 2024 release plan: suggests lines "based on how recently and frequently the customer … purchased" | Current docs also allow prompt/file input |
| 32 | 5 | Guardrails: credit, stock, authorisation, certification, OEM schemes, brand rules, discount floor | VERIFIED | `rank._check`, `apply_guardrails` | |
| 33 | 5 | Funding-aware rank: GP per working-capital day | VERIFIED | `rank.priority` | |
| 34 | 6 | GSTIN characters 3–12 are the holder's PAN | VERIFIED | Standard GSTIN format; team note `identity_resolution.md` (Income Tax Dept sources) | |
| 35 | 6 | Register the project → protected for 90 days | VERIFIED | `bom.PROTECTION_DAYS = 90`; DB `expires_at − registered_at` = 90 for all projects | |
| 36 | 6 | Ckart: earlier ordering platform, sold in FY24 (Q1 FY26 IP) | VERIFIED | Q1 FY26 IP: "Launched Ckart – digital B2B"; FY24 other-income outlier from the Ckart sale, ₹9.90 Cr | |
| 37 | 6 | Same PAN = same company; probabilistic match otherwise | VERIFIED | `ids.resolve` tiers T0–T2 | |
| 38 | 6 | BOM builder is a concept; screens part of the prototype | VERIFIED | `bom.py`, frontend Build route | |
| 39 | 7 | Cameras Matrix, Sparsh, STQC-certified | VERIFIED | Q2 FY27 IP; Q2 FY26 call | |
| 40 | 7 | Display brands Samsung, AOC, EIZO, ViewSonic | VERIFIED | Q1 FY26 IP (Samsung, AOC, ViewSonic); Q4 FY26 call (EIZO) | |
| 41 | 7 | Honeywell structured cabling; Kaspersky renewals; Honeywell filters | VERIFIED | Q2 FY26 call (cabling, filters); Q4 FY26 call (Kaspersky partnership) | |
| 42 | 7 | Brands from the FY26 annual report vendor table only | UNVERIFIABLE | Annual report not reachable | Individually corroborated elsewhere (see #112) |
| 43 | 7 | Renewals first to reseller of record; CNL desk after 15-day grace | VERIFIED | `engines.GRACE_DAYS = 15` | |
| 44 | 7 | STQC: sale of non-certified CCTV barred from 1 Apr 2026 | VERIFIED (press) | See #21 | Scope is internet-connected cameras |
| 45 | 7 | Andheri, 40 cameras: cabling, AMC and monitoring missing | VERIFIED | `recommendation_log` PRJ-000001: cabling + AMC card, monitoring card | |
| 46 | 7 | Recorder, storage, switch and UPS brands to validate | VERIFIED | Fixture uses GEN-* SKUs | Correctly labelled |
| 47 | 8 | Priority = (expected profit − cash cost) ÷ days | VERIFIED | `rank.priority` | FLAG: code is p·(GP − funding)/max(days, 7); same at p = 1 |
| 48 | 8 | Funding = value × days ÷ 365 × 9%; GP includes OEM scheme income | VERIFIED | `rank.priority`; `apply_guardrails` (gm + max rebate) | |
| 49 | 8 | 9% cost of funds; management cites 8–9% on vendor financing | VERIFIED | Q4 FY26 call: vendor financing "at around an interest cost of 8%, 8.5%, 9%" | |
| 50 | 8 | Worked example ₹909/day (₹1 lakh, 28%, 30 days) | VERIFIED | (28,000 − 739.73)/30 = 908.68 | |
| 51 | 8 | Worked example ₹31/day (₹5 lakh, 2%, 65 days) | VERIFIED | (10,000 − 8,013.70)/65 = 30.56 | |
| 52 | 8 | 28% cabling margin | ASSUMPTION | Labelled on slide | FLAG: "brand-segment range" undefined (33.2% is a segment result) |
| 53 | 8 | Card: ₹48,000 est. GP, 45-day terms (ILLUSTRATIVE) | WRONG (inconsistent) | A0 says 30 days; prototype card: ₹40,460 GP on ₹1,88,200, 27 days, ₹1,046/day | Align slide 8 and A0, ideally to the prototype |
| 54 | 8 | Seven safety checks | VERIFIED | `rank._check`: 7 hold codes | FLAG: deck list includes "OEM scheme income counted" (not a check) and omits the kill switch |
| 55 | 9 | 29.8% vs 46.6% customers with ≥1 correct of 10 | VERIFIED | `test.popularity.hit_rate` 0.2978; `test.ease.hit_rate` 0.4660 | FLAG: among 2,253 active only; all-eligible 12.8% vs 20.1% |
| 56 | 9 | 4.21% vs 8.62% share of suggestions bought | VERIFIED | `precision` 0.04208 vs 0.08620 | |
| 57 | 9 | +105% (95% range +91% to +121%) | VERIFIED | `ease.precision` lift 1.0485, CI 0.9078–1.2121 | FLAG: value-weighted shipped config is +101% (+87% to +117%) |
| 58 | 9 | Item-kNN alone gives +72% | VERIFIED | `itemknn.precision` lift 0.7247 (CI +58% to +89%) | Reword "the deck's item-kNN" |
| 59 | 9 | 0.25 value weight keeps 98% of hits | VERIFIED | 0.084687/0.086196 = 0.982; `validation.value_weight` 0.25 | |
| 60 | 9 | Lifts captured sales to £54,034 | VERIFIED | `ease_value_weighted.captured_value` 54,033.63 | FLAG: +0.7% vs £53,635 at w = 0; w = 0.1 gives £54,258 |
| 61 | 9 | Ranking by cash alone cuts hits by 27% | VERIFIED | `tradeoff_curve[6].p_at_k` 0.06289 / 0.08620 = 0.730 | Depends on `CASH_SHORTLIST = 50` |
| 62 | 9 | 1,067,371 lines → 775,543 clean | VERIFIED | `dataset.ledger` | |
| 63 | 9 | 2,253 customers with new purchases; 4,616 items | VERIFIED | `test_accounts_active_new`, `items` | |
| 64 | 9 | Tuned Jun–Aug 2011, tested 1 Sep–9 Dec 2011; 10 never-bought items; paired bootstrap, seed 42 | VERIFIED | `protocol`; `backtest_uci.py:24` | |
| 65 | 9 | UCI Online Retail II, CC BY 4.0 | VERIFIED | `dataset.licence`, DOI 10.24432/C5CG6D | |
| 66 | 9 | Title: "Tested on real sales data … twice as many" | VERIFIED (number) | 2.05× | FLAG: real but not CNL data; UK SKU level; footer says propensity |
| 67 | 9 | Synthetic: 3,000 partners | WRONG | `party`: 2,547 partner + 453 enterprise = 3,000 parties | "3,000 accounts" |
| 68 | 9 | Synthetic: 420 SKUs, 600 projects | VERIFIED | `product` 420; `project` 600 | |
| 69 | 9 | Truth sealed by SHA-256 before modelling | VERIFIED | `truth.sha256` = shasum of `truth.sealed.json` = a8b58c9d…320baef; `sealed_hash_matches: true` | Proves integrity, not blindness |
| 70 | 9 | +23% vs best-sellers (95% range +18% to +29%) | VERIFIED | `levels.category.lift_vs_popularity.itemknn_value_weighted.precision` 0.2339 (0.1848–0.2902) | FLAG: best-sellers already hit 80% at category level |
| 71 | 9 | Cabling found for 100% of buyers (best-sellers 58%) | VERIFIED | `planted_recall.camera_to_honeywell_cabling`: 1.0 vs 0.5769 (78 targets) | FLAG: segment best-sellers 88% omitted |
| 72 | 9 | All 65 planted no-AMC sites flagged | VERIFIED | `solution_gaps` 65/65 | Recall only |
| 73 | 9 | No decoy fools it (≤5 pts over control) | VERIFIED | Max `excess` +4.89 pts (region pair); whale −30.4, March −5.0 | FLAG: region decoy shown to 97% vs control 92% |
| 74 | 10 | SLA T+0/1/2/3/7/30 ladder; nudge to branch head; auto-reassign at T+7 | VERIFIED | `routing.tick`, `decide` | |
| 75 | 10 | Registered project → partner first 48–72 h, then another partner, then CNL | ASSUMPTION | Design only | FLAG: not implemented in the prototype |
| 76 | 10 | Seller acceptance figure from Karlinsky-Shichor and Netzer | UNVERIFIABLE | Paper (Marketing Science 43(1), 2024) reports +11% profit, no acceptance figure on the slide | Remove or state the figure |
| 77 | 10 | Overlay credit per Alexander Group / WorldatWork; deal registration per Dell, Cisco | UNVERIFIABLE | Not checked | |
| 78 | 10 | No added sales headcount; 2–3 person tech team | ASSUMPTION | Team design | |
| 79 | 11 | 2,943 accounts per arm to detect 20% → 23% | VERIFIED | `business_case.mde_table()` → 2,943 | |
| 80 | 11 | ×1.5 with clustering | ASSUMPTION | Not computed in code | |
| 81 | 11 | 20% stratified holdout; long-tail randomised individually: "powered" | ASSUMPTION | Recomputed: 80/20 needs ~9,300 accounts (~14,000 with ×1.5) | FLAG: vs "10,000+" partners total |
| 82 | 11 | Scale if lift ≥10% with CI above zero | ASSUMPTION | — | FLAG: 10% lift needs 6,509 per arm; the test is sized for 15% |
| 83 | 11 | +11% quote profit (Karlinsky-Shichor and Netzer) | VERIFIED | Marketing Science 2024: model price "increases profits … by 11%" (INFORMS abstract) | |
| 84 | 11 | +8.08% renewals (LinkedIn A/B) | VERIFIED | arXiv 2306.07464 abstract: 8.08% increase in renewal bookings | |
| 85 | 11 | 6-month pilot M0–M6; primary metric definition | VERIFIED | PS1 point 5 asks for a 6-month pilot | |
| 86 | 12 | Worst −₹0.61, conservative −₹0.04, base ₹1.15, upside ₹3.02 Cr | ASSUMPTION | `scenarios()`: −0.6056, −0.0356, 1.1510, 3.0219 | Reproduces; labelled |
| 87 | 12 | 1 pp of revenue moved to brands ≈ ₹7.9 Cr segment result | VERIFIED | 1% × 2,699.77 × (33.16% − 3.76%) = 7.94 | FLAG: average, not marginal, margins |
| 88 | 12 | One working-capital day ≈ ₹7.4 Cr, ≈ ₹0.67 Cr a year at 9% | VERIFIED | 2,699.77/365 = 7.40; × 9% = 0.666 | |
| 89 | 12 | Max loss ≈ ₹0.9 Cr ≈ 1.3% of FY26 PAT | VERIFIED | Consolidated PAT 7,029.29 lakh → 0.90/70.29 = 1.28% | 1.46% if owners' share (₹61.75 Cr TCI) is used |
| 90 | 12 | CMD award (scalability) | VERIFIED | PS PDF p.1: "CMD's excellence award for exceptional innovation, and highly scalable idea", ₹1,50,000 | |
| 91 | 12 | Footer inputs: ₹500 Cr base; mix 50/30/20 at 6.5/10/2.5%; 55 days × 9%; ₹0.8 Cr; ₹40,000 at 20% | ASSUMPTION | `business_case.MIX`, `GM`, `scenario()` defaults | Consistent with code |
| 92 | 12 | Worst case: all lift box sales at 2.5%, only 100 contracts | ASSUMPTION | `SCENARIOS["worst"]` | Consistent |
| 93 | 12 | Title "Expected gain is about ₹1.15 Cr a year" | ASSUMPTION | As #86 | FLAG: say "base case"; excludes ₹40–60 lakh build |
| 94 | A0 | Sai pays in 30 days; est. profit ₹48,000 | WRONG (inconsistent) | Slide 8 says 45 days; prototype 27 days, ₹40,460 | See WRONG #2 |
| 95 | A0 | No action in 7 working days → moves to surveillance specialist | VERIFIED | `routing.tick` reassign at ≥7 business days to `sl.surveillance` | |
| 96 | A1 | Party keyed on an internal ID | VERIFIED | `party.party_id` = P000001… | |
| 97 | A1 | Tables listed (party, registration, site … recommendation_log) | VERIFIED | `gapsense.db` schema (19 tables incl. `project_clash`, `audit_log`, `users`) | |
| 98 | A2 | Zicom SaaS proposed (Nov 2026), Infinova (Jul 2026) | VERIFIED | Disclosures 4 Nov and 13 Jul 2026 | See #28 status note |
| 99 | A2 | Honeywell licence renewal due March 2027 | VERIFIED | Q4 FY26 call: "it will come for renewal in March 2027" | |
| 100 | A2 | Kaspersky renewals "in portfolio" | VERIFIED | Q4 FY26 call: "partnership with Kaspersky" | |
| 101 | A3 | Credit >30 days past due → collect first; ageing >120 days | VERIFIED | `rank.SETTINGS` `overdue_suppress_days` 30, `ageing_days` 120 | |
| 102 | A3 | ε-greedy 10%: different card for ~5% of accounts, ~2% of cards | VERIFIED | DB: 89 of 1,685 accounts (5.3%); 89 of 3,854 shown cards (2.3%) | |
| 103 | A3 | Registration: 90-day expiry without activity | WRONG | `bom.PROTECTION_DAYS`: 90 days from registration, no activity reset | |
| 104 | A3 | Cap per partner; Solution Lead verifies above ₹10 lakh | VERIFIED | `bom.register_project` (10 open per partner; > ₹10 lakh → pending_verification) | |
| 105 | A3 | Competing brands: partner preference, stock, scheme, peers, margin | VERIFIED | `engines.pick_sku` order (REVIEW_BRIEF fix 9) | |
| 106 | A3 | MeitY AI Governance Guidelines (Nov 2025) recommend explainability, human oversight | VERIFIED | PIB PRID 2186639, released 5 Nov 2025 | Search summaries confirm "understandable by design" and accountability; "human oversight" wording not seen in snippets |
| 107 | A4 | DPDP Rules 2025: core duties from 13 May 2027 | VERIFIED | Rules notified 13 Nov 2025 (gazette; PIB says 14 Nov); 18-month tranche → 13 May 2027 (AZB) | Some firms say 12 May |
| 108 | A4 | MeitY guidelines non-binding | VERIFIED | Described as voluntary governance measures (Mondaq / Khaitan summaries) | |
| 109 | A4 | TRAI PR 11/2025 | VERIFIED | TRAI PR No. 11 of 2025 (12 Feb 2025): TCCCPR amendments | Third and fourth TCCCPR amendments in 2026 also exist; consider citing |
| 110 | A4 | Security controls and one-year logs built now | WRONG | No retention job in `gapsense/*.py` | "planned" |
| 111 | A4 | Proprietors pseudonymised | VERIFIED (partly) | Surrogate `party_id`; steward queue still shows `raw_name` | FLAG |
| 112 | A8 | 24 brands from the FY26 annual report vendor table | UNVERIFIABLE | Table not reached. Corroborated elsewhere: AOC, Cricut, Cooler Master, Honeywell, Lexar, Zion, Instax, Ruark, Lenco, CyberPower PC, PNY, Samsung, Colorful, ViewSonic (Q1 FY26 IP); Matrix, Sparsh, Dahua, EIZO, Kaspersky, PDRL (Q4 FY26 call) | Not found: Super Micro, OM Systems, BRYT, Corsair |
| 113 | A6 | Answers repeat +105% / +72%, −₹0.61 Cr, ₹111.15 Cr | VERIFIED | As #1, #14, #57, #58, #86 | |
| 114 | A7 | In-scope ₹500 Cr (FY26 Market Entry revenue ₹2,318.92 Cr) | VERIFIED / ASSUMPTION | MES revenue 2,31,891.75 lakh | ₹500 Cr is an assumption |
| 115 | A7 | Blended 6.75%; CFO ranges for H1 FY26 | VERIFIED | 0.5×6.5 + 0.3×10 + 0.2×2.5 = 6.75; Q2 FY26 call: channel "6% to 7%", enterprise "2% to 2.5%" | Solution 10% is the team's own assumption |
| 116 | A7 | 55 WC days × 9% = 1.36% | VERIFIED | 55/365 × 9% = 1.356% | FLAG: CRISIL debtor days 76 (Mar 2026) |
| 117 | A7 | Base with solution margin 7% / 13% = +₹0.93 / +₹1.37 Cr | WRONG (rounding) | 0.926 / **1.376** | +₹1.38 Cr |
| 118 | A7 | Conservative ≈ breakeven | VERIFIED | −0.0356 | Slide 12 shows −₹0.04; consistent |
| 119 | A7 | ERP described as "Microsoft Business Center" | VERIFIED | Q4 FY26 call: "We moved to Microsoft Business Center" | |
| 120 | A9 / A10 | References: Dacrema 2019; VALOR arXiv 2604.02472; Saraei 2025; LinkedIn arXiv 2306.07464; CRISIL 6 Aug 2026; calls 12 Nov 2025 and 15 May 2026; glossary | VERIFIED | arXiv 1907.06902 (RecSys 2019); arXiv 2604.02472 (2 Apr 2026, B2B uplift); Intelligent Systems with Applications 25 (2025); CRISIL: BBB+/Stable reaffirmed 6 Aug 2026 | A10 STQC definition overbroad (internet-connected CCTV only). IBM MAP, Splink, Mordor, ELP not fetched |

### Notes on sources

- **Fetched as PDF and text-extracted:**
  - FY26 results outcome (creativenewtech.com/wp-content/uploads/2026/05/OutcomeBM14052026.pdf);
  - Q2 FY27 IP (…/2026/10/Investor-Presentation-Q2-FY26-27.pdf);
  - Q4 FY26 call (…/2026/05/Analyst-Call-Transcript-15052026.pdf);
  - Q2 FY26 call (…/2025/11/CNL-Transcript-Investor-Call-12112025.pdf);
  - Zicom release (…/2026/11/MR-Zicom-SaaS.pdf);
  - Infinova release (…/2026/07/MR-CNL-Infinova-13072026.pdf);
  - Q1 FY26 IP (…/2025/09/CREATIVE_InvestorsPresentationQ1FY26.pdf).
- **Fetched as HTML:** CRISIL rationale (crisilratings.com, 6 Aug 2026); arXiv 2306.07464, 2604.02472 and 1907.06902; CRN India.
- **Not reachable:** FY26 annual report (creativenewtech.com/wp-content/uploads/2026/09/Annual-Report-2025-26.pdf, over the 10 MB fetch limit). One BSE attachment returned 403.
- **Press only:** STQC rule; BharatNet order value; Zicom EGM outcome.
