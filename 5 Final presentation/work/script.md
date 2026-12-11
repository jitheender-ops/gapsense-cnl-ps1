# GapSense: timed rehearsal script (Team Aurelius, 10-minute panel pitch)

For the IIT Bombay x Creative Newtech (CNL) panel. This script matches the final 14-slide deck in `work/panel_deck_text.md`. Every number comes from `work/facts.md`, with its correction sections applied, and is checked against `work/fact_check.md`. The five data extracts on slide 14 come from the team's deck.

**How to read this script**
- Lines starting with `>` are spoken. Everything else is a stage note.
- `→` marks the transition line. **[HANDOVER]** marks a change of speaker.
- Spoken target: 9:00 to 9:30, leaving a buffer of at least 30 seconds inside 10:00.
- If you are 20 seconds behind at any clock check, say nothing on the "Drop if late" line of the next two slides.

**Words to use, and words never to use**

| Say | Never say |
|---|---|
| control group | holdout |
| share of suggestions that were bought | precision |
| committed cost | maximum loss, at most, capped |
| base case on assumptions | expected gain |
| offline test on public UK data, not proof of uplift | proof that it works, uplift on real data |
| 3,000 accounts | 3,000 partners |
| second in the seller's list today | top five, fourth |

- Never mention decoys.
- The partner hand-over timing and the one-year log retention are **plans, not built**.
- On slide 7, do not say "so we could not tune towards them". Sealing the answers proves they were not changed afterwards. It does not prove the test was blind.

**Speakers and handovers (4 handovers)**

| Slides | Speaker | Handover line at the end |
|---|---|---|
| 1-3 | Jitheender Manapuram (lead) | "Over to Aditya for Join and Spot." |
| 4-7 | Aditya Pallanti | "Chharan will show how we rank and route them." |
| 8-11 | Chharan Emandi | "Kushal will show how we prove it." |
| 12-13 | Kushal Emandi | "Jitheender will close." |
| 14 | Jitheender Manapuram | (none) |

---

## Slide 1 · Title
**Speaker:** Jitheender · **Target:** 0:20 · **Clock at end:** 0:20

**Point:** to the GapSense name, then to the "+105%" tag, then open a hand towards the team names.

> Good morning. We are Team Aurelius: Jitheender, Aditya, Chharan and Kushal.
> This is GapSense. It helps CNL earn more from customers it already has, through full solutions and renewals, without adding salespeople.
> It runs today as a working prototype.
> → Let us start with the problem.

**Drop if late:** "It runs today as a working prototype." (slide 3 says it again)

---

## Slide 2 · Problem
**Speaker:** Jitheender · **Target:** 0:40 · **Clock at end:** 1:00

**Point:** to "33.2% vs 3.8%"; then trace the three division boxes (Market Entry, Brand Business, Enterprise) around the Customer; then tap "Missing parts nobody sees"; then to "10,000+".

> In FY26 audited results, Brand Business earned a segment result of thirty-three point two percent of its revenue. Market Entry, which is most of revenue, earned three point eight percent.
> But each division sees only its own slice of a customer.
> A partner may buy cameras from one team, and nobody else sees that the site still needs cabling.
> CNL has more than ten thousand partners, too many to check by hand.
> The problem statement asks for more revenue per customer, through integrated solutions.
> → Here is our answer, in five steps.

**Drop if late:** "The problem statement asks for more revenue per customer, through integrated solutions." (the Ask line is on the slide)

---

## Slide 3 · Five steps answer the five asks
**Speaker:** Jitheender · **Target:** 0:35 · **Clock at end:** 1:35

**Point:** move left to right along the five numbered steps, tapping each "Ask" chip under its step; finish on the "Ask 4: prototype runs all five today" bar.

