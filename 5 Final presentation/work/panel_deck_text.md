<!-- Slide number: 1 -->
CNL × E-Cell IIT Bombay · PS1
GapSense
More revenue per customer through solutions and renewals, without adding salespeople
+105%
more correct suggestions than best-sellers
REAL · public UK data, offline test
Team Aurelius
Jitheender Manapuram  ·  Aditya Pallanti  ·  Chharan Emandi  ·  Kushal Emandi

### Notes:
We are Team Aurelius, and this is GapSense. It helps CNL earn more from customers it already has, through complete solutions and renewals, without adding salespeople. It runs today as a working prototype. We will follow the five points the problem statement asks for.

<!-- Slide number: 2 -->
Brands earn most, yet each team sees one slice
Market Entry
Missing parts nobody sees
33.2% vs 3.8%
FY26 segment result: brands vs boxes
Customer
Brand Business
10,000+
Enterprise
channel partners
Ask: more revenue per customer, via solutions
Source: CNL FY26 annual report (audited segment results: Brand Business vs Market Entry, before unallocable and finance costs); Q1 FY26 investor presentation (10,000+ partners).
2

### Notes:
CNL earns far more on brands than on boxes. In FY26, Brand Business earned a 33.2% segment result on its revenue; Market Entry earned 3.8%. But each division sees only its own slice of a customer. If a partner buys cameras from one team, nobody else notices that the site still needs cabling or a maintenance contract. And CNL serves more than 10,000 channel partners, too many to check every account by hand. The problem statement asks for more revenue per B2B customer, moving CNL toward integrated solutions.

<!-- Slide number: 3 -->
1 Model the data
2 Detect
3 Capture & route
4 Prototype
5 Prove it works
Five steps answer the five asks
1
2
3
4
5
Join
one account
Spot
the gaps
Rank
profit first
Route
owner, deadline
Prove
fair test
Ask 1
Ask 2
Ask 3
Ask 3
Ask 5
Ask 4: prototype runs all five today
SYNTHETIC
3

### Notes:
Here is the whole idea in five steps. Join builds one account per company across divisions. Spot finds what each account is missing. Rank puts the most profitable use of CNL's cash first. Route gives every card one owner and a deadline. Prove measures the gain against a control group that never sees GapSense. Each step answers one of the five asks; the chips show which. And ask four, a working prototype, covers all of it: the prototype runs all five steps today, on synthetic data shaped like CNL.

<!-- Slide number: 4 -->
1 Model the data
2 Detect
3 Capture & route
4 Prototype
5 Prove it works
Three division records become one account per company
Market Entry
98.4%
GSTIN match
One account
Brand Business
joined automatically, of 6,754 records
typo → steward
Enterprise
SYNTHETIC
same PAN
Same GSTIN = same registration
Same PAN = same company
No tax ID → steward
4

### Notes:
Step one, join the data. The same partner appears in different divisions under slightly different names. GapSense uses tax IDs. The same GSTIN means the same registration. Characters three to twelve of a GSTIN are the PAN, so the same PAN means the same company. A record with no usable tax ID, or a typo like this one, goes to a person, the data steward. In our synthetic CNL world, 98.4% of 6,754 division records joined automatically, without a person.

<!-- Slide number: 5 -->
1 Model the data
2 Detect
3 Capture & route
4 Prototype
5 Prove it works
Three engines spot what a site is still missing
1
Next product
2
Missing solution parts
3
Renewals due
Andheri office · 40 cameras
6 of 9 owned
Honeywell cabling + AMC
₹1,88,200
Missing: Cabling, AMC, Monitoring
profit ₹40,460
SYNTHETIC
5

### Notes:
Step two, spot the gaps. Three engines run on every account: the next product it is likely to buy, the missing parts of a solution, and renewals that fall due. Here is the Andheri office of Sai Secure Systems, a Mumbai partner: 40 cameras on 3 floors. A surveillance site needs 9 kinds of component. Andheri has 6. Cabling, the maintenance contract and monitoring are missing. So GapSense raises one card: Honeywell cabling plus AMC, worth ₹1,88,200, with about ₹40,460 of gross profit.

<!-- Slide number: 6 -->
1 Model the data
2 Detect
3 Capture & route
4 Prototype
5 Prove it works
About twice as many suggestions bought on public sales data
REAL · public UK sales data, offline test
Share of suggestions that were bought
+105%

