// GapSense panel deck generator, short diagram-first version (Team Aurelius, CNL x E-Cell IIT Bombay, PS1).
// Run: ./render.sh   (or NODE_PATH=./node_modules node build_deck.js)
// The detailed 19-slide generator is preserved as build_deck_detailed_backup.js.
// ALL slide text and speaker notes live in SLIDES below. Numbers come only from facts.md (its correction
// and "Derived" sections override everything else). Company facts were confirmed by the fact-check.
//   // CHECK design detail -> team design taken from current_deck_text.md, NOT in facts.md
// Tags: REAL (UCI public data), SYNTHETIC (prototype world), ASSUMPTIONS (business case inputs).

const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require("/Users/jitheendermanapuram/Library/Application Support/Claude/local-agent-mode-sessions/skills-plugin/4cfe4ca7-8b81-4ffa-aac7-3f09bacc4117/a27c806c-c24d-4ce6-b004-b65617f1419f/skills/pptx/scripts/apply_theme.js");

const OUT = path.join(__dirname, "..", "GapSense_Panel_Aurelius.pptx");
const IMG = (f) => path.join(__dirname, "img", f);

// =====================================================================================
// SLIDE TEXT (edit here)
// =====================================================================================
const FOOTER = "Team Aurelius · GapSense · Problem Statement 1";
const SCREEN_LABEL = "Prototype screen · synthetic data";
const TRACKER = ["1 Model the data", "2 Detect", "3 Capture & route", "4 Prototype", "5 Prove it works"];

