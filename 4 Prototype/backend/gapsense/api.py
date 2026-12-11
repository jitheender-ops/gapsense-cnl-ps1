"""GapSense HTTP API (SPEC "API contract") over one SQLite file; also serves frontend/dist.

Controls (security_and_compliance.md):
- BFLA (T3): every route declares its roles through auth.require_roles; deny by default.
- BOLA (T1): object ids go through auth.assert_* or an owner predicate and answer 404, never 403.
- BOPLA (T2): partners get their own response models with no margin, rebate, floor, priority or OEM
  fields, so FastAPI's response filtering drops anything else by construction. Inputs forbid extra keys.
- Resource use (T8): body cap (SecurityMiddleware), bounded strings and ranges, limit <= 200 on lists.
Run: GAPSENSE_DEV=1 .venv/bin/uvicorn gapsense.api:app --port 8765   (from backend/)
"""
import hashlib
import json
import os
import queue
import re
import sqlite3
import threading
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Annotated, Any, Generic, Literal, TypeVar

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi import Path as PathParam
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator, model_validator
from rapidfuzz import fuzz, process, utils

from . import audit, auth, bom, business_case, catalog, db, engines, erp, ids, rank, routing
from .auth import User
from .security_headers import SecurityMiddleware

FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
DEFAULT_CLOCK = "2026-12-08"
MAX_LIMIT = 200
POOL_SIZE = 8
WA_MAX_CHARS = 1024          # WhatsApp template body limit
OPEN_SQL = str(routing.OPEN)  # "('created', 'accepted', 'contacted', 'reassigned')": constants, not input
# Open cards no person has acted on: new, or moved to a Solution Lead or the sales head by the T+7 clock alone
UNTOUCHED_SQL = "state = 'created' OR (state = 'reassigned' AND decision_reason = 'sla.t7_reassign')"
# Radix (react-remove-scroll) and sonner inject <style> elements; scripts stay 'self' only.
SPA_CSP = ("default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; object-src 'none'; "
           "base-uri 'self'; form-action 'self'")
SYNTHETIC = "synthetic"


# ================================================================ connections and clock

class Pool:
    """Idle connections reused across requests (statement cache stays warm); WAL lets reads run beside
    the single writer. A request takes one connection and returns it, rolled back if left mid-transaction."""

    def __init__(self, path: Path, size: int = POOL_SIZE):
        self.path, self.size, self.idle = path, size, queue.LifoQueue()

    def get(self) -> sqlite3.Connection:
        try:
            return self.idle.get_nowait()
        except queue.Empty:
            con = db.connect(self.path)
            con.executescript("PRAGMA busy_timeout = 5000; PRAGMA synchronous = NORMAL;")
            return con

    def put(self, con: sqlite3.Connection) -> None:
        if con.in_transaction:
            con.rollback()
        if self.idle.qsize() < self.size:
            self.idle.put(con)
        else:
            con.close()


def get_con(request: Request):
    pool = request.app.state.pool
    con = pool.get()
    try:
        yield con
    finally:
        pool.put(con)


def get_today(request: Request) -> str:
    return request.app.state.clock


Con = Annotated[sqlite3.Connection, Depends(get_con)]
Today = Annotated[str, Depends(get_today)]


def _role(*roles):
    """auth.require_roles plus an audit row for every function-level denial (BFLA probing, T3)."""
    check = auth.require_roles(*roles)

    def dep(request: Request, con: Con, user: User = Depends(auth.current_user)) -> User:
        try:
            return check(user)
        except HTTPException:
            route = getattr(request.scope.get("route"), "path", "?")      # the route template, never raw input
            audit.append(con, user.user_id, "authz.deny", f"{request.method} {route}", {"role": user.role})
            raise
    return Annotated[User, Depends(dep)]


AnyUser = Annotated[User, Depends(auth.current_user)]
Internal = _role("seller", "solution_lead", "sales_head", "finance")
Head = _role("sales_head")
HeadOrFinance = _role("sales_head", "finance")
Finance = _role("finance")
Partner = _role("partner")
Deciders = _role("seller", "solution_lead", "sales_head")
DigestHolders = _role("seller", "solution_lead", "sales_head")   # the head works cards escalated to them

Id = Annotated[str, PathParam(pattern=r"^[A-Za-z0-9_.-]{1,64}$")]


class PageParams:
    """limit is clamped to MAX_LIMIT rather than rejected (T8: a huge limit gets a bounded page)."""

    def __init__(self, limit: Annotated[int, Query(ge=1)] = 50, offset: Annotated[int, Query(ge=0, le=1_000_000)] = 0):
        self.limit, self.offset = min(limit, MAX_LIMIT), offset


Page = Annotated[PageParams, Depends()]


# ================================================================ request models

class In(BaseModel):
    model_config = ConfigDict(extra="forbid")


Text500 = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=500)]
AsOf = Annotated[date, Field(ge=date(2020, 1, 1), le=date(2100, 12, 31))]
SiteType = Literal["office", "retail", "warehouse", "school", "hospital", "factory", "bank", "hotel", "residential"]


class LoginIn(In):
    user_id: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=auth.PW_MAX)


class DecisionIn(In):
    decision: Literal["accept", "not_now", "need_lead", "contacted", "won"]
    reason: str | None = Field(None, max_length=500)

    @model_validator(mode="after")
    def _reason_for_not_now(self):
        if self.decision == "not_now" and not (self.reason or "").strip():
            raise ValueError("not_now needs a reason")
        return self


class FlagIn(In):
    reason: Text500


class KillSwitchIn(In):
    on: bool
    reason: Text500


class StewardIn(In):
    action: Literal["merge", "reject"]


class AsOfIn(In):
    as_of: AsOf


class EnginesIn(In):
    as_of: AsOf | None = None


class SettingsIn(In):
    cost_of_funds: float | None = Field(None, ge=0, le=0.5)
    min_days: int | None = Field(None, ge=1, le=90)
    exploration_share: float | None = Field(None, ge=0, le=0.5)
    explore_top: int | None = Field(None, ge=1, le=100)
    value_weight: float | None = Field(None, ge=0, le=1)
    cross_sell_k: int | None = Field(None, ge=1, le=10)
    rephrase_top: int | None = Field(None, ge=0, le=200)
    ageing_boost: float | None = Field(None, ge=1, le=3)
    ageing_days: int | None = Field(None, ge=30, le=720)
    overdue_suppress_days: int | None = Field(None, ge=1, le=180)
    overdue_warn_days: int | None = Field(None, ge=1, le=180)
    weight_cross_sell: float | None = Field(None, ge=0, le=5)
    weight_solution_gap: float | None = Field(None, ge=0, le=5)
    weight_renewal: float | None = Field(None, ge=0, le=5)


class SiteIn(In):
    """Free text and/or structured fields; structured fields win over what the text says."""
    site_desc: str | None = Field(None, max_length=2000)
    site_type: SiteType | None = None
    cameras: int | None = Field(None, ge=1, le=2000)
    floors: int | None = Field(None, ge=1, le=100)
    retention_days: int | None = Field(None, ge=1, le=365)
    hours_per_day: int | None = Field(None, ge=1, le=24)
    resolution_mp: Literal[2, 4, 5, 8] | None = None
    codec: Literal["H.264", "H.265"] | None = None
    government: bool | None = None
    outdoor_cameras: int | None = Field(None, ge=0, le=2000)
    avg_run_m: int | None = Field(None, ge=1, le=300)
    backup_min: int | None = Field(None, ge=5, le=480)

    @field_validator("site_type", mode="before")
    @classmethod
    def _blank_is_none(cls, v):
        return v or None


class ProjectIn(SiteIn):
    end_customer: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    customer_tax_id: str = Field(min_length=10, max_length=20)   # GSTIN or PAN; bom validates the checksum
    install_date: AsOf


# ================================================================ response models

T = TypeVar("T")
Prov = dict[str, Literal["real", "synthetic", "assumption"]]
Scalar = str | int | float | bool | None


