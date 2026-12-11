// GapSense panel deck generator (Team Aurelius, CNL x E-Cell IIT Bombay, PS1).
// Run: NODE_PATH=./node_modules node build_deck.js
// ALL slide text lives in SLIDES below. Numbers come only from facts.md, except lines marked
//   // CHECK company fact  -> CNL company facts taken from current_deck_text.md (fact-check pending)
//   // CHECK design detail -> team design figures from current_deck_text.md that are NOT in facts.md
// Labels: REAL (UCI data), SYNTHETIC (prototype world), ASSUMPTION (business case inputs).

const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require("/Users/jitheendermanapuram/Library/Application Support/Claude/local-agent-mode-sessions/skills-plugin/4cfe4ca7-8b81-4ffa-aac7-3f09bacc4117/a27c806c-c24d-4ce6-b004-b65617f1419f/skills/pptx/scripts/apply_theme.js");

const OUT = path.join(__dirname, "..", "GapSense_Backup_Detailed_Aurelius.pptx");
const IMG = (f) => path.join(__dirname, "img", f);

// =====================================================================================
// SLIDE TEXT (edit here)
// =====================================================================================
const FOOTER = "Team Aurelius · GapSense · Problem Statement 1";
const SCREEN_LABEL = "Prototype screen · synthetic data";
const TRACKER = ["1 Model the data", "2 Detect", "3 Capture & route", "4 Prototype", "5 Prove it works"];

