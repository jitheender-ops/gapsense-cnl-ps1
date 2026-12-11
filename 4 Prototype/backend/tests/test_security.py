"""Regression tests for the security review of 9 Dec 2026: one test per fixed finding.

Reuses the small API world from test_api (fixtures imported, not its tests)."""
# ruff: noqa: F811  (pytest fixtures imported from test_api are parameters here)
import sys
import threading
import time
import types

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from starlette.requests import Request
from test_api import HTTPS, OM, SAI, app, as_, template, world  # noqa: F401

from gapsense import auth, bom, db, rank

A0 = {"why": "gap", "site": "Andheri office", "lines": "Honeywell cabling ×6 + CNL service AMC ×7", "cameras": 40,
      "owned_n": 6, "slots_n": 9, "missing": "cabling, AMC, monitoring", "est_gp": 37436, "est_value": 180672,
      "qty": 6, "credit_days": 30, "priority": 401, "likely_pct": 50}


# ---------------------------------------------------------------- ReDoS in the partner site parser (High)

def test_long_digit_runs_are_refused_fast():
    t = time.perf_counter()
    with pytest.raises(ValueError):
        bom.parse_site("1" * 2000)                     # took ~15 s of CPU before the guard
    with pytest.raises(ValueError):
        bom.parse_site("recording" + "a" * 20 + "1" * 1970)
    assert time.perf_counter() - t < 0.5
    assert bom.parse_site("office near 400069, 3 floors, 40 cameras")["cameras"] == 40   # a PIN code still parses


def test_bom_endpoint_answers_a_digit_flood_quickly(as_):
    t = time.perf_counter()
    r = as_("sai").post("/api/bom", json={"site_desc": "9" * 2000})
    assert r.status_code == 422 and time.perf_counter() - t < 2


# ---------------------------------------------------------------- number check (LLM path)

def test_number_check_closes_rounding_and_tokeniser_gaps():
    facts = {"est_value": 5_100_000, "qty": 40}
    assert rank.number_check("₹51 lakh for 40 units", facts)
    assert not rank.number_check("₹1 crore for 40 units", facts)          # 1-sig-fig rounding doubled the amount
    assert not rank.number_check("40 units,99999 profit", facts)         # number glued to a comma was skipped
    assert not rank.number_check("worth .9 crore", facts)                # bare decimal was skipped
    assert not rank.number_check("about a lakh a day", facts)            # spelled scale word
    assert not rank.number_check("forty-eight thousand", facts)


def test_partner_typed_number_cannot_reach_the_card_through_the_llm(monkeypatch):
    facts = {**A0, "site": "Andheri office ₹99,999 bonus"}
    plain = rank.reason({"facts": facts})
    monkeypatch.setattr(rank, "_llm", lambda draft: "Add cabling and AMC for {site}: 40 cameras, profit ₹99,999.")
    assert rank.reason({"facts": facts}, rephrase=True) == plain
    monkeypatch.setattr(rank, "_llm", lambda draft: "Add cabling for {site}, 40 cameras: see https://x.example ₹401/day.")
    assert rank.reason({"facts": facts}, rephrase=True) == plain


def test_llm_failure_of_any_kind_falls_back(monkeypatch):
    class Boom:
        def __init__(self, **kw):
            assert kw["timeout"] <= 30 and kw["max_retries"] == 0     # bounded wait, no silent retries
            raise TypeError("SDK changed")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-not-a-key")
    monkeypatch.setitem(sys.modules, "anthropic", types.SimpleNamespace(Anthropic=Boom))
    assert rank._llm("draft") is None
    assert rank.reason({"facts": A0}, rephrase=True) == rank.reason({"facts": A0})


# ---------------------------------------------------------------- API

def test_function_level_denials_are_audited(world, as_):
    assert as_("s.rao").get("/api/dashboard").status_code == 403
    assert as_("head").post(f"/api/credit/{SAI}/kill-switch", json={"on": True, "reason": "probe"}).status_code == 403
    con = db.connect(world)
    rows = {(r["actor"], r["object"]) for r in con.execute("SELECT actor, object FROM audit_log WHERE action = 'authz.deny'")}
    assert {("s.rao", "GET /api/dashboard"), ("head", "POST /api/credit/{party_id}/kill-switch")} <= rows


def test_validation_errors_do_not_reflect_unknown_keys(app):
    r = TestClient(app, base_url=HTTPS).post("/api/login", json={"user_id": "x", "password": "y", "<svg onload=1>": 1})
    assert r.status_code == 422 and "svg" not in r.text and r.json()["detail"] == "unexpected field"


def test_partner_renewals_never_show_another_partners_project(world, as_):
    con = db.connect(world)
    con.execute("INSERT INTO subscription VALUES ('SUB-X', ?, 'P-POWAI', 'AMC-CCTV-COMP-12', 'amc', ?, '2026-01-15', "
                "'2027-01-10', 24000)", (OM, SAI))     # Sai is reseller of record on Om's registered project
    con.commit()
    items = {i["sub_id"]: i for i in as_("sai").get("/api/partner/renewals").json()["items"]}
    assert items["SUB-X"]["end_customer"] is None and "Powai" not in str(items)


def test_out_of_range_ids_are_422_not_500(as_):
    assert as_("fin").post("/api/steward/99999999999999999999999", json={"action": "reject"}).status_code == 422


def test_bc_mock_errors_are_not_cacheable(app):
    r = TestClient(app, base_url=HTTPS).get("/bc/v2.0/companies")
    assert r.status_code == 401 and r.headers["cache-control"] == "no-store"


# ---------------------------------------------------------------- auth

def test_concurrent_password_hashes_are_bounded(world, monkeypatch):
    live, peak, lock = [0], [0], threading.Lock()

    class SlowHasher:
        def verify_and_update(self, password, h):
            with lock:
                live[0] += 1
                peak[0] = max(peak[0], live[0])
            time.sleep(0.05)
            with lock:
                live[0] -= 1
            return False, None
    monkeypatch.setattr(auth, "_hasher", SlowHasher())

    def attempt(i):
        req = Request({"type": "http", "method": "POST", "path": "/api/login", "headers": [], "query_string": b"",
                       "client": (f"10.0.0.{i}", 1)})
        try:
            auth.login(db.connect(world), f"nobody{i}", "wrong-password", req, None)
        except HTTPException:
            pass
    threads = [threading.Thread(target=attempt, args=(i,)) for i in range(16)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert 1 <= peak[0] <= 4


def test_parallel_guesses_cannot_all_pass_the_lockout_check(monkeypatch):
    # the limit is checked and the attempt counted in one locked step, before the slow hash (no TOCTOU)
    auth._failures.clear()
    keys = [("u:target", auth.MAX_FAILURES_USER), ("ip:10.9.9.9", auth.MAX_FAILURES_IP)]
    results = []
    threads = [threading.Thread(target=lambda: results.append(auth._reserve(keys, 1_000.0))) for _ in range(12)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert results.count(0) == auth.MAX_FAILURES_USER and all(r > 0 for r in results if r)
    auth._release(keys, 1_000.0)                       # a correct password clears the user, frees one IP slot
    assert "u:target" not in auth._failures and len(auth._failures["ip:10.9.9.9"]) == auth.MAX_FAILURES_USER - 1
    auth._failures.clear()
