"""One owner and a deadline per opportunity (deck slide 10), on a business-day clock.

T+0 created -> T+1 accept/reject with reason -> T+2 first contact -> T+3 nudge copied to branch head
-> T+7 auto-reassign to the Solution Lead (or the branch sales head) -> T+30 stale. Every state change is audited.
"""
from __future__ import annotations

import functools
import hashlib
import json
import random
import time
from collections import Counter, defaultdict
from datetime import date

import numpy as np

from gapsense import audit, catalog, engines, rank

# Indian national/gazetted holidays (central government list). 2027 lunar-calendar dates are provisional:
# ponytail: re-check against the DoPT office memorandum for 2027 before relying on SLA dates in that year.
HOLIDAYS = (
    "2026-01-26", "2026-03-04", "2026-03-26", "2026-03-31", "2026-04-03", "2026-05-01", "2026-05-27",
    "2026-06-26", "2026-08-26", "2026-09-04", "2026-10-02", "2026-10-20", "2026-11-24", "2026-12-25",
    "2027-01-26", "2027-03-10", "2027-03-22", "2027-03-26", "2027-04-15", "2027-05-17", "2027-05-20",
    "2027-08-25", "2027-10-29", "2027-11-15", "2027-12-24",
)
_CAL = np.busdaycalendar(weekmask="1111100", holidays=list(HOLIDAYS))
_DAY = np.timedelta64(1, "D")
OPEN = ("created", "accepted", "contacted", "reassigned")
SYSTEM_STATES = ("created", "suppressed", "holdout")   # states the engine may refresh or withdraw on a re-run
STAGES = (0, 1, 2, 3, 7, 30)
POOL, CNL_DESK = "pool", "cnl_desk"                   # queue owners when there is no named person
HOLDOUT_SHARE, HOLDOUT_SALT = 0.20, "gapsense-holdout-v1"
DECISIONS = {   # decision -> (allowed from-states, to-state)
    "accept": ({"created", "reassigned"}, "accepted"),
    "need_lead": ({"created", "reassigned", "accepted"}, "reassigned"),
    "contacted": ({"created", "reassigned", "accepted"}, "contacted"),
    "won": ({"accepted", "contacted"}, "won"),
    "not_now": (set(OPEN), "rejected"),
}
VERB = {"accept": "accept", "need_lead": "ask for a Solution Lead", "contacted": "log contact", "won": "mark as won",
        "not_now": "mark not now"}


# ---------------------------------------------------------------- business-day calendar

def is_business_day(d) -> bool:
    return bool(np.is_busday(np.datetime64(str(d)[:10]), busdaycal=_CAL))


def add_business_days(d, n: int) -> str:
    """n business days after d; a weekend/holiday d counts from the business day before it."""
    return str(np.busday_offset(np.datetime64(str(d)[:10]), n, roll="backward", busdaycal=_CAL))


def business_days_between(a, b) -> int:
    """Business days in (a, b]; 0 when b <= a."""
    return _busdays(str(a)[:10], str(b)[:10])


@functools.lru_cache(maxsize=65536)
def _busdays(a: str, b: str) -> int:   # pure in the two dates (the calendar is a constant): every card's SLA stage asks
    a, b = np.datetime64(a), np.datetime64(b)
    return max(0, int(np.busday_count(a + _DAY, b + _DAY, busdaycal=_CAL)))


def sla_stage(row, as_of) -> tuple[str, bool]:
    """('T+k', overdue) where k is the last ladder step reached since creation."""
    elapsed = business_days_between(row["created_at"], as_of)
    stage = max(s for s in STAGES if s <= elapsed)
    return f"T+{stage}", row["state"] in OPEN and str(as_of)[:10] > row["due_at"][:10]


# ---------------------------------------------------------------- merge and assign

