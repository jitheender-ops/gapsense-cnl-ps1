"""Authentication, sessions, CSRF, login rate limiting and object-level authorisation.

Threats covered (security_and_compliance.md): T1 BOLA (404 helpers), T5 brute force
(argon2id, dummy-hash timing, sliding-window lockout), T11 CSRF (SameSite=Strict
__Host- cookie + per-session token header + Sec-Fetch-Site/Origin check).
Sessions live in memory: logout and expiry revoke instantly, a restart logs everyone out.
ponytail: single process only; move sessions and failure counters to SQLite/Redis for >1 worker.
"""
import hashlib
import hmac
import os
import secrets
import sqlite3
import threading
import time
from collections import deque
from dataclasses import asdict, dataclass, field
from urllib.parse import urlsplit

from fastapi import Depends, HTTPException, Request, Response
from pwdlib import PasswordHash

from . import audit

DEV = os.environ.get("GAPSENSE_DEV") == "1"
# One-click demo sign-in (no password). Only on the local plain-http demo build, never in production.
DEMO_LOGIN = DEV and os.environ.get("GAPSENSE_DEMO_LOGIN", "1") == "1"
COOKIE = "gs_session" if DEV else "__Host-gs_session"  # __Host- requires Secure, so plain-http dev drops it
ROLES = frozenset({"seller", "solution_lead", "sales_head", "finance", "partner"})
ALL_ACCESS_ROLES = frozenset({"sales_head", "finance"})
SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})

PW_MIN, PW_MAX = 12, 128
IDLE_TIMEOUT = 30 * 60
ABSOLUTE_TIMEOUT = 8 * 3600
LOCKOUT_WINDOW = 15 * 60
MAX_FAILURES_USER = 5
MAX_FAILURES_IP = 20  # higher than per-user: a branch office shares one NAT address

_hasher = PasswordHash.recommended()  # argon2id, m=64 MiB, t=3, p=4
# Each verify allocates 64 MiB. Unauthenticated login floods would otherwise run one per worker thread (40):
# cap concurrent hashes so memory stays bounded; excess logins queue instead of exhausting RAM.
_hash_slots = threading.BoundedSemaphore(4)
_DUMMY_HASH = _hasher.hash(secrets.token_urlsafe(16))
_now = time.monotonic  # tests patch this to travel in time


@dataclass(frozen=True)
class User:
    user_id: str
    name: str
    role: str
    party_id: str | None = None
    branch: str | None = None
    csrf_token: str = field(default="", repr=False, compare=False)

    def public(self) -> dict:
        """Body for /api/login and /api/me: the SPA keeps csrf_token in memory and echoes it."""
        return asdict(self)


@dataclass
class _Session:
    user: User
    created: float
    seen: float


_sessions: dict[str, _Session] = {}
_failures: dict[str, deque] = {}
_fail_lock = threading.Lock()


# ---- passwords and users ---------------------------------------------------------------

def validate_password(password: str) -> None:
    """Length-only policy (NIST 800-63B / ASVS): no composition rules."""
    if not PW_MIN <= len(password) <= PW_MAX:
        raise ValueError(f"password must be {PW_MIN}-{PW_MAX} characters")


def create_user(con: sqlite3.Connection, user_id: str, name: str, role: str, password: str,
                party_id: str | None = None, branch: str | None = None) -> None:
    if role not in ROLES:
        raise ValueError(f"unknown role {role!r}")
    if (role == "partner") != (party_id is not None):
        raise ValueError("party_id is required for partners and only for partners")
    validate_password(password)
    con.execute("INSERT INTO users (user_id, name, role, pw_hash, party_id, branch) VALUES (?,?,?,?,?,?)",
                (user_id, name, role, _hasher.hash(password), party_id, branch))
    audit.append(con, "system", "user.create", user_id, {"role": role})  # joins the INSERT's transaction
    con.commit()


# ---- login rate limiting ---------------------------------------------------------------

def _recent(key: str, now: float) -> deque | None:
    q = _failures.get(key)
    while q and now - q[0] >= LOCKOUT_WINDOW:
        q.popleft()
    if q is not None and not q:
        del _failures[key]
        return None
    return q


