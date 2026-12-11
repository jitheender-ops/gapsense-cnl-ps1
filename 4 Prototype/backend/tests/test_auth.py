import os

os.environ.pop("GAPSENSE_DEV", None)  # exercise production cookie/HSTS settings

import pytest
from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.testclient import TestClient
from pwdlib.hashers.argon2 import Argon2Hasher
from pydantic import BaseModel

from gapsense import audit, auth, db
from gapsense.auth import User
from gapsense.security_headers import MAX_BODY, SecurityMiddleware

PW = "correct-horse-battery-staple"  # test-only password
HTTPS = "https://testserver"  # __Host- cookies are Secure; the client only returns them over https


def _party(con, pid, owner):
    con.execute("INSERT INTO party (party_id, legal_name, constitution, kind, segment, city, owner_user, branch) "
                "VALUES (?, ?, 'C', 'partner', 'mid', 'Mumbai', ?, 'Mumbai')", (pid, pid, owner))


def _project(con, prj, partner):
    con.execute("INSERT INTO project (project_id, partner_id, end_customer, site_desc, site_type, template, "
                "registered_at, expires_at, status, est_value) "
                "VALUES (?, ?, 'end', 'desc', 'office', 'surveillance', '2026-12-01', '2027-03-01', 'registered', 1)",
                (prj, partner))


@pytest.fixture
def con(tmp_path):
    c = db.connect(tmp_path / "t.db")
    db.init(c)
    _party(c, "P_RAO", "s.rao")
    _party(c, "P_KHAN", "a.khan")
    _party(c, "P_SAI", "s.rao")
    _party(c, "P_OTHER", "a.khan")
    _project(c, "PRJ_SAI", "P_SAI")
    _project(c, "PRJ_OTHER", "P_OTHER")
    c.execute("INSERT INTO recommendation_log (rec_id, party_id, engine, category, est_value, est_gp, probability, "
              "credit_days, priority, facts_json, reason_text, owner_user, solution_lead, state, created_at, due_at) "
              "VALUES ('R1', 'P_KHAN', 'solution_gap', 'cabling', 1, 1, 0.5, 30, 1, '{}', 'r', 'a.khan', "
              "'sl.surveillance', 'created', '2026-12-01', '2026-12-02')")
    c.commit()
    for uid, role, party in [("s.rao", "seller", None), ("head", "sales_head", None), ("sai", "partner", "P_SAI")]:
        auth.create_user(c, uid, uid.title(), role, PW, party_id=party, branch="Mumbai")
    yield c
    c.close()


@pytest.fixture
def clock(monkeypatch):
    t = [10_000.0]
    monkeypatch.setattr(auth, "_now", lambda: t[0])
    auth._sessions.clear()
    auth._failures.clear()
    yield t
    auth._sessions.clear()
    auth._failures.clear()


class LoginIn(BaseModel):
    user_id: str
    password: str


@pytest.fixture
def client(con, clock):
    app = FastAPI()
    app.add_middleware(SecurityMiddleware)

    @app.post("/api/login")
    def login(body: LoginIn, request: Request, response: Response):
        return auth.login(con, body.user_id, body.password, request, response)

    @app.post("/api/logout")
    def logout(request: Request, response: Response, user: User = Depends(auth.current_user)):
        auth.logout(con, request, response)
        return {"ok": True}

    @app.get("/api/me")
    def me(user: User = Depends(auth.current_user)):
        return user.public()

    @app.post("/api/echo")
    def echo(body: dict, user: User = Depends(auth.current_user)):
        return {"n": len(body)}

    @app.get("/api/dashboard")
    def dashboard(user: User = Depends(auth.require_roles("sales_head"))):
        return {"ok": True}

    @app.get("/api/accounts/{party_id}")
    def account(party_id: str, user: User = Depends(auth.current_user)):
        auth.assert_party_access(user, party_id, con)
        return {"party_id": party_id}

    return TestClient(app, base_url=HTTPS)


def _login(client, uid="s.rao", pw=PW):
    r = client.post("/api/login", json={"user_id": uid, "password": pw})
    assert r.status_code == 200, r.text
    return r.json()["csrf_token"]


def _audit_actions(con):
    return [(r["actor"], r["action"]) for r in con.execute("SELECT actor, action FROM audit_log ORDER BY id")]


# ---- passwords and users ----------------------------------------------------------------

def test_create_user_policy_and_argon2id(con):
    with pytest.raises(ValueError):
        auth.create_user(con, "x", "X", "seller", "short-pw")
    with pytest.raises(ValueError):
        auth.create_user(con, "x", "X", "partner", PW)  # partner without party
    with pytest.raises(ValueError):
        auth.create_user(con, "x", "X", "seller", PW, party_id="P_RAO")
    with pytest.raises(ValueError):
        auth.create_user(con, "x", "X", "admin", PW)
    pw_hash = con.execute("SELECT pw_hash FROM users WHERE user_id = 's.rao'").fetchone()[0]
    assert pw_hash.startswith("$argon2id$")
    assert ("system", "user.create") in _audit_actions(con)
    assert PW not in str([tuple(r) for r in con.execute("SELECT * FROM audit_log")])