def merge(cands) -> list[dict]:
    """Division clashes become one opportunity with credited contributors (deck slide 10):
    1. one line per (party, project, SKU), the strongest kept, the other engines credited;
    2. a cross-sell for a category the party already has on a project line folds into that line;
    3. a project's solution-gap lines become one opportunity (A0: 'Honeywell cabling + AMC'); a separate
       subscription slot (monitoring, endpoint security) stays its own card, as it is its own contract."""
    best = {}
    for c in cands:
        key = (c["party_id"], c["project_id"], c["sku"])
        c.setdefault("contributors", {c["engine"]})
        if key in best:
            keep, drop = sorted((best[key], c), key=lambda x: -x["probability"] * x["est_gp"])
            keep["contributors"] |= drop["contributors"]
            best[key] = keep
        else:
            best[key] = c
    scoped = {(c["party_id"], c["category"]): c for c in best.values() if c["project_id"]}
    out, gaps = [], defaultdict(list)
    for c in best.values():
        if c["engine"] == "cross_sell" and (c["party_id"], c["category"]) in scoped:
            scoped[(c["party_id"], c["category"])]["contributors"].add("cross_sell")
        elif c["engine"] == "solution_gap":
            slot = c["facts"]["slot"]
            own_contract = catalog.TEMPLATES[c["facts"]["template"]][slot]["recurring"] and slot != "amc"
            gaps[(c["party_id"], c["project_id"], slot if own_contract else "solution")].append(c)
        else:
            out.append(c)
    out += [_combine(lines) for lines in gaps.values()]
    for c in out:
        c["facts"]["contributors"] = ", ".join(sorted(c.pop("contributors")))
    return out


def _combine(lines) -> dict:
    """One opportunity from a project's gap lines; slot labels in template order, lead line per slot."""
    lead = max(lines, key=lambda c: c["probability"] * c["est_gp"])
    order = list(catalog.TEMPLATES[lead["facts"]["template"]])
    by_slot = defaultdict(list)
    for c in lines:
        by_slot[c["facts"]["slot"]].append(c)
    slots = sorted(by_slot, key=order.index)
    heads = [max(by_slot[s], key=lambda c: c["est_value"]) for s in slots]
    value = sum(c["est_value"] for c in lines)
    gp = sum(c["est_gp"] for c in lines)
    facts = {**lead["facts"], "slot": "+".join(slots), "missing": ", ".join(engines.label(s) for s in slots),
             "lines": " + ".join(h["facts"]["lines"] for h in heads)}
    return {**lead, "category": " + ".join(dict.fromkeys(h["category"] for h in heads)), "sku": heads[0]["sku"],
            "qty": heads[0]["qty"], "est_value": value, "est_gp": gp,
            # p and days chosen so p*GP and value*days equal the sums over lines (expected profit, funding)
            "probability": sum(c["probability"] * c["est_gp"] for c in lines) / gp if gp else lead["probability"],
            "credit_days": round(sum(c["est_value"] * c["credit_days"] for c in lines) / value) if value else lead["credit_days"],
            "guardrail_flags": sorted({f for c in lines for f in c["guardrail_flags"]}),
            "contributors": set().union(*(c["contributors"] for c in lines)), "facts": facts}


def holdout_parties(con) -> set:
    """Deterministic 20% holdout per segment: parties ranked by a salted SHA-256, lowest 20% held out.
    ponytail: exact per-stratum share; adding parties can move a few across the cut. Freeze the arm
    table at experiment start if the party universe changes mid-test."""
    by_seg = defaultdict(list)
    for pid, seg in con.execute("SELECT party_id, segment FROM party"):
        by_seg[seg].append(pid)
    out = set()
    for pids in by_seg.values():
        pids.sort(key=lambda p: hashlib.sha256(f"{HOLDOUT_SALT}|{p}".encode()).hexdigest())
        out.update(pids[:round(HOLDOUT_SHARE * len(pids))])
    return out