const SLIDES = {
  s1: {
    kicker: "E-Cell IIT Bombay × Creative Newtech Ltd (CNL) · Problem Statement 1",
    title: "GapSense",
    oneLiner: "More revenue per customer through solutions and renewals, without adding salespeople",
    stat: "+105%",
    statLabel: "more correct suggestions than a best-sellers list on public UK sales data (offline backtest)",
    statBadge: "REAL · offline backtest",
    team: "Team Aurelius",
    members: "Team lead: Jitheender Manapuram  ·  Aditya Pallanti  ·  Chharan Emandi  ·  Kushal Emandi",
    notes:
      "Good morning. We are Team Aurelius and this is GapSense. In one line: it helps CNL earn more from the customers it already has, by selling complete solutions and renewals, without adding salespeople. " +
      "Everything you will see runs today as a working prototype. One number to hold on to: on public UK sales data, in an offline backtest, GapSense made 105% more correct suggestions than a best-sellers list. That is an offline test, and we will be clear about what it does and does not prove. " +
      "We will walk through the five points the problem statement asks for, in order, and then take your questions.",
  },
  s2: {
    title: "CNL earns far more on brands than on boxes, and a small team serves 10,000+ partners",
    chartTitle: "FY26 segment result as % of segment revenue",
    chartLabels: ["Brand Business", "Market Entry"],
    chartValues: [33.2, 3.8], // company fact confirmed (FY26 audited results)
    stats: [
      { n: "202", l: "permanent employees, 31 Mar 2026" }, // confirmed only with FY26 annual report (31 Mar 2026) named as source
      { n: "10,000+", l: "channel partners" }, // company fact confirmed (Q1 FY26 investor presentation)
      { n: "5,000+", l: "products" }, // company fact confirmed (Q1 FY26 investor presentation)
    ],
    askHead: "What Problem Statement 1 asks",
    askQuote: "“Beyond Distribution: Growing wallet share and solution selling across the customer network.”",
    askBody: "Design a mechanism that increases revenue per B2B customer and moves CNL toward integrated solutions.",
    source: "Source: CNL FY26 annual report (audited segment results, before ₹111.15 Cr unallocable cost and ₹20.66 Cr finance cost, so not EBITDA; permanent employees as at 31 Mar 2026); Q1 FY26 investor presentation (partners, products).", // company facts confirmed
    notes:
      "Here is the opportunity. In FY26, CNL's Brand Business earned a 33.2% segment result on its revenue; Market Entry, which is mostly single boxes, earned 3.8%. That is a segment result before shared costs, not EBITDA. " +
      "At the same time, according to the FY26 annual report, 202 permanent employees as at 31 March 2026 serve more than 10,000 channel partners and more than 5,000 products. Nobody can hand-cover that. " +
      "So the problem statement asks for a mechanism that raises revenue per B2B customer and moves CNL toward integrated solutions. Our answer has to work account by account, at that scale, with the team CNL already has.",
  },
  s3: {
    title: "GapSense in one picture: five steps that answer the five asks",
    steps: [
      { n: "Join", d: "One account per company across divisions, from GSTIN and PAN", ps: "1 Model the data" },
      { n: "Spot", d: "Three engines: cross-sell, solution gaps, renewals", ps: "2 Detect" },
      { n: "Rank", d: "Profit per day of cash tied up, after safety checks", ps: "3 Capture & route" },
      { n: "Route", d: "One owner, a reason and a deadline; escalates if ignored", ps: "3 Capture & route" },
      { n: "Prove", d: "Randomised holdout: 20% of accounts never see cards", ps: "5 Prove it works" },
    ],
    proto: "4 Working prototype: all five steps run end to end today on a synthetic CNL world of 3,000 accounts (2,547 partners + 453 enterprises)",
    screens: ["Seller: ranked list + WhatsApp digest preview", "Sales head: pipeline dashboard", "Partner: design a site", "Finance: data steward queue"],
    notes:
      "This is the whole system on one slide. Join builds one account per company across divisions. Spot runs three engines that find cross-sell, missing solution parts and renewals. Rank puts the most profitable use of CNL's cash first, after safety checks. Route gives each card one owner, a reason and a deadline. Prove keeps a random 20% of accounts as a holdout so lift can be measured honestly. " +
      "Each step maps to one of the problem statement's five points, shown in the chips. And point four, the working prototype, covers all of it: every step runs end to end today on a synthetic CNL world of 3,000 accounts, with screens for the seller, the sales head, the partner and finance.",
  },
  s4: {
    title: "Division records join into one account per company, using GSTIN and PAN",
    rules: [
      { b: "Same GSTIN", t: " = same registration" },
      { b: "GSTIN characters 3–12 are the PAN:", t: " same PAN = same company" },
      { b: "No usable tax ID:", t: " probabilistic match (Fellegi–Sunter); uncertain pairs go to a data steward" },
    ],
    chartTitle: "6,754 division customer records",
    chartLabels: ["By GSTIN", "By PAN", "Probabilistic", "Unlinked"],
    chartValues: [5733, 728, 187, 106],
    stat1: "116 pairs waiting for the data steward",
    stat2: "99.5% of invoice value linked to an account",
    dpdp: "Internal account IDs are opaque: a proprietor's PAN is personal data under DPDP.",
    notes:
      "Point one, model the data. Each division keeps its own customer record, so nobody sees the whole customer. GapSense joins them using tax IDs. Characters 3 to 12 of a GSTIN are the PAN, so the same GSTIN means the same registration and the same PAN means the same company. Records without a usable tax ID are matched probabilistically, and uncertain pairs go to a human data steward. " +
      "In our synthetic CNL world, 6,754 division records join automatically: 5,733 by GSTIN, 728 by PAN, 187 by probabilistic match, with 106 left unlinked and 116 pairs waiting for the steward. 99.5% of invoice value lands on an account. " +
      "On screen is Sai Secure Systems: two records joined automatically, and one with a mistyped GSTIN waiting for the steward.",
  },
  s5: {
    title: "Three engines spot what each account is still missing",
    engines: [
      { h: "Cross-sell", t: "The next category an account is likely to buy (EASE / item-kNN, tuned on a validation window)" },
      { h: "Solution gaps", t: "Which components of a solution template a site is missing; the bill of materials is sized from site facts: cameras, floors, recording days" },
      { h: "Renewals", t: "Licences and AMCs due; the reseller of record goes first, CNL's desk after 15 days' grace" },
    ],
    exHead: "Example: Andheri office",
    exFacts: "Sai Secure Systems, Mumbai partner · 40 cameras · 3 floors · 30-day recording",
    owned: "6 of 9",
    ownedLabel: "surveillance components owned",
    missing: ["Cabling", "AMC", "Monitoring"],
    cardHead: "Card raised: “Honeywell cabling + AMC”",
    cardBody: "Value ₹1,88,200 · est. gross profit ₹40,460 · 2nd in seller s.rao's list for the day, out of 549 open cards",
    notes:
      "Point two, detect the opportunity. Three engines run on every account. The cross-sell engine predicts the next category an account is likely to buy. The solution-gap engine compares each site with a solution template; the surveillance template has nine components, and the bill of materials is sized from site facts like cameras, floors and recording days. The renewals engine finds licences and AMCs falling due, and offers them to the reseller of record first, with CNL's desk stepping in only after 15 days' grace. " +
      "Example: Sai Secure Systems' Andheri office has 40 cameras on 3 floors with 30-day recording. It owns 6 of the 9 components; cabling, AMC and monitoring are missing. GapSense raises a Honeywell cabling plus AMC card worth ₹1,88,200, with about ₹40,460 of gross profit, and it is second in the seller's list for the day.",
  },
  s6: {
    title: "On public UK sales data, GapSense doubles correct suggestions versus best-sellers",
    badge: "REAL · offline backtest",
    c1Title: "Customers with at least one correct suggestion (of 10), among the 2,253 who bought a new item",
    c1Values: [29.8, 46.6],
    c2Title: "Share of suggestions that were bought (precision@10)",
    c2Values: [4.21, 8.62],
    labels: ["Best-sellers list", "GapSense (EASE)"],
    big: "+105%",
    bigLabel: "more correct suggestions (95% range +91% to +121%)",
    points: [
      "EASE (+105%) is the method the backtest selected; item-kNN, which GapSense runs on CNL-shaped, category-level data, gives +72% (95% range +58% to +89%)",
      "A 0.25 value weight keeps 98% of the hits (45.8% vs 46.6%) at almost the same captured sales (£54,034 vs £53,635)",
      "Ranking purely by cash cuts precision from 8.62% to 6.29% (−27%), so we don't",
    ],
    honest: "Offline propensity on UK wholesale data, not uplift. CNL uplift comes from the pilot's holdout.",
    source: "Source: UCI Online Retail II (CC BY 4.0, DOI 10.24432/C5CG6D): 10,67,371 raw lines → 7,75,543 clean; tuned on Jun–Aug 2011 only, tested 1 Sep–9 Dec 2011; 2,253 customers with new purchases; 4,616 items; 10 never-bought items per customer; paired bootstrap, 2,000 resamples, seed 42.",
    notes:
      "Still point two: is the detection accurate? We tested the cross-sell engine on real public data, the UCI Online Retail II set. We tuned only on June to August 2011 and tested on September to December, recommending 10 items each customer had never bought. " +
      "Among the 2,253 customers who bought a new item, a best-sellers list got at least one right for 29.8%; GapSense for 46.6%. Of all suggestions, 4.21% were bought against 8.62%: 105% more, with a 95% range of 91 to 121%. " +
      "EASE is the method this backtest selected; item-kNN, which GapSense runs on CNL-shaped, category-level data, gives 72% more. Two trade-offs we checked: a small value weight keeps 98% of the hits at almost the same captured sales; ranking purely by cash cuts precision by 27%, so we don't. " +
      "To be honest about it: this is propensity on UK wholesale data, not causal uplift for CNL. Uplift comes from the pilot's holdout.",
  },
  s7: {
    title: "In a blind test with sealed answers, GapSense found every planted pattern",
    badge: "SYNTHETIC",
    flow: [
      { h: "Plant", t: "4 buying patterns in the synthetic CNL world" },
      { h: "Seal", t: "Truth sealed with SHA-256 before any modelling" },
      { h: "Score", t: "Model, then compare with the sealed truth" },
    ],
    chartTitle: "Planted “camera buyers then Honeywell cabling” pattern found (78 target accounts)",
    labels: ["Best-sellers list", "Segment best-sellers", "GapSense"],
    values: [58, 88, 100],
    tiles: [
      { n: "+23%", l: "correct suggestions vs best-sellers (95% range +18% to +29%); precision@10 11.13% vs 9.02%" },
      { n: "65 of 65", l: "planted camera sites with 40+ cameras and no AMC flagged by the solution-gap engine" },
      { n: "100%", l: "of all four planted patterns found" },
    ],
    source: "Synthetic CNL world, seed 42: 3,000 accounts (2,547 partners + 453 enterprises), 420 SKUs, 600 projects, 1,61,615 invoice lines.",
    notes:
      "Real data can't show solution gaps, so we also ran a blind test on our synthetic CNL world. We planted four buying patterns and sealed the true answers with a SHA-256 hash before any modelling, so we could not tune towards them. " +
      "Results: 23% more correct suggestions than best-sellers, with a 95% range of 18 to 29%. The planted pattern of camera buyers going on to buy Honeywell cabling was found for 100% of its 78 target accounts, against 58% for a best-sellers list and 88% for segment best-sellers, and all four planted patterns were found. And all 65 planted camera sites with 40 or more cameras and no AMC were flagged by the solution-gap engine.",
  },
  s8: {
    title: "GapSense ranks by profit per day of cash tied up, after safety checks",
    formula: "Priority  =  probability × (gross profit − cost of the cash tied up) ÷ days the cash is tied up",
    formulaSub: "Gross profit includes OEM scheme income  ·  funding cost = value × credit days ÷ 365 × 9%",
    exHead: "Worked example at probability 1 (₹ per day)",
    exLabels: ["Cabling", "Box"],
    exValues: [909, 31],
    deals: [
      { h: "Cabling: ₹909 a day", t: "₹1 lakh Honeywell cabling, 28% margin, 30-day terms" },
      { h: "Box: ₹31 a day", t: "₹5 lakh enterprise box, 2% margin, 65-day terms" },
    ],
    checksHead: "Safety checks run first; held cards are logged with a reason code",
    checks: [
      { b: "Credit:", t: " over 30 days past due → “collect first”; added exposure capped at the unused limit" },
      { b: "Stock:", t: " no out-of-stock items without inbound" },
      { b: "Partner authorisation:", t: " brand and territory" },
      { b: "STQC:", t: " every new CCTV camera sale must be STQC-certified" },
      { b: "Competing brands:", t: " chosen by rule" },
      { b: "Discount floor", t: " per category" },
      { b: "Finance kill switch", t: " per account" },
    ],
    notes:
      "Point three, capture and route, starts with ranking. Most recommenders rank by who is most likely to buy. We rank by profit per day of cash tied up: probability, times gross profit minus the cost of the cash, divided by the days the cash is out. Gross profit includes OEM scheme income, and funding cost is value times credit days over 365, times 9%. " +
      "Worked example at probability 1: a one-lakh Honeywell cabling order at 28% margin on 30-day terms earns ₹909 a day. A five-lakh enterprise box at 2% margin on 65-day terms earns ₹31 a day. The smaller order goes first. " +
      "Before anything is ranked, safety checks run: credit, stock, partner authorisation, STQC-certified cameras, competing-brand rules, the discount floor, and a Finance kill switch per account. Anything held is logged with a reason code.",
  },
  s9: {
    title: "Every card gets one owner and a deadline; ignored cards escalate",
    ladderHead: "SLA ladder, business days",
    ladder: [
      { t: "T+0", d: "Created with reason and owner" },
      { t: "T+1", d: "Accept, or reject with a reason" },
      { t: "T+2", d: "First contact logged" },
      { t: "T+3", d: "Nudge, copied to branch head" },
      { t: "T+7", d: "Moved to Solution Lead or sales head" },
      { t: "T+30", d: "Stale: weekly pipeline review" },
    ],
    rules: [
      { b: "Overlaps:", t: " division clashes merge into one opportunity with credited contributors" },
      { b: "Partner first:", t: " registered partner projects go to that partner; 90 days' protection from registration" },
    ],
    screenNote: "Screen: clock advanced 7 business days, no action. 4,824 cards reach T+7; the Surveillance Solution Lead now holds 382 open cards and the sales head the rest.",
    notes:
      "Point three continued: routing. Every card has one owner, a reason and a deadline, on a ladder of business days. Accept or reject with a reason by T+1, first contact by T+2, a nudge copied to the branch head at T+3, and at T+7 the card moves to the Solution Lead, or to the branch sales head when there is none. At T+30 it is stale and comes up in the weekly pipeline review. " +
      "Where two divisions clash, they merge into one opportunity with credited contributors. Registered partner projects go to that partner first, with 90 days' protection from registration. " +
      "On screen is the sales head's dashboard after we advanced the clock seven business days with nobody acting: all 4,824 open cards reached T+7 and escalated: the Surveillance Solution Lead now holds 382 open cards, and every card with no Solution Lead goes to the branch sales head, so each escalation has a named person.",
  },
  s10: {
    title: "The seller sees a ranked list with the reason and one-tap actions",
    callouts: [
      { h: "Ranked by profit per day of cash", t: "The top card earns the most per day of cash tied up, not the biggest order" },
      { h: "Every card says “Why”", t: "Built from structured facts: what is due, reseller of record, profit and terms" },
      { h: "Accept / Not now / Need Solution Lead", t: "Accept, or reject with a reason by T+1; or call in the Solution Lead" },
    ],
    extra: [
      "The same list goes out as a WhatsApp digest (preview only in the prototype)",
      "Andheri's “Honeywell cabling + AMC” card is 2nd in seller s.rao's list for the day, out of 549 open cards",
    ],
    notes:
      "Point four, the working prototype. This is the salesperson's Today screen, with synthetic data. " +
      "One: the list is ranked by profit per day of cash tied up, so the top card is the best use of CNL's cash, not simply the largest order. " +
      "Two: every card says why, in plain words built from structured facts, here a Kaspersky renewal with its expiry date, reseller of record first, and the profit and terms. " +
      "Three: one tap to act. Accept, Not now with a reason, or Need Solution Lead to bring in a specialist. " +
      "The same top cards go out as a WhatsApp digest, shown here as a preview; nothing is sent from the prototype. Our Andheri card from earlier is second in this seller's list for the day, out of 549 open cards.",
  },
  s11: {
    tag: "Judging criteria: explainability · regulatory fit",
    title: "Every card explains itself, and the design fits India's rules",
    imgCaption: "the same card, reason in Hindi",
    left: [
      { h: "Reasons you can check", t: "Built from structured facts. An LLM may rephrase, but every number is checked against source, else the template text is sent." },
      { h: "English, Hindi, Telugu", t: "Hindi and Telugu reasons await native-speaker review; the cards say so." },
    ],
    right: [
      { h: "DPDP Act", t: "Internal account IDs are opaque (a proprietor's PAN is personal data); proprietors pseudonymised." },
      { h: "STQC CCTV rule", t: "Every new CCTV camera sale must be STQC-certified (internet-connected CCTV, from 1 Apr 2026)." },
      { h: "Audit log", t: "Append-only and hash-chained (built); one-year retention planned. Held cards logged with a reason code." },
      { h: "Security review", t: "Internal review against OWASP ASVS 5.0 Level 1: argon2id, server-side sessions, CSRF checks, object-level access." },
    ],
    notes:
      "Two judging criteria cut across the five points: explainability and regulatory fit. " +
      "Every card explains itself. The reason is built from structured facts; if a language model rephrases it, every number is checked against the source, and if any number fails, the template text is sent instead. Reasons are available in English, Hindi and Telugu, shown here in Hindi; the Hindi and Telugu text still awaits native-speaker review, and the cards say so. " +
      "On regulation: internal account IDs are opaque, because a proprietor's PAN is personal data under DPDP. Every new CCTV camera sale must be STQC-certified, and GapSense only offers certified cameras. Actions go to an append-only, hash-chained audit log; one-year retention is planned. And we reviewed the prototype ourselves against OWASP ASVS 5.0 Level 1; it is an internal review, not an external audit.",
  },
  s12: {
    title: "A 6-month randomised pilot proves the lift before CNL scales",
    // CHECK design detail: phase timing below comes from current deck slide 11, not facts.md
    gantt: [
      { t: "Data audit and baselines", s: 0, e: 1 },
      { t: "Silent test (score, don't show)", s: 1, e: 2 },
      { t: "Randomised experiments", s: 2, e: 4 },
      { t: "Gradual roll-out", s: 4, e: 6 },
      { t: "Scale / iterate / stop", s: 6, e: 6.6 },
    ],
    metricsHead: "Measured treated vs holdout",
    // CHECK design detail: solution / recurring metric definitions and the attribution line are team design (current deck slide 11), not in facts.md
    metrics: [
      { b: "Cross-sell:", t: " share of accounts buying a new category (primary)" },
      { b: "Solution:", t: " revenue on solution-gap cards" },
      { b: "Recurring:", t: " AMC, monitoring and licence contracts" },
      { b: "Attribution:", t: " incremental = treated minus holdout; influenced revenue reported separately" },
    ],
    chartTitle: "Accounts per group (50/50 split) to detect a rise in accounts buying a new category",
    chartLabels: ["20% → 21%", "20% → 22%", "20% → 23%"],
    chartValues: [25582, 6509, 2943],
    chartNote: "5% significance, 80% power",
    holdout: "With a 20% holdout (assigned by salted hash before any card is shown), detecting 20% → 23% needs ≈9,200 in-scope accounts: 1,840 held out, 7,358 treated",
    gatesHead: "Scale / stop gates",
    gates: "Scale if lift ≥15% with CI above zero, margin not worse and weekly active use ≥50–60%. Stop if use is below 30% after month 2.",
    notes:
      "Point five, prove it works. We propose a six-month randomised pilot: data audit and baselines first, then a silent month where GapSense scores but shows nothing, then randomised experiments, then a gradual roll-out. " +
      "A 20% holdout never sees cards, assigned by a salted hash before any card is shown, so the comparison is fair. We measure cross-sell, solution revenue and recurring contracts, treated versus holdout; the difference is the incremental revenue, and influenced revenue is reported separately. " +
      "To detect a rise from 20% to 23% of accounts buying a new category, at 5% significance and 80% power, a 50/50 split needs 2,943 accounts per group; with our 20% holdout that means about 9,200 in-scope accounts, 1,840 of them held out. Smaller effects need far more, as the chart shows. " +
      "And the gates are explicit: scale only if the lift is at least 15% with the confidence interval above zero, margin no worse and weekly active use of 50 to 60%; stop if use is below 30% after month 2.",
  },
  s13: {
    tag: "Business case",
    title: "Base case (assumptions) ≈ ₹1.15 Cr a year; committed cost ≈ ₹0.9 Cr if stopped at month 6",
    badge: "ASSUMPTIONS",
    chartTitle: "Annual profit after ₹0.8 Cr running cost (₹ Cr)",
    chartLabels: ["Worst case (2% lift)", "Conservative (2% lift)", "Base (5% lift)", "Upside (10% lift)"],
    chartValues: [-0.61, -0.04, 1.15, 3.02],
    worstHead: "Worst case means",
    worst: "2% lift, all of it box sales at 2.5% margin, only 100 annuity contracts",
    lossBig: "≈ ₹0.9 Cr",
    lossLabel: "committed cost if stopped at month 6, with no gain: build ₹0.5 Cr (midpoint) + 6 months' running cost ₹0.4 Cr",
    sens: "Base case excludes the one-time ₹40–60 lakh build; ₹0.64 Cr of it is the annuity line. With solution margin 7% / 13%: +₹0.93 / +₹1.38 Cr",
    inputs: "Inputs (A3): ₹500 Cr in-scope base; mix 50% channel, 30% solution, 20% enterprise; 55 working-capital days × 9%",
    notes:
      "The business case, and every input here is an assumption until CNL's data replaces it. After ₹0.8 crore a year of running cost, the base case of our assumptions, with a 5% lift, is about ₹1.15 crore a year, before the one-time build; the upside with 10% earns ₹3.02 crore. A conservative 2% lift is about breakeven. " +
      "The worst case assumes all the lift is low-margin box sales at 2.5% with only 100 annuity contracts; that loses ₹0.61 crore a year. " +
      "What matters for a decision is the commitment: if CNL stops at month six, the committed cost is about ₹0.9 crore, the build at its ₹0.5 crore midpoint plus six months' running cost, with no gain counted. Changing the solution margin to 7% or 13% moves the base case to ₹0.93 or ₹1.38 crore.",
  },
  s14: {
    tag: "CMD award: innovation and scalability",
    title: "It scales without adding salespeople, and each top risk has a stop gate",
    tiles: [
      { n: "≈ 4 s", l: "to run all engines on 3,000 accounts (world build ≈ 11 s)", badge: "SYNTHETIC" },
      // CHECK design detail: staffing from current deck slide 10, not in facts.md
      { n: "No added", l: "sales headcount: Solution Leads from existing product managers, data steward from finance" },
      // CHECK design detail: from current deck slides 12 and A8, not in facts.md
      { n: "Plug in", l: "new brands: templates name component categories; brands are chosen by rule once tagged" },
    ],
    riskHead: ["Top risk", "Early warning", "Stop gate or response"],
    // CHECK design detail: early warnings and responses from current deck A5 (only "use <30% after month 2" is in facts.md)
    risks: [
      ["Data quality", "<80% of revenue on a clean party ID at day 15", "Delay rather than pilot on bad data"],
      ["Seller adoption", "Use <30% after month 2", "Stop rule"],
      ["Partner uptake", "Flat project registrations", "Project pricing only via registration; desk captures projects by phone"],
      ["Credit shock", "Overdue share rising in the treated arm", "Credit check, exposure cap, Finance kill switch per account"],
      ["No measurable lift", "Month-5 readout", "Iterate or stop; committed cost ≈ ₹0.9 Cr if stopped at month 6"],
    ],
    notes:
      "Why it scales, for the CMD's award. The engines run on all 3,000 accounts of our synthetic world in about four seconds. There is no added sales headcount: Solution Leads come from existing product managers and the data steward from finance. New brands plug in, because templates name component categories and brands are chosen by rule. " +
      "We also know what could go wrong, and each top risk has an early warning and a stop gate: bad data delays the pilot, low seller use triggers the stop rule, credit stress hits the Finance kill switch, and if there is no measurable lift by the month-5 readout we iterate or stop, with a committed cost of about ₹0.9 crore.",
  },
  s15: {
    title: "To start the pilot, we need five data extracts",
    asks: ["24 months of invoice lines", "Customer and item masters", "Credit and stock snapshots", "Partner authorisation list", "Active partners by segment"],
    thanks: "Thank you. We'd welcome your questions.",
    recap: "Join → Spot → Rank → Route → Prove  ·  working prototype today  ·  randomised pilot; committed cost ≈ ₹0.9 Cr if stopped at month 6",
    team: "Team Aurelius  ·  Jitheender Manapuram  ·  Aditya Pallanti  ·  Chharan Emandi  ·  Kushal Emandi",
    notes:
      "To close: GapSense joins each customer's data, spots the gaps, ranks them by profit per day of cash, routes each to one owner, and tests its value with a fair, randomised pilot. It works today as a prototype. " +
      "To start the pilot we need five things from CNL: 24 months of invoice lines, the customer and item masters, credit and stock snapshots, the partner authorisation list, and active partners by segment. With those, we replace our synthetic world with CNL's own data and run the audit in month zero. " +
      "Thank you. We'd welcome your questions.",
  },
  a1: {
    title: "A1 · Data model: what each account carries",
    head: ["Table", "Contents", "Source"],
    rows: [
      ["party", "Legal entity, one per PAN, keyed on an internal ID (a proprietor's PAN is personal data); proprietorship flag; segment; owner", "ERP customer master, derived from GSTIN"],
      ["registration · site", "GSTIN per state · addresses and PIN codes", "ERP; GST e-invoice records"],
      ["source_account", "Every ERP/CRM record per division, linked to its party", "Division customer records"],
      ["product", "SKU → category → template component; recurring flag; margin band; STQC flag; CNL-owned vs OEM-confidential", "Item master, LLM-assisted tagging approved by product managers"],
      ["transaction_line", "Party, site, division, SKU, date, value, gross margin, credit days, paid date", "ERP sales invoices"],
      ["project · installed_base", "End customer, site size, install date, registering partner · supplied items, warranty/AMC end, camera certification", "Partner BOM builder"],
      ["subscription", "Licences, AMCs, monitoring; reseller of record; start and expiry", "ERP; BOM builder"],
      ["credit · inventory · oem_scheme", "Limit, utilisation, overdue days · stock, ageing, inbound · rebates, targets", "Finance, warehouse, principal agreements"],
      ["partner_authorisation", "Brands, territories and price list per partner", "Principal and partner agreements"],
      ["recommendation_log", "Every recommendation, reasons, owner, decision, SLA dates, linked order", "Written by GapSense"],
    ],
    notes: "Appendix A1, for questions on the data model. Each account is a legal entity, one per PAN, keyed on an opaque internal ID. Every division record links to it, and the account carries purchases, projects, installed base, subscriptions, credit, stock, schemes and partner authorisations. Every recommendation and decision is written to a log, which is what the pilot's measurement uses.",
  },
  a2: {
    title: "A2 · How each number was measured",
    cols: [
      {
        h: "Real data (UCI Online Retail II)", badge: "REAL",
        pts: ["CC BY 4.0, DOI 10.24432/C5CG6D", "10,67,371 raw lines → 7,75,543 clean", "Tuned on Jun–Aug 2011 only; tested 1 Sep–9 Dec 2011", "2,253 customers with new purchases; 4,616 items", "10 never-bought items recommended per customer", "Paired bootstrap, 2,000 resamples, seed 42"],
      },
      {
        h: "Synthetic CNL world", badge: "SYNTHETIC",
        pts: ["Seed 42, as of 8 Dec 2026", "3,000 accounts (2,547 partners + 453 enterprises; 754 proprietorships), 420 SKUs, 600 projects, 1,61,615 invoice lines", "Planted truth sealed with SHA-256 before any modelling", "Holdout: 600 of 3,000 accounts (20%) by salted hash, before any card is shown", "Exploration: ε-greedy, for 10% of accounts the lead card is drawn at random from their top 20"],
      },
      {
        h: "Known limits", badge: null,
        pts: ["CNL world is synthetic; no CNL internal data used", "UCI is UK retail; offline results are propensity, not uplift", "Hindi and Telugu reasons await native-speaker review", "Recorder certification under the CCTV rules is unconfirmed", "Recorder, storage, switch and UPS brands shown as “Generic (to validate)”", "Zicom and Infinova are proposed acquisitions; the monitoring card depends on Zicom"],
      },
    ],
    notes: "Appendix A2, how each number was measured. Real-data results come from UCI Online Retail II with a strict time split and a paired bootstrap. Synthetic results come from a seeded CNL world with the truth sealed before modelling. And the limits: no CNL internal data was used, offline results are propensity rather than uplift, and some translations, certifications and brands still need validation.",
  },
  a3: {
    title: "A3 · Business-case assumptions",
    badge: "ASSUMPTIONS",
    head: ["Input", "Value"],
    rows: [
      ["In-scope base", "₹500 Cr a year (FY26 Market Entry revenue ₹2,318.92 Cr)"], // company fact confirmed
      ["Incremental mix and gross margin", "50% channel (6.5%), 30% solution (10%), 20% enterprise (2.5%)"],
      ["Working capital", "55 days × 9% cost of funds"],
      ["Annuity contracts", "₹40,000 at 20% margin: 300 / 800 / 1,500 (conservative / base / upside); 100 in the worst case"],
      ["Running cost and build", "₹0.8 Cr a year; build ₹40–60 lakh"],
      ["Lift scenarios", "Worst case 2% (all box sales at 2.5% margin) · conservative 2% · base 5% · upside 10%"],
      ["Annual profit after running cost", "−₹0.61 Cr · −₹0.04 Cr (≈ breakeven) · +₹1.15 Cr (base case; excludes one-time build; annuity line ₹0.64 Cr) · +₹3.02 Cr"],
      ["Sensitivity", "Base with solution margin 7% / 13%: +₹0.93 / +₹1.38 Cr"],
      ["Committed cost if stopped at month 6", "≈ ₹0.9 Cr = build ₹0.5 Cr (midpoint) + 6 months' running cost ₹0.4 Cr, no gain counted"],
      ["Pilot sizing", "Per group at a 50/50 split: 2,943 (20% → 23%) · 6,509 (20% → 22%) · 25,582 (20% → 21%); 5% significance, 80% power. With a 20% holdout: ≈9,200 in-scope accounts (1,840 held out, 7,358 treated) for 20% → 23%"],
    ],
    notes: "Appendix A3, the business-case inputs. Every one of these is an assumption designed to be replaced with CNL's own data in month zero of the pilot. The in-scope base is ₹500 crore a year, with the incremental mix and margins shown, and annuity contracts at ₹40,000 each.",
  },
  a4: {
    title: "A4 · Sources",
    head: ["#", "Source", "#", "Source"],
    rows: [
      ["1", "CNL Annual Report 2025-26; CNL Investor Presentation Q1 FY26 (Aug 2025)", "11", "Karlinsky-Shichor & Netzer: Automating the B2B salesperson (field experiment)"],
      ["2", "CNL Investor Presentation Q2 H1 FY26-27", "12", "VALOR: B2B uplift modelling vs incumbent model (arXiv 2604.02472)"],
      ["3", "CNL Q4 FY26 earnings call (15 May 2026)", "13", "IBM Market Alignment Program: wallet estimation (Perlich et al.)"],
      ["4", "CNL Q2 FY26 investor call (12 Nov 2025)", "14", "UCI Machine Learning Repository: Online Retail II"],
      ["5", "CNL disclosures: Zicom SaaS (Nov 2026), Infinova (Jul 2026), BSNL BharatNet (Jun 2026)", "15", "Splink probabilistic record linkage (UK Ministry of Justice)"],
      ["6", "CRISIL rating rationale, Creative Newtech (6 Aug 2026)", "16", "Alexander Group; WorldatWork: overlay compensation"],
      ["7", "Saraei et al. 2025: hybrid recommender for an industrial distributor", "17", "Dell and Cisco deal-registration terms"],
      ["8", "Dacrema et al. 2019: recommender reproducibility", "18", "STQC CCTV rules: The News Minute, Business Today, Inc42"],
      ["9", "LinkedIn Account Prioritizer (arXiv 2306.07464)", "19", "Mordor Intelligence; MarketsandMarkets: India video surveillance and VSaaS"],
      ["10", "Microsoft Learn: Business Central Copilot sales line suggestions", "20", "DPDP Rules (AZB, ELP); MeitY AI guidelines (PIB, Khaitan); TRAI PR 11/2025; SCC Online"],
    ],
    source: "All links accessed December 2026. UCI Online Retail II: CC BY 4.0, DOI 10.24432/C5CG6D.",
    notes: "Appendix A4, our sources: CNL's own filings and calls, the CRISIL rating rationale, the research behind the recommender and the pilot design, and the regulatory sources for DPDP, MeitY, TRAI, competition law and the STQC CCTV rules.",
  },
};

