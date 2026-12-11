# Turn CNL's thin distribution into solution profit

The evidence strongly supports the team's "account brain" angle, and CNL's own numbers make the economic case. CNL's FY26 segment revenue was **₹2,699.77 Cr** (total income ₹2,717.51 Cr, [FY26 annual report](https://creativenewtech.com/wp-content/uploads/2026/09/Annual-Report-2025-26.pdf)). **86% of that came from a Market Entry Specialist distribution business earning about 3.8% segment margin**. The other 14% came from a Brand Business (the Honeywell licence and the CyberPowerPC JV) earning **about 33%** ([FY26 results](https://creativenewtech.com/wp-content/uploads/2026/05/OutcomeBM14052026.pdf)). Management already describes distribution as a "foot in the door" for its own brands. It names surveillance (Matrix and Sparsh cameras), Honeywell structured cabling and data-center work, sold through SIs, as its growth engines, and it points to air-purifier filters as an annuity ([Q2 FY26 call](https://creativenewtech.com/wp-content/uploads/2025/11/CNL-Transcript-Investor-Call-12112025.pdf)). Since then CNL has moved further in exactly this direction: it has won government solutions orders (₹54.15 Cr in FY26, [annual report](https://creativenewtech.com/wp-content/uploads/2026/09/Annual-Report-2025-26.pdf)), joined a consortium for the ~₹3,195 Cr BharatNet Odisha project ([BSNL release](https://creativenewtech.com/wp-content/uploads/2026/06/MR-CNL-BSNL.pdf)), and proposed buying Zicom SaaS, a security-as-a-service and 24×7 monitoring business, explicitly for "recurring revenue, cross-selling" ([Zicom release](https://creativenewtech.com/wp-content/uploads/2026/11/MR-Zicom-SaaS.pdf)). Its Q2 FY27 presentation lists "market insights, channel automation, and after-sales integration" as a way-ahead pillar ([Q2 FY27 IP](https://creativenewtech.com/wp-content/uploads/2026/10/Investor-Presentation-Q2-FY26-27.pdf)). So the submission should extend that stated strategy rather than invent a new one. Each deliverable should map onto it:

- **Data model:** a PAN/GSTIN-keyed golden account record.
- **Detection:** three engines (cross-sell, solution completeness, lifecycle/annuity) using templates, association rules, and a gradient-boosted ranker with SHAP reasons, measured on a temporal backtest against a popularity baseline.
- **Routing:** single-owner routing with a Solution Lead overlay and SLA escalation, under a partner-first rule set for when CNL sells direct.
- **Prototype:** a WhatsApp digest and account-brain view for sellers, a sales-head dashboard, and a partner BOM/quote builder that captures end-customer projects.
- **Pilot:** a seller-randomized pilot whose primary endpoint is an invoiced new-category order, with a margin guardrail.
- **Business case:** an illustrative model with stated assumptions showing roughly ₹0.85–4.5 Cr added gross profit a year after working-capital funding cost, against about ₹0.8 Cr running cost.

The weakest points are outcome evidence and CNL-internal data. No published randomized trial of a B2B cross-sell tool exists. Most uplift figures are vendor claims. CNL discloses no services revenue line, one customer still accounts for about 25% of revenue, and several brands people often link to CNL (HP, Lenovo, Dell, Dyson, OnePlus, Bose, Nothing) do not appear in its filings. The deck should present the design as a well-grounded proposal, use RCT-based benchmarks for its claims, and state its assumptions openly. That honesty scores on accuracy and explainability.

Throughout this report, **"Evidence"** means cited findings and **"Team proposal"** means design choices the team would make. Where the research notes conflicted, this report follows the primary CNL filings.

