# CNL Account Brain v6: Round 1 submission

*3 Dec 2026, IST. Base: v5 (`v5-proposal.md`) and the team's v4 report. v6 adds a real-market check, a worst-case register, and fixes to the contradictions found in v5. New or changed items are tagged **[v6]**. Every number is cited, or labelled **Assumption**, **Inference** or **Unverified**.*

> **Before submitting**
> 1. Round 1 is open (team confirmed). Re-check the exact deadline, file format (.pdf/.pptx) and slide limit on the dashboard.
> 2. **[v6]** The v5 prototype result (+44% hits on UCI Online Retail II) comes from scripts (`v5/backtest.py`, `v5/sweep.py`) that are not in the shared files. Get the scripts and outputs and re-run them before the number goes on a slide.
> 3. The end-to-end prototype screens (seller digest, account tab, sales-head dashboard, BOM builder) are still to be built. Deliverable 4 asks for a working prototype, so this is the largest remaining task.

---

## 0. Thesis

The account brain is **CNL's stated strategy made operational and measurable**: the way CNL becomes a solutions company **without turning on its own partners**. It is not a generic AI recommender. It ranks by **gross profit per working-capital day**, not by likelihood to buy, so it speaks management's ROCE language.

**[v6] One-line pitch for judges:** *CNL's margins rise when its mix shifts toward brands, solutions and recurring services. The account brain shifts that mix systematically, account by account and project by project, with 202 people serving 10,000+ partners.*

## 1. Verified economics (kept from v5)

