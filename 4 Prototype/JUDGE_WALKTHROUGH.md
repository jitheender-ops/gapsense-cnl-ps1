# GapSense: walkthrough for judges (one page)

All data is **synthetic** (the banner says so). Everything runs offline on this laptop.

## Start it
```bash
cd "4 Prototype"
./run_demo.sh --fresh     # rebuilds the demo world (about 25 s), starts backend + frontend
```
Open **http://localhost:5179** and click any demo account to sign in (no password in the demo build).
`--fresh` resets the demo clock to **Tue 8 Dec 2026** and every card to new. Use it before each run-through.

| Click | User ID (password sign-in only) | What to look at |
|---|---|---|
| **Partner** (Sai Secure Systems) | `sai` | Design a site, register it, see protected projects |
| **Seller** (Mumbai) | `s.rao` | Today's ranked cards, WhatsApp preview, Hindi and Telugu |
| **Solution Lead** | `sl.surveillance` | Cards escalated to them after 7 business days |
| **Sales head** | `head` | Dashboard, Advance time, escalated cards in Today, Evidence |
| **Finance** | `fin` | Steward queue (merge fixes), audit chain check, credit kill switch |

## The 5-minute path (every step checked on 11 Dec)
1. **Join** (**Sales head** or **Seller**, Accounts or Ctrl+K): search "Sai Secure". Two division records (Market Entry by GSTIN, Enterprise by PAN) join into one account automatically; the third (Brand) has a **mistyped GSTIN**, so it waits in the steward queue (**Finance**) with the suggested fix.
2. **Partner designs a site** (**Partner**, Design a site): type a site in your own words, e.g. *"office, 3 floors, 40 cameras, 30-day recording, government"*. The builder returns a certified bill of materials (13 lines for this example) with the partner's recurring share. Register it: protected for 90 days.
3. **Spot and rank** (**Seller**, Today): the **Andheri office** card is second in today's list: 6 of 9 components, no cabling or AMC; ₹1,88,200 order, ₹40,460 gross profit, ₹1,046 per day of working capital. Each card says why it is there.
4. **Route**: open the WhatsApp preview (the same top 5 cards as Today, each with its account), switch Hindi or Telugu, press **Accept** (logged in the audit chain).
5. **Escalate** (**Sales head**, Dashboard, Advance time, +7 business days): untouched cards pass T+3 (nudge) and T+7 (reassigned to the Solution Lead, or to the sales head where the account has none). Press **Act on these in Today** to work the head's share, or click **Solution Lead** to see the Solution Lead's. Do this step after step 3: once the clock moves, Today's list changes.
6. **Prove** (**Sales head**, Evidence): blind test against a sealed truth file (SHA-256 recorded before modelling), item-kNN P@10 11.1% vs popularity 9.0% on the synthetic world, power calculator, business case. The UCI real-data backtest and the trade-off curve for the value weight (default 0.25) show when `backend/data/eval_uci.json` is present (see below).

## Try your own inputs
Nothing is tied to the scripted data. For example:
- **Site text** in plain English, Hinglish, number words or typos: *"godown with forty five camras, 2 flors"*, *"police station with 1,200 cameras, 60 days recording"* (read as a government site). Edit any field the builder read wrong.
- **Registration** with any new end customer and GSTIN. A mistyped GSTIN says which character is wrong; spaces and dashes are fine. A double submit is refused with the existing project.
- **Account search** with partial names, any word order or typos ("Sia Secure").
- **Decisions** on any card (Accept, Not now with a reason, Need Solution Lead, Contacted, Won), and **Advance time** up to 60 business days ahead. The clock only moves forward; `./run_demo.sh --fresh` resets it.
Bad input gets a plain error message, never a crash (344 ad-hoc checks on 11 Dec, no server errors).

## Before the panel
- **Ready check (30 s):** `./run_demo.sh --check` compares the demo world with every number on this page (clock on 8 Dec, Andheri card second at ₹1,88,200 / ₹40,460 / ₹1,046 per day, 13-line BOM, Sai's two joined records and the Brand record in the steward queue, WhatsApp in three languages, sealed truth hash, audit chain). It works on a copy, so it changes nothing. If a line says FAIL, run `./run_demo.sh --fresh`.
- **Real-data evidence (one time):** download *Online Retail II* from https://archive.ics.uci.edu/dataset/502/online+retail+ii, unzip it and put `online_retail_II.xlsx` in `backend/data/uci/` (or leave it in Downloads). The next `./run_demo.sh` builds `backend/data/eval_uci.json` from it and keeps it across rebuilds. The data file is not in the repo (licence and size).
- **Run engines** on the dashboard asks before it runs: it rebuilds every card and changes the counts.
- **Kill switch** (**Finance**, any account): holds that account's new cards at once; cards a seller already accepted or contacted stay with the seller.
- Run `./run_demo.sh --fresh` before each panel so the clock and cards start from 8 Dec, then `./run_demo.sh --check`.

## Checks you can run
```bash
cd "4 Prototype/backend" && .venv/bin/python -m pytest -q    # 265 passed
cd "4 Prototype/frontend" && npm test                        # 18 passed
```
