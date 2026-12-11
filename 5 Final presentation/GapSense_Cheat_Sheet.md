# GapSense: presenter cheat sheet (Team Aurelius)

Tags: **[REAL]** public or company data · **[SYNTHETIC]** prototype world (seed 42, no CNL data) · **[ASSUMPTION]** business-case or pilot design inputs.

## 1. The 30-second version

GapSense joins each customer's records across CNL's divisions into one account using GSTIN and PAN, then spots three things: the next product it is likely to buy, the missing parts of a solution on its sites, and renewals due. It ranks them by profit per day of cash tied up, after credit, stock and authorisation checks, and sends each to one owner with a reason and a deadline, partners first on their registered projects. A randomised six-month pilot with a 20% control group shows whether it lifts revenue before CNL scales it.

## 2. The 10 numbers to remember

1. **+105%**: share of 10 suggestions that customers bought, 8.62% vs 4.21% for a best-sellers list; 95% range +91% to +121%. Offline test on public UK sales data (UCI Online Retail II). **[REAL]**
2. **98.4% auto-joined**: of 6,754 division customer records, joined into one account without a person; 116 pairs wait for the data steward. **[SYNTHETIC]**
3. **Andheri: 6 of 9, ₹40,460**: Sai's 40-camera Andheri site owns 6 of 9 surveillance components; the "Honeywell cabling + AMC" card is ₹1,88,200 with est. gross profit ₹40,460. **[SYNTHETIC]**
4. **₹909 vs ₹31 a day**: profit per day of cash. ₹1 lakh Honeywell cabling, 28% margin, 30-day terms vs ₹5 lakh enterprise box, 2% margin, 65-day terms (probability 1, 9% cost of funds). **[ASSUMPTION]**
5. **Cabling 100% vs 58%**: planted "camera buyers then Honeywell cabling" pattern found for all 78 target accounts; best-sellers 58%, segment best-sellers 88%. **[SYNTHETIC]**
6. **65 of 65**: planted camera sites with 40+ cameras and no AMC, all flagged by the solution-gap engine. **[SYNTHETIC]**
7. **≈9,200 accounts · 20% control · ≥15% gate**: pilot size to detect 20% → 23% buying a new category (1,840 held out, 7,358 treated); scale only if lift ≥15% with CI above zero. **[ASSUMPTION]**
8. **Base +₹1.15 Cr · worst −₹0.61 Cr · committed ≈₹0.9 Cr**: annual profit after ₹0.8 Cr running cost; ₹0.9 Cr = build ₹0.5 Cr + six months' running ₹0.4 Cr, if stopped at month 6. **[ASSUMPTION]**
9. **33.2% vs 3.8%**: FY26 segment result on revenue, Brand Business vs Market Entry (before unallocable and finance cost; not EBITDA). **[REAL]**
10. **≈4 s for 3,000 accounts**: all three engines on the whole world (2,547 partners + 453 enterprises). **[SYNTHETIC]**

## 3. Words to say, words NOT to say

- Say **"committed cost"** (≈₹0.9 Cr), never "maximum loss", "at most" or "loss capped".
- Say **"base case on assumptions"**, never "expected gain".
- Say **"offline test on public UK data"**, never "proven uplift".
- Say **"3,000 accounts"**, never "3,000 partners".
- Say **"internal security review"** (OWASP ASVS 5.0 Level 1), not "audited".
- Say **"₹40,460"** for the Andheri card (not ₹48,000) and **"second in s.rao's list today"** (not "4th").
- Say **"safety checks"** with no count (OEM scheme income is profit, not a check).
- Say **"segment result"** for 33.2%, not "margin"; the 29.8% vs 46.6% bars are **"among customers who bought a new item"**.
- Say **"protected 90 days from registration"**; **"moved to Microsoft ERP in FY26 (disclosed May 2026)"**; Zicom and Infinova are **"proposed"**.
- Don't claim the **48–72 h partner hand-over** or **one-year log retention** is built: both are design or planned.
- **Don't mention decoys.**