class ListOf(BaseModel, Generic[T]):
    items: list[T]
    total: int
    limit: int
    offset: int


class Me(BaseModel):
    user_id: str
    name: str
    role: str
    party_id: str | None
    branch: str | None = None
    csrf_token: str | None = None


class Card(BaseModel):
    rec_id: str
    party_id: str
    party_name: str
    project_id: str | None
    project_name: str | None
    engine: Literal["cross_sell", "solution_gap", "renewal"]
    category: str
    sku: str | None
    product_name: str | None
    brand: str | None
    qty: int
    est_value: float
    est_gp: float
    credit_days: int
    priority: float
    annualised_roc: float
    reason_text: str
    facts: dict[str, Scalar]
    guardrail_flags: list[str]
    exploration: bool
    state: str
    created_at: str
    due_at: str
    sla_stage: Literal["T+0", "T+1", "T+2", "T+3", "T+7", "T+30"]
    overdue: bool
    owner_user: str
    solution_lead: str | None


class Digest(BaseModel):
    cards: list[Card]
    total: int
    gp_total: float
    limit: int
    offset: int
    lang: str
    review_status: str
    provenance: Prov


class AccountHit(BaseModel):
    party_id: str
    legal_name: str
    city: str
    segment: str
    kind: str
    source_count: int


class PartyOut(BaseModel):
    party_id: str
    pan: str | None
    legal_name: str
    constitution: str
    kind: str
    segment: str
    city: str
    owner_user: str
    opted_in: bool


class SiteOut(BaseModel):
    site_id: str
    name: str
    city: str
    pin: str


class RegistrationOut(BaseModel):
    gstin: str
    state_code: str
    state: str
    sites: list[SiteOut]


class SourceAccountOut(BaseModel):
    src_id: str
    division: str
    raw_name: str
    raw_gstin: str | None
    gstin_fix: str | None
    match_method: str | None
    match_score: float | None


class CategoryOut(BaseModel):
    category: str
    bought: bool
    value_12m: float


class SlotOut(BaseModel):
    slot: str
    owned: bool


class ProjectCoverage(BaseModel):
    project_id: str
    end_customer: str
    site_desc: str
    template: str
    status: str
    expires_at: str
    clash_with: str | None = None   # internal 360 only; the partner API never carries it
    coverage: list[SlotOut]
    x_of_n: str


class SubscriptionOut(BaseModel):
    sub_id: str
    kind: str
    product_name: str
    expiry_date: str
    days_to_expiry: int
    reseller_id: str | None
    value: float


class CreditOut(BaseModel):
    status: Literal["ok", "collect_first", "over_limit", "kill_switch"]
    unused_limit: float
    overdue_days: int


class Account360(BaseModel):
    party: PartyOut
    registrations: list[RegistrationOut]
    source_accounts: list[SourceAccountOut]
    categories: list[CategoryOut]
    projects: list[ProjectCoverage]
    subscriptions: list[SubscriptionOut]
    credit: CreditOut | None
    open_cards: list[Card]
    provenance: Prov


class Kpis(BaseModel):
    open: int
    decided: int
    accepted_rate: float
    won_gp: float
    pipeline_gp: float
    overdue: int
    escalated: int
    suppressed: int


class StageCount(BaseModel):
    stage: str
    count: int


class EngineCount(BaseModel):
    engine: str
    count: int
    gp: float


class ReasonCount(BaseModel):
    reason: str
    count: int


class ArmCount(BaseModel):
    arm: str
    accounts: int
    converted: int


class SellerRow(BaseModel):
    user_id: str
    name: str
    open: int
    overdue: int
    decided: int
    accept_rate: float


class Dashboard(BaseModel):
    as_of: str
    kpis: Kpis
    by_stage: list[StageCount]
    by_engine: list[EngineCount]
    suppressions: list[ReasonCount]
    arms: list[ArmCount]
    sellers: list[SellerRow]
    escalations: list[Card]
    provenance: Prov


class StewardItem(BaseModel):
    id: int
    src_id: str
    raw_name: str
    division: str
    raw_gstin: str | None
    pin: str | None
    candidate_party_id: str
    candidate_name: str
    score: float
    gstin_fix: str | None


class Settings(BaseModel):
    cost_of_funds: float
    min_days: int
    exploration_share: float
    explore_top: int
    value_weight: float | None          # null = the weight picked by validation at each engine run
    cross_sell_k: int
    rephrase_top: int
    ageing_boost: float
    ageing_days: int
    overdue_suppress_days: int
    overdue_warn_days: int
    weight_cross_sell: float
    weight_solution_gap: float
    weight_renewal: float


class Scenario(BaseModel):
    name: str
    lift_pct: float
    annuity_contracts: int
    result_cr: float
    parts: dict[str, float]


class BusinessCase(BaseModel):
    scenarios: list[Scenario]
    sample_size: int
    notes: list[str]
    worst_case: dict[str, Scalar]
    max_loss_if_stopped_cr: float
    solution_margin_sensitivity: dict[str, float]
    provenance: Prov


class MdeRow(BaseModel):
    p1: float
    p2: float
    relative_lift: float
    per_group: int


class Power(BaseModel):
    alpha: float
    power: float
    rows: list[MdeRow]
    provenance: Prov


class Eval(BaseModel):
    synthetic: Any
    uci: Any
    truth_sha256: str | None
    provenance: Prov


class WhatsApp(BaseModel):
    text: str
    chars: int
    lang: str
    review_status: str


# ---- partner-facing models: no gm_pct, rebate, discount floor, priority, cost or OEM fields exist here

class PartnerSite(BaseModel):
    desc: str
    template: str
    site_type: str
    cameras: int
    floors: int
    retention_days: int
    hours_per_day: int
    resolution_mp: int
    codec: str
    is_government: bool
    outdoor_cameras: int
    avg_run_m: int
    backup_min: int
    assumed: str


class PartnerBomLine(BaseModel):
    slot: str
    category: str
    sku: str
    brand: str
    name: str
    qty: int
    unit_price: float
    line_value: float
    recurring: bool
    why: str


class PartnerBom(BaseModel):
    site: PartnerSite
    lines: list[PartnerBomLine]
    hardware_total: float
    recurring_total: float
    partner_recurring_share: float
    warnings: list[str]
    provenance: Prov


class PartnerProject(BaseModel):
    project_id: str
    end_customer: str
    site_desc: str
    template: str
    status: str
    registered_at: str
    expires_at: str
    est_value: float
    x_of_n: str


class PartnerRenewal(BaseModel):
    sub_id: str
    kind: str
    product_name: str
    expiry_date: str
    days_to_expiry: int
    value: float
    end_customer: str | None


# ================================================================ shared builders

CARD_SQL = ("SELECT r.*, pa.legal_name, pa.is_proprietor, pj.end_customer AS project_name, pr.name AS product_name, "
            "pr.brand FROM recommendation_log r JOIN party pa ON pa.party_id = r.party_id "
            "LEFT JOIN project pj ON pj.project_id = r.project_id LEFT JOIN product pr ON pr.sku = r.sku ")
CARD_PROV: Prov = {"est_value": SYNTHETIC, "est_gp": SYNTHETIC, "priority": SYNTHETIC, "annualised_roc": SYNTHETIC,
                   "gp_total": SYNTHETIC, "cost_of_funds": "assumption"}


def _display_name(party_id: str, legal_name: str, is_proprietor) -> str:
    """List views pseudonymise proprietors (natural persons under DPDP); the 360 detail shows the name."""
    return f"Proprietor {hashlib.sha256(party_id.encode()).hexdigest()[:6].upper()}" if is_proprietor else legal_name