const SLIDES = {
  s1: {
    kicker: "CNL × E-Cell IIT Bombay · PS1",
    title: "GapSense",
    oneLiner: "More revenue per customer through solutions and renewals, without adding salespeople",
    stat: "+105%",
    statLabel: "more correct suggestions than best-sellers",
    statTag: "REAL · public UK data, offline test",
    team: "Team Aurelius",
    members: "Jitheender Manapuram  ·  Aditya Pallanti  ·  Chharan Emandi  ·  Kushal Emandi",
    notes:
      "We are Team Aurelius, and this is GapSense. It helps CNL earn more from customers it already has, through complete solutions and renewals, without adding salespeople. It runs today as a working prototype. We will follow the five points the problem statement asks for.",
  },
  s2: {
    title: "Brands earn most, yet each team sees one slice",
    customer: "Customer",
    silos: ["Market Entry", "Brand Business", "Enterprise"],
    gap: "Missing parts nobody sees",
    stat1: "33.2% vs 3.8%", stat1Label: "FY26 segment result: brands vs boxes",
    stat2: "10,000+", stat2Label: "channel partners",
    ask: "Ask: more revenue per customer, via solutions",
    source: "Source: CNL FY26 annual report (audited segment results: Brand Business vs Market Entry, before unallocable and finance costs); Q1 FY26 investor presentation (10,000+ partners).",
    notes:
      "CNL earns far more on brands than on boxes. In FY26, Brand Business earned a 33.2% segment result on its revenue; Market Entry earned 3.8%. But each division sees only its own slice of a customer. If a partner buys cameras from one team, nobody else notices that the site still needs cabling or a maintenance contract. And CNL serves more than 10,000 channel partners, too many to check every account by hand. The problem statement asks for more revenue per B2B customer, moving CNL toward integrated solutions.",
  },
  s3: {
    title: "Five steps answer the five asks",
    steps: [
      { n: "Join", d: "one account", ask: "Ask 1" },
      { n: "Spot", d: "the gaps", ask: "Ask 2" },
      { n: "Rank", d: "profit first", ask: "Ask 3" },
      { n: "Route", d: "owner, deadline", ask: "Ask 3" },
      { n: "Prove", d: "fair test", ask: "Ask 5" },
    ],
    proto: "Ask 4: prototype runs all five today",
    notes:
      "Here is the whole idea in five steps. Join builds one account per company across divisions. Spot finds what each account is missing. Rank puts the most profitable use of CNL's cash first. Route gives every card one owner and a deadline. Prove measures the gain against a control group that never sees GapSense. Each step answers one of the five asks; the chips show which. And ask four, a working prototype, covers all of it: the prototype runs all five steps today, on synthetic data shaped like CNL.",
  },
  s4: {
    title: "Three division records become one account per company",
    records: [
      { div: "Market Entry", st: "GSTIN match", ok: true },
      { div: "Brand Business", st: "typo → steward", ok: false },
      { div: "Enterprise", st: "same PAN", ok: true },
    ],
    result: "One account",
    rules: ["Same GSTIN = same registration", "Same PAN = same company", "No tax ID → steward"],
    stat: "98.4%", statLabel: "joined automatically, of 6,754 records",
    notes:
      "Step one, join the data. The same partner appears in different divisions under slightly different names. GapSense uses tax IDs. The same GSTIN means the same registration. Characters three to twelve of a GSTIN are the PAN, so the same PAN means the same company. A record with no usable tax ID, or a typo like this one, goes to a person, the data steward. In our synthetic CNL world, 98.4% of 6,754 division records joined automatically, without a person.",
  },
  s5: {
    title: "Three engines spot what a site is still missing",
    engines: ["Next product", "Missing solution parts", "Renewals due"],
    site: "Andheri office · 40 cameras",
    owned: "6 of 9 owned",
    missing: ["Cabling", "AMC", "Monitoring"],
    card: "Honeywell cabling + AMC", cardValue: "₹1,88,200", cardProfit: "profit ₹40,460",
    notes:
      "Step two, spot the gaps. Three engines run on every account: the next product it is likely to buy, the missing parts of a solution, and renewals that fall due. Here is the Andheri office of Sai Secure Systems, a Mumbai partner: 40 cameras on 3 floors. A surveillance site needs 9 kinds of component. Andheri has 6. Cabling, the maintenance contract and monitoring are missing. So GapSense raises one card: Honeywell cabling plus AMC, worth ₹1,88,200, with about ₹40,460 of gross profit.",
  },
  s6: {
    title: "About twice as many suggestions bought on public sales data",
    tag: "REAL · public UK sales data, offline test",
    chartTitle: "Share of suggestions that were bought",
    labels: ["Best-sellers list", "GapSense"],
    values: [4.21, 8.62],
    big: "+105%", bigLabel: "95% range +91% to +121%",
    caveat: "Offline test, not proof of uplift",
    source: "Source: UCI Online Retail II (CC BY 4.0, DOI 10.24432/C5CG6D). Tuned Jun–Aug 2011, tested 1 Sep–9 Dec 2011; 2,253 customers who bought a new item; 10 never-bought items suggested each.",
    notes:
      "Do the suggestions work? We tested them two ways. First, on real public sales data from UK wholesale. We tuned on June to August 2011 and tested from September to December, suggesting ten items each customer had never bought. With a best-sellers list, 4.21% of suggestions were bought. With GapSense, 8.62%: about twice as many, or 105% more. This is an offline test. It shows GapSense picks better, not that it raises CNL's sales. That proof comes from the pilot.",
  },
  s7: {
    title: "Sealed blind test: GapSense found every planted pattern",
    tag: "SYNTHETIC · answers sealed before testing",
    chartTitle: "Planted pattern: camera buyers then cabling",
    labels: ["Best-sellers", "Segment best-sellers", "GapSense"],
    values: [58, 88, 100],
    big: "65 of 65", bigLabel: "big camera sites (40+) with no AMC flagged",
    caveat: "Offline test, not proof of uplift",
    source: "Synthetic CNL world, seed 42: 3,000 accounts (2,547 partners + 453 enterprises), 420 SKUs, 600 projects. Cabling pattern: 78 target accounts.",
    notes:
      "Second, a blind test on our synthetic CNL world. We planted four buying patterns and sealed the answers before testing, so they could not be changed afterwards. One pattern: camera buyers who go on to buy Honeywell cabling. A best-sellers list found 58% of those accounts; best-sellers by segment found 88%; GapSense found 100%. It found all four patterns. And all 65 planted camera sites with 40 or more cameras and no maintenance contract were flagged.",
  },
  s8: {
    title: "Rank by profit per day of cash",
    eq: [{ t: "Probability", op: "×  (" }, { t: "Profit", op: "−" }, { t: "Cost of cash", op: ")  ÷" }, { t: "Days cash is out", op: "" }],
    chartLabels: ["₹1 lakh cabling", "₹5 lakh box"],
    chartValues: [909, 31],
    chartTitle: "₹ a day",
    checksHead: "Safety checks",
    checks: ["Credit", "Stock", "Authorisation", "STQC cameras", "Brand rules", "Discount floor", "Kill switch"],
    result: "Ranked list",
    notes:
      "Step three, rank. We rank by profit per day of cash: the chance of the sale, times profit minus the cost of the cash tied up, divided by the days the cash is out. Example: a one-lakh cabling order at 28% margin on 30-day terms earns ₹909 a day. A five-lakh enterprise box at 2% margin on 65-day terms earns ₹31 a day. So the smaller order goes first. Before ranking, safety checks hold back risky cards: overdue credit, no stock, no authorisation, and more.",
  },
  s9: {
    title: "Every card gets one owner and a deadline",
    ladder: [
      { t: "T+0", d: "Owner assigned" },
      { t: "T+1", d: "Accept/reject" },
      { t: "T+2", d: "First contact" },
      { t: "T+3", d: "Branch head nudged" },
      { t: "T+7", d: "Solution Lead or sales head" },
      { t: "T+30", d: "Weekly review" },
    ],
    unit: "business days",
    proof: "7 days, no action: 4,824 cards escalated",
    partner: "Partner first, 90 days",
    notes:
      "Still step three: route each card to one person. Every card has one owner and a deadline, counted in business days. The seller accepts or rejects with a reason by day one and makes first contact by day two. On day three the branch head is copied. On day seven the card moves to the Solution Lead, or to the branch sales head when the card has no Solution Lead. In the prototype, when we moved the clock seven business days with no action, 4,824 cards escalated. Registered partner projects go to that partner first, with 90 days' protection.",
  },
  s10: {
    title: "The seller sees one card: profit, reason and one tap",
    callouts: ["Profit per day of cash", "Why, from the account's facts", "Accept · Not now · Need Solution Lead"],
    notes:
      "Step four, the working prototype. This is one card from a seller's screen. One: the profit per day of cash, which is how the list is ranked. Two: the Why, in plain words built from the account's facts: what is due, the reseller of record, the profit and the terms. Three: one tap to act. Accept, Not now with a reason, or Need Solution Lead to bring in a specialist. The prototype also previews the same list as a WhatsApp digest.",
  },
  s11: {
    title: "Why sellers and CNL can trust each card",
    items: [
      { g: "✓", h: "Numbers checked against data" },
      { g: "अ", h: "Hindi and Telugu reasons", sub: "native review pending" },
      { g: "PAN", h: "PAN kept private (DPDP)" },
      { g: "CCTV", h: "STQC-certified cameras only" },
    ],
    notes:
      "Why trust a card? First, every number in the reason is checked against the data; if a reworded reason gets a number wrong, the plain template is sent instead. Second, reasons come in English, Hindi and Telugu; the Hindi and Telugu text still needs review by native speakers. Third, privacy: a proprietor's PAN is personal data under the DPDP Act, so internal account IDs hide it. Fourth, internet-connected CCTV cameras sold in India must be STQC-certified, so GapSense offers certified cameras only.",
  },
  s12: {
    title: "A 6-month randomised pilot measures the real lift",
    // CHECK design detail: phase timing from current deck slide 11, not in facts.md
    phases: [
      { t: "Audit", m: "M0" }, { t: "Silent test", m: "M1" }, { t: "Randomised test", m: "M2–M4" }, { t: "Roll-out", m: "M4–M6" }, { t: "Decide", m: "M6" },
    ],
    treated: "80% get GapSense", control: "20% control, never sees it",
    need: "≈9,200 accounts",
    gates: [{ h: "Scale", t: "if lift ≥15%" }, { h: "Stop", t: "if use <30% after month 2" }],
    source: "Sizing: detect 20% → 23% of accounts buying a new category; 5% significance, 80% power; 1,840 held out, 7,358 treated.",
    notes:
      "Step five, prove it. We propose a six-month randomised pilot. Month zero is a data audit. Then a silent test, where GapSense scores accounts but shows nothing. Then the randomised test, then roll-out. Eighty percent of accounts get GapSense; twenty percent are a control group that never sees it, chosen at random before any card is shown. To detect a rise from 20% to 23% of accounts buying a new category, we need about 9,200 accounts. We scale only if lift is at least 15%, and stop if use is below 30% after month two.",
  },
  s13: {
    tag: "Business case and scale",
    title: "Base case (assumptions) ₹1.15 Cr a year; ₹0.9 Cr committed if stopped at month 6",
    chartTitle: "Annual profit, ₹ Cr",
    chartLabels: ["Worst (2%)", "Conservative (2%)", "Base (5%)", "Upside (10%)"],
    chartValues: [-0.61, -0.04, 1.15, 3.02],
    worst: "Worst: box sales only, 100 contracts",
    // CHECK design detail: "no added salespeople" and "new brands plug in" are from the current deck, not facts.md
    strip: ["≈4 s for 3,000 accounts (synthetic)", "No added salespeople", "Brands plug in"],
    source: "Assumptions: ₹500 Cr in-scope base; after ₹0.8 Cr a year running cost; excludes one-time ₹40–60 lakh build. Committed cost = build ₹0.5 Cr + 6 months' running cost ₹0.4 Cr. Full table in backup deck.",
    notes:
      "The business case, on stated assumptions. After ₹0.8 crore a year of running cost, the base case with a 5% lift is about ₹1.15 crore a year; the upside, ₹3.02 crore. The worst case assumes the lift is all low-margin box sales with only 100 contracts: minus ₹0.61 crore. If CNL stops at month six, the committed cost is about ₹0.9 crore. And it scales: the engines run on 3,000 accounts in about four seconds, with no added salespeople, and new brands plug into the same templates.",
  },
  s14: {
    kicker: "What we need",
    title: "To start, we need 5 data extracts",
    asks: ["24 months of invoice lines", "Customer and item masters", "Credit and stock snapshots", "Authorisation list", "Active partners by segment"],
    recap: "Join → Spot → Rank → Route → Prove: running today",
    thanks: "Thank you",
    team: "Team Aurelius",
    notes:
      "To start the pilot we need five data extracts from CNL: 24 months of invoice lines, customer and item masters, credit and stock snapshots, the partner authorisation list, and active partners by segment. With those we replace our synthetic world with CNL's own data. Join, spot, rank, route, prove: it runs today. Thank you; we'd welcome your questions.",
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
    dk1: "1F2937", lt1: "FFFFFF", dk2: "1E293B", lt2: "F3F4F6",
    accent1: "1D4ED8", // blue
    accent2: "15803D", // green
    accent3: "B45309", // amber
    accent4: "4B5563", // muted text
    accent5: "93C5FD", // light blue (dark slides)
    accent6: "9CA3AF", // baseline grey
    hlink: "1D4ED8", folHlink: "6D28D9",
  },
};
const H = THEME.colors; // hex, only for chart and line options that need hex

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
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
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.7, w: 12.33, h: 0.95, fontSize: 28, bold: true, color: C.text1, valign: "top", align: "left", margin: 0 }, text: "" } },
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
  s.addText(text, { isTextBox: true, margin: 0, valign: "top", color: C.text1, fontSize: 16, objectName: nm("text"), ...o });
}
function box(s, o, fill = C.background2, extra = {}) {
  s.addShape(SH.roundRect, { rectRadius: 0.08, fill: { color: fill, ...(extra.fillT != null ? { transparency: extra.fillT } : {}) }, line: extra.line || { type: "none" }, objectName: nm("panel"), ...o });
}
// a filled shape carrying centred text (diagram node)
function node(s, text, o, fill = C.background2, color = C.text1, extra = {}) {
  s.addText(text, { shape: o.shape || SH.roundRect, rectRadius: 0.08, fill: { color: fill, ...(extra.fillT != null ? { transparency: extra.fillT } : {}) }, line: extra.line || { type: "none" }, color, fontSize: 16, bold: true, align: "center", valign: "middle", margin: 0.05, objectName: nm("node"), ...o });
}
function circleNum(s, n, x, y, d = 0.45, fill = C.accent1, fs = 18) {
  s.addText(String(n), { shape: SH.ellipse, x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" }, color: C.background1, bold: true, fontSize: fs, align: "center", valign: "middle", margin: 0, objectName: nm("num") });
}
function arrow(s, x, y, w = 0.45, h = 0.4, color = C.accent6) {
  s.addShape(SH.rightArrow, { x, y, w, h, fill: { color }, line: { type: "none" }, objectName: nm("arrow") });
}
function line(s, x1, y1, x2, y2, color = H.accent6) {
  s.addShape(SH.line, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1) || 0.01, h: Math.abs(y2 - y1) || 0.01, flipV: y2 < y1, line: { color, width: 2.5, endArrowType: "triangle" }, objectName: nm("connector") });
}
const TAGC = { REAL: C.accent1, SYNTHETIC: C.accent4, ASSUMPTIONS: C.accent3 };
function tagPill(s, label, x, y) {
  const w = 0.35 + label.length * 0.115;
  s.addText(label, { shape: SH.roundRect, rectRadius: 0.06, x, y, w, h: 0.36, fill: { color: TAGC[label.split(" ")[0]] || C.accent4 }, line: { type: "none" }, color: C.background1, bold: true, fontSize: 14, align: "center", valign: "middle", margin: 0, objectName: nm("tag") });
  return w;
}
function tracker(s, active) {
  let x = 0.5;
  TRACKER.forEach((t, i) => {
    const w = 0.35 + t.length * 0.1;
    const on = i + 1 === active;
    s.addText(t, { shape: SH.roundRect, rectRadius: 0.06, x, y: 0.22, w, h: 0.34, fill: { color: on ? C.accent1 : C.background2 }, line: { type: "none" }, color: on ? C.background1 : C.accent4, bold: on, fontSize: 14, align: "center", valign: "middle", margin: 0, objectName: nm("tracker") });
    x += w + 0.12;
  });
}
function topTag(s, label) {
  const w = 0.35 + label.length * 0.1;
  s.addText(label, { shape: SH.roundRect, rectRadius: 0.06, x: 0.5, y: 0.22, w, h: 0.34, fill: { color: C.background1 }, line: { color: C.accent4, width: 0.75 }, color: C.accent4, fontSize: 14, align: "center", valign: "middle", margin: 0, objectName: nm("tag") });
}
function source(s, text, y = 6.62) {
  tx(s, text, { x: 0.5, y, w: 12.33, h: 0.38, fontSize: 10, color: C.accent4 });
}
function shot(s, file, x, y, w, h, alt) {
  s.addImage({ path: IMG(file), x, y, w, h, altText: alt, objectName: nm("screenshot") });
  s.addShape(SH.rect, { x, y, w, h, fill: { type: "none" }, line: { color: H.accent6, width: 0.75 }, objectName: nm("frame") });
}
function newSlide(section, master = "CONTENT") {
  return pres.addSlide({ masterName: master, sectionTitle: section });
}
function barChart(s, { x, y, w, h, labels, values, colors, fmt, min = 0, max, catSize = 16, extra = {} }) {
  s.addChart(pres.ChartType.bar, [{ name: "Value", labels, values }], {
    x, y, w, h, barDir: "col", chartColors: colors, barGapWidthPct: 50,
    showValue: true, dataLabelFormatCode: fmt, dataLabelPosition: "outEnd", dataLabelFontSize: 20, dataLabelFontBold: true, dataLabelColor: H.dk1, dataLabelFontFace: "Arial",
    valAxisHidden: true, valAxisMinVal: min, valAxisMaxVal: max, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    catAxisLabelColor: H.dk1, catAxisLabelFontSize: catSize, catAxisLabelFontFace: "Arial", catAxisLineShow: true, catAxisLineColor: H.accent6,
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
  tx(s, d.kicker, { x: 0.6, y: 0.6, w: 12.1, h: 0.4, fontSize: 16, bold: true, color: C.accent5, charSpacing: 1 });
  s.addText(d.title, { placeholder: "title" });
  tx(s, d.oneLiner, { x: 0.6, y: 2.4, w: 10.5, h: 1.0, fontSize: 28, color: C.background2 });
  box(s, { x: 0.6, y: 3.8, w: 11.2, h: 1.6 }, C.background1, { fillT: 90 });
  tx(s, d.stat, { x: 0.9, y: 3.85, w: 3.0, h: 1.5, fontSize: 60, bold: true, color: C.accent5, valign: "middle" });
  tx(s, d.statLabel, { x: 4.0, y: 4.0, w: 7.6, h: 0.5, fontSize: 24, color: C.background1 });
  tagPill(s, d.statTag, 4.0, 4.75);
  tx(s, d.team, { x: 0.6, y: 6.0, w: 8, h: 0.4, fontSize: 22, bold: true, color: C.background1 });
  tx(s, d.members, { x: 0.6, y: 6.5, w: 12, h: 0.35, fontSize: 16, color: C.background2 });
  s.addNotes(d.notes);
}

function s2() {
  const d = SLIDES.s2;
  const s = newSlide("Opening");
  s.addText(d.title, { placeholder: "title" });
  // customer -> three silos -> missing parts
  node(s, d.customer, { shape: SH.ellipse, x: 0.5, y: 2.85, w: 1.7, h: 1.7, fontSize: 18 }, C.accent1, C.background1);
  const sy = [1.9, 3.25, 4.6];
  sy.forEach((y, i) => {
    line(s, 2.2, 3.7, 3.25, y + 0.42);
    node(s, d.silos[i], { x: 3.3, y, w: 2.5, h: 0.85, fontSize: 18 });
    s.addShape(SH.line, { x: 5.8, y: y + 0.42, w: 0.65, h: 0, line: { color: H.accent6, width: 2, dashType: "dash" }, objectName: nm("connector") });
  });
  node(s, d.gap, { x: 6.45, y: 1.9, w: 1.75, h: 3.55, fontSize: 18 }, C.accent3, C.accent3, { fillT: 88, line: { color: H.accent3, width: 1.5, dashType: "dash" } });
  // two numbers
  box(s, { x: 8.6, y: 1.9, w: 4.23, h: 1.65 }, C.accent1, { fillT: 90 });
  tx(s, d.stat1, { x: 8.8, y: 1.98, w: 3.9, h: 0.75, fontSize: 36, bold: true, color: C.accent1 });
  tx(s, d.stat1Label, { x: 8.8, y: 2.78, w: 3.9, h: 0.65, fontSize: 16 });
  box(s, { x: 8.6, y: 3.8, w: 4.23, h: 1.65 }, C.accent1, { fillT: 90 });
  tx(s, d.stat2, { x: 8.8, y: 3.88, w: 3.9, h: 0.75, fontSize: 36, bold: true, color: C.accent1 });
  tx(s, d.stat2Label, { x: 8.8, y: 4.68, w: 3.9, h: 0.65, fontSize: 16 });
  node(s, d.ask, { x: 0.5, y: 5.8, w: 12.33, h: 0.65, fontSize: 20 }, C.accent1, C.background1);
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
    s.addText([{ text: st.n, options: { fontSize: 26, bold: true, breakLine: true } }, { text: st.d, options: { fontSize: 16 } }],
      { shape: SH.roundRect, rectRadius: 0.1, x, y: 2.05, w, h: 2.1, fill: { color: C.background2 }, line: { type: "none" }, color: C.text1, align: "center", valign: "middle", margin: 0.1, objectName: nm("step") });
    circleNum(s, i + 1, x + w / 2 - 0.25, 1.8, 0.5);
    if (i < 4) arrow(s, x + w + 0.05, 2.9, 0.3, 0.4);
    node(s, st.ask, { x: x + 0.35, y: 4.4, w: w - 0.7, h: 0.45, fontSize: 16 }, C.accent1, C.accent1, { fillT: 88 });
  });
  node(s, d.proto, { x: 0.5, y: 5.3, w: 12.33, h: 0.9, fontSize: 22 }, C.accent1, C.background1);
  tagPill(s, "SYNTHETIC", 0.5, 6.35);
  tracker(s, 0);
  s.addNotes(d.notes);
}

