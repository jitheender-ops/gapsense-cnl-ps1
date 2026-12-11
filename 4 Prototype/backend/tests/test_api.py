"""API tests on a small hand-built world (no synth.py): sessions and CSRF, the role x route matrix,
object-level 404s, partner property filtering, decisions, the demo clock and SLA, pagination, limits."""
import copy
import hashlib
import json
import re
import shutil

import pytest
from fastapi.testclient import TestClient

from gapsense import api, audit, auth, catalog, db, ids, rank, routing

PW = "test-only-password-42"   # test fixture password, not a real credential
HTTPS = "https://testserver"   # __Host- cookies are Secure outside dev mode
SAI, OM, ENT, PROP = "AAFCS1234K", "AAFCO5678L", "AABCE1111F", "ABCPK2222M"
CLOCK = "2026-12-08"
BC_ME = "00000000-0000-4000-8000-000000000001"   # BC company ids are GUIDs
A0_INSTALLED = {"MTX-CAM-D4": 40, "GEN-NVR-64C8B": 1, "GEN-HDD-8T": 6, "GEN-POE-16U": 3, "AOC-MON-24F": 1,
                "GEN-UPS-ON1K": 1}
USERS = {"seller": "s.rao", "seller2": "a.khan", "solution_lead": "sl.surveillance", "sales_head": "head",
         "finance": "fin", "partner": "sai", "partner2": "om"}
NAMES = ("Sai Secure", "Om Vision", "Enterprise Corp", "Ramesh", "Andheri", "Powai")


def gstin(pan, state="27"):
    first14 = f"{state}{pan}1Z"
    return first14 + ids.gstin_check_char(first14)


SAI_GSTIN = gstin(SAI)
TYPO_GSTIN = SAI_GSTIN[:7] + ("5" if SAI_GSTIN[7] != "5" else "6") + SAI_GSTIN[8:]   # one digit off: check char fails


def facts_gap(**kw):
    return {"why": "gap", "site": "Andheri office", "cameras": 40, "owned_n": 6, "slots_n": 9,
            "missing": "cabling, AMC, monitoring", "lines": "Honeywell cabling ×15", "template": "surveillance",
            "slot": "cabling", "x_of_n": "6 of 9", "contributors": "solution_gap", **kw}


def facts_xs(**kw):
    return {"why": "cross_sell_norule", "brand": "AOC", "category": "display", "rank": 1, **kw}


def add_rec(con, rec_id, party, owner, engine, category, sku, facts, priority, state="created", arm="treatment",
            project=None, exploration=0, reason=None, lead=None, value=100_000.0, gp=20_000.0):
    facts = {**facts, "est_gp": round(gp), "est_value": round(value), "qty": 1, "credit_days": 30, "priority": round(priority),
             "likely_pct": 30}  # probability 0.3, as inserted below
    held = reason if state == "suppressed" else None
    text = rank.reason({"facts": facts, "suppressed": held, "exploration": exploration})
    con.execute("INSERT INTO recommendation_log (rec_id, party_id, project_id, engine, category, sku, qty, est_value, est_gp, "
                "probability, credit_days, priority, facts_json, reason_text, exploration, owner_user, solution_lead, "
                "state, created_at, due_at, decision_reason, arm) VALUES (?,?,?,?,?,?,1,?,?,0.3,30,?,?,?,?,?,?,?,?,?,?,?)",
                (rec_id, party, project, engine, category, sku, value, gp, priority, json.dumps(facts), text, exploration,
                 owner, lead, state, CLOCK, routing.add_business_days(CLOCK, 1), reason, arm))


