# GapSense: CNL Innovation Challenge 2026 (Team Aurelius)

Problem Statement 1 for Creative Newtech Ltd (E-Cell IIT Bombay). Final: 12–13 Dec 2026; code freeze Fri 11 Dec, 18:00 IST.

| Folder | What is in it |
|---|---|
| `1 Problem statement/` | The hackathon problem statements PDF (organisers' document: kept locally, not published in this repo) |
| `2 Deck/` | The deck, `CNL_GapSense_PS1_Aurelius.pptx` (source) and `.pdf`, updated 9 Dec with the real UCI re-run (slides 1, 9, A6). The Round 1 versions as submitted are in `Archive/` |
| `3 Research/reports/` | `GapSense engine mechanisms and security.md` (how each engine works, algorithms, evaluation, security); `CNL account brain v6.md` (verified company facts, v6 plan); `CNL wallet share research.md` |
| `3 Research/notes/` | The research notes behind those reports |
| `4 Prototype/` | The working prototype: `backend/` (FastAPI + SQLite + engines), `frontend/` (React), `SPEC.md` (build contract) |
| `5 Final presentation/` | **Panel deck for the final (10 min)**: `GapSense_Panel_Aurelius.pptx` / `.pdf` (14 diagram slides, speaker notes); `GapSense_Rehearsal_Script.md` (timed, 4 speakers, 9:22); `GapSense_Cheat_Sheet.pdf` (numbers + judge Q&A); `GapSense_Backup_Detailed_Aurelius.pptx` (19-slide backup for questions). `screens/` = real prototype screenshots (frontend frozen 10 Dec). `work/` = `facts.md` (the only allowed numbers), `fact_check.md`, `code_review.md` (18 findings; 15 backend ones fixed 11 Dec), `build_deck.js` + `render.sh` (rebuild) |
| `HOW_IT_WORKS.md` | Plain guide to every folder, module, screen and how the pipeline runs |
| `5 Final presentation/GapSense_Judge_Guide_Aurelius.pdf` | Detailed judge-preparation guide: every step, formula, worked number and a large Q&A bank |
| `REVIEW_BRIEF.md` | Brief for an independent reviewer agent, with the 10 Dec fixes at the top |
| `Archive/` | Round 1 deck as submitted (pptx + pdf); earlier drafts: Account Brain PDF and HTML deck, an earlier submission export, and `Gapsende.pdf` (byte-identical copy of the deck PDF) |

## Run the prototype (offline)

New Mac? Follow [`SETUP_MAC.md`](SETUP_MAC.md) for every install step, from Homebrew to the first run.
Testing it? [`TEST_PLAN.md`](TEST_PLAN.md) is a full test plan you can hand to a tester.
Handing testing to an AI agent? Paste [`AGENT_TEST_PROMPT.md`](AGENT_TEST_PROMPT.md); it is fully self-contained.

```bash
cd "4 Prototype" && ./run_demo.sh --fresh     # sets up Python and npm packages the first time, builds the demo world, starts both servers
./run_demo.sh --check                         # before a panel: checks the world matches the judge walkthrough, changes nothing
```

Open http://localhost:5179 and click a demo account (the local demo build signs in with one click; the password form still works, with passwords in `4 Prototype/backend/data/demo_credentials.txt`, owner-only). Judges: see [`4 Prototype/JUDGE_WALKTHROUGH.md`](4%20Prototype/JUDGE_WALKTHROUGH.md).

By hand: `cd "4 Prototype/backend"`, `.venv/bin/python -m scripts.build_world`, then `GAPSENSE_DEV=1 .venv/bin/python -m uvicorn gapsense.api:app --port 8765`; and `cd "4 Prototype/frontend" && npx vite --port 5179`. Backend packages: `backend/requirements.txt` (Python 3.11+). Tests: `.venv/bin/python -m pytest -q` in `backend/`, `npm test` in `frontend/`. One-click sign-in is on only when `GAPSENSE_DEV=1` (plain-http local build); set `GAPSENSE_DEMO_LOGIN=0` to turn it off.
The UCI evidence comes from `backend/data/uci/online_retail_II.xlsx` (CC BY 4.0): `.venv/bin/python -m scripts.backtest_uci data/uci/online_retail_II.xlsx`.

## Where these files used to be (moved 9 Dec 2026)

| Old path | New path |
|---|---|
| `~/claude implementations/gapsense/` | `4 Prototype/` |
| `~/claude implementations/reports/CNL_GapSense_PS1_Aurelius.{pptx,pdf}` | `2 Deck/` |
| `~/claude implementations/reports/{GapSense engine mechanisms and security, CNL account brain v6, CNL wallet share research}.md` | `3 Research/reports/` |
| `~/claude implementations/research_notes/{GapSense engine mechanisms and security, CNL wallet share research}/` | `3 Research/notes/` |
| `~/claude implementations/reports/GapSense - CNL PS1 submission.pdf` | `Archive/` |
| `~/claude implementations/CNL_Account_Brain_Deck.html` | `Archive/` |
| `~/Downloads/Gapsende.pdf`, `~/Downloads/CNL_AccountBrain_PS1_Aurelius.pdf` | `Archive/` |
| `~/Downloads/CNL x IIT Bombay_Hackathon_Problem statements.pdf` | `1 Problem statement/` |

The `gapsense-api` and `gapsense-frontend` entries in `~/claude implementations/.claude/launch.json` point here.