// =====================================================================================
// THEME AND LAYOUTS
// =====================================================================================
const THEME = {
  name: "GapSense Aurelius",
  headFontFace: "Arial",
  bodyFontFace: "Arial",
  colors: {
    dk1: "1F2937", // slate text
    lt1: "FFFFFF",
    dk2: "1E293B", // dark slide background
    lt2: "F3F4F6", // grey panels
    accent1: "1D4ED8", // primary blue
    accent2: "15803D", // good green
    accent3: "B45309", // caution amber
    accent4: "4B5563", // muted text
    accent5: "93C5FD", // light blue (dark slides)
    accent6: "9CA3AF", // baseline grey bars
    hlink: "1D4ED8",
    folHlink: "6D28D9",
  },
};
const H = THEME.colors; // hex, only for chart options that need hex

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.author = "Team Aurelius";
pres.title = "GapSense: CNL x E-Cell IIT Bombay, Problem Statement 1";
const C = pres.SchemeColor;
const SH = pres.ShapeType;

pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: H.lt1 },
  margin: [0.5, 0.5, 0.6, 0.5],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.68, w: 12.33, h: 0.95, fontSize: 26, bold: true, color: C.text1, valign: "top", align: "left", margin: 0 }, text: "" } },
    { text: { text: FOOTER, options: { x: 0.5, y: 7.05, w: 8, h: 0.3, fontSize: 10, color: C.accent4, margin: 0 } } },
  ],
  slideNumber: { x: 12.33, y: 7.05, w: 0.5, h: 0.3, fontSize: 10, color: C.accent4, align: "right" },
});
pres.defineSlideMaster({
  title: "DARK",
  background: { color: H.dk2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.15, w: 12.1, h: 1.1, fontSize: 54, bold: true, color: C.background1, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});

// =====================================================================================
// HELPERS
// =====================================================================================
let objN = 0;
const nm = (p) => `${p}_${++objN}`;
function tx(s, text, o) {
  s.addText(text, { isTextBox: true, margin: 0, valign: "top", color: C.text1, fontSize: 14, objectName: nm("text"), ...o });
}
function box(s, o, fill = C.background2, extra = {}) {
  s.addShape(SH.roundRect, { rectRadius: 0.08, fill: { color: fill, ...(extra.fillT != null ? { transparency: extra.fillT } : {}) }, line: extra.line || { type: "none" }, objectName: nm("panel"), ...o });
}
function circleNum(s, n, x, y, d = 0.42, fill = C.accent1, fs = 16) {
  s.addText(String(n), { shape: SH.ellipse, x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" }, color: C.background1, bold: true, fontSize: fs, align: "center", valign: "middle", margin: 0, objectName: nm("num") });
}
const BADGE = { REAL: C.accent1, SYNTHETIC: C.accent4, ASSUMPTIONS: C.accent3 };
function badge(s, label, x, y) {
  const key = label.split(" ")[0];
  const w = 0.3 + label.length * 0.1;
  s.addText(label, { shape: SH.roundRect, rectRadius: 0.06, x, y, w, h: 0.28, fill: { color: BADGE[key] || C.accent4 }, line: { type: "none" }, color: C.background1, bold: true, fontSize: 11, align: "center", valign: "middle", margin: 0, objectName: nm("badge") });
  return w;
}
function tracker(s, active) {
  let x = 0.5;
  TRACKER.forEach((t, i) => {
    const w = 0.3 + t.length * 0.088;
    const on = i + 1 === active;
    s.addText(t, { shape: SH.roundRect, rectRadius: 0.06, x, y: 0.25, w, h: 0.3, fill: { color: on ? C.accent1 : C.background2 }, line: { type: "none" }, color: on ? C.background1 : C.accent4, bold: on, fontSize: 12, align: "center", valign: "middle", margin: 0, objectName: nm("tracker") });
    x += w + 0.1;
  });
}
function tag(s, label) {
  const w = 0.3 + label.length * 0.088;
  s.addText(label, { shape: SH.roundRect, rectRadius: 0.06, x: 0.5, y: 0.25, w, h: 0.3, fill: { color: C.background1 }, line: { color: C.accent4, width: 0.75 }, color: C.accent4, fontSize: 12, align: "center", valign: "middle", margin: 0, objectName: nm("tag") });
}
function source(s, text, y = 6.62) {
  tx(s, text, { x: 0.5, y, w: 12.33, h: 0.38, fontSize: 10, color: C.accent4 });
}
function screenLabel(s, x, y, w) {
  tx(s, SCREEN_LABEL, { x, y, w, h: 0.25, fontSize: 11, italic: true, color: C.accent4 });
}
function shot(s, file, x, y, w, h, alt) {
  s.addImage({ path: IMG(file), x, y, w, h, altText: alt, objectName: nm("screenshot") });
  s.addShape(SH.rect, { x, y, w, h, fill: { type: "none" }, line: { color: H.accent6, width: 0.75 }, objectName: nm("frame") });
}
function newSlide(section, master = "CONTENT") {
  return pres.addSlide({ masterName: master, sectionTitle: section });
}
// Chart defaults: same label look on every chart.
function barChart(s, { x, y, w, h, labels, values, colors, fmt, min = 0, max, dir = "col", catSize = 13, name = "Value", extra = {} }) {
  s.addChart(pres.ChartType.bar, [{ name, labels, values }], {
    x, y, w, h, barDir: dir, chartColors: colors, barGapWidthPct: 55,
    showValue: true, dataLabelFormatCode: fmt, dataLabelPosition: "outEnd", dataLabelFontSize: 16, dataLabelFontBold: true, dataLabelColor: H.dk1, dataLabelFontFace: "Arial",
    valAxisHidden: true, valAxisMinVal: min, valAxisMaxVal: max, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    catAxisLabelColor: H.accent4, catAxisLabelFontSize: catSize, catAxisLabelFontFace: "Arial", catAxisLineShow: true, catAxisLineColor: H.accent6,
    showLegend: false, showTitle: false, objectName: nm("chart"), ...extra,
  });
}

// =====================================================================================
// SLIDES
// =====================================================================================
function s1() {
  const d = SLIDES.s1;
  pres.addSection({ title: "Opening" });
  const s = newSlide("Opening", "DARK");
  tx(s, d.kicker, { x: 0.6, y: 0.6, w: 12.1, h: 0.35, fontSize: 14, bold: true, color: C.accent5, charSpacing: 1 });
  s.addText(d.title, { placeholder: "title" });
  tx(s, d.oneLiner, { x: 0.6, y: 2.35, w: 10.5, h: 1.0, fontSize: 26, color: C.background2 });
  box(s, { x: 0.6, y: 3.75, w: 9.2, h: 1.75 }, C.background1, { fillT: 90 });
  tx(s, d.stat, { x: 0.9, y: 3.95, w: 2.9, h: 1.0, fontSize: 60, bold: true, color: C.accent5, valign: "middle" });
  tx(s, d.statLabel, { x: 3.9, y: 4.0, w: 5.7, h: 0.9, fontSize: 18, color: C.background1, valign: "middle" });
  badge(s, d.statBadge, 3.9, 4.98);
  tx(s, d.team, { x: 0.6, y: 6.0, w: 8, h: 0.4, fontSize: 20, bold: true, color: C.background1 });
  tx(s, d.members, { x: 0.6, y: 6.45, w: 12, h: 0.35, fontSize: 14, color: C.background2 });
  s.addNotes(d.notes);
}

function s2() {
  const d = SLIDES.s2;
  const s = newSlide("Opening");
  s.addText(d.title, { placeholder: "title" });
  tx(s, d.chartTitle, { x: 0.5, y: 1.8, w: 5.0, h: 0.3, fontSize: 14, bold: true });
  barChart(s, { x: 0.5, y: 2.15, w: 4.9, h: 4.25, labels: d.chartLabels, values: d.chartValues, colors: [H.accent1, H.accent6], fmt: '0.0"%"', max: 38, catSize: 14 });
  d.stats.forEach((t, i) => {
    const y = 1.8 + i * 1.55;
    box(s, { x: 5.8, y, w: 3.0, h: 1.4 });
    tx(s, t.n, { x: 6.05, y: y + 0.15, w: 2.6, h: 0.7, fontSize: 36, bold: true, color: C.accent1 });
    tx(s, t.l, { x: 6.05, y: y + 0.88, w: 2.6, h: 0.35, fontSize: 14, color: C.accent4 });
  });
  box(s, { x: 9.2, y: 1.8, w: 3.63, h: 4.6 }, C.accent1, { fillT: 90 });
  tx(s, d.askHead, { x: 9.45, y: 2.0, w: 3.15, h: 0.65, fontSize: 16, bold: true, color: C.accent1 });
  tx(s, d.askQuote, { x: 9.45, y: 2.8, w: 3.15, h: 1.4, fontSize: 16, italic: true });
  tx(s, d.askBody, { x: 9.45, y: 4.4, w: 3.15, h: 1.8, fontSize: 16, bold: true });
  source(s, d.source);
  s.addNotes(d.notes);
}

function s3() {
  const d = SLIDES.s3;
  const s = newSlide("Opening");
  s.addText(d.title, { placeholder: "title" });
  const w = 2.15, gap = 0.395;
  d.steps.forEach((st, i) => {
    const x = 0.5 + i * (w + gap);
    box(s, { x, y: 1.85, w, h: 2.35 });
    circleNum(s, i + 1, x + 0.2, 2.05);
    tx(s, st.n, { x: x + 0.75, y: 2.05, w: w - 0.9, h: 0.42, fontSize: 22, bold: true, valign: "middle" });
    tx(s, st.d, { x: x + 0.2, y: 2.65, w: w - 0.4, h: 1.45, fontSize: 14 });
    if (i < 4) s.addShape(SH.rightArrow, { x: x + w + 0.07, y: 2.85, w: 0.26, h: 0.32, fill: { color: C.accent6 }, line: { type: "none" }, objectName: nm("arrow") });
    s.addText(st.ps, { shape: SH.roundRect, rectRadius: 0.06, x, y: 4.35, w, h: 0.36, fill: { color: C.accent1, transparency: 88 }, line: { type: "none" }, color: C.accent1, bold: true, fontSize: 12, align: "center", valign: "middle", margin: 0, objectName: nm("chip") });
  });
  box(s, { x: 0.5, y: 4.95, w: 12.33, h: 0.65 }, C.accent1);
  tx(s, d.proto, { x: 0.75, y: 4.95, w: 10.4, h: 0.65, fontSize: 16, bold: true, color: C.background1, valign: "middle" });
  s.addText("SYNTHETIC", { shape: SH.roundRect, rectRadius: 0.06, x: 11.3, y: 5.13, w: 1.3, h: 0.28, fill: { color: C.background1 }, line: { type: "none" }, color: C.accent1, bold: true, fontSize: 11, align: "center", valign: "middle", margin: 0, objectName: nm("badge") });
  const sw = (12.33 - 3 * 0.2) / 4;
  d.screens.forEach((t, i) => {
    const x = 0.5 + i * (sw + 0.2);
    box(s, { x, y: 5.8, w: sw, h: 0.6 }, C.background1, { line: { color: H.accent6, width: 0.75 } });
    tx(s, t, { x: x + 0.15, y: 5.8, w: sw - 0.3, h: 0.6, fontSize: 13, color: C.accent4, valign: "middle" });
  });
  s.addNotes(d.notes);
}

function s4() {
  const d = SLIDES.s4;
  pres.addSection({ title: "1 Model the data" });
  const s = newSlide("1 Model the data");
  tracker(s, 1);
  s.addText(d.title, { placeholder: "title" });
  const iw = 6.2, ih = iw / (2416 / 1800);
  shot(s, "02_account_sai_crop.png", 0.5, 1.8, iw, ih, "Prototype account screen: Sai Secure Systems joined across divisions; one record with a mistyped GSTIN waits for the data steward; Andheri office owns 6 of 9 components");
  screenLabel(s, 0.5, 1.8 + ih + 0.06, iw);
  const X = 7.05, W = 5.78;
  box(s, { x: X, y: 1.8, w: W, h: 1.55 });
  tx(s, d.rules.map((r, i) => ({ text: r.b, options: { bold: true, breakLine: false } })).flatMap((r, i) => [r, { text: d.rules[i].t, options: { breakLine: i < d.rules.length - 1 } }]),
    { x: X + 0.2, y: 1.9, w: W - 0.4, h: 1.35, fontSize: 14, paraSpaceAfter: 4, valign: "middle" });
  tx(s, d.chartTitle, { x: X, y: 3.5, w: W - 1.5, h: 0.3, fontSize: 14, bold: true });
  badge(s, "SYNTHETIC", X + W - 1.2, 3.5);
  barChart(s, { x: X, y: 3.85, w: W, h: 1.75, labels: d.chartLabels, values: d.chartValues, colors: [H.accent1, H.accent1, H.accent1, H.accent6], fmt: "#,##0", max: 7200, catSize: 13, extra: { dataLabelFontSize: 14 } });
  tx(s, [
    { text: d.stat1, options: { bullet: true, breakLine: true } },
    { text: d.stat2, options: { bullet: true, breakLine: true } },
    { text: d.dpdp, options: { bullet: true, color: C.accent4 } },
  ], { x: X, y: 5.62, w: W, h: 0.95, fontSize: 13, paraSpaceAfter: 2 });
  s.addNotes(d.notes);
}

function s5() {
  const d = SLIDES.s5;
  pres.addSection({ title: "2 Detect" });
  const s = newSlide("2 Detect");
  tracker(s, 2);
  s.addText(d.title, { placeholder: "title" });
  d.engines.forEach((e, i) => {
    const y = 1.8 + i * 1.57;
    box(s, { x: 0.5, y, w: 6.0, h: 1.42 });
    circleNum(s, i + 1, 0.7, y + 0.2);
    tx(s, e.h, { x: 1.3, y: y + 0.2, w: 5.0, h: 0.42, fontSize: 18, bold: true, valign: "middle" });
    tx(s, e.t, { x: 1.3, y: y + 0.65, w: 5.0, h: 0.7, fontSize: 14 });
  });
  const X = 6.9, W = 5.93;
  box(s, { x: X, y: 1.8, w: W, h: 4.56 }, C.background1, { line: { color: H.accent6, width: 0.75 } });
  tx(s, d.exHead, { x: X + 0.25, y: 1.95, w: W - 1.8, h: 0.35, fontSize: 16, bold: true });
  badge(s, "SYNTHETIC", X + W - 1.5, 1.98);
  tx(s, d.exFacts, { x: X + 0.25, y: 2.35, w: W - 0.5, h: 0.55, fontSize: 14, color: C.accent4 });
  const sq = 0.5, g = 0.1, gx = X + 0.3, gy = 3.0;
  for (let i = 0; i < 9; i++) {
    const own = i < 6;
    const x = gx + (i % 3) * (sq + g), y = gy + Math.floor(i / 3) * (sq + g);
    s.addShape(SH.roundRect, { rectRadius: 0.05, x, y, w: sq, h: sq, fill: { color: own ? C.accent2 : C.accent3, transparency: own ? 0 : 85 }, line: own ? { type: "none" } : { color: C.accent3, width: 1.5 }, objectName: nm("component") });
  }
  tx(s, d.owned, { x: gx + 2.0, y: gy - 0.05, w: 1.9, h: 0.7, fontSize: 36, bold: true, color: C.accent2 });
  tx(s, d.ownedLabel, { x: gx + 2.0, y: gy + 0.62, w: 3.4, h: 0.3, fontSize: 14, color: C.accent4 });
  tx(s, [{ text: "Missing: ", options: { bold: true, color: C.accent3 } }, { text: d.missing.join(", "), options: { color: C.accent3, bold: true } }], { x: gx + 2.0, y: gy + 1.05, w: 3.4, h: 0.35, fontSize: 16 });
  box(s, { x: X + 0.25, y: 4.95, w: W - 0.5, h: 1.25 }, C.accent2, { fillT: 90 });
  tx(s, d.cardHead, { x: X + 0.45, y: 5.05, w: W - 0.9, h: 0.35, fontSize: 15, bold: true, color: C.accent2 });
  tx(s, d.cardBody, { x: X + 0.45, y: 5.43, w: W - 0.9, h: 0.7, fontSize: 14 });
  s.addNotes(d.notes);
}

function s6() {
  const d = SLIDES.s6;
  const s = newSlide("2 Detect");
  tracker(s, 2);
  s.addText(d.title, { placeholder: "title" });
  badge(s, d.badge, 0.5, 1.75);
  [[d.c1Title, d.c1Values, '0.0"%"', 55], [d.c2Title, d.c2Values, '0.00"%"', 10.2]].forEach(([t, v, f, mx], i) => {
    const x = 0.5 + i * 3.5;
    tx(s, t, { x, y: 2.15, w: 3.3, h: 0.75, fontSize: 14, bold: true });
    barChart(s, { x, y: 2.9, w: 3.3, h: 3.55, labels: d.labels, values: v, colors: [H.accent6, H.accent1], fmt: f, max: mx });
  });
  const X = 7.6, W = 5.23;
  box(s, { x: X, y: 1.75, w: W, h: 4.7 });
  tx(s, d.big, { x: X + 0.25, y: 1.85, w: W - 0.5, h: 0.8, fontSize: 44, bold: true, color: C.accent1 });
  tx(s, d.bigLabel, { x: X + 0.25, y: 2.62, w: W - 0.5, h: 0.35, fontSize: 14, bold: true });
  tx(s, d.points.map((p, i) => ({ text: p, options: { bullet: true, breakLine: i < d.points.length - 1 } })), { x: X + 0.25, y: 3.3, w: W - 0.5, h: 2.05, fontSize: 13, paraSpaceAfter: 5 });
  box(s, { x: X + 0.2, y: 5.45, w: W - 0.4, h: 0.85 }, C.accent3, { fillT: 88 });
  tx(s, d.honest, { x: X + 0.35, y: 5.45, w: W - 0.7, h: 0.85, fontSize: 13, bold: true, color: C.accent3, valign: "middle" });
  source(s, d.source, 6.55);
  s.addNotes(d.notes);
}

function s7() {
  const d = SLIDES.s7;
  const s = newSlide("2 Detect");
  tracker(s, 2);
  s.addText(d.title, { placeholder: "title" });
  badge(s, d.badge, 0.5, 1.75);
  const fw = 1.95, fg = 0.2;
  d.flow.forEach((f, i) => {
    const x = 0.5 + i * (fw + fg);
    box(s, { x, y: 2.15, w: fw, h: 1.25 }, C.accent1, { fillT: 90 });
    tx(s, f.h, { x: x + 0.15, y: 2.22, w: fw - 0.3, h: 0.35, fontSize: 16, bold: true, color: C.accent1 });
    tx(s, f.t, { x: x + 0.15, y: 2.58, w: fw - 0.3, h: 0.8, fontSize: 12 });
  });
  tx(s, d.chartTitle, { x: 0.5, y: 3.6, w: 6.25, h: 0.55, fontSize: 14, bold: true });
  barChart(s, { x: 0.5, y: 4.15, w: 6.25, h: 2.35, labels: d.labels, values: d.values, colors: [H.accent6, H.accent6, H.accent1], fmt: '0"%"', max: 118 });
  d.tiles.forEach((t, i) => {
    const x = 7.15, y = 1.75 + i * 1.6;
    box(s, { x, y, w: 5.68, h: 1.45 });
    tx(s, t.n, { x: x + 0.25, y, w: 1.95, h: 1.45, fontSize: 30, bold: true, color: C.accent1, valign: "middle" });
    tx(s, t.l, { x: x + 2.25, y, w: 3.25, h: 1.45, fontSize: 14, valign: "middle" });
  });
  source(s, d.source, 6.6);
  s.addNotes(d.notes);
}

function s8() {
  const d = SLIDES.s8;
  pres.addSection({ title: "3 Capture and route" });
  const s = newSlide("3 Capture and route");
  tracker(s, 3);
  s.addText(d.title, { placeholder: "title" });
  box(s, { x: 0.5, y: 1.75, w: 12.33, h: 1.05 }, C.accent1, { fillT: 90 });
  tx(s, d.formula, { x: 0.75, y: 1.82, w: 11.8, h: 0.5, fontSize: 20, bold: true, color: C.accent1, valign: "middle" });
  tx(s, d.formulaSub, { x: 0.75, y: 2.32, w: 11.8, h: 0.4, fontSize: 14, color: C.text1, valign: "middle" });
  tx(s, d.exHead, { x: 0.5, y: 3.05, w: 6.2, h: 0.3, fontSize: 14, bold: true });
  barChart(s, { x: 0.5, y: 3.4, w: 2.9, h: 3.1, labels: d.exLabels, values: d.exValues, colors: [H.accent2, H.accent6], fmt: '"₹"#,##0', max: 1050, catSize: 14 });
  d.deals.forEach((dl, i) => {
    const y = 3.55 + i * 1.5;
    box(s, { x: 3.6, y, w: 3.0, h: 1.3 }, i === 0 ? C.accent2 : C.background2, i === 0 ? { fillT: 90 } : {});
    tx(s, dl.h, { x: 3.78, y: y + 0.12, w: 2.7, h: 0.35, fontSize: 15, bold: true, color: i === 0 ? C.accent2 : C.text1 });
    tx(s, dl.t, { x: 3.78, y: y + 0.5, w: 2.7, h: 0.75, fontSize: 13 });
  });
  const X = 7.0, W = 5.83;
  box(s, { x: X, y: 3.05, w: W, h: 3.45 });
  tx(s, d.checksHead, { x: X + 0.2, y: 3.15, w: W - 0.4, h: 0.55, fontSize: 14, bold: true });
  d.checks.forEach((c, i) => {
    const y = 3.75 + i * 0.38;
    s.addShape(SH.roundRect, { rectRadius: 0.03, x: X + 0.22, y: y + 0.07, w: 0.17, h: 0.17, fill: { color: C.accent2 }, line: { type: "none" }, objectName: nm("check") });
    tx(s, [{ text: c.b, options: { bold: true } }, { text: c.t }], { x: X + 0.5, y, w: W - 0.65, h: 0.36, fontSize: 12, valign: "middle" });
  });
  s.addNotes(d.notes);
}

function s9() {
  const d = SLIDES.s9;
  const s = newSlide("3 Capture and route");
  tracker(s, 3);
  s.addText(d.title, { placeholder: "title" });
  tx(s, d.ladderHead, { x: 0.5, y: 1.75, w: 5.4, h: 0.3, fontSize: 14, bold: true });
  d.ladder.forEach((l, i) => {
    const y = 2.1 + i * 0.44;
    const late = i >= 4;
    s.addText(l.t, { shape: SH.chevron, x: 0.5, y, w: 1.0, h: 0.4, fill: { color: late ? C.accent3 : C.accent1 }, line: { type: "none" }, color: C.background1, bold: true, fontSize: 13, align: "center", valign: "middle", margin: 0, objectName: nm("sla") });
    tx(s, l.d, { x: 1.65, y, w: 4.3, h: 0.4, fontSize: 14, valign: "middle" });
  });
  tx(s, d.rules.map((r, i) => [{ text: r.b, options: { bold: true } }, { text: r.t, options: { breakLine: i < d.rules.length - 1 } }]).flat(),
    { x: 0.5, y: 4.83, w: 5.5, h: 0.95, fontSize: 13, paraSpaceAfter: 4 });
  box(s, { x: 0.5, y: 5.95, w: 5.55, h: 0.62 }, C.accent3, { fillT: 88 });
  tx(s, d.screenNote, { x: 0.62, y: 5.95, w: 5.33, h: 0.62, fontSize: 12, color: C.accent3, bold: true, valign: "middle" });
  const iw = 6.5, ih = iw / (2416 / 1800), X = 6.33;
  shot(s, "18_dashboard_t7_crop.png", X, 1.75, iw, ih, "Prototype sales-head dashboard after the clock is advanced 7 business days: 4,824 cards at T+7, Escalated 4,824");
  screenLabel(s, X, 1.75 + ih + 0.05, iw);
  s.addNotes(d.notes);
}

function s10() {
  const d = SLIDES.s10;
  pres.addSection({ title: "4 Prototype" });
  const s = newSlide("4 Prototype");
  tracker(s, 4);
  s.addText(d.title, { placeholder: "title" });
  const iw = 6.6, ih = iw / (2416 / 1800), X0 = 0.5, Y0 = 1.75;
  shot(s, "01_today_seller_crop.png", X0, Y0, iw, ih, "Prototype seller Today screen: ranked cards with profit per day of cash, Why text, Accept / Not now / Need Solution Lead buttons, and WhatsApp digest preview");
  screenLabel(s, X0, Y0 + ih + 0.05, iw);
  // marker positions as fractions of the cropped screenshot (see work/img/01_today_seller_crop.png)
  const marks = [[0.178, 0.375], [0.035, 0.44], [0.218, 0.513]];
  marks.forEach(([fx, fy], i) => circleNum(s, i + 1, X0 + fx * iw - 0.17, Y0 + fy * ih - 0.17, 0.34, C.accent3, 14));
  const X = 7.45, W = 5.38;
  d.callouts.forEach((c, i) => {
    const y = 1.75 + i * 1.2;
    circleNum(s, i + 1, X, y + 0.02, 0.4, C.accent3, 15);
    tx(s, c.h, { x: X + 0.55, y, w: W - 0.55, h: 0.4, fontSize: 16, bold: true, valign: "middle" });
    tx(s, c.t, { x: X + 0.55, y: y + 0.42, w: W - 0.55, h: 0.7, fontSize: 14 });
  });
  box(s, { x: X, y: 5.4, w: W, h: 1.05 });
  tx(s, d.extra.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < d.extra.length - 1 } })), { x: X + 0.15, y: 5.45, w: W - 0.3, h: 0.95, fontSize: 13, paraSpaceAfter: 4, valign: "middle" });
  s.addNotes(d.notes);
}