def _card(row, today: str, lang: str = "en") -> dict:
    facts = json.loads(row["facts_json"])
    held = row["state"] == "suppressed"
    stage, overdue = routing.sla_stage(row, today)
    roc = rank.priority(row["probability"], row["est_gp"], row["est_value"], row["credit_days"])[2]
    flags = ([row["decision_reason"]] if held else []) + [f for f in str(facts.get("guardrail_flags", "")).split(",") if f]
    facts.setdefault("likely_pct", max(1, round(row["probability"] * 100)))   # cards built before the field existed
    stale = rank.refresh_days(facts, today)
    reason = row["reason_text"] if lang == "en" and not held and not stale else rank.reason(
        {"suppressed": row["decision_reason"] if held else None, "facts": facts, "exploration": row["exploration"]}, lang)
    return {**{k: row[k] for k in ("rec_id", "party_id", "project_id", "project_name", "engine", "category", "sku",
                                   "product_name", "brand", "qty", "est_value", "est_gp", "credit_days", "priority",
                                   "state", "created_at", "due_at", "owner_user", "solution_lead")},
            "party_name": _display_name(row["party_id"], row["legal_name"], row["is_proprietor"]),
            "annualised_roc": roc, "reason_text": reason, "facts": facts, "guardrail_flags": flags,
            "exploration": bool(row["exploration"]), "sla_stage": stage, "overdue": overdue}


def _visible_rec(con, user: User, rec_id: str) -> None:
    """Sellers act on their own cards, Solution Leads on cards they own or lead, the sales head on any
    shown card. Holdout rows are never shown, so they do not exist for anyone here."""
    row = con.execute("SELECT owner_user, solution_lead, arm FROM recommendation_log WHERE rec_id = ?",
                      (rec_id,)).fetchone()
    if row and row["arm"] == "treatment" and (
            user.role == "sales_head" or row["owner_user"] == user.user_id
            or (user.role == "solution_lead" and row["solution_lead"] == user.user_id)):
        return
    if row:
        audit.append(con, user.user_id, "authz.deny", f"rec:{rec_id}")
    raise HTTPException(404, "Not found")


def _digest_rows(con, user_id: str, limit: int, offset: int):
    """Open cards by priority. Exploration cards are not lifted by priority, so they get pinned slots: the
    n-th one sorts at position 10n - 7 (3, 13, 23 ...), one slot in ten like the 10% epsilon."""
    where = f"WHERE owner_user = ? AND arm = 'treatment' AND state IN {OPEN_SQL} "
    rows = con.execute(   # page on recommendation_log alone, then join the 50 rows
        CARD_SQL + "JOIN (SELECT rec_id, CASE WHEN exploration THEN 10 * ROW_NUMBER() OVER (PARTITION BY exploration "
        "ORDER BY priority DESC, rec_id) - 7.5 ELSE ROW_NUMBER() OVER (PARTITION BY exploration ORDER BY priority DESC, "
        "rec_id) END AS k FROM recommendation_log " + where + "ORDER BY k LIMIT ? OFFSET ?) pg ON pg.rec_id = r.rec_id "
        "ORDER BY pg.k", (user_id, limit, offset)).fetchall()
    total, gp = con.execute("SELECT COUNT(*), COALESCE(SUM(est_gp), 0) FROM recommendation_log " + where,
                            (user_id,)).fetchone()
    return rows, total, gp


def _coverage(con, projects) -> dict[str, list[dict]]:
    """Template slots each project owns via installed base, invoices or subscriptions (bom.solution_coverage
    in one query for many projects)."""
    owned = defaultdict(set)
    for pid, cat in con.execute(
            "SELECT x.project_id, p.category FROM (SELECT project_id, sku FROM installed_base WHERE project_id IN "
            "(SELECT value FROM json_each(:ids)) UNION SELECT project_id, sku FROM transaction_line WHERE project_id IN "
            "(SELECT value FROM json_each(:ids)) UNION SELECT project_id, sku FROM subscription WHERE project_id IN "
            "(SELECT value FROM json_each(:ids))) x JOIN product p ON p.sku = x.sku",
            {"ids": json.dumps([p["project_id"] for p in projects])}):
        owned[pid].add(cat)
    return {p["project_id"]: [{"slot": s, "owned": spec["category"] in owned[p["project_id"]]}
                              for s, spec in catalog.TEMPLATES[p["template"]].items()] for p in projects}


def _x_of_n(slots: list[dict]) -> str:
    return f"{sum(s['owned'] for s in slots)} of {len(slots)}"


def _pans(con, party_id: str) -> list[str]:
    """party_id is an opaque key; the PAN is characters 3-12 of the party's GSTINs."""
    return sorted({ids.pan_from_gstin(r[0]) for r in con.execute(
        "SELECT gstin FROM registration WHERE party_id = ?", (party_id,))})


def _gstin_fix(raw: str | None, pans) -> str | None:
    """Steward hint for a mistyped GSTIN: the one-edit valid GSTIN carrying one of these PANs (else the only one)."""
    if not raw or ids.valid_gstin(raw):
        return None
    fixes = ids.suggest_gstin_fix(raw)
    return next((g for g in fixes if ids.pan_from_gstin(g) in pans), fixes[0] if len(fixes) == 1 else None)


def _credit_status(r) -> str:
    if r["kill_switch"]:
        return "kill_switch"
    if r["utilised"] > r["limit_amt"]:
        return "over_limit"
    return "collect_first" if r["overdue_days"] > rank.SETTINGS["overdue_suppress_days"] else "ok"


def _set_clock(request: Request, con, user: User, as_of: date) -> str:
    """The demo clock lives in memory and in the audit log (so a restart resumes at the last date set)."""
    iso = as_of.isoformat()
    audit.append(con, user.user_id, "clock.set", iso)
    request.app.state.clock = iso
    return iso


def _page(items, total, p: PageParams) -> dict:
    return {"items": items, "total": total, "limit": p.limit, "offset": p.offset}


# ================================================================ routes: session

api = APIRouter(prefix="/api")


@api.get("/health")
def health():
    return {"status": "ok"}


@api.post("/login", response_model=Me)
def login(body: LoginIn, request: Request, response: Response, con: Con):
    return auth.login(con, body.user_id, body.password, request, response)


class DemoLoginIn(In):
    user_id: str = Field(min_length=1, max_length=64)


@api.get("/demo-login")
def demo_login_users(con: Con):
    """Which seeded users the login page may offer as one-click buttons (empty unless the local demo build)."""
    if not auth.DEMO_LOGIN:
        return {"enabled": False, "users": []}
    rows = con.execute("SELECT user_id, name, role FROM users ORDER BY role, user_id").fetchall()
    return {"enabled": True, "users": [dict(r) for r in rows]}


@api.post("/demo-login", response_model=Me)
def demo_login(body: DemoLoginIn, request: Request, response: Response, con: Con):
    return auth.demo_login(con, body.user_id, request, response)


@api.post("/logout", status_code=204)
def logout(request: Request, response: Response, user: AnyUser, con: Con):
    auth.logout(con, request, response)


@api.get("/me", response_model=Me)
def me(user: AnyUser):
    return user.public()


@api.get("/clock")
def get_clock(user: AnyUser, today: Today):
    return {"as_of": today}


@api.post("/clock")
def set_clock(body: AsOfIn, request: Request, user: Head, con: Con):
    return {"as_of": _set_clock(request, con, user, body.as_of)}


# ================================================================ routes: sellers and Solution Leads

@api.get("/digest", response_model=Digest)
def digest(user: DigestHolders, con: Con, today: Today, page: Page, lang: Literal["en", "hi", "te"] = "en"):
    rows, total, gp = _digest_rows(con, user.user_id, page.limit, page.offset)
    return {"cards": [_card(r, today, lang) for r in rows], "total": total, "gp_total": gp, "limit": page.limit,
            "offset": page.offset, "lang": lang, "review_status": rank.REVIEW_STATUS[lang], "provenance": CARD_PROV}


def _rec_card(con, rec_id: str, today: str) -> dict:
    return _card(con.execute(CARD_SQL + "WHERE r.rec_id = ?", (rec_id,)).fetchone(), today)


@api.post("/recs/{rec_id}/decision", response_model=Card)
def decide(rec_id: Id, body: DecisionIn, user: Deciders, con: Con, today: Today):
    _visible_rec(con, user, rec_id)
    try:
        routing.decide(con, rec_id, user.user_id, body.decision, body.reason, as_of=today)   # audits rec.<decision>
    except ValueError as e:        # illegal move for the card's state
        raise HTTPException(422, str(e)) from None
    return _rec_card(con, rec_id, today)


