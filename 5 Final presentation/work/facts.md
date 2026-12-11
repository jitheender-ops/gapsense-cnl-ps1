# Verified fact sheet for the panel deck (10 Dec 2026)

Rule: the panel deck may use ONLY numbers in this file, or company facts from `current_deck_text.md` that
`fact_check.md` marks VERIFIED (if a company fact is not in this file or not yet checked, mark it in the
build script with a `// CHECK` comment so it can be confirmed before release). Every number here was re-read
from the prototype's data or code on 10 Dec 2026; the source is in brackets.

## Problem statement (PS1, Creative Newtech Ltd x E-Cell IIT Bombay)
- Title: "Beyond Distribution: Growing wallet share and solution selling across the customer network."
- Ask: design a mechanism that increases revenue per B2B customer and moves CNL toward integrated solutions.
- Five required points: 1 Model the data · 2 Detect the opportunity · 3 Capture and route to action ·
  4 Build a working prototype · 5 Prove it works (6-month pilot metrics, attribution, scale/stop, risks).
- Judged on: accuracy and feasibility, use of data, explainability, regulatory fit, scalability, clarity of
  presentation. CMD's award: exceptional innovation and a highly scalable idea.

## What GapSense does (prototype, working end to end)
- Join → Spot → Rank → Route → Prove.
- Join: one account per legal entity across divisions. GSTIN characters 3–12 are the PAN; same GSTIN = same
  registration, same PAN = same company; records without a usable tax ID are matched probabilistically
  (Fellegi–Sunter) and uncertain pairs go to a data steward. Internal account IDs are opaque (a proprietor's
  PAN is personal data under DPDP).
- Spot, three engines: (1) cross-sell: next category an account is likely to buy (EASE / item-kNN, tuned on a
  validation window); (2) solution gaps: which components of a solution template a site is missing
  (surveillance template has 9 components; the bill of materials is sized from site facts: cameras, floors,
  recording days); (3) renewals: licences/AMCs due, reseller of record first, CNL desk after 15 days' grace.
- Rank: Priority = probability × (gross profit − cost of the cash tied up) ÷ days the cash is tied up.
  Funding cost = value × credit days ÷ 365 × 9%. Worked example at probability 1: ₹1 lakh Honeywell cabling,
  28% margin, 30-day terms → ₹909 a day; ₹5 lakh enterprise box, 2% margin, 65-day terms → ₹31 a day.
  [rank.priority; tests test_rank]
- Safety checks before ranking (held cards are logged with a reason code): credit (over 30 days past due →
  "collect first"; added exposure capped at the unused limit), stock (no out-of-stock without inbound),
  partner authorisation (brand and territory), STQC-certified cameras only on every new CCTV sale (non-
  certified CCTV barred from 1 Apr 2026), competing-brand rules, discount floor, OEM scheme income counted.
- Route: one owner per card with a reason and a deadline; SLA ladder in business days:
  T+0 created with reason and owner · T+1 accept, or reject with a reason · T+2 first contact logged ·
  T+3 nudge, copied to branch head · T+7 moved to Solution Lead or pool · T+30 stale, weekly pipeline review.
  Division clashes merge into one opportunity with credited contributors. Registered partner projects:
  partner first. [routing.py; dashboard screen]
- Explainability: every card has a "Why" built from structured facts; any LLM rephrase is number-checked
  against source, else the template text is sent; reasons available in English, Hindi, Telugu (Hindi and
  Telugu pending native-speaker review).
- Security / governance: argon2id passwords, server-side sessions, CSRF checks, role-based access with
  object-level checks (other parties' objects return 404), append-only hash-chained audit log,
  OWASP ASVS 5.0 Level 1 review passed. Partner registrations: 90-day protection, Solution Lead verifies
  above ₹10 lakh, first come first served, and a rival can't probe whether a deal is held.

## Prototype numbers (synthetic CNL world, seed 42, as of 8 Dec 2026) — label as SYNTHETIC
- 3,000 accounts (754 proprietorships), 420 SKUs, 600 projects, 161,615 invoice lines. [gapsense.db]
- 6,754 division customer records → joined automatically: 5,733 by GSTIN, 728 by PAN, 187 by probabilistic
  match; 106 left unlinked; 116 pairs waiting for the data steward. 99.5% of invoice value linked to an
  account. [source_account, transaction_line]
- Demo account: Sai Secure Systems Pvt Ltd (Mumbai, partner): 2 division records joined automatically, 1 (a
  mistyped GSTIN) waiting for the data steward. Andheri office site: 40 cameras, 3 floors, 30-day recording;
  6 of 9 surveillance components owned; missing cabling, AMC, monitoring.
- Andheri card: "Honeywell cabling + AMC", value ₹1,88,200, est. gross profit ₹40,460; 4th in seller
  s.rao's list of 449 open cards. [recommendation_log] (The current deck's ₹48,000 is an ILLUSTRATIVE mock-up.)