function s4() {
  const d = SLIDES.s4;
  pres.addSection({ title: "1 Model the data" });
  const s = newSlide("1 Model the data");
  tracker(s, 1);
  s.addText(d.title, { placeholder: "title" });
  const ry = [1.95, 3.15, 4.35];
  d.records.forEach((r, i) => {
    const y = ry[i];
    box(s, { x: 0.5, y, w: 3.6, h: 1.0 }, C.background2, r.ok ? {} : { line: { color: H.accent3, width: 1.5 } });
    tx(s, r.div, { x: 0.7, y: y + 0.1, w: 3.3, h: 0.4, fontSize: 18, bold: true });
    tx(s, r.st, { x: 0.7, y: y + 0.52, w: 3.3, h: 0.38, fontSize: 16, color: r.ok ? C.accent2 : C.accent3, bold: true });
    line(s, 4.15, y + 0.5, 5.25, 3.65, r.ok ? H.accent2 : H.accent3);
  });
  node(s, d.result, { x: 5.3, y: 2.95, w: 2.4, h: 1.4, fontSize: 22 }, C.accent1, C.background1);
  d.rules.forEach((t, i) => node(s, t, { x: 0.5 + i * 4.18, y: 5.75, w: 3.97, h: 0.6, fontSize: 16 }, C.accent1, C.accent1, { fillT: 88 }));
  box(s, { x: 8.3, y: 1.95, w: 4.53, h: 3.4 }, C.accent2, { fillT: 90 });
  tx(s, d.stat, { x: 8.5, y: 2.15, w: 4.1, h: 1.2, fontSize: 60, bold: true, color: C.accent2 });
  tx(s, d.statLabel, { x: 8.5, y: 3.45, w: 4.1, h: 0.8, fontSize: 20 });
  tagPill(s, "SYNTHETIC", 8.5, 4.6);
  s.addNotes(d.notes);
}