@api.post("/recs/{rec_id}/flag")
def flag(rec_id: Id, body: FlagIn, user: Deciders, con: Con):
    _visible_rec(con, user, rec_id)
    audit.append(con, user.user_id, "rec.flag", rec_id, {"reason": body.reason})
    return {"rec_id": rec_id, "flagged": True}


WA_TOP = 5                   # the same top cards the Today screen shows first (frontend TODAY_N)
WA = {  # WhatsApp utility template: Today's top cards with the account, the action, ₹/day and SLA stage.
    # Account names as on Today's list view: proprietors (natural persons) stay pseudonymised.
    "en": {"intro": "{name}: {n} open {opps}, est. profit ₹{gp}.", "line": "{i}. *{account}*: {action} · ₹{per_day}/day · {stage}",
           "overdue": " · overdue", "more": "+{n} more in GapSense.",
           "none": "No open opportunities today.", "link": "Open GapSense to act (login required): {url}",
           "action": {"cross_sell": "Offer {what}", "solution_gap": "Add {what}", "renewal": "Renew {what}"}},
    "hi": {"intro": "{name}: {n} खुले अवसर, अनुमानित लाभ ₹{gp}।", "line": "{i}. *{account}*: {action} · ₹{per_day}/दिन · {stage}",
           "overdue": " · समय सीमा पार", "more": "GapSense में {n} और।",
           "none": "आज कोई खुला अवसर नहीं।", "link": "कार्रवाई के लिए GapSense खोलें (लॉगिन आवश्यक): {url}",
           "action": {"cross_sell": "{what} ऑफ़र करें", "solution_gap": "{what} जोड़ें", "renewal": "{what} का नवीनीकरण करें"}},
    "te": {"intro": "{name}: {n} తెరిచి ఉన్న అవకాశాలు, అంచనా లాభం ₹{gp}.", "line": "{i}. *{account}*: {action} · ₹{per_day}/రోజు · {stage}",
           "overdue": " · గడువు దాటింది", "more": "GapSenseలో మరో {n}.", "none": "ఈ రోజు తెరిచి ఉన్న అవకాశాలు లేవు.",
           "link": "చర్య కోసం GapSense తెరవండి (లాగిన్ అవసరం): {url}",
           "action": {"cross_sell": "{what} ఆఫర్ చేయండి", "solution_gap": "{what} జోడించండి", "renewal": "{what} పునరుద్ధరించండి"}},
}
WA_ACCOUNT_MAX = 60


def _wa_account(r) -> str:
    """The account as Today names it (party, then the project site), without WhatsApp's formatting marks."""
    name = _display_name(r["party_id"], r["legal_name"], r["is_proprietor"])
    if r["project_name"]:
        name += f", {r['project_name']}"
    name = " ".join(re.sub(r"[*_~`]", "", name).split())
    return name if len(name) <= WA_ACCOUNT_MAX else name[:WA_ACCOUNT_MAX - 1].rstrip() + "…"


def whatsapp_text(name: str, rows, total: int, gp: float, today: str, url: str, lang: str) -> str:
    """Today's top cards (rows in digest order) as numbered lines, within WhatsApp's 1,024 characters."""
    t, d = WA[lang], date.fromisoformat(today)
    head = [f"*GapSense* · {d.day} {d:%b %Y}", t["intro"].format(name=name, n=total, gp=rank.inr(gp), opps="opportunity" if total == 1 else "opportunities") if total else t["none"]]
    tail = [t["link"].format(url=url)]
    lines = []
    for i, r in enumerate(rows, 1):
        stage, overdue = routing.sla_stage(r, today)
        what = " + ".join(engines.label(c) for c in r["category"].split(" + "))
        action = t["action"].get(r["engine"], t["action"]["cross_sell"]).format(what=what)
        line = t["line"].format(i=i, account=_wa_account(r), action=action, per_day=rank.inr(r["priority"]),
                                stage=stage) + (t["overdue"] if overdue else "")
        if len("\n".join(head + lines + [line, t["more"].format(n=total)] + tail)) > WA_MAX_CHARS:
            break
        lines.append(line)
    if total > len(lines):
        lines.append(t["more"].format(n=total - len(lines)))
    return "\n".join(head + lines + tail)


@api.get("/whatsapp/{user_id}", response_model=WhatsApp)
def whatsapp(user_id: Id, request: Request, user: _role("seller", "solution_lead", "sales_head"), con: Con,
             today: Today, lang: Literal["en", "hi", "te"] = "en"):
    target = con.execute("SELECT name, role FROM users WHERE user_id = ?", (user_id,)).fetchone()
    # own digest (the sales head's holds escalated cards), or the sales head previewing a seller's or lead's
    if not (target and (user.user_id == user_id
                        or (user.role == "sales_head" and target["role"] in ("seller", "solution_lead")))):
        audit.append(con, user.user_id, "authz.deny", f"user:{user_id}")
        raise HTTPException(404, "Not found")
    rows, total, gp = _digest_rows(con, user_id, WA_TOP, 0)
    # The app's public address: GAPSENSE_PUBLIC_URL, else the local demo frontend, else this server
    base = os.environ.get("GAPSENSE_PUBLIC_URL") or ("http://localhost:5179/" if auth.DEV else str(request.base_url))
    text = whatsapp_text(target["name"], rows, total, gp, today, f"{base.rstrip('/')}/today", lang)
    return {"text": text, "chars": len(text), "lang": lang, "review_status": rank.REVIEW_STATUS[lang]}


# ================================================================ routes: accounts

ACCOUNT_WHERE = ("FROM party p WHERE (:owner IS NULL OR p.owner_user = :owner) AND (:q IS NULL OR p.legal_name LIKE :q "
                 "ESCAPE '\\' OR p.party_id LIKE :q ESCAPE '\\' OR p.party_id IN (SELECT party_id FROM registration "
                 "WHERE gstin LIKE :q ESCAPE '\\' OR gstin LIKE :qc ESCAPE '\\') OR p.party_id IN (SELECT party_id FROM "
                 "source_account WHERE raw_name LIKE :q ESCAPE '\\' OR raw_gstin LIKE :q ESCAPE '\\'){tokens}) ")
TOKEN_SQL = ("(p.legal_name LIKE :t{i} ESCAPE '\\' OR p.party_id IN (SELECT party_id FROM source_account "
             "WHERE raw_name LIKE :t{i} ESCAPE '\\'))")
FUZZY_MIN, FUZZY_BAND = 80, 6     # partial token-sort score to count as a typo match, and how far below the best


def _like(s: str) -> str:
    return "%" + s.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


