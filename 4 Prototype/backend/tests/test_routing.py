import json
import time

import pytest
from conftest import OVERDUE, SAI, add_line

from gapsense import audit, routing

MON = "2026-12-21"   # Friday 25 Dec 2026 is a holiday: T+1..T+7 = 22, 23, 24, 28, 29, 30, 31 Dec


# ---------------------------------------------------------------- calendar

def test_business_days_skip_weekends_and_national_holidays():
    assert not routing.is_business_day("2026-12-25") and not routing.is_business_day("2026-12-26")
    assert routing.add_business_days("2026-12-24", 1) == "2026-12-28"
    assert routing.add_business_days("2026-12-26", 1) == "2026-12-28"          # Saturday counts from Friday's slot
    assert routing.add_business_days(MON, 7) == "2026-12-31"
    assert routing.business_days_between(MON, "2026-12-31") == 7
    assert routing.business_days_between("2026-12-31", MON) == 0
    assert routing.add_business_days("2027-01-25", 1) == "2027-01-27"          # Republic Day


def test_sla_stage_and_overdue():
    row = {"created_at": MON, "due_at": "2026-12-22", "state": "created"}
    assert routing.sla_stage(row, MON) == ("T+0", False)
    assert routing.sla_stage(row, "2026-12-24") == ("T+3", True)
    assert routing.sla_stage(row, "2026-12-30") == ("T+3", True)
    assert routing.sla_stage(row, "2026-12-31") == ("T+7", True)
    assert routing.sla_stage({**row, "state": "won"}, "2027-03-01") == ("T+30", False)


# ---------------------------------------------------------------- end to end on the A0 story

def cards(con, party=SAI, state=None):
    q = "SELECT * FROM recommendation_log WHERE party_id = ?" + (" AND state = ?" if state else "") + " ORDER BY priority DESC"
    return con.execute(q, (party, state) if state else (party,)).fetchall()


def test_a0_top_card_is_honeywell_cabling_plus_amc_for_the_40_camera_site(a0):
    summary = routing.run_all(a0, MON)
    top = cards(a0, state="created")[0]
    facts = json.loads(top["facts_json"])
    assert top["category"] == "cabling + amc" and top["engine"] == "solution_gap" and top["project_id"] == "P-ANDHERI"
    assert top["reason_text"].startswith("Add Honeywell cabling ×6 + CNL service AMC ×7 for Andheri office")
    assert "40-camera site has 6 of 9 components; no cabling, AMC" in top["reason_text"]
    assert top["owner_user"] == "s.rao" and top["solution_lead"] == "sl.surveillance" and top["arm"] == "treatment"
    assert top["due_at"] == "2026-12-22" and facts["protected_until"] == "2027-02-19"
    assert 30_000 < top["est_gp"] < 50_000 and facts["contributors"] == "cross_sell, solution_gap"   # Engine 1 agreed: credited
    monitoring = [c for c in cards(a0) if c["category"] == "monitoring"]
    assert monitoring and "no monitoring." in monitoring[0]["reason_text"]       # its own contract, its own card
    held = cards(a0, OVERDUE)
    assert held and {c["state"] for c in held} == {"suppressed"} and {c["decision_reason"] for c in held} == {"collect_first"}
    assert held[0]["reason_text"] == "Held: collect first, 45 days overdue."
    assert summary["suppressed"]["collect_first"] == len(held) and summary["seconds"] < 5


def test_seven_business_days_without_action_reassigns_to_the_solution_lead(a0):
    routing.run_all(a0, MON)
    rec = cards(a0, state="created")[0]["rec_id"]
    n_open = a0.execute("SELECT COUNT(*) FROM recommendation_log WHERE state = 'created' AND arm = 'treatment'").fetchone()[0]
    assert routing.tick(a0, "2026-12-22") == {"sla.t1_reminder": n_open}
    assert routing.tick(a0, "2026-12-22") == {}                                       # idempotent
    assert routing.tick(a0, "2026-12-24")["sla.t3_nudge"] >= 1
    nudge = a0.execute("SELECT detail FROM audit_log WHERE action = 'sla.t3_nudge' AND object = ?", (rec,)).fetchone()
    assert json.loads(nudge[0]) == {"to": "s.rao", "cc": "head"}
    routing.tick(a0, "2026-12-30")
    assert _row(a0, rec)["state"] == "created"                                        # T+6: the holiday holds it back
    assert routing.tick(a0, "2026-12-31")["sla.t7_reassign"] >= 1
    row = _row(a0, rec)
    assert (row["state"], row["owner_user"], row["due_at"]) == ("reassigned", "sl.surveillance", "2027-01-01")
    stale_day = routing.add_business_days("2026-12-31", 30)
    routing.tick(a0, routing.add_business_days("2026-12-31", 29))
    assert _row(a0, rec)["state"] == "reassigned"
    routing.tick(a0, stale_day)
    assert _row(a0, rec)["state"] == "stale"
    assert audit.verify(a0)["ok"]