function s11() {
  const d = SLIDES.s11;
  const s = newSlide("4 Prototype");
  tag(s, d.tag);
  s.addText(d.title, { placeholder: "title" });
  const iw = 6.2, ih = iw / (1575 / 507);
  shot(s, "09_hindi_card_crop.png", 0.5, 1.75, iw, ih, "Prototype card with its reason in Hindi, marked translation pending native-speaker review");
  tx(s, [{ text: SCREEN_LABEL, options: { italic: true } }, { text: "  ·  " + d.imgCaption }], { x: 0.5, y: 1.75 + ih + 0.05, w: iw, h: 0.25, fontSize: 11, color: C.accent4 });
  const card = (x, y, w, h, n, c) => {
    box(s, { x, y, w, h });
    circleNum(s, n, x + 0.18, y + 0.15, 0.36, C.accent1, 13);
    tx(s, c.h, { x: x + 0.65, y: y + 0.13, w: w - 0.8, h: 0.4, fontSize: 15, bold: true, valign: "middle" });
    tx(s, c.t, { x: x + 0.65, y: y + 0.52, w: w - 0.8, h: h - 0.6, fontSize: 13 });
  };
  d.left.forEach((c, i) => card(0.5, 4.2 + i * 1.18, iw, 1.06, i + 1, c));
  d.right.forEach((c, i) => card(7.05, 1.75 + i * 1.18, 5.78, 1.06, i + 3, c));
  s.addNotes(d.notes);
}