def _retry_after(keys: list[tuple[str, int]], now: float) -> int:
    """Seconds until every key is under its limit; 0 = not locked. Caller holds _fail_lock."""
    wait = 0.0
    for key, limit in keys:
        q = _recent(key, now)
        if q and len(q) >= limit:
            wait = max(wait, q[len(q) - limit] + LOCKOUT_WINDOW - now)
    return int(wait) + 1 if wait > 0 else 0


def _reserve(keys: list[tuple[str, int]], now: float) -> int:
    """Check the limit and count this attempt as a failure in ONE locked step, before the slow hash: parallel
    guesses cannot all pass the check first (TOCTOU). Returns seconds to wait (0 = go ahead); _release undoes it."""
    with _fail_lock:
        wait = _retry_after(keys, now)
        if wait:
            return wait
        if len(_failures) > 10_000:  # bound memory under a spray of random user ids
            for k in list(_failures):
                _recent(k, now)
        for key, _ in keys:
            _failures.setdefault(key, deque()).append(now)
    return 0


def _locked(keys: list[tuple[str, int]], now: float) -> bool:
    with _fail_lock:
        return bool(_retry_after(keys, now))


def _release(keys: list[tuple[str, int]], now: float) -> None:
    """A good password: clear the user's counter; take back only this attempt's IP slot (one good account
    must not reset a spray from the same address)."""
    with _fail_lock:
        _failures.pop(keys[0][0], None)
        q = _failures.get(keys[1][0])
        if q is not None and now in q:
            q.remove(now)


# ---- sessions and CSRF -----------------------------------------------------------------

def _sid_ref(token: str) -> str:
    """Correlatable reference for the audit log; the raw session id is never logged."""
    return hashlib.sha256(token.encode()).hexdigest()[:16]


def _expired(s: _Session, now: float) -> bool:
    return now - s.seen > IDLE_TIMEOUT or now - s.created > ABSOLUTE_TIMEOUT


def _check_same_origin(request: Request) -> None:
    """Fetch Metadata first; Origin vs Host for browsers that do not send it."""
    site = request.headers.get("sec-fetch-site")
    if site is not None:
        ok = site in ("same-origin", "none")
    else:
        origin = request.headers.get("origin")
        ok = origin is None or urlsplit(origin).netloc == request.headers.get("host")
    if not ok:
        raise HTTPException(403, "Cross-site request rejected")


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def login(con: sqlite3.Connection, user_id: str, password: str, request: Request, response: Response) -> dict:
    """Verify credentials, rotate the session, set the cookie; returns User.public()."""
    _check_same_origin(request)
    ip, now = _client_ip(request), _now()
    keys = [("u:" + user_id[:64], MAX_FAILURES_USER), ("ip:" + ip, MAX_FAILURES_IP)]
    row = con.execute("SELECT user_id, name, role, party_id, branch, pw_hash FROM users WHERE user_id = ?",
                      (user_id,)).fetchone()
    actor = row["user_id"] if row else "anonymous"  # never log a typed id that matches no user: it may be a password

    wait = _reserve(keys, now)
    if wait:  # not audited per attempt: the lockout itself was, and this path is unbounded
        raise HTTPException(429, "Too many failed attempts; try again later", headers={"Retry-After": str(wait)})

    with _hash_slots:
        ok, new_hash = _hasher.verify_and_update(password, row["pw_hash"] if row else _DUMMY_HASH)
    if not (row and ok):   # the reserved slot stays as the recorded failure
        audit.append(con, actor, "auth.fail", detail={"ip": ip})
        if _locked(keys, now):
            audit.append(con, actor, "auth.locked", detail={"ip": ip})
        raise HTTPException(401, "Invalid user id or password")
    if new_hash:  # argon2 parameters were raised since this hash was made
        con.execute("UPDATE users SET pw_hash = ? WHERE user_id = ?", (new_hash, user_id))
        con.commit()

    _release(keys, now)
    return _start_session(con, row, request, response, "auth.login")