### Chart

| Category | Value |
| --- | --- |
| Best-sellers list | 4.21 |
| GapSense | 8.62 |

95% range +91% to +121%
Offline test, not proof of uplift
Source: UCI Online Retail II (CC BY 4.0, DOI 10.24432/C5CG6D). Tuned Jun–Aug 2011, tested 1 Sep–9 Dec 2011; 2,253 customers who bought a new item; 10 never-bought items suggested each.
6

### Notes:
Do the suggestions work? We tested them two ways. First, on real public sales data from UK wholesale. We tuned on June to August 2011 and tested from September to December, suggesting ten items each customer had never bought. With a best-sellers list, 4.21% of suggestions were bought. With GapSense, 8.62%: about twice as many, or 105% more. This is an offline test. It shows GapSense picks better, not that it raises CNL's sales. That proof comes from the pilot.

<!-- Slide number: 7 -->
1 Model the data
2 Detect
3 Capture & route
4 Prototype
5 Prove it works
Sealed blind test: GapSense found every planted pattern
SYNTHETIC · answers sealed before testing
Planted pattern: camera buyers then cabling
65 of 65

### Chart

| Category | Value |
| --- | --- |
| Best-sellers | 58.0 |
| Segment best-sellers | 88.0 |
| GapSense | 100.0 |

big camera sites (40+) with no AMC flagged
Offline test, not proof of uplift
Synthetic CNL world, seed 42: 3,000 accounts (2,547 partners + 453 enterprises), 420 SKUs, 600 projects. Cabling pattern: 78 target accounts.
7

### Notes:
Second, a blind test on our synthetic CNL world. We planted four buying patterns and sealed the answers before testing, so they could not be changed afterwards. One pattern: camera buyers who go on to buy Honeywell cabling. A best-sellers list found 58% of those accounts; best-sellers by segment found 88%; GapSense found 100%. It found all four patterns. And all 65 planted camera sites with 40 or more cameras and no maintenance contract were flagged.

<!-- Slide number: 8 -->
1 Model the data
2 Detect
3 Capture & route
4 Prototype
5 Prove it works
Rank by profit per day of cash
Probability
×  (
Profit
−
Cost of cash
)  ÷
Days cash is out
₹ a day
Safety checks

### Chart

| Category | Value |
| --- | --- |
| ₹1 lakh cabling | 909.0 |
| ₹5 lakh box | 31.0 |

Credit
Stock
Ranked list
Authorisation
STQC cameras
Brand rules
Discount floor
Kill switch
8

### Notes:
Step three, rank. We rank by profit per day of cash: the chance of the sale, times profit minus the cost of the cash tied up, divided by the days the cash is out. Example: a one-lakh cabling order at 28% margin on 30-day terms earns ₹909 a day. A five-lakh enterprise box at 2% margin on 65-day terms earns ₹31 a day. So the smaller order goes first. Before ranking, safety checks hold back risky cards: overdue credit, no stock, no authorisation, and more.

<!-- Slide number: 9 -->
1 Model the data
2 Detect
3 Capture & route
4 Prototype
5 Prove it works
Every card gets one owner and a deadline
T+0
T+1
T+2
T+3
T+7
T+30
Owner assigned
Accept/reject
First contact
Branch head nudged
Solution Lead or sales head
Weekly review
7 days, no action: 4,824 cards escalated
Partner first, 90 days
SYNTHETIC
9

### Notes:
Still step three: route each card to one person. Every card has one owner and a deadline, counted in business days. The seller accepts or rejects with a reason by day one and makes first contact by day two. On day three the branch head is copied. On day seven the card moves to the Solution Lead or a pool. In the prototype, when we moved the clock seven business days with no action, 4,824 cards escalated. Registered partner projects go to that partner first, with 90 days' protection.

<!-- Slide number: 10 -->
1 Model the data
2 Detect
3 Capture & route
4 Prototype
5 Prove it works
The seller sees one card: profit, reason and one tap
![Prototype seller card: Verma Communications, Kaspersky renewal with profit per day of cash, Why text, Accept / Not now + reason / Need Solution Lead](screenshot_184)
1
2
3
Prototype screen · synthetic data
Profit per day of cash
Why, from the account's facts
Accept · Not now · Need Solution Lead
1
2
3
10