function s12() {
  const d = SLIDES.s12;
  pres.addSection({ title: "5 Prove it works" });
  const s = newSlide("5 Prove it works");
  tracker(s, 5);
  s.addText(d.title, { placeholder: "title" });
  const LX = 3.3, MW = 0.52; // gantt: label column, month width
  for (let m = 0; m <= 6; m++) tx(s, "M" + m, { x: LX + m * MW, y: 1.75, w: MW, h: 0.3, fontSize: 12, bold: true, color: C.accent4, align: "center" });
  d.gantt.forEach((g, i) => {
    const y = 2.1 + i * 0.44;
    tx(s, g.t, { x: 0.5, y, w: 2.75, h: 0.36, fontSize: 13, valign: "middle" });
    const col = i === 4 ? C.accent2 : i === 0 ? C.accent4 : C.accent1;
    s.addShape(SH.roundRect, { rectRadius: 0.05, x: LX + g.s * MW + 0.26, y: y + 0.05, w: (g.e - g.s) * MW, h: 0.26, fill: { color: col }, line: { type: "none" }, objectName: nm("gantt") });
  });
  box(s, { x: 0.5, y: 4.4, w: 6.6, h: 2.1 });
  tx(s, d.metricsHead, { x: 0.7, y: 4.5, w: 6.2, h: 0.35, fontSize: 15, bold: true });
  tx(s, d.metrics.map((m, i) => [{ text: m.b, options: { bold: true, bullet: true } }, { text: m.t, options: { breakLine: i < d.metrics.length - 1 } }]).flat(),
    { x: 0.7, y: 4.9, w: 6.2, h: 1.55, fontSize: 14, paraSpaceAfter: 6 });
  const X = 7.45, W = 5.38;
  tx(s, d.chartTitle, { x: X, y: 1.75, w: W - 1.6, h: 0.55, fontSize: 13, bold: true });
  badge(s, "ASSUMPTIONS", X + W - 1.45, 1.78);
  barChart(s, { x: X, y: 2.3, w: W, h: 1.75, dir: "bar", labels: d.chartLabels, values: d.chartValues, colors: [H.accent6, H.accent6, H.accent1], fmt: "#,##0", max: 31000, extra: { catAxisOrientation: "maxMin", dataLabelFontSize: 14 } });
  tx(s, d.chartNote, { x: X, y: 4.05, w: W, h: 0.25, fontSize: 11, color: C.accent4 });
  tx(s, d.holdout, { x: X, y: 4.4, w: W, h: 0.75, fontSize: 13 });
  box(s, { x: X, y: 5.25, w: W, h: 1.25 }, C.accent2, { fillT: 90 });
  tx(s, d.gatesHead, { x: X + 0.2, y: 5.32, w: W - 0.4, h: 0.32, fontSize: 14, bold: true, color: C.accent2 });
  tx(s, d.gates, { x: X + 0.2, y: 5.66, w: W - 0.4, h: 0.8, fontSize: 13 });
  s.addNotes(d.notes);
}