def rec_id(c) -> str:
    # a held line never shares an id with a shown card of the same project and category (it would overwrite it)
    key = "|".join(str(x) for x in (c["party_id"], c["project_id"], c["engine"], c["category"], c["facts"].get("sub_id", ""),
                                    "held" if c.get("suppressed") else ""))
    return "R" + hashlib.sha256(key.encode()).hexdigest()[:16]


def assign(con, cands, as_of: str, held=()) -> dict:
    """Owner = party.owner_user (renewals past grace go to the CNL desk); Solution Lead per template on
    project lines; registered projects stay with their partner (engines only offer the registrant);
    holdout parties' rows are scored and logged but not shown. Re-runs refresh untouched rows, keep
    their SLA clock, and withdraw system rows that no longer apply."""
    owner = dict(con.execute("SELECT party_id, owner_user FROM party").fetchall())
    leads = {r[0] for r in con.execute("SELECT user_id FROM users WHERE role = 'solution_lead'")}
    projects = {r["project_id"]: r for r in con.execute(
        "SELECT project_id, template, status, expires_at, project_id IN (SELECT project_id FROM project_clash) AS clash "
        "FROM project")}
    holdout = holdout_parties(con)
    due = add_business_days(as_of, 1)
    rows, states = [], Counter()
    for c in list(cands) + list(held):
        proj = projects.get(c["project_id"])
        sl = proj and f"sl.{proj['template']}"
        if proj and proj["status"] == "registered" and not proj["clash"]:
            c["facts"]["protected_until"] = proj["expires_at"][:10]
        soft = [f for f in c.get("guardrail_flags", ()) if f != c.get("suppressed")]
        if soft:  # facts stay flat (str/number/bool); the API splits this back into a list
            c["facts"]["guardrail_flags"] = ",".join(sorted(set(soft)))
        state = "suppressed" if c.get("suppressed") else "holdout" if c["party_id"] in holdout else "created"
        states[state] += 1
        rows.append((rec_id(c), c["party_id"], c["project_id"], c["engine"], c["category"], c["sku"], c["qty"],
                     c["est_value"], c["est_gp"], c["probability"], c["credit_days"], c["priority"],
                     json.dumps(c["facts"], sort_keys=True, ensure_ascii=False), c["reason_text"], int(c.get("exploration", False)),
                     CNL_DESK if c["facts"].get("channel") == "cnl_desk" else owner[c["party_id"]],
                     sl if sl in leads else None, state, as_of, due if state == "created" else as_of,
                     c.get("suppressed"), "holdout" if c["party_id"] in holdout else "treatment"))
    con.executemany(
        "INSERT INTO recommendation_log (rec_id, party_id, project_id, engine, category, sku, qty, est_value, est_gp, "
        "probability, credit_days, priority, facts_json, reason_text, exploration, owner_user, solution_lead, state, "
        "created_at, due_at, decision_reason, arm) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?) "
        "ON CONFLICT(rec_id) DO UPDATE SET category = excluded.category, sku = excluded.sku, qty = excluded.qty, "
        "est_value = excluded.est_value, est_gp = excluded.est_gp, probability = excluded.probability, "
        "credit_days = excluded.credit_days, priority = excluded.priority, facts_json = excluded.facts_json, "
        "reason_text = excluded.reason_text, exploration = excluded.exploration, owner_user = excluded.owner_user, "
        "solution_lead = excluded.solution_lead, decision_reason = excluded.decision_reason, arm = excluded.arm, "
        "created_at = CASE WHEN recommendation_log.state = 'created' AND excluded.state = 'created' "
        "THEN recommendation_log.created_at ELSE excluded.created_at END, "
        "due_at = CASE WHEN recommendation_log.state = 'created' AND excluded.state = 'created' "
        "THEN recommendation_log.due_at ELSE excluded.due_at END, state = excluded.state "
        "WHERE recommendation_log.state IN ('created', 'suppressed', 'holdout') "
        "OR (recommendation_log.state = 'stale' AND recommendation_log.decision_reason = 'withdrawn')", rows)
    con.execute("CREATE TEMP TABLE IF NOT EXISTS run_ids (rec_id TEXT PRIMARY KEY)")
    con.execute("DELETE FROM run_ids")
    con.executemany("INSERT OR IGNORE INTO run_ids VALUES (?)", [(r[0],) for r in rows])
    withdrawn = con.execute(
        "UPDATE recommendation_log SET state = 'stale', decision_reason = 'withdrawn', decided_at = ? "
        f"WHERE state IN {SYSTEM_STATES} AND rec_id NOT IN (SELECT rec_id FROM run_ids)", (as_of,)).rowcount
    summary = {**states, "withdrawn": withdrawn}
    audit.append(con, "engine", "recs.assigned", as_of, summary)
    con.commit()
    return summary