def demo_login(con: sqlite3.Connection, user_id: str, request: Request, response: Response) -> dict:
    """Local demo only: sign in as a seeded user with one click. 404 unless DEMO_LOGIN."""
    if not DEMO_LOGIN:
        raise HTTPException(404, "Not found")
    _check_same_origin(request)
    row = con.execute("SELECT user_id, name, role, party_id, branch FROM users WHERE user_id = ?",
                      (user_id,)).fetchone()
    if not row:
        raise HTTPException(404, "No such demo user")
    return _start_session(con, row, request, response, "auth.demo_login")


def _start_session(con: sqlite3.Connection, row, request: Request, response: Response, action: str) -> dict:
    ip, now = _client_ip(request), _now()
    old = request.cookies.get(COOKIE)
    if old:
        _sessions.pop(old, None)
    for t in [t for t, s in list(_sessions.items()) if _expired(s, now)]:  # list(): other threads add sessions
        _sessions.pop(t, None)

    token = secrets.token_urlsafe(32)
    user = User(row["user_id"], row["name"], row["role"], row["party_id"], row["branch"],
                csrf_token=secrets.token_urlsafe(32))
    _sessions[token] = _Session(user, now, now)
    response.set_cookie(COOKIE, token, max_age=ABSOLUTE_TIMEOUT, path="/", secure=not DEV,
                        httponly=True, samesite="strict")
    audit.append(con, user.user_id, action, detail={"ip": ip, "sid": _sid_ref(token)})
    return user.public()


def logout(con: sqlite3.Connection, request: Request, response: Response) -> None:
    token = request.cookies.get(COOKIE)
    s = _sessions.pop(token, None) if token else None
    response.delete_cookie(COOKIE, path="/", secure=not DEV, httponly=True, samesite="strict")
    if s:
        audit.append(con, s.user.user_id, "auth.logout", detail={"sid": _sid_ref(token)})


def current_user(request: Request) -> User:
    """Dependency: valid session (idle 30 min, absolute 8 h); unsafe methods also need CSRF proof."""
    token = request.cookies.get(COOKIE)
    s = _sessions.get(token) if token else None
    now = _now()
    if s is None or _expired(s, now):
        if s:
            _sessions.pop(token, None)
        raise HTTPException(401, "Not authenticated")
    if request.method not in SAFE_METHODS:
        _check_same_origin(request)
        sent = request.headers.get("x-csrf-token", "")
        if not hmac.compare_digest(sent.encode(), s.user.csrf_token.encode()):
            raise HTTPException(403, "CSRF token missing or invalid")
    s.seen = now
    return s.user


def require_roles(*roles: str):
    """Dependency factory: 403 unless the session's role is one of roles."""
    unknown = set(roles) - ROLES
    if unknown:
        raise ValueError(f"unknown roles {unknown}")

    def dep(user: User = Depends(current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(403, "Forbidden")
        return user
    return dep


# ---- object-level authorisation (BOLA): 404, never 403, so ids do not leak existence ----

def _not_found(con: sqlite3.Connection, user: User, kind: str, obj_id: str):
    audit.append(con, user.user_id, "authz.deny", f"{kind}:{obj_id}")  # many of these = IDOR probing
    return HTTPException(404, "Not found")


def assert_party_access(user: User, party_id: str, con: sqlite3.Connection) -> None:
    row = con.execute("SELECT owner_user FROM party WHERE party_id = ?", (party_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Not found")
    if user.role in ALL_ACCESS_ROLES:
        return
    if user.role == "partner":
        if user.party_id == party_id:
            return
    elif user.role in ("seller", "solution_lead"):
        if row["owner_user"] == user.user_id or con.execute(
                "SELECT 1 FROM recommendation_log WHERE party_id = ? AND solution_lead = ? AND arm = 'treatment' "
                "AND state IN ('created', 'accepted', 'contacted', 'reassigned', 'won') LIMIT 1",
                (party_id, user.user_id)).fetchone():
            return
    raise _not_found(con, user, "party", party_id)


def assert_project_access(user: User, project_id: str, con: sqlite3.Connection) -> None:
    """Partners: own projects only. Internal roles: whoever may see the registering partner."""
    row = con.execute("SELECT partner_id FROM project WHERE project_id = ?", (project_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Not found")
    if user.role == "partner":
        if row["partner_id"] != user.party_id:
            raise _not_found(con, user, "project", project_id)
        return
    assert_party_access(user, row["partner_id"], con)