> Join builds one account per company across divisions. That is ask one.
> Spot finds what each account is missing. Ask two.
> Rank puts the most profitable use of cash first, and Route gives every card one owner and a deadline. Both answer ask three.
> Prove measures the gain against a control group that never sees GapSense. Ask five.
> Ask four, our prototype, runs all five today, on synthetic data shaped like CNL.
> **[HANDOVER]** → Over to Aditya for Join and Spot.

**Drop if late:** "Spot finds what each account is missing. Ask two." (tap the chip silently)

---

## Slide 4 · Join
**Speaker:** Aditya · **Target:** 0:45 · **Clock at end:** 2:20

**Point:** to the three division records on the left; then along the arrows "Same GSTIN" and "same PAN" into "One account"; then to the "typo → steward" tag; then to "98.4%".

> Step one, join the data. The same partner can appear in several divisions, under slightly different names.
> So GapSense uses tax IDs. The same GST number means the same registration.
> Characters three to twelve of a GST number are the PAN, so the same PAN means the same company.
> Records with no usable tax ID get a likelihood score. Unsure matches, and typos like this one, go to a person, the data steward.
> In our synthetic CNL world, ninety-eight point four percent of six thousand seven hundred fifty-four division records joined with no person involved.
> → Next, what is the account missing?

**Drop if late:** "The same partner can appear in several divisions, under slightly different names." (go from "Step one, join the data." straight to "GapSense uses tax IDs.")

---

## Slide 5 · Spot
**Speaker:** Aditya · **Target:** 0:45 · **Clock at end:** 3:05

**Point:** to the three engine boxes in turn; then to "Andheri office · 40 cameras"; then to the "6 of 9 owned" grid, tapping the three empty squares; then to the card, ₹1,88,200 and "profit ₹40,460".

> Step two, spot the gaps. Three engines look for the next product, missing solution parts, and renewals due.
> Here is the Andheri office of Sai Secure Systems, a Mumbai partner. Forty cameras on three floors.
> A surveillance site needs nine kinds of component. Andheri has six.
> Cabling, the maintenance contract and monitoring are missing.
> Monitoring depends on Zicom, which is still a proposed acquisition.
> So GapSense raises one card: Honeywell cabling plus maintenance contract.
> Value, one lakh eighty-eight thousand two hundred rupees. Estimated gross profit, forty thousand four hundred sixty rupees.
> → Do these suggestions work? We tested them two ways.

**Drop if late:** "Monitoring depends on Zicom, which is still a proposed acquisition." (the card itself is cabling plus maintenance, so nothing else depends on this line)

---

## Slide 6 · Real test
**Speaker:** Aditya · **Target:** 0:40 · **Clock at end:** 3:45

**Point:** to the REAL label; then to the best-sellers bar (4.21), then the GapSense bar (8.62); then to "+105%"; end on "Offline test, not proof of uplift".

> First, real public sales data from UK wholesale.
> We tuned on June to August twenty eleven, and tested on the months after, suggesting ten items each customer had never bought.
> With a best-seller list, four point two one percent of suggestions were bought.
> With GapSense, eight point six two percent. About twice as many: one hundred and five percent more.
> The simpler method we use for CNL-style data still scored seventy-two percent higher.
> This is an offline test on public UK data, not proof of uplift. That proof comes from the pilot.
> → Second, a sealed blind test.

**Drop if late:** "We tuned on June to August twenty eleven, and tested on the months after, suggesting ten items each customer had never bought." (it is in the source line)

---

## Slide 7 · Sealed blind test
**Speaker:** Aditya · **Target:** 0:35 · **Clock at end:** 4:20

**Point:** to the SYNTHETIC label and "answers sealed before testing"; then up the three bars, 58 → 88 → 100; then to "65 of 65".

> On our synthetic CNL world, we planted four buying patterns, and sealed the answers before testing.
> One pattern: camera buyers who go on to buy Honeywell cabling, across seventy-eight target accounts.
> A best-seller list found fifty-eight percent of them. Best-sellers by segment found eighty-eight percent. GapSense found all of them, and all four patterns.
> And all sixty-five planted camera sites with forty or more cameras and no maintenance contract were flagged.
> **[HANDOVER]** → Finding gaps is half the job. Chharan will show how we rank and route them.