### Notes:
Step four, the working prototype. This is one card from a seller's screen. One: the profit per day of cash, which is how the list is ranked. Two: the Why, in plain words built from the account's facts: what is due, the reseller of record, the profit and the terms. Three: one tap to act. Accept, Not now with a reason, or Need Solution Lead to bring in a specialist. The prototype also previews the same list as a WhatsApp digest.

<!-- Slide number: 11 -->
1 Model the data
2 Detect
3 Capture & route
4 Prototype
5 Prove it works
Why sellers and CNL can trust each card
![Prototype card with its reason in Hindi, marked translation pending native-speaker review](screenshot_201)
✓
Numbers checked against data
अ
Hindi and Telugu reasons
native review pending
![Prototype card with its reason in Telugu, marked translation pending native-speaker review](screenshot_203)
PAN
PAN kept private (DPDP)
CCTV
STQC-certified cameras only
Prototype screen · synthetic data · Hindi and Telugu reasons
11

### Notes:
Why trust a card? First, every number in the reason is checked against the data; if a reworded reason gets a number wrong, the plain template is sent instead. Second, reasons come in English, Hindi and Telugu; the Hindi and Telugu text still needs review by native speakers. Third, privacy: a proprietor's PAN is personal data under the DPDP Act, so internal account IDs hide it. Fourth, internet-connected CCTV cameras sold in India must be STQC-certified, so GapSense offers certified cameras only.

<!-- Slide number: 12 -->
1 Model the data
2 Detect
3 Capture & route
4 Prototype
5 Prove it works
A 6-month randomised pilot measures the real lift
Audit
Silent test
Randomised test
Roll-out
Decide
M0
M1
M2–M4
M4–M6
M6
80% get GapSense
20% control, never sees it
Scale if lift ≥15%
≈9,200 accounts
Stop if use <30% after month 2
ASSUMPTIONS
Sizing: detect 20% → 23% of accounts buying a new category; 5% significance, 80% power; 1,840 held out, 7,358 treated.
12

### Notes:
Step five, prove it. We propose a six-month randomised pilot. Month zero is a data audit. Then a silent test, where GapSense scores accounts but shows nothing. Then the randomised test, then roll-out. Eighty percent of accounts get GapSense; twenty percent are a control group that never sees it, chosen at random before any card is shown. To detect a rise from 20% to 23% of accounts buying a new category, we need about 9,200 accounts. We scale only if lift is at least 15%, and stop if use is below 30% after month two.

<!-- Slide number: 13 -->
1 Model the data
2 Detect
3 Capture & route
4 Prototype
5 Prove it works
Base case (assumptions) ₹1.15 Cr a year; ₹0.9 Cr committed if stopped at month 6
ASSUMPTIONS

### Chart

| Category | Value |
| --- | --- |
| Worst (2%) | -0.61 |
| Conservative (2%) | -0.04 |
| Base (5%) | 1.15 |
| Upside (10%) | 3.02 |

Worst: box sales only, 100 contracts
≈4 s for 3,000 accounts (synthetic)
No added salespeople
Brands plug in
Assumptions: ₹500 Cr in-scope base; after ₹0.8 Cr a year running cost; excludes one-time ₹40–60 lakh build. Committed cost = build ₹0.5 Cr + 6 months' running cost ₹0.4 Cr. Full table in backup deck.
13

### Notes:
The business case, on stated assumptions. After ₹0.8 crore a year of running cost, the base case with a 5% lift is about ₹1.15 crore a year; the upside, ₹3.02 crore. The worst case assumes the lift is all low-margin box sales with only 100 contracts: minus ₹0.61 crore. If CNL stops at month six, the committed cost is about ₹0.9 crore. And it scales: the engines run on 3,000 accounts in about four seconds, with no added salespeople, and new brands plug into the same templates.

<!-- Slide number: 14 -->
What we need
To start, we need 5 data extracts
1
2
3
4
5
24 months of invoice lines
Customer and item masters
Credit and stock snapshots
Authorisation list
Active partners by segment
Join → Spot → Rank → Route → Prove: running today
Thank you
Team Aurelius

### Notes:
To start the pilot we need five data extracts from CNL: 24 months of invoice lines, customer and item masters, credit and stock snapshots, the partner authorisation list, and active partners by segment. With those we replace our synthetic world with CNL's own data. Join, spot, rank, route, prove: it runs today. Thank you; we'd welcome your questions.