@api.get("/accounts", response_model=ListOf[AccountHit])
def accounts(user: _role("seller", "sales_head", "finance"), con: Con, page: Page,
             q: Annotated[str | None, Query(max_length=100)] = None):
    """Substring match on names, GSTIN/PAN (spaces and dots ignored) and party id; several words match in any
    order ('secure sai', 'sai-secure'); with no hit, the closest names by fuzzy score (typos: 'Sia Secure')."""
    term = " ".join((q or "").split())
    words = re.findall(r"\w+", term)
    tokens = ([w for w in words if len(w) > 1] or ["".join(words)] if words else [])[:8]    # 'S.A.I' -> 'SAI'
    params = {"owner": user.user_id if user.role == "seller" else None, "q": _like(term) if term else None,
              "qc": _like(ids._clean(term)) if term else None, "prefix": _like(term)[1:],
              "limit": page.limit, "offset": page.offset, **{f"t{i}": _like(t) for i, t in enumerate(tokens)}}
    where = ACCOUNT_WHERE.format(tokens=" OR (" + " AND ".join(TOKEN_SQL.format(i=i) for i in range(len(tokens))) + ")"
                                 if tokens and tokens != [term] else "")
    select = ("SELECT p.party_id, p.legal_name, p.is_proprietor, p.city, p.segment, p.kind, "
              "(SELECT COUNT(*) FROM source_account s WHERE s.party_id = p.party_id) AS source_count ")
    rows = con.execute(select + where + "ORDER BY p.legal_name LIKE :prefix ESCAPE '\\' DESC, p.legal_name "
                       "LIMIT :limit OFFSET :offset", params).fetchall()
    total = con.execute("SELECT COUNT(*) " + where, params).fetchone()[0]
    if not total and len(term) >= 3 and re.search(r"[^\W\d_]", term):     # no hit on a name: try typos
        names = dict(con.execute("SELECT party_id, legal_name FROM party WHERE :owner IS NULL OR owner_user = :owner",
                                 params).fetchall())
        best = process.extract(term, names, scorer=fuzz.partial_token_sort_ratio, processor=utils.default_process,
                               limit=MAX_LIMIT, score_cutoff=FUZZY_MIN)
        keep = [pid for _, score, pid in best if score >= best[0][1] - FUZZY_BAND] if best else []
        total = len(keep)
        keep = keep[page.offset:page.offset + page.limit]
        found = {r["party_id"]: r for r in con.execute(
            select + "FROM party p WHERE p.party_id IN (SELECT value FROM json_each(?))", (json.dumps(keep),))}
        rows = [found[pid] for pid in keep]
    return _page([{**dict(r), "legal_name": _display_name(r["party_id"], r["legal_name"], r["is_proprietor"])}
                  for r in rows], total, page)


@api.get("/accounts/{party_id}", response_model=Account360)
def account_360(party_id: Id, user: Internal, con: Con, today: Today, lang: Literal["en", "hi", "te"] = "en"):
    auth.assert_party_access(user, party_id, con)
    party = con.execute("SELECT * FROM party WHERE party_id = ?", (party_id,)).fetchone()

    regs = {}
    for r in con.execute("SELECT g.gstin, g.state_code, s.site_id, s.name, s.city, s.pin FROM registration g "
                         "LEFT JOIN site s ON s.gstin = g.gstin WHERE g.party_id = ? ORDER BY g.gstin, s.site_id",
                         (party_id,)):
        reg = regs.setdefault(r["gstin"], {"gstin": r["gstin"], "state_code": r["state_code"],
                                           "state": ids.STATES.get(r["state_code"], r["state_code"]), "sites": []})
        if r["site_id"]:
            reg["sites"].append({k: r[k] for k in ("site_id", "name", "city", "pin")})

    pans = _pans(con, party_id)
    sources = [{**dict(r), "gstin_fix": _gstin_fix(r["raw_gstin"], pans)} for r in con.execute(
        "SELECT src_id, division, raw_name, raw_gstin, match_method, match_score FROM source_account WHERE party_id = :pid "
        "UNION ALL SELECT s.src_id, s.division, s.raw_name, s.raw_gstin, NULL, q.score FROM steward_queue q "
        "JOIN source_account s ON s.src_id = q.src_id WHERE q.candidate_party_id = :pid AND q.status = 'open' "
        "AND s.party_id IS NULL ORDER BY 1", {"pid": party_id})]

    categories = [{"category": r[0], "bought": bool(r[1]), "value_12m": r[2]} for r in con.execute(
        "SELECT c.category, x.n IS NOT NULL, COALESCE(x.v, 0) FROM (SELECT DISTINCT category FROM product) c "
        "LEFT JOIN (SELECT pr.category, COUNT(*) AS n, SUM(CASE WHEN t.inv_date >= date(:today, '-365 day') THEN t.value "
        "ELSE 0 END) AS v FROM transaction_line t JOIN product pr ON pr.sku = t.sku WHERE t.party_id = :pid "
        "AND t.inv_date <= :today GROUP BY pr.category) x ON x.category = c.category ORDER BY 2 DESC, 3 DESC, 1",
        {"pid": party_id, "today": today})]

    projects = con.execute("SELECT project_id, end_customer, site_desc, template, status, expires_at, (SELECT "
                           "holder_project_id FROM project_clash c WHERE c.project_id = project.project_id) AS clash_with "
                           "FROM project WHERE partner_id = ? ORDER BY registered_at DESC, project_id LIMIT 50", (party_id,)).fetchall()
    cover = _coverage(con, projects)

    subs = con.execute(
        "SELECT s.sub_id, s.kind, pr.name AS product_name, s.expiry_date, s.reseller_id, s.value, "
        "CAST(julianday(s.expiry_date) - julianday(:today) AS INTEGER) AS days_to_expiry FROM subscription s "
        "JOIN product pr ON pr.sku = s.sku WHERE s.party_id = :pid OR s.reseller_id = :pid ORDER BY s.expiry_date LIMIT 100",
        {"pid": party_id, "today": today}).fetchall()

    credit = None
    if user.role in auth.ALL_ACCESS_ROLES or party["owner_user"] == user.user_id:
        c = con.execute("SELECT * FROM credit WHERE party_id = ?", (party_id,)).fetchone()
        if c:
            credit = {"status": _credit_status(c), "unused_limit": max(0.0, c["limit_amt"] - c["utilised"]),
                      "overdue_days": c["overdue_days"]}

    cards = con.execute(CARD_SQL + f"WHERE r.party_id = ? AND r.arm = 'treatment' AND (r.state IN {OPEN_SQL} OR "
                        "r.state = 'suppressed') ORDER BY r.state = 'suppressed', r.priority DESC LIMIT 20",
                        (party_id,)).fetchall()
    return {
        "party": {**dict(party), "pan": pans[0] if pans else None, "constitution": ids.CONSTITUTION.get(party["constitution"], party["constitution"])},
        "registrations": list(regs.values()), "source_accounts": sources, "categories": categories,
        "projects": [{**dict(p), "coverage": cover[p["project_id"]], "x_of_n": _x_of_n(cover[p["project_id"]])}
                     for p in projects],
        "subscriptions": [dict(s) for s in subs], "credit": credit, "open_cards": [_card(r, today, lang) for r in cards],
        "provenance": {**CARD_PROV, "value_12m": SYNTHETIC, "credit": SYNTHETIC, "subscriptions": SYNTHETIC},
    }


# ================================================================ routes: sales head