function s5() {
  const d = SLIDES.s5;
  pres.addSection({ title: "2 Detect" });
  const s = newSlide("2 Detect");
  tracker(s, 2);
  s.addText(d.title, { placeholder: "title" });
  d.engines.forEach((e, i) => {
    const x = 0.5 + i * 4.18;
    circleNum(s, i + 1, x, 1.85, 0.55, C.accent1, 20);
    tx(s, e, { x: x + 0.7, y: 1.85, w: 3.3, h: 0.55, fontSize: 20, bold: true, valign: "middle" });
  });
  tx(s, d.site, { x: 0.5, y: 2.75, w: 6, h: 0.45, fontSize: 20, bold: true });
  const sq = 0.78, g = 0.12, gx = 0.5, gy = 3.35;
  for (let i = 0; i < 9; i++) {
    const own = i < 6, x = gx + (i % 3) * (sq + g), y = gy + Math.floor(i / 3) * (sq + g);
    if (own) s.addShape(SH.roundRect, { rectRadius: 0.06, x, y, w: sq, h: sq, fill: { color: C.accent2 }, line: { type: "none" }, objectName: nm("owned") });
  }
  // the three missing squares, labelled
  d.missing.forEach((m, i) => {
    s.addShape(SH.roundRect, { rectRadius: 0.06, x: gx + i * (sq + g), y: gy + 2 * (sq + g), w: sq, h: sq, fill: { color: C.accent3, transparency: 85 }, line: { color: H.accent3, width: 1.5 }, objectName: nm("missing") });
  });
  tx(s, d.owned, { x: 3.4, y: 3.35, w: 2.5, h: 0.5, fontSize: 22, bold: true, color: C.accent2 });
  tx(s, "Missing: " + d.missing.join(", "), { x: 3.4, y: 4.95, w: 2.5, h: 0.85, fontSize: 20, bold: true, color: C.accent3 });
  arrow(s, 6.0, 4.25, 0.85, 0.6, C.accent3);
  box(s, { x: 7.1, y: 3.35, w: 5.73, h: 2.4 }, C.accent2, { fillT: 90, line: { color: H.accent2, width: 1.5 } });
  tx(s, d.card, { x: 7.35, y: 3.55, w: 5.3, h: 0.5, fontSize: 24, bold: true, color: C.accent2 });
  tx(s, d.cardValue, { x: 7.35, y: 4.25, w: 5.3, h: 0.6, fontSize: 32, bold: true });
  tx(s, d.cardProfit, { x: 7.35, y: 4.95, w: 5.3, h: 0.5, fontSize: 22 });
  tagPill(s, "SYNTHETIC", 7.1, 5.95);
  s.addNotes(d.notes);
}