**What changed in v4 (loophole review).** Fixed internal contradictions left from earlier versions (stale "not disclosed" claims, a mislabelled revenue row, unverified brands in examples, and a partner-first rule that let CNL contract with a partner's own customer). Added: an honest framing of CNL's improving margins; conflict rules for Zicom's direct sales, renewal ownership and tenders; a key for overseas accounts; a realistic statistical-power plan with a separate long-tail experiment; a harder-to-game endpoint; working-capital funding cost in the business case; blind planting and real-data validation; access control; and a post-pilot roadmap.

**What changed in v3 (verified against 2026 filings).** A second research pass, checked against the FY26 annual report (Sept 2026), the Q4 FY26 call (May 2026), the Q2 FY27 investor presentation (Oct 2026), CRISIL's August 2026 rationale and 2026 exchange releases, corrected and added:

- **Headcount is 202 permanent employees** (annual report), not 350; "350+" is a group marketing figure.
- **Honeywell licence comes up for renewal in March 2027**, not end-2027. Management says it is "very sure" of renewal ([Q4 FY26 call](https://creativenewtech.com/wp-content/uploads/2026/05/Analyst-Call-Transcript-15052026.pdf)).
- **FY29 target: ~₹6,000 Cr revenue, 60% Market Entry / 40% Brand** ([Q2 FY27 IP](https://creativenewtech.com/wp-content/uploads/2026/10/Investor-Presentation-Q2-FY26-27.pdf)), replacing the older "50% brand by 2029".
- **One customer is about 25% of revenue** (historically 50–60%); debtor days rose to 76 ([CRISIL](https://www.crisilratings.com/mnt/winshare/Ratings/RatingList/RatingDocs/CreativeNewtechLimited_August%2006_%202026_RR_400704.html)).
- **The brand list** now follows the FY26 annual report vendor table. Microsoft, Epson, MSI and Polycab do not appear in the FY26 report and are dropped. **Kaspersky, Super Micro, Dahua, EIZO, PDRL, Zion, BRYT and Lenco** are added; Corsair appears as an FY26 partnership.
- **Recurring revenue now has real supply**: the proposed Zicom SaaS acquisition and Kaspersky licences.
- **Systems**: CNL moved to a new Microsoft ERP ("Microsoft Business Center", likely Dynamics 365 Business Central) and wants to add CRM and supply chain ([Q4 FY26 call](https://creativenewtech.com/wp-content/uploads/2026/05/Analyst-Call-Transcript-15052026.pdf)).
- **Peers already run AI recommendation portals** (Redington Online, Ingram Xvantage), so the deck must say what is different.

**What changed in this revision (v2).** A gap review found that the first version treated CNL like a seller that sees its end customers, which it mostly does not. It also left the brief's "become a system integrator" goal unresolved, had little real annuity supply, and gave no rupee business case. This version adds:

- a **partner-first SI stance** with explicit rules for when CNL sells direct
- a **partner BOM/quote builder** that captures end-customer project data, which the completeness and renewal engines need
- an **annuity catalogue** CNL would have to add (software, cloud, partner-delivered AMCs); v3 adds the Zicom and Kaspersky streams
- **guardrails** for credit health, stock, OEM back-end incentives and competing brands
- a **scope split**: key accounts versus the long-tail partner base, and enterprise/SI divisions only
- a **business case** with stated assumptions
- tighter pilot metrics that are harder to game

## CNL makes 33% on brands and 3.8% on boxes

### What the filings verify

CNL (formerly Creative Peripherals and Distribution) is a Mumbai-based, asset-light distributor. In August 2025 it claimed **31+ branches, 350+ staff, 10,000+ channel partners, 25+ brands and 5,000+ products**. The FY26 annual report gives the statutory figure: **202 permanent employees on the rolls as on 31 March 2026**, against 10,000+ partners, 5,000+ products and 18 warehouses ([FY26 annual report](https://creativenewtech.com/wp-content/uploads/2026/09/Annual-Report-2025-26.pdf)) ([Q1 FY26 presentation](https://creativenewtech.com/wp-content/uploads/2025/09/CREATIVE_InvestorsPresentationQ1FY26.pdf)). The Market Entry Specialist segment has four sub-categories:

- **FMSG** (Fast Moving Social-media Gadgets)
- **FMCT** (Fast Moving Consumer Technology)
- **FMEG** (Fast Moving Electronics Goods)
- **Enterprise Business (EB)**, "high volume products supplied to enterprises"

EB was **68% of FY25 revenue (₹1,205.95 Cr of ₹1,774.5 Cr)** ([Q1 FY26 presentation](https://creativenewtech.com/wp-content/uploads/2025/09/CREATIVE_InvestorsPresentationQ1FY26.pdf)). Revenue grew 52% in FY26, driven mainly by enterprise volume: Market Entry Specialist revenue rose about 54%, while consolidated gross margin slipped from about 8.4% to 7.9% ([FY26 results](https://creativenewtech.com/wp-content/uploads/2026/05/OutcomeBM14052026.pdf)).

The CFO gave the margin gap directly: "channel business gross margins are in the range of 6% to 7%, and enterprise business are in the range of 2% to 2.5%". He also agreed that distribution EBITDA, excluding brands, was about **0.2%** in H1 FY26. Enterprise customers now need **60–65 days of credit**. Standalone receivables roughly doubled, from ₹208 Cr to ₹440 Cr, and finance cost roughly doubled in FY26 ([Q2 FY26 call](https://creativenewtech.com/wp-content/uploads/2025/11/CNL-Transcript-Investor-Call-12112025.pdf); [FY26 results](https://creativenewtech.com/wp-content/uploads/2026/05/OutcomeBM14052026.pdf)). The latest quarter, Q2 FY27, showed total income of ₹754.80 Cr (+14.4%) and PAT of ₹25.94 Cr, and **gross margin expanded to 11.34% from 7.90% a year earlier** ([Q2 FY27 IP](https://creativenewtech.com/wp-content/uploads/2026/10/Investor-Presentation-Q2-FY26-27.pdf)).

**Do not present FY26 margins as today's margins.** The 0.2% distribution EBITDA and 2–2.5% enterprise gross margin describe H1 FY26. By Q2 FY27, gross margin had risen to 11.34%, and the second research pass reports Brand Business at about 19% of Q2 FY27 segment revenue. A CNL judge will know this. The right framing for slide 1 is: *margins improve when mix shifts toward brands and solutions, and the account brain is the machine that shifts mix systematically, account by account*. That turns their recent improvement into evidence for our thesis instead of a contradiction of it.

| Fact the deck can use | Value | Source |
|---|---|---|
| FY26 segment revenue / total income / PAT | ₹2,699.77 Cr / ₹2,717.51 Cr / ₹70.29 Cr | [FY26 results](https://creativenewtech.com/wp-content/uploads/2026/05/OutcomeBM14052026.pdf) |
| Brand Business FY26 revenue / segment result | ₹380.86 Cr / ₹126.29 Cr (~33%) | [FY26 results](https://creativenewtech.com/wp-content/uploads/2026/05/OutcomeBM14052026.pdf) |
| Market Entry Specialist FY26 revenue / result | ₹2,318.92 Cr / ₹87.29 Cr (~3.8%) | [FY26 results](https://creativenewtech.com/wp-content/uploads/2026/05/OutcomeBM14052026.pdf) |
| Gross margin: channel vs enterprise | 6–7% vs 2–2.5% | [Q2 FY26 call](https://creativenewtech.com/wp-content/uploads/2025/11/CNL-Transcript-Investor-Call-12112025.pdf) |
| Enterprise credit days | 60–65 | [Q2 FY26 call](https://creativenewtech.com/wp-content/uploads/2025/11/CNL-Transcript-Investor-Call-12112025.pdf) |
| Growth target | ~₹6,000 Cr revenue by FY29; 60% Market Entry / 40% Brand | [Q2 FY27 IP](https://creativenewtech.com/wp-content/uploads/2026/10/Investor-Presentation-Q2-FY26-27.pdf) |
| Permanent employees | 202 (31 Mar 2026) | [FY26 annual report](https://creativenewtech.com/wp-content/uploads/2026/09/Annual-Report-2025-26.pdf) |
| Single-customer concentration | ~25% (historically 50–60%) | [CRISIL](https://www.crisilratings.com/mnt/winshare/Ratings/RatingList/RatingDocs/CreativeNewtechLimited_August%2006_%202026_RR_400704.html) |
| Trade receivables / borrowings | ₹565.11 Cr / ₹324.26 Cr (FY26, from ₹237.77 Cr / ₹71.80 Cr) | [FY26 annual report](https://creativenewtech.com/wp-content/uploads/2026/09/Annual-Report-2025-26.pdf) |
| Operating cash flow | –₹271.88 Cr in FY26; +₹351.24 Cr in H1 FY27; NWC 45 days at Sept 2026 | [Q2 FY27 IP](https://creativenewtech.com/wp-content/uploads/2026/10/Investor-Presentation-Q2-FY26-27.pdf) |
| PAT margin target | 4.5–5% in ~3 years | [Q2 FY26 call](https://creativenewtech.com/wp-content/uploads/2025/11/CNL-Transcript-Investor-Call-12112025.pdf) |
| Distribution yardstick | ROCE, target ~20–22% | [Q2 FY26 call](https://creativenewtech.com/wp-content/uploads/2025/11/CNL-Transcript-Investor-Call-12112025.pdf) |
| Honeywell licence term | renewal due March 2027 (management "very sure" of renewal) | [Q4 FY26 call](https://creativenewtech.com/wp-content/uploads/2026/05/Analyst-Call-Transcript-15052026.pdf) |

### Verified brands are the only brands the deck should name

**Verified brands (FY26 annual report vendor table).** AOC (monitors, TV), Dahua Technology (video door phones), Cricut, Cooler Master, Honeywell (air purifiers, home audio, laptop enhancement, structured cabling), Lexar, Zion, Instax Fujifilm, Super Micro (servers and processors), Ruark, Lenco (turntables, speakers), OM Systems, CyberPower PC (gaming, workstation and business PCs), PNY, BRYT, Samsung (monitors), Colorful, ViewSonic (projectors, IFPD), Sparsh and Matrix (surveillance), Kaspersky (cybersecurity), EIZO (advanced monitors) and PDRL (drones). The same report describes an FY26 partnership with Corsair ([FY26 annual report](https://creativenewtech.com/wp-content/uploads/2026/09/Annual-Report-2025-26.pdf)). **Microsoft, Epson, MSI and Polycab, which appear in older decks or the company timeline, are not in the FY26 report; do not claim them.**

Older decks and the company timeline also list:

- **IT and gaming (historic, unconfirmed for FY26):** Thermaltake.
- **Consumer:** GoPro, Panasonic audio, ZEISS, Insta360, Hama and BaByliss.
- **Other:** Philips digital signage (TPV), and Reliance Retail ties.

Sources: [Q1 FY26 presentation](https://creativenewtech.com/wp-content/uploads/2025/09/CREATIVE_InvestorsPresentationQ1FY26.pdf). The Q2 FY26 deck adds Zion and Corsair in storage and memory ([Q2/H1 FY26 deck](https://nsearchives.nseindia.com/corporate/CREATIVE_12112025111120_Revised_Investor_Presentation_Q2_H1_FY26.pdf)); this comes from a search snippet only.

**Surveillance.** FY26 added distribution tie-ups with **Matrix** and **Sparsh**, two STQC-certified Indian CCTV makers. Honeywell structured cabling is sold into the same accounts. Data-center work goes through consultants and large SIs (CMS and L&T are named), with pre-qualification, POCs and longer cycles ([Q2 FY26 call](https://creativenewtech.com/wp-content/uploads/2025/11/CNL-Transcript-Investor-Call-12112025.pdf)).

**Brand Business.** The Honeywell licence covers four categories: air purifiers, electronic essentials, home audio/video and structured cabling. CyberPowerPC is a JV in which CNL pays no licence fee. **Check before naming it on a slide:** the FY26 annual report lists "CyberPower PC" as gaming, workstation and business PCs, but on the May 2026 call the chairman described "CyberPower" as "a UPS brand" ([Q4 FY26 call](https://creativenewtech.com/wp-content/uploads/2026/05/Analyst-Call-Transcript-15052026.pdf)). Ask CNL which it is, or describe it only as "CyberPower PC (per the FY26 annual report)" ([Q2 FY26 call](https://creativenewtech.com/wp-content/uploads/2025/11/CNL-Transcript-Investor-Call-12112025.pdf)).

**Do not claim these brands.** **HP, Lenovo, Dell, Dyson, OnePlus, Bose and Nothing appear in none of the FY24–FY26 decks reviewed.** Transcend appears only in a third-party TradingView profile ([TradingView](https://my.tradingview.com/chart/CREATIVE/ascGiyDZ-CREATIVE-has-become-Active-Can-it-become-Explosive)), so treat it as weakly sourced. Note that the FY26 vendor table lists **Lenco** (turntables and speakers), which is easily misread as Lenovo. This matters because generic distributor playbooks lean on HP Care Packs and Dell ProSupport. CNL's annuity story has to be built from Zicom monitoring subscriptions (if the acquisition closes), Kaspersky renewals, Honeywell filters, and surveillance and cabling AMCs delivered through SIs.

**Other gaps.** The filings do not disclose:

- the identity of the large EB customers (CRISIL gives only the ~25% single-customer share)
- an exact current SKU count (the annual report says 5,000+ products)
- any services, AMC or cloud revenue line
- CNL's revenue share of the BharatNet consortium
- whether the Zicom and Infinova acquisitions have closed

The second research pass reports that CNL's own consumer brand, WOZOYO, launched on 15 June 2026; that release was not re-checked here.

**A note on conflicting figures.** One research note, drawing on search excerpts of the Q3 FY26 deck, reversed the segment labels (it called Market Entry about 14%) and gave FY25 revenue as about ₹1,801 Cr. The audited FY26 outcome contradicts this: Brand Business was ₹380.86 Cr and Market Entry ₹2,318.92 Cr. The FY25 annual report shows ₹1,782.75 Cr, later restated to ₹1,774.48 Cr ([FY26 results](https://creativenewtech.com/wp-content/uploads/2026/05/OutcomeBM14052026.pdf)). Use the audited figures.

### Why the market rewards a solution layer

India's listed distributors all run on thin margins. Note that the figures below are different measures (gross margin for Redington, PAT for Rashi) and should not be compared directly; Rashi's EBITDA is about 2.6% per the research notes:

| Distributor | Scale | Margin (measure differs) | Source |
|---|---|---|---|
| Redington | ₹1,19,347 Cr FY26 revenue | ~5% gross | [CXOToday](https://cxotoday.com/media-coverage/redington-delivers-record-fy26-revenue-of-%E2%82%B9119347-crore-q4-revenue-grows-25-yoy/); [Kyro Ventures](https://kyroventures.substack.com/p/redington-india-decoding-the-high) |
| Rashi Peripherals | — | ~1.5–1.7% PAT | [BSE filing](https://www.bseindia.com/xml-data/corpfiling/AttachHis/8d58f555-7089-475e-930a-a3d4bce90e28.pdf) |

The growth in these businesses sits in solutions and subscriptions:

- **Redington:** cloud grew about 41% and TSG 28% in Q4 FY25 ([IT VARnews](https://itvarnews.techplusmedia.com/2025/05/20/redington-closes-fy25-with-%e2%82%b999562-cr-revenue-cloud-business-soars-41)). A broker estimates its subscription cloud margin at 5.5–6%, against 4–5% for hardware ([MNCL](https://www.mnclgroup.com/storage/redington-ltd-initiating-coverage.pdf)).
- **Ingram Micro:** cloud is under 1% of net revenue but about 18–20% of gross profit dollars ([Investing.com](https://ph.investing.com/news/stock-market-news/ingram-micro-at-goldman-sachs-conference-ai-fuels-growth-margin-push-93CH-2580633)).

For CNL, a small, high-margin solution and recurring layer would move profit far more than revenue. **Team proposal:** headline the pitch in gross-profit and ROCE terms, not revenue.

One cautionary precedent matters for the prototype. CNL built a customer-facing B2B platform, Ckart, and sold it, booking a ₹9.90 Cr gain in FY24 ([Q1 FY26 presentation](https://creativenewtech.com/wp-content/uploads/2025/09/CREATIVE_InvestorsPresentationQ1FY26.pdf)). That argues against another general B2B ordering portal. It does not rule out a narrow partner tool with a clear job the partner cannot do elsewhere: the partner BOM/quote builder proposed below designs a full solution and supports project pricing, which a catalogue store never did. The deck should name Ckart and explain the difference before a judge asks.

## Strategic stance: partner-first, CNL as solution orchestrator

**The tension.** The brief wants CNL to "participate in the delivery of integrated technology solutions as a system integrator". But SIs are among CNL's own customers. If CNL competes with them for end-customer projects, they can move their box purchases to Redington or Ingram. Version 1 of this design routed every solution opportunity to partners first, which keeps the peace but gives away most of the solution margin. The submission has to take a position.

**Team proposal: partner-first by default, direct only by rule.**

| Situation | Who leads | How CNL earns |
|---|---|---|
| Opportunity inside a registered partner's project | Partner SI | Kit margin, design and pre-sales fee, and a **wholesale share of the recurring service**: the partner holds the AMC or monitoring contract with its customer; CNL supplies the service platform (e.g., Zicom monitoring) or back-to-back AMC cover at a wholesale rate. CNL never contracts with a registered partner's end customer |
| No qualified partner in that region or specialisation | CNL direct, with a local installer subcontracted | Full solution margin plus AMC |
| Large government or tender project (e.g., GeM, Railways/Smart City CCTV) | CNL as prime, partners as delivery consortium | Prime margin; partners get delivery share. **CNL already does this:** ₹54.15 Cr of FY26 government solutions orders (body-worn cameras for an RTO, disaster-management kits) and a consortium advance work order for the ~₹3,194.83 Cr BharatNet Odisha project; CNL's share is not disclosed ([annual report](https://creativenewtech.com/wp-content/uploads/2026/09/Annual-Report-2025-26.pdf); [BSNL release](https://creativenewtech.com/wp-content/uploads/2026/06/MR-CNL-BSNL.pdf)) |
| Partner declines or stays inactive past its protection window | CNL offers to another partner, then goes direct | As above |

Two commitments make this credible to partners: CNL never quotes a registered partner's end customer directly, and when CNL delivers a service inside a partner's account the partner gets a referral share.

**Three conflict rules the first versions missed.**

1. **Zicom sells direct today.** If the acquisition closes, CNL will own a business that contracts with end customers for monitoring, which is exactly what SI partners fear. Rule: Zicom's existing direct customers stay with Zicom; for any new site in a registered partner's project, Zicom is offered **through the partner** as a white-label or co-branded service with a recurring revenue share. Without this rule, the acquisition undercuts the partner-first promise.
2. **Renewals belong to the reseller of record.** Kaspersky licences, AMCs and monitoring renewals are offered first to the partner who made the original sale, even when no BOM-builder project exists. The renewal engine stores a `reseller_of_record` on every subscription and AMC line. CNL's renewal desk acts only if the partner lets the renewal lapse past a grace window (e.g., 15 days after expiry), and then pays the partner a reduced renewal commission.
3. **Tenders.** If a registered partner is bidding a government tender, CNL does not bid against it as prime; it supports the partner's bid with kit and pricing. CNL bids as prime only on tenders no registered partner is pursuing, or where it brings partners into its consortium. Partners declare tender pursuits in the BOM builder. This positions CNL as the **orchestrator** (design, kit, financing, contract, service coordination) rather than a rival SI, while still building SI capability step by step, as the brief asks.

## Scope: where the account brain applies, and where it does not

**Divisions in scope.** Integrated solutions live in the **Enterprise Business, surveillance (Matrix/Sparsh), Honeywell structured cabling, data-center passive, and the CyberPowerPC/IT-gaming lines**. Consumer gadgets sold into retail (FMSG items such as Instax and pTron) are not solution components. They stay on ordinary cross-sell at most and are left out of the pilot.

**Two operating modes.**

| Segment | Who they are | What the account brain does |
|---|---|---|
| **Key accounts** | The large enterprise and SI accounts behind most EB revenue (EB was 68% of FY25 revenue; one customer is about 25% of revenue, down from a historical 50–60%, per [CRISIL](https://www.crisilratings.com/mnt/winshare/Ratings/RatingList/RatingDocs/CreativeNewtechLimited_August%2006_%202026_RR_400704.html)) | Account plan support: whitespace and completeness map per account, reviewed by the existing key-account manager. Low automation, high value per insight. |
| **Long-tail partners** | Most of the 10,000+ channel partners, rarely visited by a salesperson | Automated nudges and the partner BOM builder, with consented partner-facing WhatsApp messages. This is where "no added headcount" is actually tested. |

202 permanent employees cannot personally cover 10,000+ partners with 3–5 alerts a week. So partner-facing messaging (opt-in, approved templates, utility category) is part of the core plan for the long tail, not a phase-2 extra. Internal-only messaging remains the pilot default for key accounts.

## Deliverable 1: one PAN-keyed account across every division

**Evidence.** In India, characters 3–12 of a GSTIN are the holder's PAN. One PAN can hold several GSTINs, one per state ([Cashfree](https://www.cashfree.com/docs/secure-id/know-your-business/pan-to-gstin); [Tally](https://tallysolutions.com/gst/supplier-gstin-verification-checklist-before-booking-purchases/)). That gives a deterministic legal-entity key that most B2B record-linkage problems lack. Practitioners dedupe on exact GSTIN first, then fuzzy-match names ([AI Accountant](https://www.aiaccountant.com/blog/vendor-master-data-management-clean)). For records with no tax ID, Splink applies Fellegi–Sunter probabilistic matching with EM-estimated parameters on DuckDB or Spark. It was built by the UK Ministry of Justice ([Splink docs](https://moj-analytical-services.github.io/splink/topic_guides/theory/fellegi_sunter.html); [GOV.UK](https://www.gov.uk/government/publications/joined-up-data-in-government-the-future-of-data-linking-methods/splink-mojs-open-source-library-for-probabilistic-record-linkage-at-scale)). It has critics: a Commonwealth Bank team judged it unsuitable for high-precision enterprise use ([arXiv 2508.03767](https://arxiv.org/html/2508.03767v1)). So the deck should present it as the fallback tier behind tax IDs, with human review of uncertain matches.

Sparsity is the dominant data problem in distributor recommenders. In a study of an industrial distributor with 5,000+ customers and 15,000+ SKUs, the purchase matrix was only 0.43% dense. **Rolling SKUs up to an "item family" taxonomy improved precision by 23%** ([Saraei et al. 2025](https://publications.polymtl.ca/61966/1/2025_Saraei_Hybrid_Recommendation_System_Association_Rule.pdf)). For CNL, with 5,000+ products across FMSG, FMCT, FMEG, EB and the Brand Business, a shared category and solution taxonomy is therefore core modelling infrastructure.

**Team proposal: the data model.** Six tables:

1. **`party`**: the legal entity, keyed on PAN for Indian customers. Proprietorships are flagged. Overseas customers (the Hong Kong subsidiaries and exports; standalone "outside India" revenue was ₹754.03 Cr in FY26 per the second research pass) have no PAN or GSTIN, so they are keyed on their local company registration or tax number, with fuzzy matching as fallback. The pilot covers Indian accounts only, which keeps the PAN key clean.
2. **`registration`**: one GSTIN per state.
3. **`site`**: address and PIN code.
4. **`source_account`**: one row per ERP or CRM record per division (Market Entry sub-category, Brand Business/Honeywell, CyberPowerPC, HK subsidiaries), each linked to a `party_id`.
5. **`product`**: division SKU → normalized category → solution-template component, with flags for recurring, margin band and data-source tag (CNL-owned vs OEM-confidential).
6. **`transaction_line`**: party, site, division, product, date, net value, gross margin, credit days.

Add these supporting tables:

- **`project`**: end customer, site, size (e.g., camera count, floors), install date and the partner who registered it. This comes from the partner BOM builder (below), not from invoices.
- **`installed_base`**: per project, what was supplied, ship and install dates, warranty end, AMC or filter interval. Populated only where a project or serial number is known.
- **`credit_status`**: per party, credit limit, utilisation, overdue days and bucket, from finance.
- **`inventory`**: per SKU and warehouse, stock on hand, ageing days and inbound.
- **`oem_scheme`**: per brand and SKU, active back-end rebates, targets and scheme payouts.
- **`recommendation_log`**: recommendation ID, reason codes, owner, accept or dismiss with reason, linked opportunity and order lines.

**The visibility gap, and how to close it.** Most CNL customers are resellers, SIs and sub-distributors. An invoice shows that an SI bought 48 cameras; it does not show the end customer, the site, what is already installed there, or when its AMC ends. Without that, the solution-completeness and renewal engines would be guessing, and a model trained on reseller purchases learns reseller restocking habits, not end-customer need.

**Team proposal: a partner BOM/quote builder.** A free, simple tool (web or WhatsApp-driven) where a partner SI describes a site, for example "3-floor office, 40 cameras, 30-day recording", and gets back a complete bill of materials from CNL's catalogue: cameras, cabling, storage, display, power backup, installation and AMC options, with project pricing support from CNL. In exchange, the partner registers the project, which records the end customer, site size and expected install date. This:

- fills the `project` and `installed_base` tables with real end-customer data
- gives the completeness engine actual gaps to find ("this 40-camera project has no AMC")
- gives the renewal engine real dates
- acts as **deal registration**, so partner protection rules have something to protect
- pre-sells the whole solution at quote time instead of one product at a time

It is the main innovation hook for the CMD award. Its risk is adoption: partners will only use it if it saves them design time and wins them better project prices, so the pilot should measure partner registrations as a leading indicator.

**Cleaning effort: tagging 5,000+ SKUs.** Mapping every SKU to a normalised category and to solution-template components is real manual work. **Team proposal:** an LLM proposes tags from SKU descriptions and brand spec sheets; a product manager approves them in batches; low-confidence tags go to review. Budget roughly 2–3 weeks of part-time product-manager time for the pilot divisions, and track "% of lines mapped" as a data-quality KPI.

**Where the data lives.** In May 2026 management said CNL had "moved to a new ERP", "Microsoft Business Center" (most likely Dynamics 365 Business Central), and "wanted to incorporate CRM and supply chain into that" ([Q4 FY26 call](https://creativenewtech.com/wp-content/uploads/2026/05/Analyst-Call-Transcript-15052026.pdf)). **Team proposal:** read sales, credit and stock from Business Central by nightly export or its APIs; write opportunities into the Microsoft CRM layer CNL is planning (Dynamics 365 Sales would be the natural fit); until that CRM is live, the account-brain web app and the WhatsApp digest act as the lightweight opportunity tracker. Positioning the account brain as the intelligence layer for CNL's own CRM roll-out makes adoption a timing win rather than a new system.

Match in three tiers:

1. Same PAN means the same entity.
2. Same GSTIN means the same registration.
3. Otherwise, Splink on normalized name, PIN, phone and email domain, blocked on PIN. Pairs in the uncertain band go to a data steward.

Then roll parties into a hierarchy, so an SI's group companies and each end-customer site sit under one roof. Publish a gold-layer "customer 360 + wallet features" mart that both the models and the BI layer read.

**Team proposal: wallet sizing.** Peer-quantile wallet sizing gives whitespace a number. IBM's MAP estimated each account's unobservable "wallet" as a high quantile of spend among similar firms, and has used it in sales planning since 2006 ([IBM Research](https://research.ibm.com/publications/operations-research-improves-sales-force-productivity-at-ibm); [Perlich et al.](https://dominoweb.draco.res.ibm.com/reports/rc24278.pdf)). The prototype can copy that recipe: cluster parties by segment, region and turnover band, then set the per-category benchmark at the peer 75th–90th percentile. Whitespace is benchmark minus actual. Public GSTIN lookup supplies the turnover band for segmentation. Annual aggregate turnover is visible after login ([GST portal manual](https://tutorial.gst.gov.in/userguide/taxpayersdashboard/Search_Taxpayer_manual.htm)).

**Data-quality KPIs to show on a slide:**

- percentage of accounts with a valid PAN or GSTIN
- duplicate rate before and after matching
- match precision and recall on about 500 hand-labelled pairs
- percentage of transaction lines mapped to a category
- data freshness
- percentage of opportunities carrying a recommendation ID

The data-trust problem is real: only 35% of sales professionals fully trust their data ([Salesforce State of Sales](https://salesforce.com/news/stories/sales-ai-statistics-2024)).

## Deliverable 2: three engines, four layers, one auditable reason

### Technique choice rests on what actually works in sparse B2B data

**Evidence.** The best-documented distributor result comes from a hybrid. On the industrial-distributor dataset, adding association-rule reinforcement and a taxonomy to implicit ALS reached **precision@3 of 0.358, against 0.134 for most-popular, about 2.7×**. Low-confidence rules helped more than strict ones ([Saraei et al. 2025](https://publications.polymtl.ca/61966/1/2025_Saraei_Hybrid_Recommendation_System_Association_Rule.pdf)). The study used a random 70/30 split, not a temporal holdout, so its numbers are likely optimistic.

Large B2B technology sellers actually deploy gradient-boosted propensity models:

- **Cisco** builds about 60,000 propensity-to-buy models a quarter on GBM and ensembles ([H2O case study](https://h2o.ai/content/dam/h2o/en/marketing/documents/2019/02/Case-Studies_Cisco-1.pdf); vendor claim).
- **LinkedIn's** Account Prioritizer uses XGBoost, retrained monthly ([arXiv 2306.07464](https://ar5iv.labs.arxiv.org/html/2306.07464)).

A reproducibility study is the strongest argument against over-engineering. Of 18 neural top-N recommenders, only 7 could be reproduced, and only 1 clearly beat simple baselines ([Dacrema et al. 2019](https://arxiv.org/abs/1907.06902)).

No peer-reviewed study benchmarks expert "solution completeness" templates against ML. The templates are justified by design logic: they encode domain knowledge where data is too sparse, and they handle cold start for new SKUs and accounts. The deck should say so plainly rather than imply published validation.

**Why history alone will not find cross-division solutions.** The brief's core problem is that divisions work in silos. That means customers rarely buy across divisions today, so CNL's purchase history contains few cross-division patterns. Association rules and the ML ranker will mostly rediscover patterns *within* a division. Templates, and project data from the BOM builder, must carry the cross-division logic. The deck should state this, because it explains why the design is not "just a recommender".

**Team proposal: layered technique.**

| Layer | Method | Why for CNL | Reason shown to seller |
|---|---|---|---|
| 1. Solution templates | Expert bills of components per solution; completeness = owned ÷ required, per registered project (or per account where no project is known) | Cold-start coverage; matches the surveillance + cabling + data-center bundle management describes | "Project 'Andheri office, 40 cameras': cameras and storage quoted, no structured cabling or AMC" |
| 2. Association rules / co-purchase graph | Apriori/FP-growth at category level, low confidence threshold; graph of category co-occurrence | Cheap, transparent, adds lift as an input ([Saraei](https://publications.polymtl.ca/61966/1/2025_Saraei_Hybrid_Recommendation_System_Association_Rule.pdf)) | "62% of SIs buying Matrix cameras also bought Honeywell cabling within 90 days" (illustrative) |
| 3. GBM ranker | LightGBM/XGBoost on account × category with firmographic, recency, frequency, whitespace and rule features; TreeSHAP | What Cisco and LinkedIn deploy; works with few accounts; native SHAP | Top 3 SHAP drivers rendered as text |
| 4. Lifecycle triggers | Date rules on installed base | No training data needed; inherently explainable and time-bound | "Filter due in 21 days"; "AMC for 48-camera site ends 30 Jun" |
| LLM (wording only) | Rewrites the structured reason into one sentence in English or Hindi | Mirrors LinkedIn's attribution-to-narrative pattern; no invented rationale | — |

Final priority could blend propensity × expected gross profit ÷ working-capital days. Management judges distribution on ROCE, and enterprise credit runs 60–65 days ([Q2 FY26 call](https://creativenewtech.com/wp-content/uploads/2025/11/CNL-Transcript-Investor-Call-12112025.pdf)). A ₹1 lakh Honeywell or brand attach on short credit should outrank a ₹5 lakh enterprise box line at 2% margin on 65-day terms. This one design choice ties the model directly to CNL's stated economics, which judges will notice. The weights should be tunable by the sales head, since management also values volume growth and may not want enterprise deprioritised too sharply.

**Team proposal: business guardrails applied before ranking.**

| Guardrail | Rule | Why |
|---|---|---|
| **Credit health** | Suppress or flag opportunities for parties over their limit or with invoices more than 30 days **past due** (measured from the due date, not the invoice date, since normal terms already run 60–65 days); route those to "collect first". The model never sets credit limits; it only reads the status. | Consolidated receivables rose from ₹237.77 Cr to ₹565.11 Cr in FY26 and debtor days from 49 to 76. Pushing more product to slow payers raises bad-debt risk. |
| **Stock** | Never recommend items out of stock with no inbound; boost slow-moving and ageing stock when it fits the template. | Avoids dead alerts and turns the tool into a cash lever for ageing inventory. |
| **OEM back-end income** | Expected gross profit includes active rebates and scheme payouts, not just invoice margin. | In distribution, back-end incentives are a large part of real profit; ignoring them ranks opportunities wrongly. |
| **Competing brands** | Templates name a component *category* (e.g., "monitor"), and the brand is chosen by rule: partner's past preference, stock, then scheme and margin, within what each principal agreement allows. | CNL carries competing brands (Samsung, ViewSonic and AOC monitors; PNY, Corsair and Lexar memory). Brand choice must be explainable and must not breach principal agreements. |

**Team proposal: avoid a self-reinforcing loop.** If the model learns only from what sellers accept, it will reinforce existing habits and never test new bundles. Reserve a small share of recommendations (for example 10%) for exploration: new templates or under-tested categories, clearly labelled. This also produces the randomized treatment data needed for an uplift model in phase 2.

### The three engines mapped to CNL's real portfolio

**Engine 1: cross-sell (next product).** Layers 2 and 3 cover adjacent categories within verified brands. Examples, using only FY26-verified brands: monitors (Samsung, AOC, EIZO for advanced imaging) and ViewSonic IFPDs attached to CyberPower PC workstations and business PCs; memory and storage (PNY, Zion, BRYT, Lexar, Corsair) attached to CyberPower PC and Cooler Master builds; Kaspersky licences attached to every business-PC order; and Honeywell electronic essentials sold into FMCT retail accounts.

**Engine 2: solution completeness (full integrated solution).** This engine uses templates. The flagship should be the **surveillance site template**: Matrix or Sparsh cameras (or Infinova, if the proposed Make-in-India surveillance acquisition closes, [Infinova release](https://creativenewtech.com/wp-content/uploads/2026/07/MR-CNL-Infinova-13072026.pdf)) + Honeywell structured cabling + display + storage + installation, with a **Zicom monitoring subscription** or AMC as the recurring tail. It is the bundle management itself describes as a growth engine. It links to the ₹24,000 Cr+ Railways CCTV tender and Smart City demand management cited, and to their remark that AI analytics mean "software also now plays a major role" ([Q2 FY26 call](https://creativenewtech.com/wp-content/uploads/2025/11/CNL-Transcript-Investor-Call-12112025.pdf)). A second template, **data-center** (Super Micro servers, now a verified FY26 brand, plus Honeywell cabling and passive DC products via SIs such as CMS and L&T), carries longer cycles and needs POCs. A third, **creator/gaming workstation** (CyberPowerPC + peripherals + monitor), uses the Brand Business margin. Mark any component not confirmed in CNL's catalogue, such as NVR or HDD brands, as "to validate with CNL".

**Engine 3: lifecycle and annuity triggers.** These rules fire on dates. A trigger is only useful if CNL has an annuity product to sell. CNL discloses no services, AMC or cloud revenue line yet, and Honeywell filters depend on a licence due for renewal in March 2027. But supply is arriving: CNL has proposed acquiring **Zicom SaaS**, whose security-as-a-service model gives customers "surveillance equipment, remote monitoring, maintenance and security management services against recurring subscription charges", and the board cites "opportunities for recurring revenue, cross-selling" as a reason for the deal ([Zicom release](https://creativenewtech.com/wp-content/uploads/2026/11/MR-Zicom-SaaS.pdf)). Kaspersky licences, already in the FY26 catalogue, renew annually. So Engine 3 needs a supply side as well as a detection side, and part of that supply now exists or is being bought.

**Team proposal: the annuity catalogue CNL would add.** All of these are proposals to validate with CNL; none is confirmed in its catalogue.

| Annuity product | Fits which template | How it is delivered | Why plausible for CNL |
|---|---|---|---|
| Video management software (VMS) licences and renewals | Surveillance | Software vendor partner; CNL resells | Management said AI analytics mean "software also now plays a major role" |
| Cloud video storage / remote monitoring subscription | Surveillance | Cloud partner; monthly or annual billing | Same; recurring by nature |
| AI video analytics subscription | Surveillance, Smart City/Railways tenders | Analytics vendor partner | Same; matches tender demand management cited |
| AMC on surveillance and cabling installs | Surveillance, data-center passive | **Partner-led projects:** partner holds the contract, CNL provides back-to-back cover at a wholesale rate. **CNL-direct projects:** CNL holds the contract and subcontracts delivery to an SI | CNL has no field service team, but SIs do |
| **Zicom security-as-a-service: 24×7 monitoring, virtual guard, system-health monitoring** | Surveillance | Zicom SaaS (proposed acquisition, ~₹50.50 Cr EV, subject to approvals) | CNL's own planned recurring stream; flagship annuity for the surveillance template ([Zicom release](https://creativenewtech.com/wp-content/uploads/2026/11/MR-Zicom-SaaS.pdf)) |
| **Kaspersky cybersecurity licence renewals** | IT / workstation, SME and enterprise accounts | Existing Kaspersky distribution | Verified FY26 brand; annual renewals are a natural trigger ([annual report](https://creativenewtech.com/wp-content/uploads/2026/09/Annual-Report-2025-26.pdf)) |
| Device-as-a-service for CyberPowerPC / workstations | Creator/gaming workstation | Bundled lease with a financing partner | Brand Business margin; needs financing partner |
| Honeywell filter replacement | Air purifiers | Existing product | Named by management; licence renewal due March 2027 |

Warranty expiry is an OEM matter, not CNL revenue. It is still a useful *trigger* (offer an AMC or extended service before the OEM warranty ends), but the deck should not count warranty itself as CNL annuity.

The trigger rules are:

- **Honeywell air-purifier filter replacement**, the annuity management names ([Q2 FY26 call](https://creativenewtech.com/wp-content/uploads/2025/11/CNL-Transcript-Investor-Call-12112025.pdf)). Replacement intervals are a team assumption to validate.
- **AMC and software-licence renewal** on registered surveillance and cabling projects (dates come from the BOM builder's project records).
- **OEM warranty expiry minus 90 days**, as a prompt to sell an AMC, where install dates are known.
- **Device age of 36–42 months for refresh.** IDC puts Indian enterprise refresh cycles at 3–3.5 years. The Windows 10 end-of-support wave lifted India enterprise PC shipments 20.9% in 2025 ([IDC](https://www.idc.com/resource-center/press-releases/india-pc-market-2025/)). That points to a predictable refresh wave around 2028–29, which matters for CNL's CyberPower PC workstation and business-PC lines.

**Risk to flag:** the Honeywell licence comes up for renewal in **March 2027**. Management says it is "very sure" of renewal and expects a further 5-year term once Honeywell's corporate split settles ([Q4 FY26 call](https://creativenewtech.com/wp-content/uploads/2026/05/Analyst-Call-Transcript-15052026.pdf)). Annuity design should still not depend only on Honeywell, and the deck should acknowledge the date.

### Measuring accuracy the way reviewers expect

**Evidence.** Offline, use time-based backtests: features as of date T, labels from purchases in (T, T+horizon]. Report hit-rate, precision@k and NDCG against a popularity baseline. Online, the gold standard is a randomized holdout. A B2B uplift model at a cloud provider (VALOR) ran a 4-month RCT with a 20% control. Opportunity rate was **17.6% vs 9.3%**, and incremental annual revenue per account was **$1,185 vs $445**. Its authors warn that propensity models send sellers to accounts that would have bought anyway ([VALOR, arXiv 2604.02472](https://arxiv.org/html/2604.02472v1)).

**Team proposal: evaluation protocol.**

1. A rolling-origin temporal backtest with several cut-offs and 6- and 12-month horizons.
2. Hit@5/@10, precision@k, recall@k and NDCG@k per account, plus AUC and a calibration curve (Brier score) for the GBM.
3. Lift over "most popular in segment" and over "rules only".
4. An ablation table: templates → +rules → +GBM → +triggers.
5. Coverage: the share of accounts with at least one opportunity, and the share of cold-start accounts served by templates or triggers.

On synthetic data, add **planted-pattern recovery**. Inject, for example, "accounts buying category A have k× propensity for B" and duplicate parties with GSTIN or name variants. Then report recall of planted pairs and entity-resolution precision and recall against known duplicates. A seeded generator is more transparent than SDV when no real data exists. SDV synthesizers learn from real data and "may smooth, extrapolate, or add noise" ([SDV docs](https://docs.sdv.dev/sdv/single-table-data/evaluation/data-quality)). State plainly that synthetic results prove the pipeline, not the business value.

**Two guards against "you only found what you planted".** Judges may call planted-pattern recovery circular. So: (1) **plant blind**: one teammate generates the data and plants patterns at varying strengths with noise and decoys; another builds the models without seeing the generator, and the results are unsealed afterwards; (2) **also run the pipeline on a real public dataset**, such as the UCI Online Retail II dataset (real transactions of a UK wholesaler whose customers are mostly businesses), and report the temporal-backtest lift there. That gives at least one result on real buying behaviour. Microsoft evaluated its Dynamics 365 Sales agent on synthetically generated CRM data, a usable precedent ([Microsoft Tech Community](https://techcommunity.microsoft.com/t5/microsoft-365-copilot-blog/sales-agent-in-microsoft-365-copilot-evaluation-results/ba-p/4476867)). Frame uplift modelling as phase 2, once treatment logs from the pilot exist.

## Deliverable 3: one owner, one Solution Lead, a clock that escalates

**Evidence on speed.** Speed matters, though the evidence is old and comes from inbound leads. Firms that contacted a web lead within an hour were about **7×** as likely to qualify it ([HBR 2011 via BYU](https://scholarsarchive.byu.edu/facpub/9711)). Calling within 5 minutes rather than 30 gave **21×** the odds of qualification ([MIT/InsideSales study](https://www.mortech.com/hs-fs/hub/25649/file-13535879-pdf/docs/mit_study.pdf)). Internally detected cross-sell opportunities are a different lead type, so cite these figures as directional only.

**Evidence on credit and conflict.** On compensation, the standard answer for overlay specialists is **double credit**: account owner and specialist each get full credit, so nobody hides opportunities ([Alexander Group](https://www.alexandergroup.com/insights/how-should-you-compensate-sales-specialists/); [WorldatWork](https://worldatwork.org/publications/workspan-daily/double-sales-crediting-when-and-why-to-apply-it)). Ambiguity about whether a specialist is an overlay or a split is reported as the largest source of commission disputes ([Visdum](https://visdum.com/term/overlay-commission)). Team norms explain **37%** of the variance in cross-selling behaviour, and up to **75%** of cross-selling initiatives fail, mostly for salesforce-related reasons ([JAMS](https://link.springer.com/article/10.1007/s11747-012-0304-7)). Routing and credit design is therefore where most of the risk sits.

For channel overlap, vendor deal registration is the template. Dell will not pursue a deal directly once a partner holds an approved registration. Protection is extendable up to 90 days on evidence of activity, and in LATAM competing registrations are rejected 48 hours after the first approval ([Dell terms](https://www.delltechnologies.com/asset/en-pa/solutions/business-solutions/legal-pricing/Deal-Registration-Terms.pdf)). Cisco's registration gives the registering partner exclusive pricing protection ([Cisco](https://www.cisco.com/c/en/us/partners/sell-integrate-consult/incentives/deal-registration.html)). These are OEM programmes, cited only as patterns. The deck must not imply CNL distributes Dell.

**Team proposal: ownership rules.**

1. **Single accountable owner:** the existing account owner of the `party`.
2. **Solution Lead overlay**, by template (surveillance, data center, Brand Business), who joins Engine 2 opportunities and takes double credit, capped to solution and annuity SKUs so the cost stays bounded. Double credit means paying incentive twice on the same deal, which on 2–2.5% enterprise margins can erase the profit. So the overlay credit should be a smaller rate than the owner's, paid only on the solution and annuity lines, and the deck should show the cost per ₹1 Cr of solution revenue under the planned rates.
3. **Origination credit** for whichever division's signal or seller surfaced the opportunity.
4. **Round-robin only for orphan accounts**, within the matching skill pool.

**Team proposal: overlap handling.**

1. Partner-sourced deals belong to the partner, and CNL never quotes that partner's end customer directly.
2. CNL only knows a partner's end customer when the partner registers the project (through the BOM builder or deal registration). Registered projects are protected. CNL-detected opportunities inside a registered project go first to that partner, with a 48–72 hour accept window. Opportunities on unregistered end customers follow the direct-sales rules in the strategic stance section.
3. If declined, offer the opportunity to a qualified SI in the matching specialisation.
4. Protection lasts 90 days, extendable on logged activity.
5. When two CNL divisions claim the same party, the system merges them into one opportunity with one owner, and the other division becomes a contributor with credit.

**Team proposal: SLA ladder.**

| Time | Event |
|---|---|
| T+0 | Opportunity created with source, engine, reason codes, owner and Solution Lead |
| T+1 business day | Owner accepts, or rejects with a reason code (a 4-hour window was considered and rejected: field sellers would rubber-stamp accepts to clear alerts) |
| T+2 business days | First contact logged |
| T+3 days | Nudge, copied to the branch or division head |
| T+7 days | Auto-reassign to the Solution Lead or pool, and flag on the aging report |
| T+30 days | Stale; reviewed in the weekly pipeline meeting |

No public benchmark exists for distributor escalation ladders, so present this ladder as a design.

Reason codes on every rejection ("partner already quoted", "price", "not interested") feed back into the model. They are also the override log that MeitY's human-in-the-loop guidance expects. The Karlinsky-Shichor and Netzer field experiment shows why this matters. Sellers accepted only **19.5%** of the model's recommendations, yet treated quotes earned **11% more profit**, and humans outperformed the model on unusual cases ([Columbia working paper](https://business.columbia.edu/sites/default/files-efs/citation_file_upload/Automating_the_B2B_Salesperson1_0.pdf)). The design point for the deck: "recommend, explain, let the seller decide", and treat overrides as signal, not failure.

## Deliverable 4: a seller digest, a sales-head view and a partner BOM builder

**Evidence.** WhatsApp is the natural surface in India: 500M+ users, about 60% of whom interact with businesses there ([Business Standard](https://business-standard.com/companies/news/whatsapp-business-revenue-doubled-in-a-year-meta-s-sandhya-devanathan-124091201135_1.html)). Gartner reports that **50% of sellers are overwhelmed by the amount of technology** ([Gartner 2024](https://www.gartner.com/en/newsroom/press-releases/2024-09-16-gartner-sales-survey-reveals-sellers-who-partner-with-ai-re-three-point-seven-times-more-likely-to-meet-quota)), and that sellers ignore AI advice that is generic or wrong for their deals ([Gartner](https://www.gartner.com/en/articles/ai-for-sellers)). LinkedIn's focus groups found scores alone were not enough. With SHAP-driven narrative reasons, its tool reached **85% cumulative adoption and +8.08% renewal growth in an A/B test**, and **+20.4% for consistent users** ([arXiv 2306.07464](https://ar5iv.labs.arxiv.org/html/2306.07464)). An experiment with B2B sellers found AI recommendations need both accuracy *and* explanation to earn the trust human recommendations get by default ([CBS](https://research.cbs.dk/en/publications/doubting-the-machine-trusting-the-human-the-role-of-accuracy-and-/)).

**Team proposal: the salesperson view.** A daily or weekly WhatsApp digest via a BSP on the Cloud API, using utility-type templates. It carries 3–5 opportunities, each showing:

- company name
- the opportunity
- estimated gross profit
- one-line reason
- due date
- quick-reply buttons (**Accept / Not now + reason / Need Solution Lead**), which write back to CRM through a webhook

The CRM account page gets an "Account brain" tab with a completeness ring per solution template, a whitespace bar per category, upcoming triggers and recommendation history. Batch low-priority nudges into the digest to control per-message fees and fatigue.

**Team proposal: the sales head view.** A branch and division dashboard showing:

- opportunities created, accepted and aged by owner
- SLA breaches and escalations
- pipeline and won gross profit from recommended vs seller-originated opportunities
- attach and completeness rates by template
- recurring-revenue share
- adoption (weekly active sellers)

The sales head can also reassign and approve overlap merges.

**Team proposal: the long-tail partner view.** For the many partners no salesperson visits, the same engines reach the partner directly, with consent:

- the **BOM/quote builder** (described under Deliverable 1)
- an opt-in WhatsApp message to the partner when a registered project has a gap or a renewal is due ("Your Andheri project's AMC ends in 45 days: renew now, or we can arrange service"), using approved utility templates
- a reply that converts straight into a quote request routed to the inside-sales desk

This is the part that tests "no added headcount": a small inside-sales desk handles replies, instead of field sellers chasing thousands of small accounts.

**"Redington already has this."** Redington Online and Ingram Micro's Xvantage already offer partners AI product recommendations based on purchase patterns (company descriptions). Expect a judge to raise it. **Team answer:** those portals recommend catalogue products to a buyer; the account brain finds **missing components of a solution at project level**, ranks by profit per credit-day with credit and stock guardrails, protects the registered partner, and coordinates SI delivery and the recurring tail. It also shows a partner-facing tool is now standard practice, which weakens the Ckart objection.

**Build or buy?** Judges may ask why CNL should not simply switch on Salesforce Einstein, Zoho Zia or Dynamics 365 Copilot. **Team answer:** those tools score leads inside their own CRM, but they do not come with PAN/GSTIN party matching, distributor solution templates, partner-protection rules, OEM scheme-aware margin, or a partner BOM builder. Use a CRM, where one exists, as the screen sellers see; the account brain is the logic behind it. Off-the-shelf models can replace layer 3 later without changing the rest.

**Why it scales without headcount.** Detection, routing and escalation are automated. The LLM only drafts wording. Sellers make no new logins, and all compute is batch. With 202 permanent employees ([FY26 annual report](https://creativenewtech.com/wp-content/uploads/2026/09/Annual-Report-2025-26.pdf)) and FY26 total income of ₹2,717.51 Cr, CNL earns roughly ₹13 Cr per employee while serving 10,000+ partners, so the sales base is already very lean. Digital platforms are how large distributors scale: most of Ingram Micro's net sales flow through Xvantage ([Ingram Q4 2025 release](https://www.sec.gov/Archives/edgar/data/1897762/000162828026013222/earningsreleaseq425.htm)). Contrast this with CNL's divested Ckart: the seller tools sit inside existing workflows, and the only partner-facing piece, the BOM builder, does a design job a store never did.

**"No added headcount" has to be honest about who runs it.** The design needs some people, and the deck should say where each comes from rather than let a judge find the gap:

| Role | Source | Load |
|---|---|---|
| Solution Leads (surveillance, data center, Brand Business) | Existing product or brand managers, given overlay credit | Part of current role |
| Data steward (uncertain matches, SKU tag approval) | Existing finance or ops staff | A few hours a week after set-up |
| Inside-sales desk for long-tail replies | Redeployed from existing inside sales or order desk | Scales with replies, not with partner count |
| Build and model upkeep | Small central data team or an implementation vendor (2–3 people) | This is a technology cost, not sales headcount |

So the claim is precisely "no added **sales** headcount as the partner base and portfolio grow", which is what the brief asks.

**Team proposal: build stack for the demo.** Python batch jobs (pandas or DuckDB, mlxtend for rules, LightGBM with the SHAP library, Splink) on a seeded synthetic dataset; a Streamlit or simple web dashboard for the sales head; a simple BOM builder form; and a mocked or sandbox WhatsApp flow showing the Accept button closing the loop into the opportunity record.

**Show the prototype in the submission.** Round 1 accepts only .pdf or .pptx, so the deck must carry the prototype: 3–4 annotated screenshots (seller digest, account-brain tab, sales-head dashboard, BOM builder) and a link to a 2–3 minute demo video that walks one opportunity from data signal to an assigned, tracked, closed order.

## Deliverable 5: a stepped-wedge pilot judged on margin, not revenue

**Evidence.** No published randomized field experiment exists for a B2B cross-sell or NBA tool with revenue effects. The closest analogues are:

- the B2B pricing experiment: +11% profit with sellers randomized ([Columbia](https://business.columbia.edu/sites/default/files-efs/citation_file_upload/Automating_the_B2B_Salesperson1_0.pdf))
- a telemarketing AI-assistant RCT: +15% productivity, up to 30% for novices ([arXiv review](https://arxiv.org/pdf/2509.15265))
- LinkedIn's +8% ([arXiv 2306.07464](https://ar5iv.labs.arxiv.org/html/2306.07464))

Usage-cohort comparisons like Microsoft's Copilot analysis (+9.4% revenue per seller for heavy users) are confounded by self-selection, and the article says so itself ([Microsoft Tech Community](https://techcommunity.microsoft.com/blog/microsoft365copilotblog/how-we-measured-the-business-impact-of-copilot-on-sales-at-microsoft/4402144)). Cross-selling profit is U-shaped: "low or mediocre" cross-selling can leave EBITDA below no cross-selling at all ([IJRM 2020](https://apps.unive.it/avvisi/download/326434/allegato_1/Cross-selling%20structure%20organization%20Hom%20IJRM_2020%20examole%20research%20gap%20survey%20design.pdf)). For CNL, with 2–2.5% enterprise margins, the pilot must track gross margin.

Stepped-wedge designs suit rollouts where everyone must eventually receive the tool. Power is fragile with few clusters ([PMC4687983](https://pmc.ncbi.nlm.nih.gov/articles/PMC4687983); [arXiv 2009.05171](https://arxiv.org/pdf/2009.05171)). CUPED uses pre-period data on the same units to cut variance ([Datadog/Deng et al.](https://docs.datadoghq.com/experiments/statistics/cuped/)).

**Three limits the deck should state up front.**

1. **Six months is shorter than a solution sale.** Data-center work needs pre-qualification and POCs, and large surveillance projects run long. Most solution revenue started in the pilot will not close inside it. The pilot therefore judges solution progress on leading indicators (registered projects, completeness gain, solution quotes issued) and reports closed solution revenue as a 12-month follow-up.
2. **Statistical power is the hardest constraint, and the earlier "5–15% MDE" was optimistic.** CNL has 202 permanent employees in total, so perhaps a few dozen sellers per arm. An illustrative calculation: if 20% of in-scope accounts buy a new category in a 3-month window, detecting a 15% relative lift (20% → 23%) needs roughly 2,900 accounts per arm at 80% power and 5% significance, before any clustering penalty. Seller-owned key accounts will not reach that. The fix:
   - **Two separate experiments.** (a) *Long-tail partners* are randomized individually or by district: thousands of partners with no assigned seller, so the partner nudges and BOM-builder invitations can be tested with real power. (b) *Seller-owned accounts* are randomized by seller team, stratified by branch, with CUPED on 12–24 months of history, and read as a decision aid, not a publishable effect.
   - **Pre-register a realistic MDE per experiment** after estimating baselines and intra-cluster correlation in month 0. For seller-owned accounts that may be 25–30% relative, which is why the scale decision also uses Bayesian probability-of-benefit and margin guardrails rather than a single significance test.
3. **Seasonality.** Diwali demand and the March year-end push distort sales. Randomized arms share the same calendar, which protects the comparison, but the pilot should avoid starting or reading out in those windows, and difference-in-differences must compare the same months.

**Team proposal: the 6-month plan.**

| Month | Activity | Gate |
|---|---|---|
| 0 (pre) | Data unification on 2–3 divisions; estimate ICC and baselines from 12–24 months of history; contract and legal check of OEM data clauses | ER precision ≥ target; ≥80% of lines mapped to a category |
| 1 | Shadow mode: score but do not show; calibrate precision@k against actual purchases | Backtest beats popularity baseline |
| 2–3 | Two randomized experiments: (a) long-tail partners randomized individually or by district for partner nudges and BOM-builder invitations; (b) seller teams randomized (stratified by branch, division, prior revenue, tenure) with their accounts following their arm | Weekly active use of treated sellers ≥50%; partner opt-in rate tracked |
| 4–5 | Stepped-wedge: roll remaining clusters in waves | Pre-registered month-5 readout |
| 6 | Decision: scale, iterate, or stop | Criteria below |

**Team proposal: metrics.**

- **Primary endpoint (binary, pre-registered):** percentage of in-scope accounts with an **invoiced, paid-or-within-terms order line in a category they had not bought in the prior 12 months, above a minimum value (e.g., ₹25,000) and at non-negative gross margin**. The value floor stops token orders being used to hit the metric, and the category list is frozen before the pilot starts. Version 1 also counted "qualified solution opportunities", but sellers can log those freely, so they are now a secondary metric only.
- **Leading indicators:** registered projects via the BOM builder; partner opt-ins; solution quotes issued; acceptance rate.
- **Cross-sell:** categories per account; attach rate.
- **Solution:** template completeness gain; number of multi-component orders; gross profit per solution deal.
- **Recurring:** filter and AMC renewals booked; recurring share of account gross profit (NRR is indicative only in 6 months).
- **Guardrails:** total account revenue and gross margin (cannibalisation check); gross profit per working-capital day; dismissal rate.
- **Adoption:** view, accept and SLA-met rates.

Expect true effects in the **5–15% relative** range spanned by randomized analogues; the long-tail experiment is powered to detect that range, the seller-owned experiment probably is not (see the power note above). Treat vendor claims of 20–40% (BCG, McKinsey CustomerOne) as unplanned upside ([BCG](https://www.bcg.com/en-br/beyond-consulting/bcg-gamma/ai-powered-customer-management); [McKinsey](https://www.mckinsey.com/capabilities/growth-marketing-and-sales/solutions/customerone/sales-growth-pricing)).

**Team proposal: attribution.** Stamp every opportunity with its recommendation ID. Count a recommended-category order line within N days of acceptance as "influenced". Report influenced revenue separately from **incremental** revenue, which only the arm comparison (with DiD as a backup) estimates. Log control sellers' access to block contamination. Watch managers who coach both arms.

**Team proposal: scale and stop criteria.**

- **Scale** if the primary endpoint lifts at least 10% relative with a confidence interval excluding zero, gross margin is not worse, and weekly active use is at least 50–60%. The usage threshold mirrors Microsoft's "high usage" bar.
- **Iterate** if adoption is healthy but there is no lift.
- **Stop or rework** if weekly use stays below about 30% after month 2, or data-quality KPIs miss target.

**Risks and mitigations.**

| Risk | Mitigation |
|---|---|
| Algorithm aversion | Reasons on every opportunity, champion sellers, manager reviews |
| Alert fatigue | Cap at 3–5 per week; digest format |
| Channel conflict | Incumbency rules and double credit |
| Gaming | Primary endpoint counts only invoiced new-category orders above a value floor at non-negative margin |
| Thin margin on enterprise volume | ROCE-weighted ranking |
| Bad debt from selling more to slow payers | Credit-health guardrail suppresses or flags overdue accounts |
| Partners see CNL as a competitor | Partner-first rules, registered-project protection, referral share on CNL-delivered services |
| Partners ignore the BOM builder | Make it save design time and unlock project pricing; track registrations as a leading indicator |
| Double incentive erodes margin | Lower overlay rate, paid only on solution and annuity lines |
| Annuity products not yet in catalogue | Sign 1–2 software/cloud partners for surveillance before the pilot; AMCs delivered by partner SIs |
| Model reinforces existing habits | 10% exploration share |
| Honeywell licence renewal due March 2027 | Templates not tied to a single principal; Zicom and Kaspersky annuities do not depend on Honeywell |
| DPDP obligations starting May 2027 mid-rollout | See next section |
| Zicom's direct sales clash with SI partners | Partner-channel rule: new sites in partner projects go through the partner with a recurring share |
| Renewals taken from the original reseller | Reseller-of-record rule with grace window |
| Pilot too small to detect realistic lifts | Separate, well-powered long-tail experiment; Bayesian decision rule for seller-owned accounts |
| Synthetic-data results dismissed as circular | Blind planting plus a real public wholesale dataset |

## Access control and data security

The account brain joins data that divisions and principals keep apart, so it must not become a leak.

- **Role-based access:** sellers see their own accounts and opportunities; Solution Leads see accounts in their template; sales heads see their branch or division; only the central team sees everything.
- **OEM-confidential fields** (special bid prices, rebates, sell-out data) are visible only to the division that holds that principal, and are never shown beside a competing principal's terms (also a competition-law guard, below).
- **Partners** see only their own registered projects and renewals in the BOM builder and WhatsApp messages, never another partner's data.
- **Audit log** of every view and export, kept at least a year, which also meets the DPDP security baseline.

## Roadmap beyond the pilot

| Phase | Timing | What happens |
|---|---|---|
| 0. Prototype | Hackathon | Synthetic and public data; seller digest, sales-head view, BOM builder, demo video |
| 1. Pilot | 6 months | Indian accounts, enterprise/SI divisions; two experiments; scale/stop decision |
| 2. Scale | Months 7–18 | All Indian branches; Dynamics CRM integration live; uplift model trained on pilot treatment logs; Zicom monitoring and Kaspersky renewals fully in the renewal engine if the acquisition closes |
| 3. Extend | Months 18–36 | Hong Kong and export accounts; Infinova own-brand surveillance in templates if that deal closes; partner portal features (order status, credit visibility) only where they support solution selling |

## Business case: what it could earn and what it costs

CNL does not disclose the numbers needed for a precise case, so this is an **illustrative model with every assumption stated**. The deck should present it as a template CNL can refill with its own data in a day. All figures below are team assumptions except where marked.

**Assumptions.**

| Input | Value | Basis |
|---|---|---|
| In-scope revenue (enterprise SI channel, surveillance, cabling, IT/gaming; excludes retail gadgets) | ₹500 Cr a year | Team assumption; FY26 Market Entry revenue was ₹2,318.92 Cr (evidence), most of it enterprise volume |
| Gross margin on incremental cross-sell and solution revenue | 8% | Between channel 6–7% (evidence) and Brand Business lines; mix-dependent |
| AMC / subscription contract value | ₹40,000 a year average | Team assumption |
| Margin on CNL's share of AMC/subscription (wholesale or CNL-direct) | 20% | Team assumption |
| Net working-capital days on incremental revenue | 55 | CFO's stated normal range of 52–55 days (second research pass, Q2 FY27 call) |
| Cost of funds | ~10% | FY26 finance cost ₹20.66 Cr on average borrowings of roughly ₹200 Cr (team calculation from annual report figures) |
| Project pricing support given to partners via the BOM builder | Included in the 8% margin | Team assumption; a deeper discount lowers the margin line |

**Scenarios (annual, at steady state).**

| | Conservative | Base | Upside |
|---|---|---|---|
| Revenue lift on in-scope base | 2% → ₹10 Cr | 5% → ₹25 Cr | 10% → ₹50 Cr |
| Gross profit from that lift (8%) | ₹0.8 Cr | ₹2.0 Cr | ₹4.0 Cr |
| New annuity contracts | 300 | 800 | 1,500 |
| Annuity gross profit | ₹0.24 Cr | ₹0.64 Cr | ₹1.2 Cr |
| **Total added gross profit** | **~₹1.0 Cr** | **~₹2.6 Cr** | **~₹5.2 Cr** |
| Less: carrying cost of extra working capital (55 net WC days at ~10% cost of funds) | –₹0.15 Cr | –₹0.38 Cr | –₹0.75 Cr |
| **Added gross profit after funding cost** | **~₹0.85 Cr** | **~₹2.2 Cr** | **~₹4.45 Cr** |

The 2–10% revenue range is deliberately below vendor claims (20–40%) and in line with the randomized analogues (+8% LinkedIn, +11% profit in the B2B pricing experiment).

**Costs (team estimates).**

| Item | Estimate |
|---|---|
| One-time build (data unification, models, apps, BOM builder) | ₹40–60 lakh |
| Data team or vendor, 2–3 people | ~₹60 lakh a year |
| Cloud, tools, LLM calls | ₹15–25 lakh a year |
| WhatsApp Business messaging fees | Small at this volume (per-message rates to be confirmed with a BSP) |
| Overlay incentive on solution lines | Budget from the solution margin itself; at, say, 0.5% of solution revenue, the base case's ₹25 Cr would cost ~₹0.1 Cr (illustrative) |

**Reading it.** Extra revenue is not free for a distributor: it ties up receivables, and CNL's borrowings rose to ₹324 Cr in FY26, so the case is shown after funding cost. At roughly ₹0.8–1 Cr a year to run, the conservative case roughly breaks even, the base case returns roughly 2.7× running cost (₹2.2 Cr against about ₹0.8 Cr), and payback on the build falls within the first year in the base case. Against FY26 PAT of ₹70.29 Cr (evidence), the base case adds a few percent to profit, before counting two benefits that are hard to price: working capital released by ROCE-weighted ranking and the credit guardrail, and ageing stock cleared through the stock boost. The pilot exists to replace these assumptions with measured numbers before CNL commits to scale.

## Regulatory fit is mostly design hygiene, with one live date

**DPDP Act and Rules.**

- **Timeline.** The DPDP Rules were notified on 13 Nov 2025. Substantive obligations (notice, consent, security, breach, rights) start about **13 May 2027**. A January 2026 MeitY proposal to shorten this to 12 months had not been notified as of late Nov 2026 ([AZB](https://www.azbpartners.com/bank/update-indias-digital-personal-data-protection-framework-comes-into-effect/); [The Privacy Labs](https://theprivacylabs.com/blogs/dpdp-13-november-2026-what-starts)). A pilot starting in early 2027 would cross that date.
- **Lawful basis.** The Act has no contract or legitimate-interest ground, so a B2B contract does not by itself cover a counterparty's employee contact data ([ELP](https://elplaw.in/wp-content/uploads/2026/03/Your-contract-is-not-a-consent-form-DPDP-Act-and-the-deliberate-rejection-of-contractual-necessity.pdf)).
- **Security baseline.** The Rules list encryption or masking, access control, one-year logs and processor clauses ([AZB](https://www.azbpartners.com/bank/update-indias-digital-personal-data-protection-framework-comes-into-effect/)).
- **Penalties.** Up to ₹250 Cr is a per-obligation ceiling for security failures, not a general exposure figure ([Konfirmity](https://www.konfirmity.com/blog/dpdp-penalties)).
- **What counts as personal data.** Company-level invoice data is not personal data. Named contacts are. So are proprietorship resellers, where the business is the individual. This is the team's reading; no official guidance on B2B contact data was found.

**Team proposal for DPDP:** train and score on party-level features; keep contacts in a separate CRM table shown only at the point of action; pseudonymise proprietor identities; send only de-identified, company-level features to any offshore LLM; and build to the Rule 6 controls now.

**MeitY AI Governance Guidelines (5 Nov 2025).** These are non-binding and principles-based. They recommend explainability, bias checks, human-in-the-loop at critical points, and grievance redressal ([PIB](https://pib.gov.in/PressReleasePage.aspx?PRID=2186639); [Khaitan ERGO](https://www.khaitanco.com/sites/default/files/2025-11/ERGO%20-%20India%20AI%20Governance%20Guidelines%20-%2011%20November%202025.pdf)). The design maps onto the "sutras" directly:

- **Understandable by Design:** reason codes.
- **Accountability:** the seller decides; overrides are logged.
- **Fairness:** monitor that small and regional resellers are not systematically under-served.
- **Grievance:** an in-tool "flag bad recommendation" button.

Keep credit-limit decisions out of scope. They raise the risk level.

**TRAI.** TCCCPR headers and DLT rules govern commercial communication to customers ([TRAI PR 11/2025](https://cms.trai.gov.in/sites/default/files/2025-02/PR_No.11of2025.pdf)). Nudges to CNL's own employees fall outside that. WhatsApp outreach to customers would need opt-in and approved templates ([Meta docs](https://developers.facebook.com/documentation/business-messaging/whatsapp/getting-opt-in)). **Keep seller nudges internal.** The long-tail partner messages proposed in this version go only to partners who opt in (for example when they register on the BOM builder), use approved utility templates tied to their own registered projects, and carry no unsolicited promotion. Proprietorship partners' contact details are personal data under DPDP, so consent capture and notice belong in the BOM builder sign-up from day one.

**Competition law.** The 2023 hub-and-spoke proviso to s.3(3) can reach a distributor acting as a hub ([SCC Online](https://www.scconline.com/blog/post/2023/10/05/navigating-hub-and-spoke-cartel-in-india-an-analytical-overview-of-new-provision/)). **Team proposal:**

- Tag OEM-confidential fields (special bid prices, rebates, sell-out data).
- Never show one principal's pricing beside a competitor's.
- Keep cross-OEM bundle scoring to CNL-owned data unless the OEM agreement allows otherwise.
- Never make bundles conditional, to avoid tie-in concerns under s.3(4).

**External data.** CNL's own e-invoice and GSTR-1 data are its own records. GST through Account Aggregator and credit-bureau data are consent-gated lending channels and should not be used for sales targeting ([RBI](https://rbi.org.in/Scripts/BS_NBFCNotificationView.aspx?Id=12412)). GeM and CPPP tender feeds are legitimate demand signals for government-facing SIs, within portal terms ([PIB](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/aug/doc202688948401.pdf)).

## Suggested deck outline mapping evidence to each deliverable

| # | Slide | Content | Evidence anchor (cited) vs team proposal |
|---|---|---|---|
| 1 | The 33% vs 3.8% problem | FY26 segment economics; enterprise 2–2.5% gross margin; 60–65 credit days; Q2 FY27 gross margin up to 11.34% as mix shifts, which is the account brain's thesis | Evidence: FY26 results, Q2 FY26 call, Q2 FY27 IP |
| 2 | CNL already said this | "Foot in the door"; surveillance + cabling + data center via SIs; filters annuity; ₹6,000 Cr by FY29 at 60/40; "market insights, channel automation, after-sales integration"; Zicom for recurring revenue and cross-selling; government SI orders | Evidence: Q2 FY26 and Q4 FY26 calls, Q2 FY27 IP, Zicom release, FY26 annual report |
| 3 | Why solutions pay in distribution | Ingram cloud <1% of revenue, ~20% of gross profit; Redington cloud +41% | Evidence: Investing.com, IT VARnews |
| 4 | Partner-first, CNL as orchestrator | When CNL sells direct vs through partners; referral share; scope (key accounts vs long tail, enterprise/SI divisions only) | Team proposal |
| 5 | Account brain overview | Three engines → guardrails → routing → seller, sales-head and partner views → pilot | Team proposal |
| 6 | D1: One account, every division | PAN → GSTIN → site → source accounts; Splink fallback; taxonomy; LLM-assisted SKU tagging | Evidence: GSTIN structure, Saraei +23%; design = proposal |
| 6a | D1: Seeing the end customer | The visibility gap; partner BOM builder as project registration | Team proposal (innovation slide) |
| 7 | D1: Data quality and wallet | DQ KPIs; peer-quantile whitespace | Evidence: IBM MAP; KPIs = proposal |
| 8 | D2: Three engines on CNL's real catalogue | Surveillance template, data-center template, CyberPowerPC build; annuity catalogue to add; filter/AMC/licence triggers | Evidence: verified brands, IDC refresh; templates and catalogue = proposal |
| 9 | D2: Why this technique stack, and its guardrails | Templates + rules + GBM/SHAP + triggers; LLM for wording only; credit, stock, OEM scheme and brand rules; 10% exploration | Evidence: Saraei 2.7×, Cisco/LinkedIn GBM, Dacrema; guardrails = proposal |
| 10 | D2: Measured accuracy | Temporal backtest, P@k/NDCG/AUC/calibration, ablation, planted-pattern recovery | Protocol = proposal; numbers from prototype run |
| 11 | D2: Every opportunity has a reason | Sample cards with reason codes and SHAP drivers | Evidence: LinkedIn +8%, CBS trust study |
| 12 | D3: Routing and ownership | Single owner + Solution Lead (reduced overlay rate); registered-project protection; SLA ladder | Evidence: Alexander Group, Dell terms, JAMS 37%; ladder = proposal |
| 13 | D4: Seller and partner experience | WhatsApp digest with Accept/Reject; account-brain view; BOM builder screens | Evidence: WhatsApp India reach, Gartner overload; screens from prototype |
| 14 | D4: Sales head dashboard | Pipeline, SLA breaches, attach and recurring share, adoption | Team proposal |
| 15 | D4: Scales without sales headcount | Who runs it (roles table); "Redington already has this" answer; build vs buy; Ckart difference; access control; demo video link | Evidence: 202 employees (annual report), Ckart sale |
| 16 | Business case | Assumptions, three scenarios after working-capital cost, costs, payback | Team assumptions, clearly labelled |
| 16a | Roadmap | Prototype → pilot → scale → extend; links to Zicom, Infinova and the Dynamics CRM roll-out | Team proposal |
| 17 | D5: Pilot design | Shadow → seller-randomized trial → stepped-wedge; limits (cycle length, clusters, seasonality) | Evidence: Karlinsky-Shichor 11%, stepped-wedge power |
| 18 | D5: Metrics, attribution, scale/stop and risks | Invoiced new-category endpoint; margin guardrail; influenced vs incremental; thresholds; risk register | Evidence: IJRM U-shape, Microsoft cohort caveat |
| 19 | Regulatory fit (one slide) | DPDP May 2027 and consent in BOM builder sign-up; MeitY sutras; TRAI; hub-and-spoke guardrails | Evidence: AZB, Khaitan, TRAI, SCC |
| 20 | Assumptions and unknowns | Synthetic data assumptions; unverified brands; annuity products to sign; data CNL must supply | Honesty slide |

If the submission has a slide limit, merge 6/6a/7, 10/11 and 13/14 first, and keep the business case, the partner-first stance and the BOM builder slides intact.

## Conclusion

The winning move is to present the account brain as **CNL's existing strategy, made operational and measurable**, and as the route by which CNL becomes a solutions company without turning on its own partners. It is not a generic AI recommender.

Four additions in this revision close the holes a CNL judge would find first. The **partner BOM builder** gives CNL sight of end-customer projects, which the completeness and renewal engines cannot work without. The **partner-first stance** answers how CNL becomes an SI without driving SIs to competitors. The **annuity catalogue** gives the recurring-revenue engine something to sell beyond Honeywell filters. And the **business case** puts rupees and costs on the table. The **guardrails** (credit, stock, OEM schemes, competing brands) show the team understands how a distributor actually makes and loses money.

Beyond those, three choices set the submission apart. First, rank by gross profit per working-capital day rather than propensity alone, so the model speaks management's ROCE language and avoids pushing thin-margin enterprise volume. Second, make the surveillance solution template the flagship of Engine 2. It is the one bundle CNL's leadership has publicly named, it sells through the SIs CNL already serves, and it carries a natural AMC annuity. Third, build the pilot around a binary endpoint (an invoiced new-category order, which sellers cannot inflate) with a margin guardrail. That addresses the U-shaped cross-sell risk and the honest fact that 6 months cannot prove a revenue lift on a few hundred accounts.

Judges will probe the gaps the evidence cannot close. There is no public RCT of B2B cross-sell AI. CNL discloses no services revenue line, and one customer still makes up about 25% of revenue. The Honeywell licence comes up for renewal in March 2027, and the Zicom and Infinova acquisitions are still proposed. The annuity products and partner adoption of the BOM builder are unproven. And the team has only synthetic data. Naming these gaps on an assumptions slide, and showing that the pipeline recovers planted patterns and beats a popularity baseline on a temporal backtest, turns a weakness into evidence of rigour. Claiming unverified brands or vendor-grade uplift numbers would undo that credibility in one question.