@api.get("/dashboard", response_model=Dashboard)
def dashboard(user: Head, con: Con, today: Today):
    k = con.execute(
        f"SELECT COALESCE(SUM(state IN {OPEN_SQL} AND arm = 'treatment'), 0), "
        "COALESCE(SUM(state IN ('accepted', 'contacted', 'won')), 0), COALESCE(SUM(state = 'rejected'), 0), "
        "COALESCE(SUM(CASE WHEN state = 'won' THEN est_gp END), 0), "
        f"COALESCE(SUM(CASE WHEN state IN {OPEN_SQL} AND arm = 'treatment' THEN est_gp END), 0), "
        f"COALESCE(SUM(state IN {OPEN_SQL} AND arm = 'treatment' AND due_at < ?), 0), "
        "COALESCE(SUM(state = 'reassigned'), 0), COALESCE(SUM(state = 'suppressed' AND arm = 'treatment'), 0) "
        "FROM recommendation_log",
        (today,)).fetchone()
    stages = dict.fromkeys((f"T+{s}" for s in routing.STAGES), 0)
    for created, n in con.execute(f"SELECT created_at, COUNT(*) FROM recommendation_log WHERE state IN {OPEN_SQL} "
                                  "AND arm = 'treatment' GROUP BY created_at"):
        stages[routing.sla_stage({"created_at": created, "state": "", "due_at": ""}, today)[0]] += n
    by_engine = con.execute(f"SELECT engine, COUNT(*) AS count, SUM(est_gp) AS gp FROM recommendation_log WHERE state IN "
                            f"{OPEN_SQL} AND arm = 'treatment' GROUP BY engine ORDER BY engine").fetchall()
    suppressions = con.execute("SELECT decision_reason AS reason, COUNT(*) AS count FROM recommendation_log WHERE "
                               "state = 'suppressed' AND arm = 'treatment' GROUP BY 1 ORDER BY 2 DESC, 1").fetchall()
    # converted = the account bought the card's category after the card was written (or it was marked won);
    # the holdout never sees cards, so purchases are the only fair comparison between arms
    arms = con.execute(   # one purchase check per (arm, account, category), not per card
        "SELECT arm, COUNT(DISTINCT party_id) AS accounts, COUNT(DISTINCT CASE WHEN won OR EXISTS (SELECT 1 FROM "
        "transaction_line t JOIN product tp ON tp.sku = t.sku WHERE t.party_id = x.party_id AND tp.category = x.category "
        "AND t.inv_date >= x.created) THEN party_id END) AS converted FROM (SELECT r.arm, r.party_id, pr.category, "
        "MIN(r.created_at) AS created, MAX(r.state = 'won') AS won FROM recommendation_log r JOIN product pr "
        "ON pr.sku = r.sku WHERE r.state != 'suppressed' GROUP BY 1, 2, 3) x GROUP BY arm ORDER BY arm DESC").fetchall()
    sellers = con.execute(
        f"SELECT u.user_id, u.name, COALESCE(SUM(r.state IN {OPEN_SQL}), 0) AS open, "
        f"COALESCE(SUM(r.state IN {OPEN_SQL} AND r.due_at < ?), 0) AS overdue, "
        "COALESCE(SUM(r.state IN ('accepted', 'contacted', 'won')), 0) AS took, COALESCE(SUM(r.state = 'rejected'), 0) AS rej "
        "FROM users u LEFT JOIN recommendation_log r ON r.owner_user = u.user_id AND r.arm = 'treatment' "
        "WHERE u.role IN ('seller', 'solution_lead') GROUP BY u.user_id ORDER BY u.user_id", (today,)).fetchall()
    escalations = con.execute(CARD_SQL + "WHERE r.state = 'reassigned' AND r.arm = 'treatment' "
                              "ORDER BY r.decided_at DESC, r.priority DESC LIMIT 20").fetchall()
    return {
        "as_of": today,
        "kpis": {"open": k[0], "decided": k[1] + k[2], "accepted_rate": k[1] / (k[1] + k[2]) if k[1] + k[2] else 0.0, "won_gp": k[3],
                 "pipeline_gp": k[4], "overdue": k[5], "escalated": k[6], "suppressed": k[7]},
        "by_stage": [{"stage": s, "count": n} for s, n in stages.items()],
        "by_engine": [dict(r) for r in by_engine], "suppressions": [dict(r) for r in suppressions],
        "arms": [dict(r) for r in arms],
        "sellers": [{"user_id": s["user_id"], "name": s["name"], "open": s["open"], "overdue": s["overdue"],
                     "decided": s["took"] + s["rej"], "accept_rate": s["took"] / (s["took"] + s["rej"]) if s["took"] + s["rej"] else 0.0} for s in sellers],
        "escalations": [_card(r, today) for r in escalations],
        "provenance": {"kpis": SYNTHETIC, "by_engine": SYNTHETIC, "arms": SYNTHETIC, **CARD_PROV},
    }


@api.post("/sla/tick")
def sla_tick(body: AsOfIn, request: Request, user: Head, con: Con, today: Today):
    if body.as_of.isoformat() < today:     # escalations cannot be undone, so the SLA clock only moves forward
        raise HTTPException(422, f"as_of must be on or after the demo clock ({today}): the SLA clock only moves forward")
    as_of = _set_clock(request, con, user, body.as_of)
    return {"as_of": as_of, **routing.tick(con, as_of)}      # tick audits every nudge and move


_engine_lock = threading.Lock()


@api.post("/engines/run")
def engines_run(body: EnginesIn, request: Request, user: Head, con: Con, today: Today):
    if not _engine_lock.acquire(blocking=False):
        raise HTTPException(409, "An engine run is already in progress")
    try:
        as_of = _set_clock(request, con, user, body.as_of) if body.as_of else today
        audit.append(con, user.user_id, "engines.run", as_of)
        return routing.run_all(con, as_of)
    finally:
        _engine_lock.release()


def _settings() -> dict:
    s = rank.SETTINGS
    return {**{k: s[k] for k in ("cost_of_funds", "min_days", "explore_top", "value_weight", "cross_sell_k", "rephrase_top",
                                 "ageing_boost", "ageing_days", "overdue_suppress_days", "overdue_warn_days")},
            "exploration_share": s["exploration"], **{f"weight_{e}": w for e, w in s["weights"].items()}}


@api.get("/settings", response_model=Settings)
def get_settings(user: Head):
    return _settings()


@api.put("/settings", response_model=Settings)
def put_settings(body: SettingsIn, user: Head, con: Con):
    changes = body.model_dump(exclude_unset=True)
    merged = {**_settings(), **changes}
    if merged["overdue_warn_days"] > merged["overdue_suppress_days"]:
        raise HTTPException(422, "overdue_warn_days must not exceed overdue_suppress_days")
    if any(v is None for k, v in changes.items() if k != "value_weight"):
        raise HTTPException(422, "only value_weight may be null")
    for k, v in changes.items():
        if k.startswith("weight_"):
            rank.SETTINGS["weights"][k.removeprefix("weight_")] = v
        else:
            rank.SETTINGS["exploration" if k == "exploration_share" else k] = v
    # ponytail: settings live in process memory and reset on restart; persist them if they must survive one
    audit.append(con, user.user_id, "settings.update", detail=changes)
    return _settings()


def _eval_shape(report):
    """Adds the Evidence screen's table shape to a backtest report (scripts/backtest_uci.py layout: test
    metrics per method, paired-bootstrap lift vs popularity, trade-off curve); everything else passes through.
    ci_low/ci_high bound the relative P@10 lift over popularity (null for popularity itself)."""
    if not isinstance(report, dict):
        return report
    out, src = dict(report), report
    shipped = report.get("shipped")
    if isinstance(shipped, dict) and isinstance(report.get("levels"), dict):  # synthetic blind test: the shipped level
        src = report["levels"].get(shipped.get("level"), {})
        out["shipped_level"] = shipped.get("level")
    if "methods" not in report and isinstance(src.get("test"), dict):
        lifts = src.get("lift_vs_popularity", {})
        out["methods"] = [{"method": m, "p_at_10": r.get("precision"), "hit_rate": r.get("hit_rate"),
                           "recall": r.get("recall"), "captured_share": r.get("captured_share"),
                           **{k: lifts.get(m, {}).get("precision", {}).get(k) for k in ("lift", "ci_low", "ci_high")},
                           "shipped": m == src.get("shipped")} for m, r in src["test"].items()]
    if "tradeoff" not in report and isinstance(src.get("tradeoff_curve"), list):
        out["tradeoff"] = [{"w": "pure_cash" if p["w"] is None else p["w"], "p_at_10": p["p_at_k"]}
                           for p in src["tradeoff_curve"]]
    if isinstance(report.get("planted_recall"), dict):
        out["planted"] = [{"pattern": k, "targets": v.get("targets"),
                           **{f"recall_{m}": r for m, r in v.get("recall_at_k", {}).items()}}
                          for k, v in report["planted_recall"].items()]
    if isinstance(report.get("decoys"), dict):
        out["decoy_rows"] = [{"decoy": k, "pair": f"{v.get('antecedent')} → {v.get('consequent')}", "accounts": v.get("accounts"),
                              **{f"excess_{m}": s for m, s in v.get("excess", {}).items()}}
                             for k, v in report["decoys"].items()]
    return out


@api.get("/eval", response_model=Eval)
def evaluation(request: Request, user: Head):
    data = request.app.state.data_dir

    def read(name):
        path = data / name
        return _eval_shape(json.loads(path.read_text(encoding="utf-8"))) if path.is_file() else None
    truth = data / "truth.sealed.json"
    return {"synthetic": read("eval_synthetic.json"), "uci": read("eval_uci.json"),
            "truth_sha256": hashlib.sha256(truth.read_bytes()).hexdigest() if truth.is_file() else None,
            "provenance": {"uci": "real", "synthetic": SYNTHETIC}}