- Engines run on the whole world in about 4 seconds (routing.run_all 'seconds' ≈ 4.0); world build ≈ 11 s.
- Randomised holdout: 600 of 3,000 accounts (20%) never see cards, assigned by salted hash before any card is
  shown. Exploration: ε-greedy, 10% of accounts get a random lead card from their top 20.

## Accuracy on real data (UCI Online Retail II, CC BY 4.0, DOI 10.24432/C5CG6D) — label as REAL, offline
- 1,067,371 raw lines → 775,543 clean. Tuned on Jun–Aug 2011 only; tested 1 Sep–9 Dec 2011; 2,253
  customers with new purchases; 4,616 items; 10 never-bought items recommended per customer; paired
  bootstrap, 2,000 resamples, seed 42. [eval_uci.json]
- Customers with at least one correct suggestion (of 10): best-sellers 29.8% → GapSense (EASE) 46.6%.
- Share of suggestions bought (precision@10): 4.21% → 8.62% = +105% (95% range +91% to +121%).
- Item-kNN alone: +72% (95% range +58% to +89%). Segment best-sellers: +13%.
- Value weight 0.25 keeps 98% of hits (hit rate 45.8% vs 46.6%) and raises captured sales from £53,635 to
  £54,034. Ranking purely by cash cuts precision from 8.62% to 6.29% (−27%).
- This is propensity on UK wholesale data, NOT causal uplift for CNL; uplift comes from the pilot's holdout.

## Blind test on the synthetic CNL world — label as SYNTHETIC
- Planted truth sealed with SHA-256 before any modelling.
- +23% correct suggestions vs best-sellers (95% range +18% to +29%); precision@10 11.13% vs 9.02%.
- Planted "camera buyers then Honeywell cabling" pattern found for 100% of its 78 target accounts
  (best-sellers: 58%). All four planted patterns: 100%.
- All 65 planted camera sites with 40+ cameras and no AMC flagged by the solution-gap engine (65 of 65).
- Three decoys (one big buyer, a March-only pair, a one-state pair): none fools the model — at most +4.9
  points of extra exposure over a control group.

## Pilot and business case — label as ASSUMPTIONS (A7 inputs)
- Randomised 6-month pilot: 2,943 accounts per arm detect a rise from 20% to 23% buying a new category
  (5% significance, 80% power); 6,509 per arm for 20→22%; 25,582 for 20→21%. [business_case.mde_table]
- Annual profit after ₹0.8 Cr running cost: worst case −₹0.61 Cr (2% lift, all of it box sales at 2.5%
  margin, only 100 annuity contracts); conservative (2% lift) −₹0.04 Cr (≈ breakeven); base (5% lift)
  +₹1.15 Cr; upside (10% lift) +₹3.02 Cr. Base with solution margin 7% / 13%: +₹0.93 / +₹1.37 Cr.
- Inputs: ₹500 Cr in-scope base; incremental mix 50% channel (6.5% gross margin), 30% solution (10%), 20%
  enterprise (2.5%); 55 working-capital days × 9%; annuity contracts ₹40,000 at 20% margin (300 / 800 /
  1,500 for conservative / base / upside); build ₹40–60 lakh.