def _row(con, rec):
    return con.execute("SELECT * FROM recommendation_log WHERE rec_id = ?", (rec,)).fetchone()


def test_decisions_follow_the_state_machine_and_are_audited(a0):
    routing.run_all(a0, MON)
    rec = cards(a0, state="created")[0]["rec_id"]
    with pytest.raises(ValueError, match="reason"):
        routing.decide(a0, rec, "s.rao", "not_now")
    with pytest.raises(ValueError, match="Cannot mark as won a card that is created"):
        routing.decide(a0, rec, "s.rao", "won")
    with pytest.raises(LookupError):
        routing.decide(a0, "R-missing", "s.rao", "accept")
    assert routing.decide(a0, rec, "s.rao", "accept", as_of=MON)["state"] == "accepted"
    routing.tick(a0, "2026-12-31")
    assert _row(a0, rec)["state"] == "accepted"                                       # accepted cards are not reassigned
    row = routing.decide(a0, rec, "s.rao", "contacted", as_of="2026-12-31")
    assert row["state"] == "contacted" and row["due_at"] == routing.add_business_days("2026-12-31", 30)
    assert routing.decide(a0, rec, "s.rao", "won", as_of="2027-01-04")["state"] == "won"
    actions = [r[0] for r in a0.execute("SELECT action FROM audit_log WHERE object = ? ORDER BY id", (rec,))]
    assert actions == ["rec.accept", "sla.t3_nudge", "rec.contacted", "rec.won"] and audit.verify(a0)["ok"]


def test_need_lead_and_not_now(a0):
    routing.run_all(a0, MON)
    a, b = [c["rec_id"] for c in cards(a0, state="created")[:2]]
    row = routing.decide(a0, a, "s.rao", "need_lead", as_of=MON)
    assert (row["state"], row["owner_user"]) == ("reassigned", "sl.surveillance")
    row = routing.decide(a0, b, "s.rao", "not_now", "  partner busy until   January ", as_of=MON)
    assert (row["state"], row["decision_reason"]) == ("rejected", "partner busy until January")


def test_reruns_refresh_untouched_cards_keep_decisions_and_withdraw_filled_gaps(a0):
    routing.run_all(a0, MON)
    top = cards(a0, state="created")[0]
    routing.decide(a0, cards(a0, state="created")[1]["rec_id"], "s.rao", "accept", as_of=MON)
    second = routing.run_all(a0, "2026-12-22")
    assert _row(a0, top["rec_id"])["created_at"] == MON                               # SLA clock kept
    assert second["written"]["withdrawn"] == 0 and len(cards(a0, state="accepted")) == 1
    add_line(a0, SAI, "HON-C6U305", "2026-12-22", 6, project="P-ANDHERI")             # the gap gets filled
    add_line(a0, SAI, "AMC-CCTV-COMP-12", "2026-12-22", 7, project="P-ANDHERI")
    routing.run_all(a0, "2026-12-23")
    assert (_row(a0, top["rec_id"])["state"], _row(a0, top["rec_id"])["decision_reason"]) == ("stale", "withdrawn")