# ---------------------------------------------------------------- decisions and SLA

def decide(con, rec_id: str, user: str, decision: str, reason: str | None = None, as_of: str | None = None) -> dict:
    """Seller/Solution Lead decision. Raises LookupError (unknown rec) or ValueError (illegal move,
    not_now without a reason). Role checks belong to the API layer."""
    if decision not in DECISIONS:
        raise ValueError(f"unknown decision {decision!r}")
    reason = " ".join((reason or "").split())[:500]
    if decision == "not_now" and not reason:
        raise ValueError("not_now needs a reason")
    row = con.execute("SELECT * FROM recommendation_log WHERE rec_id = ?", (rec_id,)).fetchone()
    if row is None:
        raise LookupError(rec_id)
    allowed, to = DECISIONS[decision]
    if row["state"] not in allowed:
        can = [VERB[d] for d, (frm, _) in DECISIONS.items() if row["state"] in frm]
        raise ValueError(f"Cannot {VERB[decision]} a card that is {row['state']}"
                         + (f"; you can {' or '.join(can)}" if can else ""))
    today = as_of or date.today().isoformat()
    owner = (row["solution_lead"] or escalation_owner(con, row["party_id"])) if decision == "need_lead" else row["owner_user"]
    due = {"accept": add_business_days(today, 1), "need_lead": add_business_days(today, 1),
           "contacted": add_business_days(today, 30)}.get(decision, row["due_at"])
    con.execute("UPDATE recommendation_log SET state = ?, owner_user = ?, due_at = ?, decided_at = ?, decision_reason = ? "
                "WHERE rec_id = ?", (to, owner, due, today, reason or decision, rec_id))
    audit.append(con, user, f"rec.{decision}", rec_id, {"from": row["state"], "to": to, "owner": owner, "reason": reason})
    con.commit()
    return dict(con.execute("SELECT * FROM recommendation_log WHERE rec_id = ?", (rec_id,)).fetchone())


def _heads(con) -> dict:
    """branch -> sales head user (None -> any sales head)."""
    heads = {}
    for uid, branch in con.execute("SELECT user_id, branch FROM users WHERE role = 'sales_head' ORDER BY user_id"):
        heads.setdefault(branch, uid)
        heads.setdefault(None, uid)
    return heads


def escalation_owner(con, party_id, heads=None) -> str:
    """Who gets a card with no Solution Lead: the account's branch sales head, so an escalation always has a person."""
    heads = heads if heads is not None else _heads(con)
    branch = con.execute("SELECT branch FROM party WHERE party_id = ?", (party_id,)).fetchone()
    return heads.get(branch[0] if branch else None, heads.get(None, POOL))