function s6() {
  const d = SLIDES.s6;
  const s = newSlide("2 Detect");
  tracker(s, 2);
  s.addText(d.title, { placeholder: "title" });
  tagPill(s, d.tag, 0.5, 1.75);
  tx(s, d.chartTitle, { x: 0.5, y: 2.3, w: 7, h: 0.45, fontSize: 20, bold: true });
  barChart(s, { x: 0.5, y: 2.8, w: 7.0, h: 3.7, labels: d.labels, values: d.values, colors: [H.accent6, H.accent1], fmt: '0.00"%"', max: 10.2, catSize: 18 });
  box(s, { x: 8.1, y: 2.3, w: 4.73, h: 2.3 }, C.accent1, { fillT: 90 });
  tx(s, d.big, { x: 8.35, y: 2.45, w: 4.3, h: 1.1, fontSize: 60, bold: true, color: C.accent1 });
  tx(s, d.bigLabel, { x: 8.35, y: 3.7, w: 4.3, h: 0.5, fontSize: 18 });
  node(s, d.caveat, { x: 8.1, y: 4.9, w: 4.73, h: 1.0, fontSize: 18 }, C.accent3, C.accent3, { fillT: 88 });
  source(s, d.source);
  s.addNotes(d.notes);
}

function s7() {
  const d = SLIDES.s7;
  const s = newSlide("2 Detect");
  tracker(s, 2);
  s.addText(d.title, { placeholder: "title" });
  tagPill(s, d.tag, 0.5, 1.75);
  tx(s, d.chartTitle, { x: 0.5, y: 2.3, w: 7.3, h: 0.45, fontSize: 20, bold: true });
  barChart(s, { x: 0.5, y: 2.8, w: 7.3, h: 3.7, labels: d.labels, values: d.values, colors: [H.accent6, H.accent6, H.accent1], fmt: '0"%"', max: 118, catSize: 16 });
  box(s, { x: 8.3, y: 2.3, w: 4.53, h: 2.3 }, C.accent1, { fillT: 90 });
  tx(s, d.big, { x: 8.55, y: 2.45, w: 4.1, h: 1.0, fontSize: 52, bold: true, color: C.accent1 });
  tx(s, d.bigLabel, { x: 8.55, y: 3.55, w: 4.1, h: 0.9, fontSize: 18 });
  node(s, d.caveat, { x: 8.3, y: 4.9, w: 4.53, h: 1.0, fontSize: 18 }, C.accent3, C.accent3, { fillT: 88 });
  source(s, d.source);
  s.addNotes(d.notes);
}