function s13() {
  const d = SLIDES.s13;
  const s = newSlide("5 Prove it works");
  tag(s, d.tag);
  s.addText(d.title, { placeholder: "title" });
  tx(s, d.chartTitle, { x: 0.5, y: 1.78, w: 5.5, h: 0.3, fontSize: 14, bold: true });
  badge(s, d.badge, 6.2, 1.78);
  barChart(s, { x: 0.5, y: 2.15, w: 7.3, h: 4.35, labels: d.chartLabels, values: d.chartValues, colors: [H.accent3, H.accent3, H.accent1, H.accent2], fmt: '+0.00;−0.00', min: -1, max: 3.5, catSize: 13, extra: { catAxisLabelPos: "low", valAxisCrossesAt: 0 } });
  const X = 8.2, W = 4.63;
  box(s, { x: X, y: 1.78, w: W, h: 1.3 }, C.accent3, { fillT: 90 });
  tx(s, d.worstHead, { x: X + 0.2, y: 1.86, w: W - 0.4, h: 0.32, fontSize: 14, bold: true, color: C.accent3 });
  tx(s, d.worst, { x: X + 0.2, y: 2.2, w: W - 0.4, h: 0.8, fontSize: 14 });
  box(s, { x: X, y: 3.23, w: W, h: 1.85 });
  tx(s, d.lossBig, { x: X + 0.2, y: 3.3, w: W - 0.4, h: 0.75, fontSize: 36, bold: true, color: C.accent1 });
  tx(s, d.lossLabel, { x: X + 0.2, y: 4.05, w: W - 0.4, h: 0.95, fontSize: 13 });
  tx(s, [{ text: d.sens, options: { bullet: true, breakLine: true } }, { text: d.inputs, options: { bullet: true } }], { x: X, y: 5.25, w: W, h: 1.25, fontSize: 12, color: C.accent4, paraSpaceAfter: 4 });
  s.addNotes(d.notes);
}