# ================================================================ routes: sales head and finance

@api.get("/business-case", response_model=BusinessCase)
def business_case_view(user: HeadOrFinance,
                       base_cr: Annotated[float, Query(gt=0, le=100_000)] = 500.0,
                       wc_days: Annotated[int, Query(ge=0, le=365)] = 55,
                       cof: Annotated[float, Query(ge=0, le=0.5)] = 0.09,
                       running_cost_cr: Annotated[float, Query(ge=0, le=100)] = 0.8):
    scen = business_case.scenarios(base_cr=base_cr, wc_days=wc_days, cof=cof, running_cost_cr=running_cost_cr)
    base = next(s for s in scen if s["name"] == "base")
    worst = business_case.worst_case(base_cr=base_cr, wc_days=wc_days, cof=cof, running_cost_cr=running_cost_cr)
    loss = business_case.max_loss_if_stopped(running_cost_cr=running_cost_cr)
    n = business_case.sample_size()
    return {
        "scenarios": scen, "sample_size": n, "worst_case": {k: v for k, v in worst.items() if k != "provenance"},
        "max_loss_if_stopped_cr": loss["loss_cr"],
        "solution_margin_sensitivity": {f"{m:.0%}": v for m, v in business_case.solution_margin_sensitivity().items()},
        "notes": [
            "Every input is an appendix A7 assumption, to be replaced with CNL data.",
            (f"Annuity line: ₹{base['parts']['annuity']:.2f} Cr of the base case's ₹{base['result_cr']:.2f} Cr comes "
             f"from {base['annuity_contracts']} annuity contracts."),
            f"Scenario worst case ₹{worst['result_cr']:.2f} Cr: {worst['note']}",
            (f"Committed cost if stopped at month 6 ≈ ₹{loss['loss_cr']:.1f} Cr (build ₹{loss['parts']['build']:.1f} Cr + "
             f"running ₹{loss['parts']['running_cost']:.1f} Cr, no gain assumed): a different figure from the scenario worst case."),
            f"{n:,} accounts per arm detect 20% → 23% at 5% significance and 80% power.",
        ],
        "provenance": {"scenarios": "assumption", "worst_case": "assumption", "max_loss_if_stopped_cr": "assumption",
                       "sample_size": "assumption"},
    }


@api.get("/power", response_model=Power)
def power_table(user: HeadOrFinance,
          p1: Annotated[float, Query(gt=0, lt=1)] = 0.20,
          p2: Annotated[list[float] | None, Query(max_length=10)] = None,
          alpha: Annotated[float, Query(gt=0, lt=0.5)] = 0.05,
          power: Annotated[float, Query(gt=0.5, lt=1)] = 0.80):
    targets = p2 or [0.21, 0.22, 0.23]
    if any(not 0 < t < 1 or t == p1 for t in targets):
        raise HTTPException(422, "each p2 must be between 0 and 1 and differ from p1")
    return {"alpha": alpha, "power": power, "rows": business_case.mde_table(p1, tuple(targets), alpha, power),
            "provenance": {"rows": "assumption"}}


@api.get("/audit/verify")
def audit_verify(user: HeadOrFinance, con: Con):
    return audit.verify(con)


# ================================================================ routes: finance

@api.get("/steward/queue", response_model=ListOf[StewardItem])
def steward_queue(user: Finance, con: Con, page: Page):
    rows = con.execute(
        "SELECT q.id, q.src_id, s.raw_name, s.division, s.raw_gstin, s.pin, q.candidate_party_id, p.legal_name, "
        "p.is_proprietor, q.score FROM steward_queue q JOIN source_account s ON s.src_id = q.src_id "
        "JOIN party p ON p.party_id = q.candidate_party_id WHERE q.status = 'open' ORDER BY q.score DESC, q.id "
        "LIMIT ? OFFSET ?", (page.limit, page.offset)).fetchall()
    total = con.execute("SELECT COUNT(*) FROM steward_queue WHERE status = 'open'").fetchone()[0]
    return _page([{**dict(r), "candidate_name": _display_name(r["candidate_party_id"], r["legal_name"], r["is_proprietor"]),
                   "gstin_fix": _gstin_fix(r["raw_gstin"], _pans(con, r["candidate_party_id"]))} for r in rows], total, page)


@api.post("/steward/{item_id}")
def steward_decide(item_id: Annotated[int, PathParam(ge=1, le=2**62)], body: StewardIn, user: Finance, con: Con):
    try:
        out = ids.steward_decide(con, item_id, body.action, user.user_id)
    except LookupError:
        raise HTTPException(404, "Not found") from None
    except ValueError as e:
        raise HTTPException(409, str(e)) from None
    audit.append(con, user.user_id, f"steward.{body.action}", f"steward:{item_id}",
                 {"src_id": out["src_id"], "party_id": out["party_id"]})
    return out


@api.post("/credit/{party_id}/kill-switch")
def kill_switch(party_id: Id, body: KillSwitchIn, user: Finance, con: Con):
    """Finance-only, reasoned and audited. On: the party's cards nobody has acted on are held at once (not at the
    next run), and the engine holds new ones while the switch is on (rank._check). Cards a person already took on
    (accepted, contacted, or sent to a Solution Lead) stay with their owner; the answer counts them as 'kept' so
    finance can check them with the seller."""
    with con:
        if not con.execute("UPDATE credit SET kill_switch = ? WHERE party_id = ?", (int(body.on), party_id)).rowcount:
            raise HTTPException(404, "Not found")
        held = kept = 0
        if body.on:
            held = con.execute(f"UPDATE recommendation_log SET state = 'suppressed', decision_reason = 'kill_switch' "
                               f"WHERE party_id = ? AND ({UNTOUCHED_SQL})", (party_id,)).rowcount
            kept = con.execute(f"SELECT COUNT(*) FROM recommendation_log WHERE party_id = ? AND arm = 'treatment' "
                               f"AND state IN {OPEN_SQL}", (party_id,)).fetchone()[0]
        audit.append(con, user.user_id, "credit.kill_switch", party_id,
                     {"on": body.on, "reason": body.reason, "held": held, "kept": kept})
    return {"party_id": party_id, "kill_switch": body.on, "held": held, "kept": kept}


# ================================================================ routes: partners

def _site(body: SiteIn) -> dict:
    given = {k: v for k in ("site_type", "cameras", "floors", "retention_days", "hours_per_day", "resolution_mp",
                            "codec", "outdoor_cameras", "avg_run_m", "backup_min") if (v := getattr(body, k)) is not None}
    if body.government is not None:
        given["is_government"] = body.government
    site = {}
    if body.site_desc and body.site_desc.strip():
        try:
            site = bom.parse_site(body.site_desc)
        except ValueError as e:
            if "cameras" not in given:
                raise HTTPException(422, str(e)) from None
            site = {"desc": body.site_desc.strip()}
        site["assumed"] = ", ".join(a for a in site.get("assumed", "").split(", ") if a and a not in given)
    return {**site, **given}


def _quote(con, partner_id: str, site: dict) -> dict:
    """bom.quote with this partner's price tier, brands authorised for its GST states, and live stock."""
    segment = con.execute("SELECT segment FROM party WHERE party_id = ?", (partner_id,)).fetchone()[0]
    brands = {r[0] for r in con.execute(
        "SELECT brand FROM partner_authorisation WHERE party_id = :pid AND (territory = '*' OR territory IN "
        "(SELECT state_code FROM registration WHERE party_id = :pid))", {"pid": partner_id})}
    stock = dict(con.execute("SELECT p.sku, CASE WHEN p.recurring THEN 1000000000 ELSE COALESCE(i.on_hand + i.inbound, 0) "
                             "END FROM product p LEFT JOIN inventory i ON i.sku = p.sku").fetchall())
    try:
        return bom.quote(site, brands, stock, segment)
    except ValueError as e:
        raise HTTPException(422, str(e)) from None


PARTNER_PROV: Prov = {"unit_price": "assumption", "partner_recurring_share": "assumption", "lines": "assumption"}