**Drop if late:** "Finding gaps is half the job." (go straight to "Chharan will show…")

---

## Slide 8 · Rank
**Speaker:** Chharan · **Target:** 0:55 · **Clock at end:** 5:15

**Point:** trace the formula boxes left to right (Probability × (Profit − Cost of cash) ÷ Days cash is out); then to the two bars, ₹909 against ₹31; then run a finger along the safety-check chips into "Ranked list".

> Thanks. Step three: rank by profit per day of cash.
> That is the chance of the sale, times the profit left after the cost of the cash, divided by the days the cash is out. Cash costs nine percent a year.
> If both sales are certain: a one-lakh cabling order, at an assumed twenty-eight percent margin on thirty-day terms, earns nine hundred nine rupees a day.
> A five-lakh enterprise box, at two percent on sixty-five-day terms, earns thirty-one rupees a day. So the smaller order goes first.
> Before ranking, safety checks hold back risky cards: credit, stock, authorisation, STQC cameras, brand rules, a discount floor, and a Finance kill switch.
> An account over thirty days past due gets "collect first".
> → Next, each card goes to one person.

**Drop if late:** "An account over thirty days past due gets 'collect first'."

---

## Slide 9 · Route
**Speaker:** Chharan · **Target:** 0:50 · **Clock at end:** 6:05

**Point:** walk along the timeline T+0 → T+1 → T+2 → T+3 → T+7 → T+30, stopping hard on T+7; then to "7 days, no action: 4,824 cards escalated"; then to "Partner first, 90 days".

> Every card has one owner and a deadline, counted in business days.
> By day one, the seller accepts it, or rejects it with a reason. By day two, first contact. On day three, the branch head is copied.
> On day seven, with no action, it moves to the Solution Lead, or to the branch sales head.
> When we moved the prototype's clock seven business days with no action, four thousand eight hundred twenty-four cards escalated.
> On day thirty, a stale card goes to the weekly review.
> Registered partner projects go to that partner first, with ninety days of protection from registration. The timed hand-over to another partner is a plan, not built yet.
> → So what does the seller actually see?

**Drop if late:** "On day thirty, a stale card goes to the weekly review." (point to T+30 silently)

---

## Slide 10 · Seller's card
**Speaker:** Chharan · **Target:** 0:30 · **Clock at end:** 6:35

**Point:** to the card screenshot as a whole; then to callout 1 (profit per day of cash), callout 2 (Why) and callout 3 (the three buttons), in order.

> Step four, the working prototype. This is one card from a seller's screen.
> One: the profit per day of cash, which is how the list is ranked.
> Two: the Why, in plain words, built from the account's facts.
> Three: one tap to act. Accept. Not now, with a reason. Or Need Solution Lead, to bring in a specialist.
> → Why should sellers, and CNL, trust that card?

**Drop if late:** "This is one card from a seller's screen." (the screenshot says it)

---

## Slide 11 · Trust
**Speaker:** Chharan · **Target:** 0:35 · **Clock at end:** 7:10

**Point:** to the ✓ "Numbers checked" icon; then to the Hindi and Telugu screenshots and their "native review pending" tag; then to the PAN icon; then to the CCTV icon.

> First, numbers. If a language model rewords a reason, every number is checked against the data. If one is wrong, the plain template is sent instead.
> Second, reasons come in English, Hindi and Telugu. The Hindi and Telugu still need native-speaker review.
> Third, privacy. A proprietor's PAN is personal data under DPDP, so internal account IDs hide it.
> Fourth, the rules require STQC certification for internet-connected CCTV cameras, so GapSense offers certified cameras only.
> **[HANDOVER]** → Kushal will show how we prove it.

**Drop if late:** "If one is wrong, the plain template is sent instead."

---