function s14() {
  const d = SLIDES.s14;
  const s = newSlide("5 Prove it works");
  tag(s, d.tag);
  s.addText(d.title, { placeholder: "title" });
  const tw = (12.33 - 2 * 0.3) / 3;
  d.tiles.forEach((t, i) => {
    const x = 0.5 + i * (tw + 0.3);
    box(s, { x, y: 1.75, w: tw, h: 1.55 }, C.accent1, { fillT: 90 });
    tx(s, t.n, { x: x + 0.2, y: 1.85, w: tw - 1.8, h: 0.6, fontSize: 30, bold: true, color: C.accent1 });
    if (t.badge) badge(s, t.badge, x + tw - 1.45, 1.92);
    tx(s, t.l, { x: x + 0.2, y: 2.47, w: tw - 0.4, h: 0.78, fontSize: 13 });
  });
  const hdr = d.riskHead.map((t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text1 } } }));
  const rows = d.risks.map((r) => r.map((t, j) => ({ text: t, options: { bold: j === 0 } })));
  s.addTable([hdr, ...rows], { x: 0.5, y: 3.55, w: 12.33, colW: [2.4, 4.3, 5.63], fontSize: 13, color: C.text1, border: { type: "solid", pt: 0.75, color: H.accent6 }, valign: "middle", margin: 0.07, rowH: 0.48, objectName: nm("risks") });
  s.addNotes(d.notes);
}