def test_login_sets_hardened_cookie(client, con):
    r = client.post("/api/login", json={"user_id": "s.rao", "password": PW})
    assert r.status_code == 200
    body = r.json()
    assert body["user_id"] == "s.rao" and body["role"] == "seller" and body["party_id"] is None
    assert len(body["csrf_token"]) >= 40
    cookie = r.headers["set-cookie"].lower()
    assert cookie.startswith("__host-gs_session=")
    for attr in ("httponly", "secure", "samesite=strict", "path=/"):
        assert attr in cookie
    assert "domain" not in cookie
    me = client.get("/api/me").json()
    assert me["user_id"] == "s.rao" and me["csrf_token"] == body["csrf_token"]
    assert ("s.rao", "auth.login") in _audit_actions(con)


def test_wrong_password_and_unknown_user_look_identical(client, con):
    a = client.post("/api/login", json={"user_id": "s.rao", "password": "wrong-password-123"})
    b = client.post("/api/login", json={"user_id": "nobody-at-all", "password": "wrong-password-123"})
    assert a.status_code == b.status_code == 401 and a.json() == b.json()
    acts = _audit_actions(con)
    assert ("s.rao", "auth.fail") in acts and ("anonymous", "auth.fail") in acts
    assert "nobody-at-all" not in str([tuple(r) for r in con.execute("SELECT * FROM audit_log")])


def test_rehash_on_login_when_parameters_were_weaker(client, con):
    con.execute("UPDATE users SET pw_hash = ? WHERE user_id = 's.rao'", (Argon2Hasher(time_cost=1).hash(PW),))
    con.commit()
    _login(client)
    assert "t=3" in con.execute("SELECT pw_hash FROM users WHERE user_id = 's.rao'").fetchone()[0]


# ---- rate limiting ----------------------------------------------------------------------

def test_lockout_after_five_failures_then_sliding_window_reopens(client, con, clock):
    for _ in range(5):
        assert client.post("/api/login", json={"user_id": "s.rao", "password": "nope-nope-nope"}).status_code == 401
    r = client.post("/api/login", json={"user_id": "s.rao", "password": PW})  # even the right password
    assert r.status_code == 429 and 0 < int(r.headers["retry-after"]) <= auth.LOCKOUT_WINDOW + 1
    assert _audit_actions(con).count(("s.rao", "auth.locked")) == 1
    clock[0] += auth.LOCKOUT_WINDOW
    _login(client)


def test_per_ip_limit_across_user_ids(client):
    for i in range(auth.MAX_FAILURES_IP):
        assert client.post("/api/login", json={"user_id": f"spray{i}", "password": "x" * 12}).status_code == 401
    assert client.post("/api/login", json={"user_id": "head", "password": PW}).status_code == 429


# ---- sessions ---------------------------------------------------------------------------

def test_idle_timeout(client, clock):
    _login(client)
    clock[0] += auth.IDLE_TIMEOUT - 1
    assert client.get("/api/me").status_code == 200
    clock[0] += auth.IDLE_TIMEOUT + 1
    assert client.get("/api/me").status_code == 401


def test_absolute_timeout_despite_activity(client, clock):
    _login(client)
    for _ in range(23):  # 460 min of activity, never idle
        clock[0] += 20 * 60
        assert client.get("/api/me").status_code == 200
    clock[0] += 25 * 60
    assert client.get("/api/me").status_code == 401


def test_login_rotates_session_and_logout_revokes(client, con):
    _login(client)
    first = client.cookies.get(auth.COOKIE)
    csrf = _login(client)
    second = client.cookies.get(auth.COOKIE)
    assert first != second and first not in auth._sessions
    assert client.post("/api/logout").status_code == 403  # logout is CSRF-protected too
    assert client.post("/api/logout", headers={"X-CSRF-Token": csrf}).status_code == 200
    assert second not in auth._sessions
    client.cookies.set(auth.COOKIE, second)
    assert client.get("/api/me").status_code == 401
    assert ("s.rao", "auth.logout") in _audit_actions(con)
    assert second not in str([tuple(r) for r in con.execute("SELECT * FROM audit_log")])


# ---- CSRF -------------------------------------------------------------------------------

def test_csrf_and_fetch_metadata(client):
    csrf = _login(client)
    assert client.post("/api/echo", json={"a": 1}).status_code == 403
    assert client.post("/api/echo", json={"a": 1}, headers={"X-CSRF-Token": "forged"}).status_code == 403
    ok = {"X-CSRF-Token": csrf}
    assert client.post("/api/echo", json={"a": 1}, headers={**ok, "Sec-Fetch-Site": "cross-site"}).status_code == 403
    assert client.post("/api/echo", json={"a": 1}, headers={**ok, "Origin": "https://evil.example"}).status_code == 403
    assert client.post("/api/echo", json={"a": 1}, headers={**ok, "Sec-Fetch-Site": "same-origin"}).status_code == 200
    assert client.get("/api/me").status_code == 200  # safe methods need no token