def build_world(path):
    con = db.connect(path)
    db.init(con)
    catalog.load_catalog(con)
    con.executemany("INSERT INTO inventory VALUES (?, 500, 0, 30)", [(s["sku"],) for s in catalog.SKUS if not s["recurring"]])
    for pid, name, kind, seg, owner, prop in [(SAI, "Sai Secure Systems", "partner", "key", "s.rao", 0),
                                              (OM, "Om Vision Traders", "partner", "mid", "a.khan", 0),
                                              (ENT, "Enterprise Corp", "enterprise", "key", "s.rao", 0),
                                              (PROP, "Ramesh Kumar", "partner", "long_tail", "s.rao", 1)]:
        con.execute("INSERT INTO party VALUES (?,?,?,?,?,?,'Mumbai',?,'Mumbai',1)", (pid, name, pid[3], prop, kind, seg, owner))
        con.execute("INSERT INTO registration VALUES (?,?,'27')", (gstin(pid), pid))
        con.executemany("INSERT INTO partner_authorisation VALUES (?,?,'27')",
                        [(pid, b) for b in ("Honeywell", "Matrix", "Sparsh", "AOC")])
    con.execute("INSERT INTO site VALUES ('S1', ?, 'Andheri East', '400069', 'Mumbai')", (SAI_GSTIN,))
    for i, div in enumerate(("market_entry", "brand", "enterprise")):
        con.execute("INSERT INTO source_account VALUES (?,?,?,?,?,'400069',?,'gstin',1.0)",
                    (f"SRC-{i}", div, ("SAI SECURE SYS", "Sai Secure Systems", "M/S Sai Secure")[i], SAI_GSTIN, SAI, SAI))
    con.execute("INSERT INTO source_account VALUES ('SRC-TYPO','brand','Sai Secure Systems Pvt',?,NULL,'400069',NULL,NULL,NULL)",
                (TYPO_GSTIN,))
    con.execute("INSERT INTO steward_queue (src_id, candidate_party_id, score) VALUES ('SRC-TYPO', ?, 0.93)", (SAI,))
    for pid, partner, cust, installed in [("P-ANDHERI", SAI, "Andheri office", A0_INSTALLED),
                                          ("P-POWAI", OM, "Powai clinic", {"MTX-CAM-D4": 16})]:
        con.execute("INSERT INTO project VALUES (?,?,?,NULL,?,'office','surveillance',40,3,30,0,'2026-11-10',"
                    "'2026-11-20','2027-02-18','registered',500000)", (pid, partner, cust, f"{cust}, 40 cameras"))
        for sku, qty in installed.items():
            con.execute("INSERT INTO installed_base (project_id, sku, qty, install_date, warranty_end) "
                        "VALUES (?,?,?,'2026-11-10','2027-11-10')", (pid, sku, qty))
    for sku, d in [("AOC-MON-24F", "2026-06-01"), ("MTX-CAM-D4", "2025-01-15")]:
        con.execute("INSERT INTO transaction_line (src_id, party_id, division, sku, inv_date, qty, value, gross_margin, "
                    "credit_days) VALUES ('SRC-0', ?, 'brand', ?, ?, 1, 10000, 1000, 30)", (SAI, sku, d))
    for sub, reseller in [("SUB-1", SAI), ("SUB-2", OM)]:
        con.execute("INSERT INTO subscription VALUES (?, ?, NULL, 'AMC-CCTV-COMP-12', 'amc', ?, '2026-01-15', "
                    "'2027-01-15', 24000)", (sub, ENT, reseller))
    con.execute("INSERT INTO credit VALUES (?, 2000000, 200000, 0, 0)", (SAI,))
    con.execute("INSERT INTO credit VALUES (?, 1500000, 400000, 45, 0)", (OM,))
    add_rec(con, "R-GAP", SAI, "s.rao", "solution_gap", "cabling", "HON-C6U305", facts_gap(), 1200, project="P-ANDHERI",
            lead="sl.surveillance", gp=48_000)
    add_rec(con, "R-XS", SAI, "s.rao", "cross_sell", "display", "AOC-MON-24F", facts_xs(), 500)
    add_rec(con, "R-EXP", ENT, "s.rao", "cross_sell", "display", "AOC-MON-24F", facts_xs(), 10, exploration=1)
    add_rec(con, "R-PROP", PROP, "s.rao", "cross_sell", "display", "AOC-MON-24F", facts_xs(), 300)
    add_rec(con, "R-ENT", ENT, "s.rao", "cross_sell", "ups", "GEN-UPS-ON1K", facts_xs(category="UPS"), 200)
    add_rec(con, "R-HOLD", ENT, "s.rao", "cross_sell", "cabling", "HON-C6U305", facts_xs(), 900, state="holdout", arm="holdout")
    add_rec(con, "R-KHAN", OM, "a.khan", "cross_sell", "display", "AOC-MON-24F", facts_xs(), 400)
    add_rec(con, "R-HELD", OM, "a.khan", "solution_gap", "cabling", "HON-C6U305", facts_gap(site="Powai clinic", overdue_days=45),
            800, state="suppressed", reason="collect_first", project="P-POWAI")
    con.commit()
    for role, uid in USERS.items():
        r = role.rstrip("2")
        auth.create_user(con, uid, uid.title(), r, PW, party_id={"sai": SAI, "om": OM}.get(uid), branch="Mumbai")
    con.close()


@pytest.fixture(scope="module")
def template(tmp_path_factory):
    path = tmp_path_factory.mktemp("world") / "gapsense.db"
    build_world(path)
    return path


@pytest.fixture
def world(template, tmp_path, monkeypatch):
    path = tmp_path / "gapsense.db"
    shutil.copy(template, path)
    auth._sessions.clear()
    auth._failures.clear()
    monkeypatch.setattr(rank, "SETTINGS", copy.deepcopy(rank.SETTINGS))
    return path


@pytest.fixture
def app(world):
    return api.create_app(world)


def login(app, uid, base=HTTPS):
    c = TestClient(app, base_url=base)
    r = c.post("/api/login", json={"user_id": uid, "password": PW})
    assert r.status_code == 200, r.text
    c.headers["X-CSRF-Token"] = r.json()["csrf_token"]
    return c


@pytest.fixture
def as_(app):
    cache = {}

    def get(uid):
        if uid not in cache:
            cache[uid] = login(app, uid)
        return cache[uid]
    return get


# ---------------------------------------------------------------- sessions, CSRF, headers

def test_login_me_logout_and_csrf(app):
    c = TestClient(app, base_url=HTTPS)
    assert c.post("/api/login", json={"user_id": "s.rao", "password": "wrong-password-123"}).status_code == 401
    assert c.post("/api/login", json={"user_id": "s.rao", "password": PW, "admin": True}).status_code == 422  # extra=forbid
    r = c.post("/api/login", json={"user_id": "s.rao", "password": PW})
    me = r.json()
    assert me["role"] == "seller" and me["csrf_token"] and r.headers["cache-control"] == "no-store"
    assert "default-src 'self'" in r.headers["content-security-policy"]
    assert c.get("/api/me").json()["user_id"] == "s.rao"
    body = {"decision": "accept"}
    assert c.post("/api/recs/R-XS/decision", json=body).status_code == 403                    # no CSRF header
    assert c.post("/api/recs/R-XS/decision", json=body, headers={"X-CSRF-Token": "x"}).status_code == 403
    assert c.post("/api/recs/R-XS/decision", json=body, headers={"X-CSRF-Token": me["csrf_token"],
                                                                 "Sec-Fetch-Site": "cross-site"}).status_code == 403
    assert c.post("/api/logout", headers={"X-CSRF-Token": me["csrf_token"]}).status_code == 204
    assert c.get("/api/me").status_code == 401


def test_dev_proxy_origin_is_same_origin(app):
    """Vite proxies /api without changeOrigin: Host and Origin are both the dev server's, so the check passes."""
    c = login(app, "s.rao", base="https://127.0.0.1:5179")
    r = c.post("/api/recs/R-XS/decision", json={"decision": "accept"}, headers={"Origin": "https://127.0.0.1:5179"})
    assert r.status_code == 200