## 4. Likely judge questions

**Q1. Is +105% real uplift?**
No, and we don't call it that. On public UK sales data, customers bought 8.62% of our suggestions vs 4.21% for best-sellers, +105% (95% range +91% to +121%); item-kNN, the method we run on CNL-shaped category data, gives +72%. That is propensity, offline; real uplift for CNL comes only from the pilot's randomised holdout. **[REAL]**

**Q2. Why should we trust synthetic data?**
Not for business results: we use it to test the machinery. We planted patterns and sealed the answers with a SHA-256 hash before modelling; the engines found the camera-to-cabling pattern for 100% of 78 accounts (best-sellers 58%, segment best-sellers 88%) and flagged 65 of 65 no-AMC sites. **[SYNTHETIC]** CNL's own result comes from the pilot.

**Q3. What if CNL's data is messy?**
That's why Join comes first: same GSTIN = same registration, same PAN = same company; records without a usable tax ID get a probabilistic match, and uncertain pairs go to a data steward. In our world 98.4% of records joined automatically and 99.5% of invoice value linked to an account. **[SYNTHETIC]** Month 0 of the pilot is a data audit: if under 80% of revenue is on a clean account at day 15, we back-fill GSTINs from e-invoices or delay rather than pilot on bad data. **[ASSUMPTION]**

**Q4. How is this different from Redington or Ingram recommendations, or Business Central Copilot?**
They recommend catalogue items; Copilot suggests lines from one customer's history on one document. GapSense builds on Business Central and adds one account across divisions, project and site data from the partner design tool (so it sees missing solution parts), partner rules, renewals, and ranking by profit per day of cash.

**Q5. Won't partners see CNL as a rival?**
The rules are partner-first: a registered project is protected for 90 days, and a rival can't probe whether a deal is held. Renewals go to the reseller of record first; CNL's desk acts only after 15 days' grace. Partners also get a free design tool and a recurring share of AMC or monitoring.

**Q6. How do you protect personal data (DPDP)?**
Company-level features only; internal account IDs are opaque because a proprietor's PAN is personal data; contacts sit separately; consent at design-tool sign-up; no bureau or Account Aggregator data. The prototype has argon2id passwords, object-level access checks and a hash-chained audit log, and passed an internal security review (OWASP ASVS 5.0 Level 1). DPDP core duties start 13 May 2027; one-year log retention and masking names in the steward queue are next steps.

**Q7. Why rank by profit per day of cash?**
CNL's management cites 8–9% on vendor financing, so a thin-margin box on long terms earns little once cash is counted: ₹1 lakh of cabling scores ₹909 a day, a ₹5 lakh box ₹31. **[ASSUMPTION]** We don't rank on cash alone: on the public data that cut precision 27%, so a small value weight keeps 98% of the hits. **[REAL]**

**Q8. Is the ROI real? Where do the assumptions come from?**
It's a base case on assumptions, not a forecast: ₹500 Cr in-scope base, 5% lift, a 50/30/20 channel/solution/enterprise mix, 55 working-capital days at 9%, ₹0.8 Cr running cost → +₹1.15 Cr a year; worst −₹0.61 Cr, upside +₹3.02 Cr. It excludes the one-time ₹40–60 lakh build, and ₹0.64 Cr of it is annuity contracts. **[ASSUMPTION]** Every input is meant to be replaced with CNL data (CRISIL shows 76 debtor days vs our 55), and the pilot measures the lift.