Sources: [FY26 annual report](https://creativenewtech.com/wp-content/uploads/2026/09/Annual-Report-2025-26.pdf), [Q2 FY27 investor presentation](https://creativenewtech.com/wp-content/uploads/2026/10/Investor-Presentation-Q2-FY26-27.pdf), [Q4 FY26 call](https://creativenewtech.com/wp-content/uploads/2026/05/Analyst-Call-Transcript-15052026.pdf), [CRISIL Aug 2026](https://www.crisilratings.com/mnt/winshare/Ratings/RatingList/RatingDocs/CreativeNewtechLimited_August%2006_%202026_RR_400704.html).

| Fact | Value |
|---|---|
| FY26 segment revenue / total income / PAT | ₹2,699.77 Cr / ₹2,717.51 Cr / ₹70.29 Cr |
| Segment result ÷ segment revenue (before ₹111.15 Cr unallocable cost and ₹20.66 Cr finance cost; **not EBITDA**) | Brand Business 33.2%; Market Entry 3.76% |
| Brand share of segment revenue | H1 FY27 17.37% (Q2 FY27 alone 19.03%; H1 FY26 14.20%) |
| Q2 FY27 gross margin | 11.34% vs 7.90% a year earlier |
| **[v6] Implied Brand Business gross margin** | ~34% (**Inference**: if Market Entry gross margin is ~6%, an 11.34% blended margin at 19.03% brand share implies ~34% on brands) |
| Borrowings / receivables (FY26) | ₹324.26 Cr (from ₹71.80 Cr) / ₹565.11 Cr (from ₹237.77 Cr) |
| Net working-capital days | 75 (Mar 2026) → 45 (Sep 2026); CFO: 52–55 is sustainable |
| Operating cash flow | FY26 −₹271.88 Cr; H1 FY27 +₹351.24 Cr |
| Employees | 202 permanent (31 Mar 2026); revenue per employee ~₹12.6 Cr (standalone basis) |
| Concentration / debtor days | One customer ~25% (historically 50–60%); 76 days |
| Honeywell licence | Renewal due March 2027; management "very sure" |
| FY29 target | ~₹6,000 Cr; 60% Market Entry / 40% Brand |
| Government solutions orders FY26 | ₹54.15 Cr; BharatNet Odisha consortium AWO ~₹3,194.83 Cr (CNL share undisclosed) |
| Proposed acquisitions (not closed) | Zicom SaaS (~₹50.50 Cr EV, security-as-a-service, "recurring revenue, cross-selling"); Infinova India (up to USD 4M, Make-in-India surveillance) |
| Systems | New Microsoft ERP ("Microsoft Business Center", likely Dynamics 365 Business Central; product name **Unverified**); CRM and supply chain to be added |

**Verified brands only** (FY26 annual report vendor table): AOC, Dahua, Cricut, Cooler Master, Honeywell, Lexar, Zion, Instax Fujifilm, Super Micro, Ruark, Lenco, OM Systems, CyberPower PC, PNY, BRYT, Samsung (monitors), Colorful, ViewSonic, Sparsh, Matrix, Kaspersky, EIZO, PDRL; Corsair partnership. **Do not claim** HP, Lenovo, Dell, Dyson, OnePlus, Bose, Nothing, Microsoft, Epson, MSI or Polycab. Lenco is not Lenovo. **CyberPower:** the annual report says "CyberPower PC" (PCs); the chairman called "CyberPower" "a UPS brand". Write "CyberPower PC (per the FY26 annual report)" or ask CNL.

**Do not show FY26 margins as today's.** The CFO's channel 6–7% / enterprise 2–2.5% gross margins (Q2 FY26 call) and the "0.2% distribution EBITDA" describe H1 FY26. Q2 FY27 gross margin was 11.34% as mix shifted. That improvement is evidence for the thesis, not against it.

## 2. [v6] Real-market check: what the market adds or changes

| Market fact | Source | Effect on the plan |
|---|---|---|
| **CCTV certification rule (STQC) is now enforced.** Internet-connected cameras need STQC testing and component-origin disclosure; enforcement began 1 April 2026. Reports say Hikvision, Dahua and TP-Link were not certified; Indian players gained share; compliance may raise CCTV prices 15–20%. Coverage mixes "ban" and "certification gate" language | [The News Minute](https://www.thenewsminute.com/news/explained-why-india-is-restricting-chinese-cctv-cameras-from-april-1); [Business Today](https://www.businesstoday.in/industry/story/china-part-of-concern-indias-cctv-crackdown-over-spying-fears-hits-global-giants-like-hikvision-xiaomi-478143-2025-05-28); [Inc42](https://inc42.com/features/the-cctv-gold-rush-indian-startups-oems-race-to-fill-surveillance-vacuum/) | **Tailwind:** CNL's Matrix and Sparsh are STQC-certified Indian brands, and Infinova would add a Make-in-India brand. **New trigger:** the rule bars the *sale* of non-conforming cameras; installed ones are not outlawed. So Engine 3 offers a certified replacement quote only when a site with uncertified cameras expands, re-tenders, or is a government/critical site, and never claims installed cameras are illegal or lose support. **New guardrail:** templates for government and critical sites may only use certified components. **Risk:** CNL distributes Dahua video door phones; whether the rule covers them is **Unverified**, so Dahua is excluded from surveillance templates until checked |
| **Video surveillance-as-a-service is the fastest-growing segment.** India video surveillance ~USD 4.4–4.8B (2025–26); hardware 63% of value; on-premises 79% of deployments; VSaaS growing fastest; India VSaaS ~USD 187M in 2026 rising to ~USD 409M by 2031 | [Mordor Intelligence](https://www.mordorintelligence.com/industry-reports/india-video-surveillance-market); [MarketsandMarkets VSaaS](https://www.marketsandmarkets.com/Market-Reports/geography/video-surveillance-as-a-service-market/India) | Supports Zicom monitoring and cloud video as the annuity tail. Most sites are still on-premises, so the template offers a **hybrid**: on-site recording plus a monitoring subscription. Market-research figures vary widely; cite as ranges |
| **Distributors are moving partner profitability to recurring services.** Redington's software head says recurring engagement and services, not product resale, will drive partner profitability | [CRN India 2026](https://www.crnasia.com/india/news/2026/redington-says-recurring-services-not-product-sales-will-drive-partner-profitability) | Validates giving partners a recurring revenue share (Zicom white-label, partner-held AMCs). Frame it to judges as where the market is going, not a CNL concession |
| **AMC and warranty renewals often go uncollected by IT dealers** because invoicing is manual (claimed 10–15% of hardware cost) | [Innoviti dealer guide](https://innoviti.com/blogs/payment-faqs-for-it-hardware-and-laptop-dealers-business-owners-in-india/) (**vendor blog**) | The renewal engine solves a real partner pain: it reminds the reseller of record before expiry. Use as a qualitative point; do not quote the percentage on a slide |
| **CRM and sales-tool failures come mainly from cultural resistance, low capacity and poor ERP integration**; B2B engines fail when they recommend outside a buyer's contracted catalogue or contradict the account manager | [McKinsey salestech survey](https://www.mckinsey.com/~/media/mckinsey/business%20functions/marketing%20and%20sales/our%20insights/five%20ways%20b2b%20sales%20leaders%20can%20win%20with%20tech%20and%20ai/five-ways-b2b-sales-leaders-can-win-with-tech-and-ai_final.pdf); [Modern Distribution Management](https://www.mdm.com/?p=146702); [practitioner note](https://dev.to/elogic_commerce/paul-okhrem-on-ai-product-recommendations-in-b2b-what-works-what-wastes-budget-h30) | Build on Business Central (no new system); add a **partner-authorisation guardrail** (only brands and territories the partner is authorised for, at its price list); owner sees every recommendation before the partner does. Headline CRM failure rates (30–90%) are unreliable, so don't quote them |
| **WhatsApp utility messages became billable inside the service window from 1 Oct 2026.** Third-party rate cards: utility ~₹0.145 per message, marketing ~₹0.86–1.09 | [Meta pricing](https://developers.facebook.com/docs/whatsapp/pricing); [AiSensy](https://m.aisensy.com/blog/whatsapp-pricing-update-october-2026/) | Even if Meta classes every partner message as marketing, 10,000 partners × 4 messages a month × ₹1.09 ≈ **₹5.2 lakh a year**; seller digests cost under ₹0.1 lakh. Cost is not a risk; template rejection and spam reports are (see worst cases) |
| **Peers already run partner portals with AI recommendations** (Redington Online, Ingram Xvantage), but publish no adoption figures | [Redington Online](https://redingtongroup.com/our-services/redington-online/) | Keep the "Redington already has this" answer: they recommend catalogue products; the account brain finds missing solution components per project, ranks by cash-adjusted profit, protects partners, and runs the recurring tail |

## 3. Partner-first stance (kept from v4/v5)

| Situation | Who leads | How CNL earns |
|---|---|---|
| Opportunity inside a registered partner's project | Partner SI | Kit margin, design/pre-sales fee, wholesale share of recurring service (the partner holds the AMC or monitoring contract; CNL supplies the platform or back-to-back cover). CNL never contracts with a registered partner's end customer |
| No qualified partner in region or specialisation | CNL direct, local installer subcontracted | Full solution margin plus AMC |
| Large government or tender project nobody registered is pursuing | CNL as prime, partners as delivery consortium | Prime margin; partners get delivery share (CNL already does this: ₹54.15 Cr FY26 orders; BharatNet consortium) |
| Partner declines or stays inactive past its protection window | Offer to another partner, then direct | As above |

**Three conflict rules (kept):** (1) Zicom's existing direct customers stay with Zicom; new sites in registered partner projects get Zicom *through the partner*, white-label or co-branded, with a recurring share. (2) Renewals belong to the **reseller of record**; CNL's renewal desk acts only after a 15-day grace window and pays a reduced commission. (3) CNL never bids as prime against a registered partner's declared tender pursuit.

**[v6] Fourth rule: registration squatting.** Deal registration invites abuse: a partner registers many projects to block rivals. Rules: a registration needs the end customer's name and GSTIN, the site and an expected install date; it expires after 90 days unless activity is logged; there is a cap on open registrations per partner; registrations above a value threshold are verified by the Solution Lead. Disputes go to the branch head within 5 working days.

**Scope (kept):** enterprise and SI channel, surveillance (Matrix/Sparsh), Honeywell structured cabling, data-centre (Super Micro and passive), CyberPower PC/IT lines. Consumer gadgets (Instax, pTron, WOZOYO) are out. **Two modes:** key accounts (human-led, account-plan whitespace map; the brain does not chase the ~25% customer) and long-tail partners (automated, where "no added sales headcount" is tested).

## 4. Deliverable 1: data model and BOM builder (kept, with [v6] additions)

**Core tables:** `party` (PAN key; proprietorships flagged; overseas keyed on local registration; pilot is Indian accounts only), `registration` (GSTIN per state), `site`, `source_account`, `product` (SKU → category → template component; recurring flag; margin band; CNL-owned vs OEM-confidential tag; **[v6] STQC-certified flag**), `transaction_line`. **Supporting:** `project`, `installed_base` (**[v6]** plus a `certification_status` field for cameras), `credit_status`, `inventory`, `oem_scheme`, `recommendation_log`, **[v6] `partner_authorisation`** (brand × territory × price list per partner), **[v6] `subscription`** (with `reseller_of_record`, start and expiry dates).

**Matching:** same PAN = same entity; same GSTIN = same registration; otherwise Splink on name, PIN, phone and email domain, blocked on PIN; uncertain pairs go to a data steward. Business Central's India localisation stores GSTIN on customer records (**Assumption** to confirm with CNL IT), so the PAN key is derivable from data CNL already has.

**[v6] Minimum viable schema if the ERP data is messy:** invoice lines only (customer, SKU, quantity, price, date). That is the same five-field shape the UCI prototype uses, so the pipeline runs on day one even before the item master is clean.

**Partner BOM/quote builder (main innovation hook, kept):** the SI describes a site and gets a full bill of materials from CNL's catalogue with project pricing support; in return the partner registers the project (end customer, site, install date). This fills `project` and `installed_base`, gives the completeness and renewal engines real data, acts as deal registration and pre-sells the whole solution. **[v6]** The BOM builder enforces the STQC rule for government and critical-infrastructure sites, and shows the partner its own recurring-revenue share on every monitoring or AMC line, which is the main reason a partner would use it.

**Data-quality KPIs:** % accounts with valid PAN/GSTIN; duplicate rate before and after; match precision/recall on ~500 hand-labelled pairs; % lines mapped to a category; freshness; % opportunities with a recommendation ID.

## 5. Deliverable 2: engines, layers, guardrails, accuracy

**Why history alone won't find cross-division solutions:** divisions are siloed, so history shows few cross-division patterns. Templates and BOM project data carry that logic.

| Layer | Method | Reason shown to the seller |
|---|---|---|
| 1 Solution templates | Expert component lists; completeness = owned ÷ required per project | "Andheri office, 40 cameras: no cabling or AMC" |
| 2 Association rules | Apriori/FP-growth at category level, low threshold | "Most SIs who bought Matrix cameras also bought Honeywell cabling within 90 days" (illustrative) |
| 3 Ranker | Item-kNN/ALS first, then LightGBM with TreeSHAP | Top-3 drivers as text |
| 4 Lifecycle triggers | Date rules on installed base and subscriptions | "Kaspersky renewal due in 21 days"; **[v6]** "12 uncertified cameras on this site: replacement quote" |
| LLM | Rewrites the structured reason into one sentence (English/Hindi) | **[v6]** A check confirms every number in the sentence matches the structured reason; if not, the plain template text is sent |

**Priority:** propensity × expected gross profit (including OEM schemes) ÷ working-capital days; weights tunable by the sales head.

**Guardrails before ranking:**

| Guardrail | Rule |
|---|---|
| Credit health | Flag or suppress parties over limit or >30 days past due (from due date); route to "collect first"; **[v6]** cap added exposure per party at its unused credit limit |
| Stock | No out-of-stock-without-inbound items; boost ageing stock where it fits |
| OEM back-end | Expected profit includes rebates and scheme payouts |
| Competing brands | Template names a category; brand chosen by partner preference, stock, then scheme and margin, within principal agreements |
| **[v6] Partner authorisation** | Only brands and territories the partner is authorised for, at its price list |
| **[v6] Certification** | Government and critical sites: STQC-certified components only |
| **[v6] Discount floor** | No recommendation may require a discount below the margin floor set per category |

**10% exploration (kept),** clearly labelled, to avoid a self-reinforcing loop and to generate randomised data for a phase-2 uplift model.

**Engines on the verified portfolio:** (1) *cross-sell*: monitors (Samsung, AOC, EIZO) and ViewSonic IFPDs on CyberPower PC builds; memory and storage (PNY, Zion, BRYT, Lexar, Corsair); Kaspersky on every business-PC order; Honeywell essentials into FMCT. (2) *completeness*: flagship **surveillance site** (Matrix/Sparsh, or Infinova if it closes, + Honeywell cabling + display + storage + install + Zicom monitoring or AMC); **data-centre** (Super Micro + Honeywell + passive, via SIs; long cycles); **creator/business workstation**. NVR/HDD brands marked "to validate with CNL". (3) *lifecycle/annuity*.

**Annuity catalogue (proposals to validate):** VMS licences; cloud video storage and monitoring; AI video analytics; AMC on surveillance and cabling (partner holds the contract, CNL wholesale; CNL-direct: CNL holds, SI delivers); Zicom security-as-a-service (if the deal closes); Kaspersky renewals; device-as-a-service for CyberPower PC; Honeywell filters. Warranty expiry is a trigger, not CNL revenue. **[v6]** New trigger: replacement of uncertified installed cameras.

**Accuracy protocol (kept):** rolling-origin temporal backtest (several cut-offs; 6- and 12-month horizons); Hit@5/10, precision/recall@k, NDCG@k; AUC and Brier for the GBM; lift over popularity and rules-only; ablation (templates → +rules → +ranker → +triggers); cold-start coverage. **Blind planting** on synthetic data (one teammate plants, another models). **Real-data run** on UCI Online Retail II: v5 reports item-kNN **+44% hit-rate vs popularity (paired bootstrap 95% CI +34% to +55%)**, precision@10 5.75% vs 4.00%; margins in the contribution columns are synthetic. **[v6]** Reproduce from the scripts before submission; until then, present as "reported, pending re-run".

**VALOR, stated correctly:** its 17.6% vs 9.3% opportunity rate and $1,185 vs $445 per account compare the new uplift model with the **incumbent model**, both against a 20% unassigned control. It is not "2.7× vs no model", and the source paper does not name the company, so do not call it Google.

## 6. Deliverable 3: routing (kept)

Single accountable owner (existing account owner); Solution Lead overlay per template with a **reduced-rate** credit on solution and annuity lines (illustrative 0.5% of solution revenue ≈ ₹0.04 Cr on the base case's ₹7.5 Cr solution share); origination credit; round-robin only for orphan accounts. Registered projects are protected; CNL-detected gaps go first to that partner (48–72 hour accept window), then another qualified SI; 90-day protection extendable on logged activity (Dell India's pattern: 90 days plus one 90-day extension, partly verified); division clashes merge into one opportunity.

**SLA ladder:** T+0 created → T+1 business day accept/reject with reason → T+2 first contact → T+3 nudge copied to branch head → T+7 auto-reassign to Solution Lead or pool → T+30 stale, weekly review. A design, not a benchmark. Reason codes on every rejection feed the model and form the override log (Karlinsky-Shichor & Netzer: sellers accepted only 19.5% of recommendations yet treated quotes earned 11% more profit).

## 7. Deliverable 4: experience and scale (kept, with [v6] fixes)

- **Seller:** WhatsApp digest of 3–5 opportunities (profit estimate, reason, due date; Accept / Not now + reason / Need Solution Lead) and an "Account brain" tab in the CRM.
- **Sales head:** opportunities, SLA breaches, attach and completeness rates, recurring share, weekly active sellers; reassign and approve merges.
- **Long-tail partner [v6 fixed]:** the treatment is delivered by the **inside-sales desk**, an internal tool: the desk works a daily list of brain-flagged partners by phone and WhatsApp. Partners who opt in (at BOM-builder sign-up) also receive utility-template messages about their own registered projects and renewals. This keeps the pilot internal-first, as the Q&A promises, and still lets the long-tail experiment run with enough accounts.
- **Positioning:** vs Redington Online / Ingram Xvantage (catalogue recommendations); vs Business Central Copilot ("sales line suggestions" from one customer's own history on one document, [Microsoft Learn](https://learn.microsoft.com/en-us/dynamics365/business-central/sales-suggest-sales-lines-with-copilot)); vs Einstein/Zia (lead scoring in their own CRM). The account brain builds **on** Business Central.
- **Roles:** Solution Leads from existing product or brand managers; data steward from finance or ops; inside-sales desk redeployed; 2–3 person tech team or vendor (technology cost). Claim: "no added **sales** headcount".
- **Access control:** role-based; OEM-confidential fields only for that principal's division and never beside a competitor's terms; partners see only their own projects; audit log kept at least a year.
- **[v6] New SKUs** are recommended **once tagged** into a category or template (LLM-proposed, product-manager-approved), not automatically.

## 8. Deliverable 5: pilot (v5 reconciled, [v6] contradictions removed)

**One primary endpoint, used everywhere [v6]:** % of in-scope accounts with an **invoiced, paid-or-within-terms order line in a category not bought in the prior 12 months, of at least ₹25,000 at non-negative margin, within a 3-month measurement window**; category list frozen before the start. (v5's Q&A said "60 days"; that is dropped.)

**Two adoption measures, kept separate [v6]:** *weekly opens* of the digest (usability gate at day 60 of the 90-day plan: ≥70%) and *weekly active use* = opened and acted on at least one item (scale criterion: ≥50–60%).

**Power (one set of numbers [v6]):** 20%→23% needs **2,943 accounts per arm**; 10%→13% needs 1,774; 10%→12% needs 3,841 (all 80% power, α 0.05, before clustering; multiply by ~1.5 with clustering). The baseline is estimated in month 0 and the matching number used. **[v6]** CNL's 10,000+ partners include inactive and consumer-retail accounts; if active in-scope long-tail partners are fewer than two arms need, lengthen the window to 6 months or accept a larger detectable lift, and say so in the pre-registration.

**Two experiments:** (a) long-tail partners randomised individually or by district, treated via the inside-sales desk (powered); (b) seller teams randomised, stratified by branch, with CUPED on 12–24 months of history and a Bayesian probability-of-benefit rule (decision aid, not powered).

**Six-month plan:** M0 data audit (gate: ≥80% of revenue on a clean party ID), baselines, OEM data-clause check · M1 shadow mode · M2–3 two experiments · M4–5 stepped-wedge waves · M6 scale, iterate or stop. **Limits stated up front:** solution deals outlast six months (leading indicators now, closed revenue at 12 months); power; seasonality (Diwali, March).

**Scale** if the primary endpoint lifts ≥10% relative with an interval excluding zero (long-tail) or ≥80% probability of benefit (seller-owned), margin is not worse, and weekly active use ≥50–60%. **Iterate** if adoption is healthy but lift is absent. **Stop** if weekly active use stays under 30% after month 2, or data-quality gates fail.

## 9. Business case (rebuilt per engine) [v6]

v5 applied the *average* company mix to incremental revenue, which contradicts the thesis (the brain is designed to push solution and recurring lines), and its low case mixed a gross margin (2.5% enterprise) with an after-tax margin (11% brand). v6 uses **incremental gross margin by engine**, then subtracts funding cost and overlay incentive.

**Assumptions:** in-scope base ₹500 Cr; incremental revenue split 50% cross-sell into channel (6.5% gross margin, CFO's channel range), 30% solution bundles (10% blended gross margin: cameras at channel margin plus Honeywell cabling at brand margin; sensitivity 7–13%), 20% enterprise box (2.5%); blended **6.75%**. Carry 1.36% (55 net WC days × 9% cost of funds, per v5). Overlay 0.5% on the solution share. Annuity: ₹40,000 contracts at 20% margin. Running cost ~₹0.8 Cr a year. All **Assumptions** except the cited margins.

| Annual, steady state | Conservative (2% lift, ₹10 Cr) | Base (5%, ₹25 Cr) | Upside (10%, ₹50 Cr) |
|---|---|---|---|
| Profit on incremental revenue after carry and overlay | ₹0.52 Cr | ₹1.31 Cr | ₹2.62 Cr |
| Annuity profit (300 / 800 / 1,500 contracts) | ₹0.24 Cr | ₹0.64 Cr | ₹1.20 Cr |
| **Total** | **₹0.76 Cr** | **₹1.95 Cr** | **₹3.82 Cr** |
| **After ~₹0.8 Cr running cost** | **≈ breakeven (−₹0.04 Cr)** | **+₹1.15 Cr** | **+₹3.02 Cr** |
| Base case with solution margin 7% / 13% | — | +₹0.93 / +₹1.38 Cr | — |

**Worst case (shown openly):** lift only 2%, all of it enterprise box at 2.5%, Zicom and Honeywell both lost so only 100 annuity contracts: total ₹0.19 Cr, **−₹0.61 Cr a year after running cost**.

**Maximum loss if CNL stops at month 6:** build ₹40–60 lakh plus six months' running cost ~₹40 lakh ≈ **₹0.9 Cr, about 1.3% of FY26 PAT**. That is the honest downside, and the stage gates cap it.

**Levers not in the table (shown as levers, not claims):** mix shift (1 percentage point of revenue moved to Brand ≈ ₹7.9 Cr of segment result before unallocated cost); cash (one net WC day on FY26 revenue ≈ ₹7.4 Cr, ≈ ₹0.67 Cr a year at 9%; the mechanism is the credit guardrail and credit-days ranking, so it is a pilot metric, not a promise); ageing stock cleared. Pitch "contribution after carry, measured with a holdout", not a revenue number.

## 10. [v6] Worst-case register

| # | Worst case | Likelihood / impact | Early warning | Response |
|---|---|---|---|---|
| 1 | **ERP data unusable** after the move to Business Central: history split, no PAN/GSTIN on many accounts, item master without categories | Medium / High | Day-15 audit: <80% of revenue on a clean party ID | Run on the five-field invoice schema; GSTIN back-fill from e-invoice records; delay the pilot rather than pilot on bad data |
| 2 | **Sellers ignore it** | Medium / High | Weekly opens <70% at day 60; active use <30% after month 2 | Owner sees every recommendation first; reasons on every card; champion seller per branch; credit for cross-division bundles; stop rule if still low |
| 3 | **Partners won't register projects** in the BOM builder | Medium / High | Registrations per week flat after launch | Make project pricing available only through registration; show the partner's recurring share; inside-sales desk captures projects by phone; fall back to account-level completeness |
| 4 | **Zicom and Infinova don't close; Honeywell not renewed (Mar 2027)** | Low–medium / High | Deal and licence news | Annuity falls back to Kaspersky renewals, VMS and cloud resale, partner-held AMCs; templates are brand-agnostic; worst-case business case already shown |
| 5 | **Credit shock:** partners pushed into over-buying, then default | Medium / High | Overdue >30 days rising in treated arm | Credit guardrail plus exposure cap at unused limit; credit-health metric compared across arms; finance can switch off recommendations for a party |
| 6 | **Channel revolt:** partners see CNL (or Zicom) as a competitor | Medium / High | Partner complaints; drop in partner box volume | Published rules of engagement (four rules); partner council each quarter; registered-project protection; recurring share |
| 7 | **Registration squatting** to block rivals | Medium / Medium | Many open registrations with no activity | Evidence required, 90-day expiry, cap per partner, Solution Lead verification above a threshold |
| 8 | **Embarrassing or non-compliant recommendations** (unauthorised brand, uncertified camera for a government site, competitor's brand to an exclusive partner) | Medium / Medium | Rejection reason codes; flags | Authorisation, certification and brand guardrails; one-month shadow mode; "flag bad recommendation" button |
| 9 | **Margin erosion:** bundles pushed with discounts | Medium / Medium | Treated-arm margin below control | Discount floor per category; margin is a pilot guardrail; scale only if margin is not worse |
| 10 | **No measurable lift** | Medium / Medium | Month-5 readout | Iterate/stop rules; maximum loss ≈ ₹0.9 Cr; keep the data ledger, which has value on its own |
| 11 | **Pilot underpowered** (too few active in-scope partners) | Medium / Medium | Month-0 count | Longer window or larger detectable lift, pre-registered; long-tail arm treated via inside-sales desk |
| 12 | **WhatsApp templates rejected, reclassified as marketing, or number flagged for spam** | Medium / Low–medium | Template approval status; block rate | Opt-in only, frequency cap, utility wording tied to the partner's own project; SMS with DLT templates as fallback; cost even at marketing rates ≈ ₹5.2 lakh a year |
| 13 | **Data leak or OEM-confidential breach** | Low / High | Audit-log anomalies | Role-based access, field tagging, audit log; DPDP breach report to the Board within 72 hours and CERT-In within 6 hours |
| 14 | **DPDP obligations start earlier** (the January 2026 proposal to shorten the timeline gets notified) | Low / Medium | Gazette | Build to the DPDP Rules from day one: consent at BOM-builder sign-up, contacts separated, proprietor data pseudonymised |
| 15 | **LLM writes a wrong number or invented reason** | Medium / Medium | Automated number check | LLM only rephrases; numbers checked against the structured reason; template text fallback |
| 16 | **Peers copy it** (Redington adds solution bundles) | Medium / Low | Peer announcements | CNL's edge is its own brands, surveillance specialisation and the registered-project data no peer has; speed of the pilot |
| 17 | **Hackathon-day failures:** live demo breaks, format or slide limit surprises | Medium / High | Rehearsal | Recorded demo video as backup; offline demo build; deck works in both .pdf and .pptx; 13-slide main deck with an appendix that can be cut |
| 18 | **CyberPower or Dahua named wrongly** | Medium / Medium | Judge question | Name CyberPower only "per the FY26 annual report"; keep Dahua out of surveillance templates until the STQC position is checked |

## 11. Regulatory fit (kept, condensed)

**DPDP:** Rules notified 13 Nov 2025; core duties from 13 May 2027 (a proposal to shorten had not been notified as of late Nov 2026). No contract or legitimate-interest ground, so consent for contact data; proprietor resellers count as personal data (team reading). Design: party-level features; contacts in a separate table; pseudonymised proprietors; only de-identified features to any offshore LLM; Rule 6 security controls; consent and notice at BOM-builder sign-up. **MeitY AI guidelines (non-binding):** reason codes, logged overrides, fairness monitoring for small and regional resellers, a "flag bad recommendation" button; no credit-limit decisions. **TRAI:** seller nudges are internal; partner messages only to opted-in partners, utility templates, no promotion; SMS needs DLT templates. **Competition law:** hub-and-spoke proviso (s.3(3), 2023): tag OEM-confidential fields, never show one principal's pricing beside a competitor's, no conditional bundles (s.3(4)). **[v6] CCTV certification (STQC):** certified-components-only rule for government and critical sites; Dahua position to check. **External data:** no Account Aggregator or bureau data for targeting; GeM/CPPP feeds are legitimate within portal terms.

## 12. Roadmap (kept)

0 Prototype (hackathon) · 1 Pilot (6 months; Indian accounts; enterprise/SI) · 2 Scale (months 7–18; Dynamics CRM integration; uplift model on pilot logs; Zicom and Kaspersky in renewals if closed) · 3 Extend (months 18–36; Hong Kong and export accounts; Infinova templates if closed; partner portal features only where they support solution selling).

## 13. Deck: 13 main slides + appendix [v6: tagged to deliverables; regulatory and explainability restored]

| # | Slide | Deliverable | Anchor |
|---|---|---|---|
| 1 | Segment result 33% vs 3.8% (labelled) and the mix shift (GM 11.34%; brand 17.37% H1) | Problem | AR, Q2 FY27 IP |
| 2 | CNL already said this: foot in the door, surveillance + cabling + DC, Zicom for recurring, ₹6,000 Cr FY29 | Problem | Calls, IP, Zicom release |
| 3 | Market tailwinds: STQC certification, VSaaS growth, recurring services for partners; partner-first stance and four conflict rules | Strategy | Sections 2–3 |
| 4 | Account brain overview: engines, layers, guardrails, routing, views | All | Proposal |
| 5 | One PAN-keyed account across divisions + BOM builder for end-customer visibility | **D1** | GSTIN, Saraei, Ckart |
| 6 | Engines on the verified portfolio + annuity catalogue (surveillance flagship, uncertified-camera trigger) | **D2** | Verified brands, STQC |
| 7 | Cash-aware ranking, seven guardrails, 10% exploration, and **reason cards** (explainability) | **D2** | LinkedIn, CBS trust study |
| 8 | Accuracy: protocol, prototype backtest (+44% hits, re-run), blind planting | **D2** | UCI run, scripts |
| 9 | Routing: owner, Solution Lead, SLA ladder, reduced overlay, registration rules | **D3** | Alexander Group, Dell pattern |
| 10 | Experience: seller digest, account tab, sales-head dashboard, BOM builder screens; inside-sales desk; vs Redington, BC Copilot; roles; access control | **D4** | Prototype screenshots |
| 11 | Pilot: two experiments, one endpoint, power, scale/stop, 90-day plan | **D5** | Karlinsky-Shichor, power calc |
| 12 | Business case per engine after carry, worst case and maximum loss; roadmap | **D5** | Assumptions labelled |
| 13 | Regulatory fit and top worst cases with responses | Criteria | DPDP, MeitY, TRAI, STQC, competition |

**Appendix:** full data model, annuity catalogue, worst-case register, risk details, Q&A, unverified-claims list. Deliver .pdf and .pptx with 3–4 annotated screenshots and a 2–3 minute demo video link.

## 14. Demo script (3 minutes)

1. A real test-set customer's history. 2. Popularity top-10 vs account-brain top-10 vs what was actually bought. 3. Value-weight slider: precision vs net contribution. 4. BOM builder: "40 cameras, no cabling/AMC, 6 uncertified cameras" → bundle quote with the partner's recurring share → partner registers the project. 5. Seller accepts on the WhatsApp mock; SLA clock starts; sales-head dashboard shows it against the holdout.

## 15. [v6] Q&A corrections to the v5 red-team appendix

| v5 item | Problem | v6 answer |
|---|---|---|
| C3 "Google VALOR 2.7× incremental revenue" | Reintroduces the corrected overclaim; "Google" unsourced | "A published uplift model beat the incumbent model 2.7× on incremental revenue per account in a randomised test" |
| C4 "~1,800 per arm" | Only true at a 10% baseline | "1,774 to 2,943 per arm depending on the baseline, more with clustering; we estimate the baseline in month 0" |
| B "primary: conversion within 60 days" | Conflicts with the proposal | One endpoint: 3-month window, ≥₹25,000, non-negative margin |
| A7 "≥70% weekly opens" vs 50–60% weekly use | Two different measures presented as one | Opens = usability gate; active use = scale criterion |
| A3 "cross-entity ledger incl. HK subs" as the edge | Pilot is Indian accounts only | Edge = project-level solution gaps, cash-aware ranking, partner protection, holdout; HK in phase 3 |
| A10 / C9 "partner nudges later" | Would block the powered long-tail experiment | Long-tail treatment via the internal inside-sales desk; opted-in partners also get WhatsApp |
| B "Idea 2", "Power BI" | Leftovers from an earlier draft | Removed |
| C10 "each new SKU recommended automatically" | Overclaim | "once tagged into a category or template" |

## 16. Still to verify before slides

- Re-run the UCI backtest from the v5 scripts (not in the shared files).
- CyberPower: PC or UPS; Dahua video door phones under the STQC rule.
- Business Central product name and whether customer records hold GSTIN.
- Count of active in-scope long-tail partners (sets the experiment size).
- Inherited figures not re-verified (v5 list): FY26 GM 8.4%→7.9%; standalone receivables ₹208→₹440 Cr; 60–65 enterprise credit days and the 6–7% / 2–2.5% margins; ₹24,000 Cr Railways CCTV tender; ₹754.03 Cr outside-India revenue; Ingram cloud share of gross profit; Redington cloud +41%; IDC PC-refresh figures.
- Market-size figures vary by research house; cite as ranges.