def test_health_is_public_and_empty(app):
    assert TestClient(app, base_url=HTTPS).get("/api/health").json() == {"status": "ok"}


# ---------------------------------------------------------------- function-level authorisation matrix

TICK = {"as_of": CLOCK}
PROJECT_BODY = {"end_customer": "Thane Warehouse", "customer_tax_id": gstin(ENT), "install_date": "2026-12-20",
                "site_desc": "warehouse, 1 floor, 8 cameras, 30-day recording"}
ROUTES = [  # method, path, body, roles allowed (others: 403; anonymous: 401)
    ("GET", "/api/me", None, "*"),
    ("GET", "/api/clock", None, "*"),
    ("POST", "/api/clock", TICK, {"sales_head"}),
    ("GET", "/api/digest", None, {"seller", "solution_lead", "sales_head"}),
    ("POST", "/api/recs/R-GAP/flag", {"reason": "wrong site"}, {"seller", "solution_lead", "sales_head"}),
    ("POST", "/api/recs/R-GAP/decision", {"decision": "accept"}, {"seller", "solution_lead", "sales_head"}),
    ("GET", "/api/whatsapp/s.rao", None, {"seller", "solution_lead", "sales_head"}),
    ("GET", "/api/accounts", None, {"seller", "sales_head", "finance"}),
    ("GET", f"/api/accounts/{SAI}", None, {"seller", "solution_lead", "sales_head", "finance"}),
    ("GET", "/api/dashboard", None, {"sales_head"}),
    ("POST", "/api/sla/tick", TICK, {"sales_head"}),
    ("POST", "/api/engines/run", {}, {"sales_head"}),
    ("GET", "/api/settings", None, {"sales_head"}),
    ("PUT", "/api/settings", {"cost_of_funds": 0.09}, {"sales_head"}),
    ("GET", "/api/eval", None, {"sales_head"}),
    ("GET", "/api/business-case", None, {"sales_head", "finance"}),
    ("GET", "/api/power", None, {"sales_head", "finance"}),
    ("GET", "/api/audit/verify", None, {"sales_head", "finance"}),
    ("GET", "/api/steward/queue", None, {"finance"}),
    ("POST", "/api/steward/1", {"action": "reject"}, {"finance"}),
    ("POST", f"/api/credit/{SAI}/kill-switch", {"on": False, "reason": "matrix check"}, {"finance"}),
    ("POST", "/api/bom", {"site_desc": "office, 2 floors, 12 cameras"}, {"partner"}),
    ("POST", "/api/site/read", {"site_desc": "office, 2 floors, 12 cameras"}, {"partner"}),
    ("POST", "/api/projects", PROJECT_BODY, {"partner"}),
    ("GET", "/api/projects", None, {"partner"}),
    ("GET", "/api/projects/P-ANDHERI", None, "*"),
    ("GET", "/api/partner/renewals", None, {"partner"}),
    ("GET", "/bc/v2.0/companies", None, {"sales_head", "finance"}),
    ("GET", f"/bc/v2.0/companies({BC_ME})/customers", None, {"sales_head", "finance"}),
]
ROLES = ("seller", "solution_lead", "sales_head", "finance", "partner")


def test_authorisation_matrix(app, as_, monkeypatch):
    monkeypatch.setattr(routing, "run_all", lambda con, as_of: {"as_of": as_of})
    anon = TestClient(app, base_url=HTTPS)
    for method, path, body, allowed in ROUTES:
        assert anon.request(method, path, json=body).status_code == 401, path
        for role in ROLES:
            status = as_(USERS[role]).request(method, path, json=body).status_code
            if allowed == "*" or role in allowed:
                assert status not in (401, 403), (role, method, path, status)
            else:
                assert status == 403, (role, method, path, status)


def test_object_level_access_is_404(as_):
    assert as_("sai").get("/api/projects/P-ANDHERI").status_code == 200
    assert as_("om").get("/api/projects/P-ANDHERI").status_code == 404          # partner A -> partner B's project
    assert as_("a.khan").get("/api/projects/P-ANDHERI").status_code == 404
    assert as_("s.rao").get(f"/api/accounts/{OM}").status_code == 404            # another seller's account
    assert as_("a.khan").get(f"/api/accounts/{OM}").status_code == 200
    assert as_("s.rao").get("/api/accounts/NOPE").status_code == 404
    assert as_("s.rao").post("/api/recs/R-KHAN/decision", json={"decision": "accept"}).status_code == 404
    assert as_("head").post("/api/recs/R-HOLD/decision", json={"decision": "accept"}).status_code == 404  # holdout
    assert as_("s.rao").get("/api/whatsapp/a.khan").status_code == 404
    assert as_("head").get("/api/whatsapp/fin").status_code == 404
    assert as_("fin").post("/api/credit/NOPE/kill-switch", json={"on": True, "reason": "test"}).status_code == 404
    assert as_("head").post(f"/api/credit/{SAI}/kill-switch", json={"on": True, "reason": "test"}).status_code == 403
    hits = as_("a.khan").get("/api/accounts").json()["items"]
    assert [h["party_id"] for h in hits] == [OM]


def test_bola_denials_are_audited(world, as_):
    as_("s.rao").get(f"/api/accounts/{OM}")
    con = db.connect(world)
    assert con.execute("SELECT COUNT(*) FROM audit_log WHERE action = 'authz.deny' AND actor = 's.rao'").fetchone()[0] == 1
    assert audit.verify(con)["ok"]


# ---------------------------------------------------------------- partner property-level filtering

FORBIDDEN_KEY = re.compile(r"gm|margin|rebate|floor|cost|priority|oem", re.IGNORECASE)
ALLOWED_KEYS = {"floors"}   # building floors on the site, not a discount floor