function s8() {
  const d = SLIDES.s8;
  pres.addSection({ title: "3 Capture and route" });
  const s = newSlide("3 Capture and route");
  tracker(s, 3);
  s.addText(d.title, { placeholder: "title" });
  // visual equation
  const bw = [2.1, 1.7, 2.2, 2.7], ow = [0.9, 0.55, 0.9, 0];
  let x = 0.5;
  d.eq.forEach((b, i) => {
    node(s, b.t, { x, y: 1.85, w: bw[i], h: 0.9, fontSize: 20 }, C.accent1, C.background1);
    x += bw[i];
    if (b.op) { tx(s, b.op, { x, y: 1.85, w: ow[i], h: 0.9, fontSize: 26, bold: true, color: C.accent1, align: "center", valign: "middle" }); x += ow[i]; }
  });
  // worked example chart
  tx(s, d.chartTitle, { x: 0.5, y: 3.05, w: 4.2, h: 0.4, fontSize: 18, bold: true });
  barChart(s, { x: 0.5, y: 3.45, w: 4.2, h: 3.05, labels: d.chartLabels, values: d.chartValues, colors: [H.accent2, H.accent6], fmt: '"₹"#,##0', max: 1080, catSize: 16 });
  // funnel of safety checks -> ranked list
  s.addShape(SH.trapezoid, { x: 5.2, y: 3.05, w: 4.4, h: 3.45, flipV: true, fill: { color: C.background2 }, line: { type: "none" }, objectName: nm("funnel") });
  tx(s, d.checksHead, { x: 5.2, y: 3.1, w: 4.4, h: 0.4, fontSize: 18, bold: true, align: "center" });
  const cw = [3.6, 3.6, 3.4, 3.4, 3.4, 3.4, 2.4];
  // two per row, narrowing
  const rows = [[0, 1], [2, 3], [4, 5], [6]];
  rows.forEach((r, ri) => {
    const y = 3.6 + ri * 0.68;
    const rowW = cw[r[0]], cx = 7.4 - rowW / 2;
    r.forEach((ci, k) => {
      const w = r.length === 2 ? rowW / 2 - 0.05 : rowW;
      node(s, d.checks[ci], { x: cx + k * (rowW / 2 + 0.05), y, w, h: 0.52, fontSize: 14 }, C.background1, C.text1, { line: { color: H.accent6, width: 0.75 } });
    });
  });
  arrow(s, 9.75, 4.55, 0.8, 0.5, C.accent2);
  node(s, d.result, { x: 10.7, y: 4.1, w: 2.13, h: 1.4, fontSize: 20 }, C.accent2, C.background1);
  s.addNotes(d.notes);
}