def test_cross_site_login_rejected(client):
    r = client.post("/api/login", json={"user_id": "s.rao", "password": PW}, headers={"Sec-Fetch-Site": "cross-site"})
    assert r.status_code == 403


# ---- roles and BOLA ---------------------------------------------------------------------

def test_role_dependency(client):
    assert client.get("/api/dashboard").status_code == 401
    _login(client, "s.rao")
    assert client.get("/api/dashboard").status_code == 403
    _login(client, "head")
    assert client.get("/api/dashboard").status_code == 200
    with pytest.raises(ValueError):
        auth.require_roles("admin")


SELLER = User("s.rao", "S", "seller")
LEAD = User("sl.surveillance", "L", "solution_lead")
HEAD = User("head", "H", "sales_head")
FIN = User("fin", "F", "finance")
PARTNER = User("sai", "Sai", "partner", party_id="P_SAI")


@pytest.mark.parametrize("user, party, allowed", [
    (SELLER, "P_RAO", True), (SELLER, "P_SAI", True), (SELLER, "P_KHAN", False),
    (LEAD, "P_KHAN", True), (LEAD, "P_RAO", False),
    (HEAD, "P_KHAN", True), (FIN, "P_RAO", True), (HEAD, "P_MISSING", False),
    (PARTNER, "P_SAI", True), (PARTNER, "P_RAO", False), (PARTNER, "P_OTHER", False),
])
def test_party_access_matrix(con, user, party, allowed):
    if allowed:
        auth.assert_party_access(user, party, con)
    else:
        with pytest.raises(HTTPException) as e:
            auth.assert_party_access(user, party, con)
        assert e.value.status_code == 404


@pytest.mark.parametrize("user, project, allowed", [
    (PARTNER, "PRJ_SAI", True), (PARTNER, "PRJ_OTHER", False), (PARTNER, "PRJ_MISSING", False),
    (SELLER, "PRJ_SAI", True), (SELLER, "PRJ_OTHER", False), (HEAD, "PRJ_OTHER", True),
])
def test_project_access_matrix(con, user, project, allowed):
    if allowed:
        auth.assert_project_access(user, project, con)
    else:
        with pytest.raises(HTTPException) as e:
            auth.assert_project_access(user, project, con)
        assert e.value.status_code == 404


def test_bola_over_http_returns_404_and_is_audited(client, con):
    _login(client, "sai")
    assert client.get("/api/accounts/P_SAI").status_code == 200
    r = client.get("/api/accounts/P_RAO")
    assert r.status_code == 404 and r.json() == {"detail": "Not found"}
    assert ("sai", "authz.deny") in _audit_actions(con)
    assert audit.verify(con)["ok"]


# ---- security headers and body limit ---------------------------------------------------

def test_security_headers(client):
    h = client.get("/api/me").headers
    csp = h["content-security-policy"]
    for directive in ("default-src 'self'", "frame-ancestors 'none'", "object-src 'none'", "base-uri 'self'"):
        assert directive in csp
    assert h["x-content-type-options"] == "nosniff"
    assert h["referrer-policy"] == "no-referrer"
    assert h["cross-origin-opener-policy"] == "same-origin"
    assert "camera=()" in h["permissions-policy"]
    assert h["strict-transport-security"].startswith("max-age=")
    assert h["cache-control"] == "no-store"


def test_body_limit_413(client):
    big = {"user_id": "s.rao", "password": "x" * (MAX_BODY + 1)}
    r = client.post("/api/login", json=big)
    assert r.status_code == 413 and r.json() == {"detail": "Request body too large"}

    def chunked():  # no content-length header
        yield b'{"user_id": "s.rao", "password": "'
        for _ in range(MAX_BODY // 1024 + 1):
            yield b"x" * 1024
        yield b'"}'
    r = client.post("/api/login", content=chunked(), headers={"content-type": "application/json"})
    assert r.status_code == 413 and r.json() == {"detail": "Request body too large"}


def test_a_lead_named_only_on_a_holdout_row_cannot_open_the_account(con):
    con.execute("INSERT INTO recommendation_log (rec_id, party_id, engine, category, est_value, est_gp, probability, "
                "credit_days, priority, facts_json, reason_text, owner_user, solution_lead, state, created_at, due_at, arm) "
                "VALUES ('R2', 'P_OTHER', 'solution_gap', 'cabling', 1, 1, 0.5, 30, 1, '{}', 'r', 'a.khan', "
                "'sl.surveillance', 'holdout', '2026-12-01', '2026-12-01', 'holdout')")
    with pytest.raises(HTTPException) as e:
        auth.assert_party_access(LEAD, "P_OTHER", con)
    assert e.value.status_code == 404