def keys(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield k
            yield from keys(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from keys(v)


def test_partner_responses_carry_no_confidential_keys(app):
    c = TestClient(app, base_url=HTTPS)
    bodies = [c.post("/api/login", json={"user_id": "sai", "password": PW}).json()]
    c.headers["X-CSRF-Token"] = bodies[0]["csrf_token"]
    flagship = {"site_desc": "office, 3 floors, 40 cameras, 30-day recording, government"}
    for method, path, body in [("GET", "/api/me", None), ("GET", "/api/clock", None), ("POST", "/api/bom", flagship),
                               ("POST", "/api/projects", PROJECT_BODY), ("GET", "/api/projects", None),
                               ("GET", "/api/projects/P-ANDHERI", None), ("GET", "/api/partner/renewals", None)]:
        r = c.request(method, path, json=body)
        assert r.status_code in (200, 201), (path, r.text)
        bodies.append(r.json())
    leaked = {k for b in bodies for k in keys(b) if FORBIDDEN_KEY.search(k) and k not in ALLOWED_KEYS}
    assert not leaked
    assert len(bodies[3]["lines"]) >= 8


# ---------------------------------------------------------------- digest, cards, WhatsApp

def test_digest_order_states_and_languages(as_):
    d = as_("s.rao").get("/api/digest").json()
    assert [c["rec_id"] for c in d["cards"]] == ["R-GAP", "R-XS", "R-EXP", "R-PROP", "R-ENT"]  # exploration pinned at 3
    assert d["total"] == 5 and d["gp_total"] == pytest.approx(48_000 + 4 * 20_000)
    gap = d["cards"][0]
    assert gap["sla_stage"] == "T+0" and not gap["overdue"] and gap["project_name"] == "Andheri office"
    assert gap["annualised_roc"] == pytest.approx(rank.priority(0.3, 48_000, 100_000, 30)[2])
    assert d["provenance"]["est_gp"] == "synthetic"
    assert d["cards"][3]["party_name"].startswith("Proprietor ") and "Ramesh" not in json.dumps(d)
    hi = as_("s.rao").get("/api/digest?lang=hi").json()
    assert "जोड़ें" in hi["cards"][0]["reason_text"] and hi["review_status"].startswith("pending")
    khan = as_("a.khan").get("/api/digest").json()
    assert [c["rec_id"] for c in khan["cards"]] == ["R-KHAN"]                   # held card stays out of the digest
    assert as_("s.rao").get("/api/digest?lang=fr").status_code == 422


def test_whatsapp_lists_todays_top_five_by_account(world, as_):
    con = db.connect(world)
    for i in range(80):
        add_rec(con, f"R-BULK{i:02d}", ENT, "s.rao", "renewal", "amc", "AMC-CCTV-COMP-12", facts_xs(), 50 - i / 10)
    con.commit()
    top = as_("s.rao").get("/api/digest?limit=5").json()["cards"]
    assert [c["rec_id"] for c in top] == ["R-GAP", "R-XS", "R-EXP", "R-PROP", "R-ENT"]
    accounts = [c["party_name"] + (f", {c['project_name']}" if c["project_name"] else "") for c in top]
    for lang, verb in (("en", "Add cabling"), ("hi", "cabling जोड़ें"), ("te", "cabling జోడించండి")):
        w = as_("s.rao").get(f"/api/whatsapp/s.rao?lang={lang}").json()
        assert w["chars"] == len(w["text"]) <= 1024 and w["text"].startswith("*GapSense*")
        lines = [l for l in w["text"].split("\n") if re.match(r"\d+\. ", l)]
        assert [l.split(". ", 1)[1].split("*")[1] for l in lines] == accounts     # Today's top 5, same order
        assert lines[0].startswith("1. *Sai Secure Systems, Andheri office*: ") and verb in lines[0] and "1,200" in lines[0]
        assert "Ramesh" not in w["text"] and accounts[3].startswith("Proprietor ")  # natural persons stay pseudonymised
        assert "/today" in w["text"] and "80" in w["text"]    # "+80 more": the backlog stays in the app
    assert as_("head").get("/api/whatsapp/a.khan").status_code == 200
    assert as_("head").get("/api/whatsapp/head").status_code == 200                # the head's own escalations


# ---------------------------------------------------------------- decisions and the SLA clock

def test_decision_flow(as_):
    s = as_("s.rao")
    assert s.post("/api/recs/R-XS/decision", json={"decision": "not_now"}).status_code == 422
    assert s.post("/api/recs/R-XS/decision", json={"decision": "not_now", "reason": "  "}).status_code == 422
    assert s.post("/api/recs/R-XS/decision", json={"decision": "won"}).status_code == 422        # illegal from created
    assert s.post("/api/recs/R-XS/decision", json={"decision": "maybe"}).status_code == 422
    for decision, state in [("accept", "accepted"), ("contacted", "contacted"), ("won", "won")]:
        r = s.post("/api/recs/R-XS/decision", json={"decision": decision})
        assert r.status_code == 200 and r.json()["state"] == state
    r = s.post("/api/recs/R-PROP/decision", json={"decision": "not_now", "reason": "budget frozen"})
    assert r.json()["state"] == "rejected"
    r = s.post("/api/recs/R-PROP/decision", json={"decision": "won"})
    assert r.status_code == 422 and r.json()["detail"] == "Cannot mark as won a card that is rejected"
    r = s.post("/api/recs/R-GAP/decision", json={"decision": "need_lead"})
    assert r.json()["owner_user"] == "sl.surveillance"
    assert s.post("/api/recs/R-GAP/decision", json={"decision": "accept"}).status_code == 404   # now the lead's card
    assert [c["rec_id"] for c in as_("sl.surveillance").get("/api/digest").json()["cards"]] == ["R-GAP"]
    assert as_("s.rao").post("/api/recs/R-ENT/flag", json={"reason": "already has a UPS"}).json()["flagged"]
    k = as_("head").get("/api/dashboard").json()["kpis"]
    assert k["accepted_rate"] == pytest.approx(0.5) and k["won_gp"] == 20_000


def test_clock_advance_and_tick_reassign_at_t7(app, world, as_):
    head = as_("head")
    r = head.post("/api/sla/tick", json={"as_of": "2026-12-16"})                 # T+6 business days
    assert r.status_code == 200 and r.json().get("sla.t7_reassign", 0) == 0
    r = head.post("/api/sla/tick", json={"as_of": "2026-12-17"})                 # T+7
    assert r.json()["sla.t7_reassign"] >= 1
    assert head.get("/api/clock").json() == {"as_of": "2026-12-17"}
    back = head.post("/api/sla/tick", json={"as_of": "2026-12-16"})              # escalations cannot be undone
    assert back.status_code == 422 and "only moves forward" in back.json()["detail"]
    assert head.post("/api/sla/tick", json={"as_of": "2026-12-17"}).status_code == 200   # same day is a no-op
    dash = head.get("/api/dashboard").json()
    gap = next(c for c in dash["escalations"] if c["rec_id"] == "R-GAP")
    assert gap["owner_user"] == "sl.surveillance" and gap["sla_stage"] == "T+7"
    assert "R-GAP" not in [c["rec_id"] for c in as_("s.rao").get("/api/digest").json()["cards"]]
    assert {s["stage"] for s in dash["by_stage"]} == {"T+0", "T+1", "T+2", "T+3", "T+7", "T+30"}
    assert dash["suppressions"] == [{"reason": "collect_first", "count": 1}]
    assert api.create_app(world).state.clock == "2026-12-17"                      # restart resumes the clock
    assert as_("s.rao").post("/api/clock", json={"as_of": CLOCK}).status_code == 403


def test_kill_switch_requires_reason_and_holds_cards(world, as_):
    fin = as_("fin")
    assert fin.post(f"/api/credit/{SAI}/kill-switch", json={"on": True}).status_code == 422
    r = fin.post(f"/api/credit/{SAI}/kill-switch", json={"on": True, "reason": "cheque bounced"})
    assert r.json() == {"party_id": SAI, "kill_switch": True, "held": 2, "kept": 0}
    assert [c["rec_id"] for c in as_("s.rao").get("/api/digest").json()["cards"]] == ["R-PROP", "R-ENT", "R-EXP"]  # pinned slot 3 sorts after 2 cards
    acct = as_("s.rao").get(f"/api/accounts/{SAI}").json()
    assert acct["credit"]["status"] == "kill_switch"
    assert all(c["guardrail_flags"] == ["kill_switch"] and c["reason_text"].startswith("Held") for c in acct["open_cards"])
    row = db.connect(world).execute("SELECT actor, detail FROM audit_log WHERE action = 'credit.kill_switch'").fetchone()
    assert row[0] == "fin" and json.loads(row[1])["reason"] == "cheque bounced"


def test_kill_switch_leaves_cards_a_person_already_took_on(world, as_):
    s = as_("s.rao")
    assert s.post("/api/recs/R-GAP/decision", json={"decision": "accept"}).json()["state"] == "accepted"
    assert as_("head").post("/api/sla/tick", json={"as_of": "2026-12-17"}).json()["sla.t7_reassign"] >= 1   # R-XS at T+7
    assert db.connect(world).execute("SELECT state FROM recommendation_log WHERE rec_id = 'R-XS'").fetchone()[0] == "reassigned"
    r = as_("fin").post(f"/api/credit/{SAI}/kill-switch", json={"on": True, "reason": "cheque bounced"})
    assert r.json() == {"party_id": SAI, "kill_switch": True, "held": 1, "kept": 1}   # R-XS held (nobody acted), R-GAP kept
    states = dict(db.connect(world).execute("SELECT rec_id, state FROM recommendation_log WHERE party_id = ?", (SAI,)))
    assert states == {"R-GAP": "accepted", "R-XS": "suppressed"}
    assert "R-GAP" in [c["rec_id"] for c in s.get("/api/digest").json()["cards"]]       # the seller still has it
    assert s.post("/api/recs/R-GAP/decision", json={"decision": "contacted"}).json()["state"] == "contacted"


def test_sales_head_works_cards_escalated_to_them(world, as_):
    head = as_("head")
    assert head.get("/api/digest").json()["cards"] == []                        # nothing reaches the head before T+7
    assert head.post("/api/sla/tick", json={"as_of": "2026-12-17"}).status_code == 200
    mine = head.get("/api/digest").json()["cards"]
    assert {c["rec_id"] for c in mine} == {"R-XS", "R-EXP", "R-PROP", "R-ENT", "R-KHAN"}  # no Solution Lead: to the head
    assert all(c["owner_user"] == "head" and c["state"] == "reassigned" for c in mine)
    assert "R-GAP" not in {c["rec_id"] for c in mine}                            # R-GAP went to its Solution Lead
    r = head.post("/api/recs/R-XS/decision", json={"decision": "accept"})
    assert r.status_code == 200 and r.json()["state"] == "accepted" and r.json()["owner_user"] == "head"
    assert head.post("/api/recs/R-ENT/decision", json={"decision": "not_now", "reason": "budget frozen"}).json()["state"] == "rejected"
    w = head.get("/api/whatsapp/head").json()["text"]
    assert "*Sai Secure Systems*: Offer display" in w and "Enterprise Corp*" in w


# ---------------------------------------------------------------- accounts

def test_account_360(as_):
    a = as_("s.rao").get(f"/api/accounts/{SAI}").json()
    assert a["party"]["pan"] == SAI and a["party"]["constitution"] == "company"
    assert a["registrations"][0]["state"] == "Maharashtra" and a["registrations"][0]["sites"][0]["pin"] == "400069"
    typo = next(s for s in a["source_accounts"] if s["src_id"] == "SRC-TYPO")
    assert typo["match_method"] is None and typo["gstin_fix"] == SAI_GSTIN and len(a["source_accounts"]) == 4
    assert a["projects"][0]["x_of_n"] == "6 of 9"
    assert {s["slot"] for s in a["projects"][0]["coverage"] if not s["owned"]} == {"cabling", "amc", "monitoring"}
    assert next(c for c in a["categories"] if c["category"] == "display") == {"category": "display", "bought": True,
                                                                               "value_12m": 10000}
    assert a["subscriptions"][0]["days_to_expiry"] == 38
    assert a["credit"] == {"status": "ok", "unused_limit": 1_800_000, "overdue_days": 0}
    assert [c["rec_id"] for c in a["open_cards"]] == ["R-GAP", "R-XS"]
    assert as_("sl.surveillance").get(f"/api/accounts/{SAI}").json()["credit"] is None   # lead sees the account, not credit
    om = as_("fin").get(f"/api/accounts/{OM}").json()
    assert om["credit"]["status"] == "collect_first"
    assert om["open_cards"][-1]["guardrail_flags"] == ["collect_first"]


def test_account_search(as_):
    hits = as_("s.rao").get("/api/accounts?q=sai secure").json()
    assert [h["party_id"] for h in hits["items"]] == [SAI] and hits["items"][0]["source_count"] == 3
    assert as_("fin").get(f"/api/accounts?q={SAI_GSTIN[:9]}").json()["items"][0]["party_id"] == SAI
    assert as_("fin").get("/api/accounts?q=%25").json()["total"] == 0                  # LIKE wildcards are literal
    assert as_("fin").get("/api/accounts?q=ramesh").json()["items"][0]["legal_name"].startswith("Proprietor ")



def test_account_search_takes_free_form_queries(as_):
    """Words in any order or joined by punctuation, GSTIN with spaces, initials, and typos all find the account."""
    fin = as_("fin")
    for q in ("secure sai", "sai-secure", "Sai  Secure", "S.A.I", "Sia Secure", "Sai Secure Sytems",
              " ".join([SAI_GSTIN[:2], SAI_GSTIN[2:7], SAI_GSTIN[7:12]]).lower()):
        r = fin.get("/api/accounts", params={"q": q})
        assert r.status_code == 200 and SAI in [h["party_id"] for h in r.json()["items"]], q
    for q in ("xyz corp", "'; DROP TABLE party --", "%", "\u0939\u093f"):
        assert fin.get("/api/accounts", params={"q": q}).json()["total"] == 0, q
    assert as_("a.khan").get("/api/accounts", params={"q": "Sia Secure"}).json()["total"] == 0   # typo match keeps scope

def test_pagination_is_clamped(as_):
    fin = as_("fin")
    r = fin.get("/api/accounts?limit=100000").json()
    assert r["limit"] == 200 and r["total"] == 4
    r = fin.get("/api/accounts?limit=2&offset=1").json()
    assert len(r["items"]) == 2 and r["total"] == 4 and r["offset"] == 1
    assert fin.get("/api/accounts?limit=0").status_code == 422
    assert fin.get("/api/accounts?offset=-1").status_code == 422
    assert len(as_("s.rao").get("/api/digest?limit=2").json()["cards"]) == 2


# ---------------------------------------------------------------- finance: steward

def test_steward_merge_links_the_records_past_purchases_at_once(world, as_):
    with db.connect(world) as con:
        con.execute("INSERT INTO transaction_line (src_id, party_id, division, sku, inv_date, qty, value, gross_margin, "
                    "credit_days) VALUES ('SRC-TYPO', NULL, 'brand', 'MTX-CAM-D4', '2026-09-01', 2, 20000, 2000, 30)")
    fin = as_("fin")
    item = fin.get("/api/steward/queue").json()["items"][0]["id"]
    assert fin.post(f"/api/steward/{item}", json={"action": "merge"}).json()["status"] == "merged"
    with db.connect(world) as con:
        assert con.execute("SELECT party_id FROM transaction_line WHERE src_id = 'SRC-TYPO'").fetchone()[0] == SAI


def test_steward_queue_and_merge(as_):
    fin = as_("fin")
    q = fin.get("/api/steward/queue").json()
    assert q["total"] == 1 and q["items"][0]["gstin_fix"] == SAI_GSTIN and q["items"][0]["raw_gstin"] == TYPO_GSTIN
    item = q["items"][0]["id"]
    assert fin.post(f"/api/steward/{item}", json={"action": "merge"}).json()["status"] == "merged"
    assert fin.post(f"/api/steward/{item}", json={"action": "merge"}).status_code == 409
    assert fin.post("/api/steward/999", json={"action": "merge"}).status_code == 404
    assert fin.get("/api/steward/queue").json()["total"] == 0
    src = {s["src_id"]: s for s in fin.get(f"/api/accounts/{SAI}").json()["source_accounts"]}
    assert src["SRC-TYPO"]["match_method"] == "steward"


# ---------------------------------------------------------------- partners

def test_bom_and_registration(as_):
    sai = as_("sai")
    b = sai.post("/api/bom", json={"site_desc": "office, 3 floors, 40 cameras, 30-day recording, government"}).json()
    cams = [line for line in b["lines"] if line["slot"] == "ip_camera"]
    assert cams and all(line["brand"] in ("Matrix", "Sparsh") for line in cams) and b["site"]["is_government"]
    assert b["partner_recurring_share"] == pytest.approx(0.2 * b["recurring_total"], abs=0.01)
    s = sai.post("/api/bom", json={"site_desc": "office, 40 cameras", "floors": 2, "government": False}).json()["site"]
    assert s["floors"] == 2 and "floors" not in s["assumed"] and not s["is_government"]
    assert sai.post("/api/bom", json={"site_desc": "a nice office"}).status_code == 422
    assert sai.post("/api/bom", json={"cameras": 5000}).status_code == 422
    assert sai.post("/api/bom", json={"cameras": 8, "gm_pct": 1}).status_code == 422              # mass assignment
    r = sai.post("/api/projects", json=PROJECT_BODY)
    assert r.status_code == 201 and r.json()["x_of_n"] == "0 of 9" and r.json()["expires_at"] == "2027-03-08"
    clash = as_("om").post("/api/projects", json=PROJECT_BODY)                                    # first come first served:
    assert clash.status_code == 201 and clash.json()["status"] == r.json()["status"]             # same as any: no rival oracle
    assert "clash" not in clash.text
    assert sai.post("/api/projects", json={**PROJECT_BODY, "install_date": "2026-12-01"}).status_code == 400
    assert sai.post("/api/projects", json={**PROJECT_BODY, "customer_tax_id": "27ABCDE1234F1Z9"}).status_code == 400
    mine = sai.get("/api/projects").json()
    assert mine["total"] == 2 and {p["project_id"] for p in mine["items"]} >= {"P-ANDHERI"}
    ren = sai.get("/api/partner/renewals").json()
    assert [x["sub_id"] for x in ren["items"]] == ["SUB-1"] and ren["items"][0]["days_to_expiry"] == 38



def test_registration_rejects_double_submit_and_explains_a_gstin_typo(as_):
    sai = as_("sai")
    assert sai.post("/api/projects", json=PROJECT_BODY).status_code == 201
    again = sai.post("/api/projects", json={**PROJECT_BODY, "customer_tax_id": gstin(ENT).lower()})
    assert again.status_code == 409 and "already registered" in again.json()["detail"]
    other_site = {**PROJECT_BODY, "site_desc": "office, 2 floors, 12 cameras"}                   # same customer, new site
    assert sai.post("/api/projects", json=other_site).status_code == 201
    good = gstin("AABCT1234Q")
    typo = good[:14] + ("A" if good[14] != "A" else "B")
    r = sai.post("/api/projects", json={**PROJECT_BODY, "customer_tax_id": typo})
    assert r.status_code == 400 and r.json()["detail"].endswith(f"should end in {good[14]}. Check for a typo.")


def test_bom_reads_free_form_site_text(as_):
    sai = as_("sai")
    for text, want in [("factory with forty five cameras", {"cameras": 45}),
                       ("one hundred and twenty cameras over three floors", {"cameras": 120, "floors": 3}),
                       ("ofice 3 flors 40 camras", {"cameras": 40, "floors": 3}),
                       ("need 25 cctv, 1 mahina recording", {"cameras": 25, "retention_days": 30}),
                       ("government hospital, 60 cameras, 90 days", {"cameras": 60, "retention_days": 90}),
                       ("30 cameras, 1 year retention", {"retention_days": 365})]:
        r = sai.post("/api/bom", json={"site_desc": text})
        assert r.status_code == 200, text
        assert {k: r.json()["site"][k] for k in want} == want, text
    r = sai.post("/api/bom", json={"site_desc": "office 12.5 cameras"})
    assert r.status_code == 422 and "whole number" in r.json()["detail"]

def test_body_size_limit(as_):
    r = as_("sai").post("/api/bom", json={"site_desc": "x" * 70_000})
    assert r.status_code == 413 and r.json() == {"detail": "Request body too large"}


# ---------------------------------------------------------------- sales head and finance views

def test_settings_roundtrip(as_):
    head = as_("head")
    s = head.get("/api/settings").json()
    assert s["cost_of_funds"] == 0.09 and s["value_weight"] is None and s["exploration_share"] == 0.10
    r = head.put("/api/settings", json={"cost_of_funds": 0.08, "value_weight": 0.25, "weight_renewal": 1.5})
    assert r.json()["cost_of_funds"] == 0.08 and rank.SETTINGS["weights"]["renewal"] == 1.5
    assert head.put("/api/settings", json={"cost_of_funds": 2}).status_code == 422
    assert head.put("/api/settings", json={"overdue_warn_days": 90}).status_code == 422
    assert head.put("/api/settings", json={"min_days": None}).status_code == 422
    assert head.put("/api/settings", json={"value_weight": None}).json()["value_weight"] is None


def test_business_case_and_power(as_):
    bc = as_("fin").get("/api/business-case").json()
    base = next(s for s in bc["scenarios"] if s["name"] == "base")
    assert round(base["result_cr"], 2) == 1.15 and "annuity" in base["parts"]
    assert bc["sample_size"] == 2943 and bc["max_loss_if_stopped_cr"] == pytest.approx(0.9)
    rows = as_("head").get("/api/power").json()["rows"]
    assert [r["per_group"] for r in rows][::2] == [25582, 2943]
    assert as_("head").get("/api/power?p2=0.2").status_code == 422


def test_eval_with_and_without_files(world, as_):
    head = as_("head")
    assert head.get("/api/eval").json() == {"synthetic": None, "uci": None, "truth_sha256": None,
                                            "provenance": {"uci": "real", "synthetic": "synthetic"}}
    uci = {"shipped": "itemknn", "test": {"popularity": {"precision": 0.04, "hit_rate": 0.2},
                                          "itemknn": {"precision": 0.0575, "hit_rate": 0.25}},
           "lift_vs_popularity": {"itemknn": {"precision": {"lift": 0.44, "ci_low": 0.342, "ci_high": 0.55}}},
           "tradeoff_curve": [{"w": 0.0, "p_at_k": 0.0575}, {"w": None, "p_at_k": 0.0132}]}
    (world.parent / "eval_uci.json").write_text(json.dumps(uci))
    (world.parent / "eval_synthetic.json").write_text(json.dumps({"methods": [], "recall": 0.8}))
    (world.parent / "truth.sealed.json").write_bytes(b"sealed")
    e = head.get("/api/eval").json()
    knn = next(m for m in e["uci"]["methods"] if m["method"] == "itemknn")
    assert knn["p_at_10"] == 0.0575 and knn["ci_low"] == 0.342 and knn["shipped"]
    assert e["uci"]["tradeoff"][-1] == {"w": "pure_cash", "p_at_10": 0.0132}
    assert e["synthetic"] == {"methods": [], "recall": 0.8}
    assert e["truth_sha256"] == hashlib.sha256(b"sealed").hexdigest()


def test_audit_verify(as_):
    v = as_("fin").get("/api/audit/verify").json()
    assert v["ok"] and v["rows"] > 7 and v["first_bad_id"] is None


def test_engines_run_on_the_small_world(as_):
    r = as_("head").post("/api/engines/run", json={"as_of": "2026-12-09"})
    assert r.status_code == 200, r.text
    assert as_("head").get("/api/clock").json() == {"as_of": "2026-12-09"}


def test_bc_mock(world, as_):
    folder = world.parent / "bc"
    for cid in (BC_ME, "ME"):
        (folder / cid).mkdir(parents=True)
        (folder / cid / "customers.json").write_text(json.dumps({"value": [{"number": str(i)} for i in range(5)]}))
    (folder / "companies.json").write_text(json.dumps({"value": [{"id": BC_ME, "name": "CNL Market Entry"},
                                                                 {"id": "ME", "name": "not a GUID"}]}))
    r = as_("fin").get(f"/bc/v2.0/companies({BC_ME})/customers?$top=2&$skip=1")
    assert r.status_code == 200 and [c["number"] for c in r.json()["value"]] == ["1", "2"]
    assert r.headers["cache-control"] == "no-store" and "@odata.nextLink" in r.json()
    assert as_("fin").get("/bc/v2.0/companies(XX)/customers").status_code == 404
    assert as_("fin").get("/bc/v2.0/companies(ME)/customers").status_code == 404   # listed, but never a path
    assert as_("fin").get(f"/bc/v2.0/companies({BC_ME})/vendors").status_code == 422
    assert as_("fin").get(f"/bc/v2.0/companies({BC_ME})/customers?$top=0").status_code == 422
    assert as_("head").get("/bc/v2.0/companies").json()["value"][0]["id"] == BC_ME


# ---------------------------------------------------------------- static frontend

def test_spa_fallback_and_csp(world, tmp_path):
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<!doctype html><title>GapSense</title>")
    (dist / "assets" / "app-1a2b.js").write_text("console.log(1)")
    (tmp_path / "secret.txt").write_text("no")
    c = TestClient(api.create_app(world, frontend_dist=dist), base_url=HTTPS)
    for path in ("/", "/digest", "/accounts/X"):
        r = c.get(path)
        assert r.status_code == 200 and "GapSense" in r.text
        assert "style-src 'self' 'unsafe-inline'" in r.headers["content-security-policy"]
        assert "script-src" not in r.headers["content-security-policy"]
    r = c.get("/assets/app-1a2b.js")
    assert "immutable" in r.headers["cache-control"] and r.headers.get("etag")
    assert "GapSense" in c.get("/%2e%2e/secret.txt").text                       # traversal falls back to the SPA
    assert c.get("/api/nope").status_code == 404 and c.get("/bc").status_code == 404


def test_matrix_covers_every_route():
    """A new route must be added to ROUTES (or be one of the session routes tested above)."""
    ids_ = {"R-GAP": "{rec_id}", "s.rao": "{user_id}", "steward/1": "steward/{item_id}", "P-ANDHERI": "{project_id}",
            SAI: "{party_id}", f"({BC_ME})/customers": "({company_id})/{entity}"}
    covered = set()
    for method, path, _, _ in ROUTES:
        for concrete, template in ids_.items():
            path = path.replace(concrete, template)
        covered.add((method, path))
    for router in (api.api, api.bc):
        for route in router.routes:
            for method in route.methods:
                assert (method, route.path) in covered or route.path in ("/api/login", "/api/logout", "/api/health", "/api/demo-login"), \
                    (method, route.path)


# ---------------------------------------------------------------- one-click demo sign-in (local demo build only)

def test_demo_login_signs_in_without_password(app, monkeypatch):
    monkeypatch.setattr(auth, "DEMO_LOGIN", True)
    c = TestClient(app, base_url=HTTPS)
    users = c.get("/api/demo-login").json()
    assert users["enabled"] and any(u["user_id"] == "s.rao" for u in users["users"])
    r = c.post("/api/demo-login", json={"user_id": "s.rao"})
    assert r.status_code == 200 and r.json()["role"] == "seller" and r.json()["csrf_token"]
    assert c.get("/api/me").json()["user_id"] == "s.rao"
    assert c.post("/api/demo-login", json={"user_id": "nobody"}).status_code == 404


def test_demo_login_is_off_outside_the_demo_build(app, monkeypatch):
    monkeypatch.setattr(auth, "DEMO_LOGIN", False)
    c = TestClient(app, base_url=HTTPS)
    assert c.get("/api/demo-login").json() == {"enabled": False, "users": []}
    assert c.post("/api/demo-login", json={"user_id": "s.rao"}).status_code == 404


def test_site_read_matches_what_the_bom_uses(as_):
    sai = as_("sai")
    text = "CCTV for 3 floors with 15 cameras on each floor"
    r = sai.post("/api/site/read", json={"site_desc": text}).json()
    site = sai.post("/api/bom", json={"site_desc": text}).json()["site"]
    assert (r["cameras"], r["floors"]) == (site["cameras"], site["floors"]) == (45, 3)
    assert "error" in sai.post("/api/site/read", json={"site_desc": "a nice office"}).json()