function s9() {
  const d = SLIDES.s9;
  const s = newSlide("3 Capture and route");
  tracker(s, 3);
  s.addText(d.title, { placeholder: "title" });
  const cw = 2.12;
  d.ladder.forEach((l, i) => {
    const x = 0.5 + i * (cw - 0.08);
    const late = i >= 4;
    s.addText(l.t, { shape: SH.chevron, x, y: 2.0, w: cw, h: 0.85, fill: { color: late ? C.accent3 : C.accent1 }, line: { type: "none" }, color: C.background1, bold: true, fontSize: 20, align: "center", valign: "middle", margin: 0, objectName: nm("sla") });
    tx(s, l.d, { x: x + 0.15, y: 3.0, w: cw - 0.35, h: 0.8, fontSize: 16, align: "center" });
  });
  node(s, d.proof, { x: 0.5, y: 4.55, w: 7.6, h: 1.0, fontSize: 18 }, C.accent3, C.accent3, { fillT: 88 });
  tagPill(s, "SYNTHETIC", 0.5, 5.75);
  node(s, d.partner, { x: 8.5, y: 4.55, w: 4.33, h: 1.0, fontSize: 18 }, C.accent2, C.accent2, { fillT: 88 });
  s.addNotes(d.notes);
}

function s10() {
  const d = SLIDES.s10;
  pres.addSection({ title: "4 Prototype" });
  const s = newSlide("4 Prototype");
  tracker(s, 4);
  s.addText(d.title, { placeholder: "title" });
  const iw = 11.6, ih = iw / (1580 / 510), X0 = 0.85, Y0 = 1.75;
  shot(s, "01_seller_card_crop.png", X0, Y0, iw, ih, "Prototype seller card: Verma Communications, Kaspersky renewal with profit per day of cash, Why text, Accept / Not now + reason / Need Solution Lead");
  tx(s, SCREEN_LABEL, { x: X0, y: Y0 + ih + 0.05, w: 6, h: 0.3, fontSize: 12, italic: true, color: C.accent4 });
  const marks = [[0.195, 0.335], [0.52, 0.66], [0.33, 0.835]];
  marks.forEach(([fx, fy], i) => circleNum(s, i + 1, X0 + fx * iw - 0.25, Y0 + fy * ih - 0.25, 0.5, C.accent3, 20));
  const cwid = 12.33 / 3;
  d.callouts.forEach((c, i) => {
    const x = 0.5 + i * cwid;
    circleNum(s, i + 1, x, 6.0, 0.5, C.accent3, 20);
    tx(s, c, { x: x + 0.65, y: 5.92, w: cwid - 0.8, h: 0.66, fontSize: 18, bold: true, valign: "middle" });
  });
  s.addNotes(d.notes);
}

function s11() {
  const d = SLIDES.s11;
  const s = newSlide("4 Prototype");
  tracker(s, 4);
  s.addText(d.title, { placeholder: "title" });
  const iw = 6.4, ih = iw / (1575 / 507), ih2 = iw / (1575 / 565);
  shot(s, "09_hindi_card_crop.png", 0.5, 1.85, iw, ih, "Prototype card with its reason in Hindi, marked translation pending native-speaker review");
  shot(s, "09b_telugu_card_crop.png", 0.5, 1.85 + ih + 0.15, iw, ih2, "Prototype card with its reason in Telugu, marked translation pending native-speaker review");
  tx(s, SCREEN_LABEL + " · Hindi and Telugu reasons", { x: 0.5, y: 1.85 + ih + 0.15 + ih2 + 0.05, w: iw, h: 0.3, fontSize: 12, italic: true, color: C.accent4 });
  d.items.forEach((it, i) => {
    const y = 1.85 + i * 1.18;
    node(s, it.g, { shape: SH.ellipse, x: 8.1, y, w: 0.95, h: 0.95, fontSize: it.g.length > 2 ? 14 : 26 }, C.accent1, C.background1);
    tx(s, it.sub ? [{ text: it.h, options: { breakLine: true } }, { text: it.sub, options: { fontSize: 14, bold: false, color: C.accent4 } }] : it.h,
      { x: 9.25, y, w: 3.6, h: 0.95, fontSize: 18, bold: true, valign: "middle" });
  });
  s.addNotes(d.notes);
}