function s15() {
  const d = SLIDES.s15;
  pres.addSection({ title: "Close" });
  const s = newSlide("Close", "DARK");
  tx(s, "What we need to start", { x: 0.6, y: 0.6, w: 12.1, h: 0.35, fontSize: 14, bold: true, color: C.accent5, charSpacing: 1 });
  s.addText(d.title, { placeholder: "title", fontSize: 38 });
  const aw = (12.13 - 4 * 0.2) / 5;
  d.asks.forEach((a, i) => {
    const x = 0.6 + i * (aw + 0.2);
    box(s, { x, y: 2.5, w: aw, h: 1.45 }, C.background1, { fillT: 90 });
    circleNum(s, i + 1, x + 0.2, 2.65, 0.4, C.accent1, 15);
    tx(s, a, { x: x + 0.2, y: 3.15, w: aw - 0.4, h: 0.7, fontSize: 16, bold: true, color: C.background1 });
  });
  tx(s, d.recap, { x: 0.6, y: 4.3, w: 12.1, h: 0.4, fontSize: 16, color: C.background2 });
  tx(s, d.thanks, { x: 0.6, y: 5.05, w: 12.1, h: 0.8, fontSize: 36, bold: true, color: C.background1 });
  tx(s, d.team, { x: 0.6, y: 6.3, w: 12.1, h: 0.35, fontSize: 14, color: C.background2 });
  s.addNotes(d.notes);
}

function tableSlide(d, colW, fs = 12, extra) {
  const s = newSlide("Appendix");
  s.addText(d.title, { placeholder: "title" });
  const hdr = d.head.map((t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text1 } } }));
  const rows = d.rows.map((r) => r.map((t, j) => ({ text: t, options: { bold: j === 0 || (d.head.length === 4 && j === 2), color: (d.head.length === 4 && (j === 0 || j === 2)) ? C.accent4 : C.text1 } })));
  s.addTable([hdr, ...rows], { x: 0.5, y: 1.55, w: 12.33, colW, fontSize: fs, border: { type: "solid", pt: 0.75, color: H.accent6 }, valign: "middle", margin: 0.05, objectName: nm("table"), ...extra });
  s.addNotes(d.notes);
  return s;
}

function appendix() {
  pres.addSection({ title: "Appendix" });
  tableSlide(SLIDES.a1, [2.55, 6.6, 3.18], 13);

  const d = SLIDES.a2;
  const s = newSlide("Appendix");
  s.addText(d.title, { placeholder: "title" });
  const cw = (12.33 - 2 * 0.3) / 3;
  d.cols.forEach((c, i) => {
    const x = 0.5 + i * (cw + 0.3);
    box(s, { x, y: 1.75, w: cw, h: 4.75 }, i === 2 ? C.accent3 : C.background2, i === 2 ? { fillT: 90 } : {});
    tx(s, c.h, { x: x + 0.2, y: 1.9, w: cw - 0.4, h: 0.35, fontSize: 16, bold: true, color: i === 2 ? C.accent3 : C.text1 });
    if (c.badge) badge(s, c.badge, x + 0.2, 2.3);
    tx(s, c.pts.map((p, j) => ({ text: p, options: { bullet: true, breakLine: j < c.pts.length - 1 } })), { x: x + 0.2, y: 2.75, w: cw - 0.4, h: 3.6, fontSize: 13, paraSpaceAfter: 6 });
  });
  s.addNotes(d.notes);

  const a3 = tableSlide(SLIDES.a3, [3.6, 8.73], 13);
  badge(a3, SLIDES.a3.badge, 0.5, 0.25);

  const a4 = tableSlide(SLIDES.a4, [0.45, 5.72, 0.45, 5.71], 12);
  source(a4, SLIDES.a4.source, 6.65);
}

(async () => {
  s1(); s2(); s3(); s4(); s5(); s6(); s7(); s8(); s9(); s10(); s11(); s12(); s13(); s14(); s15();
  appendix();
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  // Keynote cannot read pptxgenjs's embedded chart workbooks; swap in clean ones (data unchanged).
  require("child_process").execFileSync("uv", ["run", "-q", "--with", "openpyxl", "--with", "lxml", "python", path.join(__dirname, "fix_chart_workbooks.py"), OUT], { stdio: "inherit" });
  console.log("wrote", OUT);
})();
