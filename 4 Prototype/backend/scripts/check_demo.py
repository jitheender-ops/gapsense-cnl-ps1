"""Pre-panel check: is the demo world ready for the judge walkthrough?

    .venv/bin/python -m scripts.check_demo        (or: ./run_demo.sh --check)

Works on a throw-away copy of data/gapsense.db, so it never moves the clock, accepts a card or registers a
project in the world you will demo. Each line of JUDGE_WALKTHROUGH.md that quotes a number is checked
against what the screens will show. Exit code 0 when every check passes; warnings do not fail it.
"""
import hashlib
import os
import sqlite3
import sys
import tempfile
import warnings
from pathlib import Path

os.environ.setdefault("GAPSENSE_DEV", "1")          # one-click demo sign-in, as run_demo.sh starts the server
warnings.filterwarnings("ignore", message=".*httpx.*")       # TestClient notice, not a demo problem

from fastapi.testclient import TestClient            # noqa: E402

from gapsense import api, db                          # noqa: E402

DEMO_DAY = "2026-12-08"
SITE = "office, 3 floors, 40 cameras, 30-day recording, government"
DATA = db.DB_PATH.parent

fails: list[str] = []
warns: list[str] = []


def ok(cond: bool, what: str, hint: str = "") -> bool:
    print(f"  {'ok  ' if cond else 'FAIL'}  {what}" + ("" if cond or not hint else f"\n        {hint}"))
    if not cond:
        fails.append(what)
    return cond


def warn(what: str, hint: str) -> None:
    print(f"  warn  {what}\n        {hint}")
    warns.append(what)


def client(app, uid: str) -> TestClient:
    c = TestClient(app, base_url="http://localhost")
    r = c.post("/api/demo-login", json={"user_id": uid})
    r.raise_for_status()
    c.headers["X-CSRF-Token"] = r.json()["csrf_token"]
    return c


def main() -> int:
    if not db.DB_PATH.is_file():
        print("No demo world yet. Run ./run_demo.sh --fresh first.")
        return 1
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "gapsense.db"
        src, dst = sqlite3.connect(db.DB_PATH), sqlite3.connect(copy)
        src.backup(dst)                                  # consistent copy, even while the demo server is running
        src.close(), dst.close()
        for f in ("eval_synthetic.json", "eval_uci.json", "truth.sealed.json"):
            if (DATA / f).is_file():
                (Path(tmp) / f).write_bytes((DATA / f).read_bytes())
        app = api.create_app(copy, frontend_dist=Path(tmp) / "no-frontend")
        return run(app)


def run(app) -> int:
    print("Clock")
    head = client(app, "head")
    today = head.get("/api/clock").json()["as_of"]
    if not ok(today == DEMO_DAY, f"demo clock is {today}", "The clock has moved. Run ./run_demo.sh --fresh before the panel."):
        print("  (the checks below assume the fresh world, so some may fail until you rebuild)")

    print("1. Join (Accounts search)")
    hits = head.get("/api/accounts", params={"q": "Sai Secure"}).json()["items"]
    sai = next((h for h in hits if h["party_id"] == "P000001"), None)
    ok(bool(sai), "'Sai Secure' finds Sai Secure Systems")
    ok(bool(sai) and sai["source_count"] == 2, "two division records joined into one account")
    ok(any(h["party_id"] == "P000001" for h in head.get("/api/accounts", params={"q": "Sia Secure"}).json()["items"]),
       "the typo 'Sia Secure' still finds it")
    queue = client(app, "fin").get("/api/steward/queue").json()["items"]
    brand = next((q for q in queue if q["candidate_party_id"] == "P000001"), None)
    ok(bool(brand and brand.get("gstin_fix")), "the Brand record waits in Finance's steward queue with a GSTIN fix")

    print("2. Partner designs a site")
    bom = client(app, "sai").post("/api/bom", json={"site_desc": SITE})
    lines = len(bom.json().get("lines", [])) if bom.status_code == 200 else 0
    ok(lines == 13, f"'{SITE}' gives {lines} BOM lines (walkthrough says 13)")

    print("3. Spot and rank (Seller, Today)")
    seller = client(app, "s.rao")
    cards = seller.get("/api/digest", params={"limit": 5}).json()["cards"]
    pos, card = next(((i, c) for i, c in enumerate(cards, 1) if c["party_id"] == "P000001" and c["engine"] == "solution_gap"),
                     (None, None))
    if ok(card is not None, f"the Andheri office card is in Today's top 5 (position {pos})",
          "Someone has acted on it or moved the clock. Run ./run_demo.sh --fresh."):
        ok(pos == 2, "it is second, as the walkthrough says")
        ok(round(card["est_value"]) == 188200, f"order value ₹{card['est_value']:,.0f} (walkthrough: ₹1,88,200)")
        ok(round(card["est_gp"]) == 40460, f"gross profit ₹{card['est_gp']:,.0f} (walkthrough: ₹40,460)")
        ok(round(card["priority"]) == 1046, f"₹{card['priority']:,.0f} per day of working capital (walkthrough: ₹1,046)")

    print("4. Route (WhatsApp)")
    for lang in ("en", "hi", "te"):
        wa = seller.get("/api/whatsapp/s.rao", params={"lang": lang})
        ok(wa.status_code == 200 and "Sai Secure" in wa.json()["text"], f"WhatsApp preview ({lang}) lists Sai Secure Systems")

    print("5. Escalate (Sales head)")
    ok(head.get("/api/dashboard").status_code == 200, "dashboard loads")

    print("6. Prove (Evidence)")
    ev = head.get("/api/eval").json()
    ok(ev["synthetic"] is not None, "synthetic blind test is built")
    sealed = DATA / "truth.sha256"
    if sealed.is_file():
        recorded = sealed.read_text().split()[0]
        ok(ev["truth_sha256"] == recorded, "sealed truth file still matches the SHA-256 recorded before modelling")
    if ev["uci"] is None:
        warn("real-data (UCI) backtest is missing", "Evidence will show the synthetic test only. See 'Before the panel' "
             "in JUDGE_WALKTHROUGH.md to add online_retail_II.xlsx.")
    audit = head.get("/api/audit/verify").json()
    ok(audit["ok"], f"audit chain intact ({audit['rows']:,} rows)")

    print()
    if fails:
        print(f"{len(fails)} check(s) failed. Run ./run_demo.sh --fresh, then this check again.")
        return 1
    print("Ready for the panel." + (f" {len(warns)} warning(s) above." if warns else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