def test_merge_folds_a_matching_cross_sell_into_the_project_card():
    base = {"party_id": "P", "probability": 0.5, "est_gp": 100.0, "est_value": 1000.0, "credit_days": 30, "qty": 1,
            "guardrail_flags": []}
    gap = {**base, "project_id": "J", "engine": "solution_gap", "category": "cabling", "sku": "HON-C6U305",
           "facts": {"slot": "cabling", "template": "surveillance", "lines": "Honeywell cabling ×6"}}
    amc = {**base, "project_id": "J", "engine": "solution_gap", "category": "amc", "sku": "AMC-CCTV-COMP-12", "credit_days": 60,
           "probability": 0.25, "facts": {"slot": "amc", "template": "surveillance", "lines": "CNL service AMC ×7"}}
    xs = {**base, "project_id": None, "engine": "cross_sell", "category": "cabling", "sku": "HON-C6U305", "facts": {}}
    out = routing.merge([amc, xs, gap])
    assert len(out) == 1
    m = out[0]
    assert m["category"] == "cabling + amc" and m["facts"]["lines"] == "Honeywell cabling ×6 + CNL service AMC ×7"
    assert m["facts"]["contributors"] == "cross_sell, solution_gap" and m["est_value"] == 2000
    assert m["probability"] * m["est_gp"] == pytest.approx(0.5 * 100 + 0.25 * 100) and m["credit_days"] == 45


def test_holdout_is_a_deterministic_20_percent_per_segment(big):
    held = routing.holdout_parties(big)
    assert held == routing.holdout_parties(big)
    for seg in ("long_tail", "mid", "key"):
        pids = {r[0] for r in big.execute("SELECT party_id FROM party WHERE segment = ?", (seg,))}
        assert len(held & pids) == round(0.2 * len(pids))


def test_run_all_meets_the_5_second_budget_on_3000_parties(big):
    t = time.perf_counter()
    summary = routing.run_all(big, "2026-12-01")
    assert time.perf_counter() - t < 5.0
    assert summary["opportunities"] > 500 and summary["written"]["holdout"] > 0
    assert summary["suppressed"].get("not_authorised", 0) > 0           # half the parties hold no authorisations


def test_deals_that_lose_money_after_the_cost_of_cash_are_never_shown(a0):
    routing.run_all(a0, MON)
    shown = a0.execute("SELECT est_gp, est_value, credit_days FROM recommendation_log "
                       "WHERE state IN ('created','accepted','contacted','reassigned')").fetchall()
    assert shown and all(gp > v * d / 365 * 0.09 for gp, v, d in shown)
    held = a0.execute("SELECT est_gp, est_value, credit_days FROM recommendation_log "
                      "WHERE state = 'suppressed' AND decision_reason = 'below_cost_of_cash'").fetchall()
    assert all(gp <= v * d / 365 * 0.09 + 1 for gp, v, d in held)


def test_a_held_line_never_shares_an_id_with_the_shown_card():
    c = {"party_id": SAI, "project_id": "P-ANDHERI", "engine": "solution_gap", "category": "cabling", "facts": {}}
    assert routing.rec_id(c) != routing.rec_id({**c, "suppressed": "competing_brand"})


def test_a_withdrawn_card_comes_back_when_it_applies_again(a0):
    routing.run_all(a0, MON)
    rec = cards(a0, state="created")[0]["rec_id"]
    a0.execute("UPDATE recommendation_log SET state = 'stale', decision_reason = 'withdrawn' WHERE rec_id = ?", (rec,))
    routing.run_all(a0, MON)
    assert _row(a0, rec)["state"] == "created"


def test_escalations_without_a_solution_lead_go_to_the_branch_sales_head(a0):
    routing.run_all(a0, MON)
    rec = a0.execute("SELECT rec_id FROM recommendation_log WHERE state = 'created' AND arm = 'treatment' "
                     "AND solution_lead IS NULL LIMIT 1").fetchone()[0]
    routing.tick(a0, "2026-12-31")
    assert (_row(a0, rec)["state"], _row(a0, rec)["owner_user"]) == ("reassigned", "head")


def test_an_accepted_card_gets_contact_due_then_the_nudge(a0):
    routing.run_all(a0, MON)
    rec = cards(a0, state="created")[0]["rec_id"]
    routing.decide(a0, rec, "s.rao", "accept", as_of=MON)
    routing.tick(a0, "2026-12-22")
    routing.tick(a0, "2026-12-23")
    actions = [r[0] for r in a0.execute("SELECT action FROM audit_log WHERE object = ? ORDER BY id", (rec,))]
    assert actions == ["rec.accept", "sla.t2_contact_due", "sla.t3_nudge"]