## Slide 12 · Pilot
**Speaker:** Kushal · **Target:** 0:50 · **Clock at end:** 8:00

**Point:** along the phase bar M0 → M1 → M2–M4 → M4–M6 → M6; then to the 80% / 20% split, resting on "20% control, never sees it"; then to "≈9,200 accounts"; then to "Scale if lift ≥15%" and "Stop if use <30% after month 2".

> Thanks. Step five, prove it, with a six-month randomised pilot.
> Month zero is a data audit, then a silent test where GapSense shows nothing, then the randomised test and roll-out.
> Twenty percent of accounts are a control group that never sees it, chosen at random before any card is shown.
> To detect a rise from twenty to twenty-three percent of accounts buying a new category, we need about nine thousand two hundred accounts.
> We scale only if lift is fifteen percent or more, with the confidence range above zero, margins no worse, and weekly use of fifty to sixty percent.
> We stop if use is below thirty percent after month two.
> → What could it be worth? These numbers rest on assumptions.

**Drop if late:** "Month zero is a data audit, then a silent test where GapSense shows nothing, then the randomised test and roll-out." (point along the phase bar silently)

---

## Slide 13 · Business case and scale
**Speaker:** Kushal · **Target:** 1:00 · **Clock at end:** 9:00

**Point:** to the ASSUMPTIONS label first; then to the four bars, Base (+1.15) and Upside (+3.02) first, then Worst (−0.61) and Conservative (−0.04); then to the committed cost in the title; then to "≈4 s, 3,000 accounts" and "No added salespeople".

> On assumptions, not results: five hundred crore rupees of in-scope sales, and eighty lakh rupees a year of running cost.
> After that cost, the base case on assumptions, a five percent lift, is about one point one five crore a year. The upside, a ten percent lift, is three point zero two crore.
> The worst case puts all the lift in low-margin box sales, with only one hundred contracts: minus zero point six one crore.
> The conservative case, a two percent lift, is about breakeven.
> The base case leaves out the one-time build of forty to sixty lakh rupees.
> If CNL stops at month six, the committed cost is about zero point nine crore: the build at its midpoint, plus six months of running cost.
> The engines run on three thousand accounts in about four seconds, with no added salespeople.
> **[HANDOVER]** → Jitheender will close.

**Drop if late:** "The conservative case, a two percent lift, is about breakeven." (keep the bar on screen and point to it silently)

---

## Slide 14 · Close
**Speaker:** Jitheender · **Target:** 0:25 · **Clock at end:** 9:25

**Point:** count the five numbered extracts on your fingers as you read them; then to "Join → Spot → Rank → Route → Prove: running today"; then face the panel for "Thank you".

> To start the pilot, we need five data extracts from CNL.
> Twenty-four months of invoice lines. Customer and item masters. Credit and stock snapshots. The partner authorisation list. And active partners by segment.
> With those, we replace our synthetic world with CNL's own data.
> Join, spot, rank, route, prove. It runs today. Thank you. We welcome your questions.

**Drop if late:** "With those, we replace our synthetic world with CNL's own data."

---

## Demo option: 90-second live demo in place of slides 10 and 11

**Who:** Chharan speaks; Kushal drives the laptop. Both browser tabs are logged in before the pitch: tab 1 as `s.rao`, tab 2 as `head`.

**Before the pitch**
- Run the demo on a fresh copy of the world, as the screenshots were, and restore it before every rehearsal: "Advance time" moves thousands of cards.
- **Do not press "Run engines" live.** It is not needed. (The duplicate-card bug after a registration was fixed on 11 Dec.)
- Do not register a project during the demo at all. It is not needed for this path.
- Slide 9 already states the 4,824 escalated cards from the screenshot copy. A live run can show a different number, so in the demo read the number off the screen or do not say one.

**Change to slide 9:** its last line becomes "→ Let me show you what the seller actually sees, live." Then skip slides 10 and 11, and go to slide 12 after the demo.