- Maximum loss if stopped at month 6 ≈ ₹0.9 Cr (build ₹0.5 Cr midpoint + 6 months' running cost ₹0.4 Cr).

## Known limits to state honestly
- CNL world is synthetic; no CNL internal data used. UCI is UK retail. Offline results are propensity.
- Hindi/Telugu reason templates await native-speaker review. Recorder certification under the CCTV rules is
  unconfirmed. Brands for recorders, storage, switches and UPS shown as "Generic (to validate)".
- Zicom and Infinova are proposed acquisitions (monitoring card depends on Zicom).

## Escalation demo (screens 18 and 10_after; synthetic, screenshot copy of the world)
- Advancing the clock 7 business days with no seller action: 3,854 cards reach T+7 and move to the Solution
  Lead or pool (dashboard "Escalated 3,854"); the Surveillance Solution Lead then holds 344 open cards.
- A partner registration ("Powai Tech Park, Tower B") is registered with 90 days' protection (until 8 Mar 2027).

## Fact-check corrections (10 Dec, evening) — these OVERRIDE anything above or in current_deck_text.md
- Synthetic world: 3,000 accounts = 2,547 partners + 453 enterprises (never "3,000 partners").
- Cabling pattern: GapSense 100% vs best-sellers 58% vs segment best-sellers 88% (state all three).
- UCI bars: 29.8% vs 46.6% is among the 2,253 customers who bought a new item (label it so).
- UCI wording: item-kNN (the method GapSense runs on CNL-shaped, category-level data) gives +72%; EASE +105% is
  the method the backtest selected. Say "public UK sales data, offline backtest" for the +105%.
- Value weight: "keeps 98% of the hits at almost the same captured sales (£54,034 vs £53,635)" — not "lifts".
- ₹0.9 Cr is the COMMITTED COST if stopped at month 6 (build midpoint + 6 months' running cost, no gain),
  not a maximum loss: never write "at most" / "maximum loss" / "loss capped".
- ₹1.15 Cr is the BASE CASE of assumptions (not "expected gain"); it excludes the one-time ₹40–60 lakh build;
  the annuity line is ₹0.64 Cr of it.
- Base with solution margin 13%: +₹1.38 Cr (not 1.37).
- Pilot sizing: 2,943 per group assumes a 50/50 split; with the 20% holdout the pilot needs ≈9,200 in-scope
  accounts (1,840 held out, 7,358 treated) to detect 20% → 23%. Scale gate: lift ≥15% (what the test detects)
  with CI above zero, margin not worse, weekly active use ≥50–60%; stop if use <30% after month 2.
- Registrations: 90 days' protection from registration (no activity reset in the prototype).
- Audit: append-only hash-chained audit log built; one-year retention PLANNED (not built).
- Partner-first 48–72 h hand-over to another partner is a DESIGN rule, not implemented in the prototype.
- "1 pp of revenue moved to brands ≈ ₹7.9 Cr segment result" must say "at average segment margins".
- Microsoft ERP: moved in FY26, disclosed on the May 2026 call (not "live May 2026").
- STQC: applies to internet-connected CCTV cameras; deck wording "every new CCTV camera sale must be STQC-certified".
- Safety-check list: do not call "OEM scheme income counted" a check; say "safety checks" without a count.
- Company facts confirmed: 33.2% vs 3.8% (FY26 audited results), ₹2,318.92 Cr, ₹111.15 Cr, ₹20.66 Cr, Q2 FY27
  margins 11.34% vs 7.90% (p.8) and brand share 17.37% vs 14.20% (p.18), 10,000+ partners and 5,000+ products
  (Q1 FY26 investor presentation), Zicom and Infinova "proposed", CRISIL Aug 2026, DPDP core duties from 13 May
  2027, MeitY guidelines Nov 2025. "202 permanent employees" is from the FY26 annual report (31 Mar 2026) — keep
  it only with that source named; other public figures say 350+ (group/marketing).

## Code-review corrections (10 Dec, late) — also OVERRIDE
- Do NOT claim anything about decoys ("no decoy fools it", "≤5 pts"): the code review showed the measure cannot
  tell a fooled model from best-sellers at category level. Drop decoys from the deck.
- The Andheri card is in seller s.rao's top 5 for the day (5th, because an exploration card is pinned at slot 3);
  do not say "4th".
- Safety checks (no count): credit (collect first, exposure cap at unused limit), stock, partner authorisation,
  STQC-certified cameras, competing-brand rules, discount floor, Finance kill switch per account. OEM scheme
  income is part of gross profit, not a check.
- Demo caution: do NOT press "Run engines" after registering a project live (it creates a duplicate site card).

## Derived (10 Dec, for the 12-slide deck)
- Auto-joined share: (5,733 + 728 + 187) / 6,754 = 98.4% of division records joined without a person
  (matches the build summary clean_share 0.9843).
- GapSense finds about twice as many correct suggestions as best-sellers on the public data (8.62% vs 4.21%).

## Bug-fix corrections (11 Dec, midday): OVERRIDE everything above
The 15 backend findings of `code_review.md` were fixed and the world rebuilt (seed 42; truth hash unchanged
a8b58c9d…320baef, so the join, UCI and blind-test numbers above are unchanged). 238 backend tests pass.
- Gross profit now follows the ledger: billed value (partner price for the account's segment) − qty × list × (1 − margin%)
  + OEM scheme income. Long-tail accounts (like Sai) are unchanged; mid (−2%) and key (−4%) were overstated 24–48% before.
- Andheri card unchanged: ₹1,88,200 value, ₹40,460 est. gross profit, 27-day terms, ₹1,046 per day (incl. ×1.2 ageing-stock
  boost), 6 of 9. It is now **2nd** in seller s.rao's list for the day (was 5th: three partner designs with nothing bought
  were wrongly shown as gap cards above it), out of **549** open cards (was 449).
- Sai's PC cross-sell is 2 units (was 3): the credit cap now counts GST (limits are on GST-inclusive receivables).
- Cards after the engine run (synthetic): 4,824 shown (treatment arm), 3,056 held by safety checks in the treatment arm
  (exposure cap 2,357 · collect first 604 · over limit 56 · not authorised 35 · loses money after cost of cash 3 ·
  competing brand 1), 1,272 holdout cards (logged, never shown). Pipeline gross profit ₹7.42 Cr (synthetic).
- "Over credit limit" is now its own hold with its own text ("Held: over credit limit by ₹X"); only 32 of 3,000 accounts
  are over limit (limits are sized at ≥ 1.1 × open receivables). "Collect first" = more than 30 days overdue only.
- Escalation demo: advancing 7 business days with no action escalates **4,824** cards; the Surveillance Solution Lead holds
  **382**; the other **4,442** (no Solution Lead) go to the **branch sales head** (not a "pool").
  Deck wording: "T+7: Solution Lead or sales head". The frozen frontend's stage label still reads "Moved to Solution Lead
  or pool" (frontend frozen 10 Dec; known cosmetic mismatch).
- Warranty-end AMC cards quote the template's AMC (CCTV comprehensive AMC per ₹1 lakh of hardware; server-room AMC for
  server rooms; none for workstations), and say "warranty ended N days ago" when it already ended. When the site's own
  gap card already offers AMC, the two merge into one card.
- STQC replacement cards now fire: 2 shown (plus 1 holdout, 3 held), all government sites with legacy uncertified cameras installed before 1 Apr 2026.
- A partner's registered design with nothing bought is no longer a "gap" card, so pressing "Run engines" after a live
  registration no longer creates a duplicate Andheri card (still: do not register live; it is not needed).
- Other fixes: a held line can no longer overwrite a shown card (separate card IDs); a withdrawn card comes back when it
  applies again; the cross-sell model refreshes after a steward merge; the SLA ladder sends "contact due" then the nudge for
  accepted cards; a Solution Lead can open only accounts where they hold a live card; dashboard "held" counts the
  treatment arm only; renewal pack counts use the partner price; the competing-brand rule needs a same-model, in-stock,
  sellable alternative and ignores placeholder brands.
- Not fixed: decoy metric (#10; decoys are not in the deck); frontend items #13 (advance-time counts from the real date)
  and #17 (decoy table decimals): frontend frozen.
- Join accuracy against the sealed truth (11 Dec, read-only check): all 6,648 automatic links (5,733 GSTIN + 728 PAN
  + 187 probabilistic) are correct; for every one of the 106 steward records the true party is among its candidates;
  10 of the 116 steward pairs are wrong candidates the steward should reject. SYNTHETIC.
- Engine 1 is item-kNN in production (k 20, shrink 500, T_half 90 days, weight 0.25); the blind-test fold tunes its own
  settings (item-kNN, shrink 0). Do not quote one setting as "the" configuration for both.
- Exploration: 10% of accounts get a random DRAW of their lead card from their top 20; the draw can land on the top card,
  so 102 of 2,171 treatment accounts with open cards (4.7%) actually show a different (exploration) lead. Say "10% of
  accounts get a random draw", not "10% see a random card".
- Andheri's ×1.2 ageing-stock boost comes from one merged line (the RJ45 pack, 238 days in stock); without it the card
  would be ₹872 a day. Don't present ₹1,046 as pure profit-per-day maths without mentioning the boost.
- The ASVS 5.0 Level 1 review is our own self-assessment, not a certification.
- UI labels fixed 11 Dec ~17:00 (user approved two text-only frontend edits): the dashboard T+7 label now reads "Moved to
  Solution Lead or sales head"; the Evidence business-case card reads "Committed cost if stopped at month 6" with
  "Build plus six months' running cost, with no gain assumed". Screenshots retaken. No other frontend change.