function s12() {
  const d = SLIDES.s12;
  pres.addSection({ title: "5 Prove it works" });
  const s = newSlide("5 Prove it works");
  tracker(s, 5);
  s.addText(d.title, { placeholder: "title" });
  const pw = [1.9, 2.3, 3.0, 2.6, 2.75];
  let x = 0.5;
  d.phases.forEach((p, i) => {
    s.addText(p.t, { shape: i === 0 ? SH.homePlate : SH.chevron, x, y: 1.85, w: pw[i], h: 0.8, fill: { color: i === 4 ? C.accent2 : i === 0 ? C.accent4 : C.accent1 }, line: { type: "none" }, color: C.background1, bold: true, fontSize: 16, align: "center", valign: "middle", margin: 0, objectName: nm("phase") });
    tx(s, p.m, { x, y: 2.7, w: pw[i], h: 0.35, fontSize: 14, color: C.accent4, align: "center", bold: true });
    x += pw[i] - 0.1;
  });
  // the split
  node(s, d.treated, { x: 0.5, y: 3.4, w: 5.5, h: 1.1, fontSize: 20 }, C.accent1, C.background1);
  node(s, d.control, { x: 6.05, y: 3.4, w: 3.1, h: 1.1, fontSize: 16 }, C.accent6, C.text1);
  tx(s, d.need, { x: 0.5, y: 4.65, w: 8.65, h: 0.45, fontSize: 20, bold: true });
  tagPill(s, "ASSUMPTIONS", 0.5, 5.2);
  d.gates.forEach((g, i) => {
    const y = 3.4 + i * 1.25;
    node(s, [{ text: g.h + " ", options: { bold: true } }, { text: g.t, options: { bold: false } }], { x: 9.55, y, w: 3.28, h: 1.1, fontSize: 18, align: "center", margin: 0.15 },
      i === 0 ? C.accent2 : C.accent3, i === 0 ? C.accent2 : C.accent3, { fillT: 88 });
  });
  source(s, d.source);
  s.addNotes(d.notes);
}

function s13() {
  const d = SLIDES.s13;
  const s = newSlide("5 Prove it works");
  tracker(s, 5);
  s.addText(d.title, { placeholder: "title" });
  tagPill(s, "ASSUMPTIONS", 0.5, 1.8);
  barChart(s, { x: 0.5, y: 2.25, w: 8.0, h: 4.1, labels: d.chartLabels, values: d.chartValues, colors: [H.accent3, H.accent3, H.accent1, H.accent2], fmt: "+0.00;−0.00", min: -1.5, max: 3.6, catSize: 16, extra: { catAxisLabelPos: "low" } });
  node(s, d.worst, { x: 8.9, y: 2.25, w: 3.93, h: 1.4, fontSize: 18, margin: 0.18 }, C.accent3, C.accent3, { fillT: 88 });
  d.strip.forEach((t, i) => node(s, t, { x: 8.9, y: 3.95 + i * 0.82, w: 3.93, h: 0.66, fontSize: 18 }, C.accent1, C.accent1, { fillT: 88 }));
  source(s, d.source, 6.5);
  s.addNotes(d.notes);
}

function s14() {
  const d = SLIDES.s14;
  pres.addSection({ title: "Close" });
  const s = newSlide("Close", "DARK");
  tx(s, d.kicker, { x: 0.6, y: 0.6, w: 12.1, h: 0.4, fontSize: 16, bold: true, color: C.accent5, charSpacing: 1 });
  s.addText(d.title, { placeholder: "title", fontSize: 44 });
  const aw = (12.13 - 4 * 0.2) / 5;
  d.asks.forEach((a, i) => {
    const x = 0.6 + i * (aw + 0.2);
    box(s, { x, y: 2.4, w: aw, h: 1.9 }, C.background1, { fillT: 90 });
    circleNum(s, i + 1, x + 0.2, 2.55, 0.5, C.accent1, 18);
    tx(s, a, { x: x + 0.2, y: 3.15, w: aw - 0.3, h: 1.05, fontSize: 18, bold: true, color: C.background1 });
  });
  tx(s, d.recap, { x: 0.6, y: 4.6, w: 12.1, h: 0.5, fontSize: 22, color: C.background2 });
  tx(s, d.thanks, { x: 0.6, y: 5.3, w: 12.1, h: 0.9, fontSize: 48, bold: true, color: C.background1 });
  tx(s, d.team, { x: 0.6, y: 6.3, w: 12.1, h: 0.4, fontSize: 18, color: C.background2 });
  s.addNotes(d.notes);
}

(async () => {
  s1(); s2(); s3(); s4(); s5(); s6(); s7(); s8(); s9(); s10(); s11(); s12(); s13(); s14();
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  // Keynote cannot read pptxgenjs's embedded chart workbooks; swap in clean ones (data unchanged).
  require("child_process").execFileSync("uv", ["run", "-q", "--with", "openpyxl", "--with", "lxml", "python", path.join(__dirname, "fix_chart_workbooks.py"), OUT], { stdio: "inherit" });
  console.log("wrote", OUT);
})();