**Make room:** slides 10 and 11 (about 1:05) give way to 1:30 of demo, so leave out the "Drop if late" lines of slides 2, 4, 6, 8 and 12 (76 words, about 0:33).

**Click path and spoken text (target 1:30)**

1. **Tab 1, `s.rao` → Today.**
   > This is the live prototype, logged in as the seller, S Rao. This is Today, the seller's short list.
   > The Andheri card is here, second in the list for the day.
2. **Click Sai's account (Sai Secure Systems).**
   > This is Sai's account. Two division records joined on their own. The third, with the mistyped GST number, waits for the data steward.
   > Here is the Andheri site. Six of nine parts are owned.
   > And here is the Why, built from the account's facts. If a language model rewords it, every number is checked against the data.
   > It also comes in Hindi and Telugu, still under native-speaker review.
3. **Tab 2, `head` → dashboard → "Advance time" → +7 business days.**
   > Now the head's dashboard. I move the clock forward seven business days, with no seller action.
   > The cards move to the Solution Lead, or to the branch sales head. This is the escalated count.
   > Internal account IDs hide the PAN, and only STQC-certified cameras are offered.
   > **[HANDOVER]** → Kushal will show how we prove it.

**If anything fails:** say "Let me show you the slides instead", go to slide 10, and say slides 10 and 11 with their "Drop if late" lines left out.

---

## Timing check (140 words a minute)

Spoken words are the `>` lines only, with stage marks (`→`, **[HANDOVER]**) not counted. Numbers are written as words so that the count matches what is said.

| Slide | Speaker | Words | Time at 140 wpm | Target | Clock at end (target) |
|---|---|---|---|---|---|
| 1 · Title | Jitheender | 45 | 0:19 | 0:20 | 0:20 |
| 2 · Problem | Jitheender | 91 | 0:39 | 0:40 | 1:00 |
| 3 · Five steps answer the five asks | Jitheender | 79 | 0:34 | 0:35 | 1:35 |
| 4 · Join | Aditya | 101 | 0:43 | 0:45 | 2:20 |
| 5 · Spot | Aditya | 100 | 0:43 | 0:45 | 3:05 |
| 6 · Real test | Aditya | 97 | 0:42 | 0:40 | 3:45 |
| 7 · Sealed blind test | Aditya | 86 | 0:37 | 0:35 | 4:20 |
| 8 · Rank | Chharan | 127 | 0:54 | 0:55 | 5:15 |
| 9 · Route | Chharan | 117 | 0:50 | 0:50 | 6:05 |
| 10 · Seller's card | Chharan | 66 | 0:28 | 0:30 | 6:35 |
| 11 · Trust | Chharan | 81 | 0:35 | 0:35 | 7:10 |
| 12 · Pilot | Kushal | 121 | 0:52 | 0:50 | 8:00 |
| 13 · Business case and scale | Kushal | 143 | 1:01 | 1:00 | 9:00 |
| 14 · Close | Jitheender | 58 | 0:25 | 0:25 | 9:25 |
| **Total** | | **1,312** | **9:22** | **9:25** | buffer 0:35 |

**Demo variant:** the demo's spoken text is 149 words (1:04 of speech; the rest of the 1:30 is clicking and pointing). Slides 10 and 11 (147 words) go, the five drop lines remove 76, and slide 9's new last line adds 3. Spoken total in this variant: 1,241 words = 8:52 of speech. Target clock: slide 2 0:35 · slide 4 0:40 · slide 6 0:30 · slide 8 0:50 · slide 9 0:50 · slide 12 0:45, demo 1:30, others unchanged: 9:20 in all, a 0:40 buffer.

Spoken total 1,312 words, within the 1,330 limit: 9:22 at 140 words a minute. Targets are rounded to the nearest 5 seconds and add up to 9:25, leaving 0:35. If the clock reads past 9:10 at the end of slide 13, leave out slide 14's "Drop if late" line.