**Q9. What does the pilot need, and how long?**
Six months: data audit, a silent run (score, don't show), randomised experiments, gradual roll-out. About 9,200 in-scope accounts with 20% held out detects 20% → 23% buying a new category; scale if lift ≥15% with CI above zero, margin not worse and weekly use ≥50–60%; stop if use is under 30% after month 2. Stopping at month 6 is a committed cost of about ₹0.9 Cr. **[ASSUMPTION]**

**Q10. What if Zicom doesn't close?**
The design doesn't depend on it: only the monitoring card needs Zicom, which is still a proposed acquisition. Annuity falls back to Kaspersky renewals, software resale and partner-held AMCs, and templates are brand-agnostic.

**Q11. How does it scale without headcount?**
The engines score all 3,000 accounts in about 4 seconds **[SYNTHETIC]**, and each card goes to the existing account owner. Solution Leads come from existing product managers, the steward from finance, an inside-sales desk works the long tail, and a 2–3 person tech team is a technology cost. We haven't yet load-tested beyond the 3,000-account world.

**Q12. "202 employees? We've seen 350+."**
202 is permanent employees on the rolls at 31 March 2026, per the FY26 annual report; 350+ is the group / marketing figure (Q1 FY26 investor presentation). **[REAL]** Either way, a few hundred people can't hand-cover 10,000+ partners and 5,000+ products; that's the point.

**Q13. What are the prototype's weaknesses?**
An independent code review gave 18 findings; the 15 backend ones are fixed (11 Dec, 238 tests pass): gross profit now follows the ledger for discounted partners, warranty cards quote the CCTV/server-room AMC per ₹1 lakh of hardware, T+7 cards with no Solution Lead go to the branch sales head, and a partner's unbought design no longer becomes a duplicate gap card. **[SYNTHETIC]** Also pending: Hindi/Telugu review by native speakers, and recorder, storage, switch and UPS brands to validate with CNL.

**Q14. Why is the "Why" text trustworthy if an LLM writes it?**
The LLM doesn't write it: it's built from structured facts, and an LLM may only rephrase it. Every number in a rephrase is checked against source; if one doesn't match, the template text is sent, and the seller still decides and can flag a bad card. Known gap: number words like "half" still pass the check; that's on the fix list.

**Q15. What exactly do you need from CNL?**
24 months of invoice lines, customer and item masters, credit and stock snapshots, the partner authorisation list, and active partners by segment. People: Solution Leads from product managers, a data steward from finance, an inside-sales desk. And confirmation of recorder, storage, switch and UPS brands, and of recorder certification.

**Q16. Is 33% your margin?**
No: 33.2% vs 3.8% is FY26 segment result over segment revenue, before ₹111.15 Cr unallocable cost and ₹20.66 Cr finance cost, so not EBITDA. Gross margin is separate: 11.34% in Q2 FY27, up from 7.90%. **[REAL]**

## 5. Demo do's and don'ts

- **Say "synthetic data"** on every screen.
- **s.rao**: Today (Andheri card is 2nd; slot 3 is an exploration card), then Sai's account: 2 records auto-joined, 1 mistyped GSTIN with the steward; Andheri 6 of 9.
- **sai**: design a site ("office, 3 floors, 40 cameras, 30-day recording") and register it: 90 days' protection.
- **head**: dashboard, then **Advance time +7 business days**: untouched cards move to the Solution Lead or the branch sales head. Don't promise the exact count live (screenshot: "Escalated 4,824").
- **Keep the demo simple: do not register a project or press "Run engines" live.** (The duplicate-card bug behind this rule was fixed on 11 Dec, but neither step is needed.)
- **Passwords** are in the team's private credentials file. Never show it on screen; log in before mirroring.
- **Clock caveat**: "+7" and the "protected until" preview count from today's real date, not the demo date (8 Dec 2026); quote the confirmed date. After +7, s.rao's untouched cards leave his queue.

## 6. If the projector or laptop fails

"GapSense joins each customer's records across CNL's divisions into one account, finds the next product, the missing parts of a solution and the renewals due, and ranks them by profit per day of cash after credit and stock checks. Each opportunity goes to one owner with a reason and a deadline, partners first on their registered projects, and it escalates if nobody acts. On public UK sales data it found about twice as many correct suggestions as a best-sellers list, and a six-month randomised pilot with a 20% control group will show whether it lifts CNL's revenue before anything scales."