@api.post("/bom", response_model=PartnerBom)
def partner_bom(body: SiteIn, user: Partner, con: Con):
    return {**_quote(con, user.party_id, _site(body)), "provenance": PARTNER_PROV}


@api.post("/site/read")
def read_site(body: SiteIn, user: Partner):
    """What the builder reads from the text, for the live preview: the same parse /bom uses, so they never disagree."""
    try:
        s = bom.normalise_site(_site(body))
    except HTTPException as e:
        return {"error": e.detail}
    except ValueError as e:
        return {"error": str(e)}
    return {"site_type": s["site_type"], "cameras": s["cameras"], "floors": s["floors"],
            "retention_days": s["retention_days"], "government": s["is_government"],
            "outdoor_cameras": s["outdoor_cameras"], "resolution_mp": s["resolution_mp"], "assumed": s["assumed"]}


PROJECT_SQL = ("SELECT project_id, end_customer, site_desc, template, registered_at, expires_at, est_value, "
               f"CASE WHEN status IN {bom.OPEN} AND expires_at < :today THEN 'expired' ELSE status END AS status "
               "FROM project ")


@api.post("/projects", response_model=PartnerProject, status_code=201)
def register(body: ProjectIn, user: Partner, con: Con, today: Today):
    q = _quote(con, user.party_id, _site(body))
    try:
        row = bom.register_project(con, user.party_id, q["site"], q["lines"], body.end_customer, body.customer_tax_id,
                                   body.install_date.isoformat(), today)
    except bom.RegistrationError as e:
        raise HTTPException(e.status, str(e)) from None
    clash = con.execute("SELECT holder_project_id FROM project_clash WHERE project_id = ?", (row["project_id"],)).fetchone()
    audit.append(con, user.user_id, "project.register", row["project_id"],
                 {"status": row["status"], "est_value": row["est_value"], "clash_with": clash and clash[0]})
    return {**row, "x_of_n": _x_of_n(_coverage(con, [row])[row["project_id"]])}


@api.get("/projects", response_model=ListOf[PartnerProject])
def projects(user: Partner, con: Con, today: Today, page: Page):
    rows = con.execute(PROJECT_SQL + "WHERE partner_id = :p ORDER BY registered_at DESC, project_id DESC "
                       "LIMIT :limit OFFSET :offset",
                       {"p": user.party_id, "today": today, "limit": page.limit, "offset": page.offset}).fetchall()
    total = con.execute("SELECT COUNT(*) FROM project WHERE partner_id = ?", (user.party_id,)).fetchone()[0]
    cover = _coverage(con, rows)
    return _page([{**dict(r), "x_of_n": _x_of_n(cover[r["project_id"]])} for r in rows], total, page)


@api.get("/projects/{project_id}", response_model=PartnerProject)
def project(project_id: Id, user: AnyUser, con: Con, today: Today):
    auth.assert_project_access(user, project_id, con)
    row = con.execute(PROJECT_SQL + "WHERE project_id = :id", {"id": project_id, "today": today}).fetchone()
    return {**dict(row), "x_of_n": _x_of_n(_coverage(con, [row])[project_id])}


@api.get("/partner/renewals", response_model=ListOf[PartnerRenewal])
def partner_renewals(user: Partner, con: Con, today: Today, page: Page):
    """Subscriptions where this partner is reseller of record, from 30 days lapsed onward."""
    params = {"p": user.party_id, "today": today, "lapse": f"-{engines.LAPSE_DAYS} day",
              "limit": page.limit, "offset": page.offset}
    where = "WHERE s.reseller_id = :p AND s.expiry_date >= date(:today, :lapse) "
    rows = con.execute(
        "SELECT s.sub_id, s.kind, pr.name AS product_name, s.expiry_date, s.value, pj.end_customer, "
        "CAST(julianday(s.expiry_date) - julianday(:today) AS INTEGER) AS days_to_expiry FROM subscription s "
        "JOIN product pr ON pr.sku = s.sku LEFT JOIN project pj ON pj.project_id = s.project_id AND pj.partner_id = :p "
        + where
        + "ORDER BY s.expiry_date, s.sub_id LIMIT :limit OFFSET :offset", params).fetchall()
    total = con.execute("SELECT COUNT(*) FROM subscription s " + where, params).fetchone()[0]
    return _page([dict(r) for r in rows], total, page)


# ================================================================ Business Central v2.0 mock (read-only)

bc = APIRouter()


BcTop = Annotated[int, Query(alias="$top", ge=1)]
BcSkip = Annotated[int, Query(alias="$skip", ge=0, le=10_000_000)]


def _bc_page(request: Request, entity: str, company_id: str | None, top: int, skip: int) -> JSONResponse:
    try:
        page = erp.bc_view(request.app.state.data_dir / "bc", entity, company_id, min(top, MAX_LIMIT), skip)
    except (LookupError, FileNotFoundError):     # unknown company, or the mock was never built
        raise HTTPException(404, "Not found") from None
    return JSONResponse(page, headers={"Cache-Control": "no-store"})


@bc.get("/bc/v2.0/companies")
def bc_companies(request: Request, user: HeadOrFinance, top: BcTop = 50, skip: BcSkip = 0):
    return _bc_page(request, "companies", None, top, skip)


@bc.get("/bc/v2.0/companies({company_id})/{entity}")
def bc_entity(company_id: Annotated[str, PathParam(pattern=r"^[0-9A-Za-z-]{1,64}$")],
              entity: Literal["customers", "items", "salesInvoices"], request: Request, user: HeadOrFinance,
              top: BcTop = 50, skip: BcSkip = 0):
    return _bc_page(request, entity, company_id, top, skip)


# ================================================================ app factory

def _validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    """{"detail": str} like every other error; input values are never echoed back."""
    parts = []
    for e in exc.errors():
        if e["type"] == "extra_forbidden":     # the location is the caller's own key: do not reflect it
            parts.append("unexpected field")
            continue
        where = ".".join(str(x) for x in e["loc"][1:])
        msg = e["msg"].removeprefix("Value error, ")
        parts.append(f"{where}: {msg}" if where else msg)
    return JSONResponse({"detail": "; ".join(parts)}, status_code=422)


def _server_error(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse({"detail": "Internal server error"}, status_code=500)


def _mount_spa(app: FastAPI, dist: Path) -> None:
    dist = dist.resolve()
    index = dist / "index.html"

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        if path.split("/", 1)[0] in ("api", "bc"):
            raise HTTPException(404, "Not found")
        f = (dist / path).resolve()
        if path and f.is_file() and f.is_relative_to(dist):
            immutable = path.startswith("assets/")          # Vite content-hashes everything under assets/
            return FileResponse(f, headers={"Cache-Control": "public, max-age=31536000, immutable" if immutable
                                            else "no-cache"})
        return FileResponse(index, headers={"Content-Security-Policy": SPA_CSP, "Cache-Control": "no-cache"})


def create_app(db_path=None, frontend_dist: Path = FRONTEND_DIST) -> FastAPI:
    path = Path(db_path or db.DB_PATH)
    con = db.connect(path)
    con.execute("PRAGMA journal_mode = WAL")      # persistent per file
    db.init(con)
    row = con.execute("SELECT object FROM audit_log WHERE action = 'clock.set' ORDER BY id DESC LIMIT 1").fetchone()
    con.close()

    app = FastAPI(title="GapSense", docs_url="/api/docs" if auth.DEV else None, redoc_url=None,
                  openapi_url="/api/openapi.json" if auth.DEV else None)
    app.state.pool, app.state.data_dir = Pool(path), path.parent
    app.state.clock = row[0] if row else DEFAULT_CLOCK
    app.add_middleware(GZipMiddleware, minimum_size=1024)
    app.add_middleware(SecurityMiddleware)          # outermost: body cap and headers apply to every response
    app.add_exception_handler(RequestValidationError, _validation_error)
    app.add_exception_handler(Exception, _server_error)
    app.include_router(api)
    app.include_router(bc)
    if frontend_dist.is_dir():
        _mount_spa(app, frontend_dist)
    return app


app = create_app()