def tick(con, as_of: str) -> dict:
    """Apply the business-day ladder up to as_of. Idempotent: each nudge is sent once per card."""
    sent = {tuple(r) for r in con.execute("SELECT object, action FROM audit_log WHERE action LIKE 'sla.%'")}
    heads = _heads(con)
    rows = con.execute(
        "SELECT r.*, p.branch FROM recommendation_log r JOIN party p ON p.party_id = r.party_id "
        f"WHERE r.state IN {OPEN} AND r.arm = 'treatment'").fetchall()
    counts = Counter()

    def notify(r, action, **detail):
        if (r["rec_id"], action) not in sent:
            audit.append(con, "sla", action, r["rec_id"], {"to": r["owner_user"], **detail})
            counts[action] += 1

    def move(r, to, action, owner, due):
        con.execute("UPDATE recommendation_log SET state = ?, owner_user = ?, due_at = ?, decided_at = ?, decision_reason = ? "
                    "WHERE rec_id = ?", (to, owner, due, as_of, action, r["rec_id"]))
        audit.append(con, "sla", action, r["rec_id"], {"from": r["state"], "to": to, "owner": owner})
        counts[action] += 1

    own_tx = not con.in_transaction
    if own_tx:      # one write transaction for the whole tick, not one commit per audit row
        con.execute("BEGIN IMMEDIATE")
    try:
        _ladder(rows, as_of, heads, notify, move)
    except BaseException:
        if own_tx:
            con.rollback()
        raise
    con.commit()
    return dict(counts)


def _ladder(rows, as_of, heads, notify, move) -> None:
    for r in rows:
        age = business_days_between(r["created_at"], as_of)
        if business_days_between(r["decided_at"] or r["created_at"], as_of) >= 30:
            move(r, "stale", "sla.t30_stale", r["owner_user"], r["due_at"])
            continue
        if r["state"] == "created" and age >= 7:
            owner = r["solution_lead"] or heads.get(r["branch"], heads.get(None, POOL))
            move(r, "reassigned", "sla.t7_reassign", owner, add_business_days(as_of, 1))
            continue
        cc = heads.get(r["branch"], heads.get(None))
        if r["state"] == "accepted":    # accepted ~T+1: contact due a business day later, nudge the day after
            since = business_days_between(r["decided_at"] or r["created_at"], as_of)
            steps = (("sla.t3_nudge", since >= 2, {"cc": cc}), ("sla.t2_contact_due", since >= 1, {}))
        elif r["state"] == "created":
            steps = (("sla.t3_nudge", age >= 3, {"cc": cc}), ("sla.t1_reminder", age >= 1, {}))
        else:
            steps = ()
        for action, due, detail in steps:   # the latest step reached; notify() sends each step once per card
            if due:
                notify(r, action, **detail)
                break


# ---------------------------------------------------------------- pipeline

def run_all(con, as_of: str) -> dict:
    """engines -> guardrails -> merge -> score -> explore -> reason -> assign. Returns a run summary."""
    t0 = time.perf_counter()
    shelf = engines.load_shelf(con, as_of)
    cands = (engines.cross_sell(con, as_of, rank.SETTINGS["cross_sell_k"], rank.SETTINGS["value_weight"], shelf)
             + engines.solution_gaps(con, as_of, shelf) + engines.renewals(con, as_of, shelf))
    kept, held = rank.apply_guardrails(con, cands, as_of, shelf)
    kept, held = rank.score(merge(kept)), rank.score(merge(held))
    losing = [c for c in kept if c["est_gp"] <= c["funding_cost"]]  # loses money even if it closes: never shown
    for c in losing:
        c["suppressed"] = "below_cost_of_cash"
    kept, held = [c for c in kept if not c.get("suppressed")], held + losing
    rank.explore(kept, random.Random(42))
    for i, c in enumerate(kept):
        c["reason_text"] = rank.reason(c, rephrase=i < rank.SETTINGS["rephrase_top"])
    for c in held:
        c["reason_text"] = rank.reason(c)
    written = assign(con, kept, as_of, held)
    return {"as_of": as_of, "candidates": dict(Counter(c["engine"] for c in cands)), "opportunities": len(kept),
            "suppressed": dict(Counter(c["suppressed"] for c in held)), "exploration": sum(c["exploration"] for c in kept),
            "written": written, "model": {k: engines.model(con, as_of)["cfg"][k] for k in ("level", "method", "hp", "t_half", "value_weight")},
            "seconds": round(time.perf_counter() - t0, 3)}
