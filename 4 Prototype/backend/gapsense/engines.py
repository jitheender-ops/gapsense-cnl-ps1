"""GapSense engines (deck slide 5): Engine 1 cross-sell, Engine 2 solution gaps, Engine 3 renewals.

Each engine returns Candidate dicts exactly as SPEC.md defines them. Engine 1's recommender core
(interaction matrix, item-kNN, EASE, popularity baselines, temporal-fold tuning, metrics, paired
bootstrap) is plain numpy and is shared with scripts/backtest_uci.py and the synthetic evaluator.
Formulas: research_notes/.../crosssell_algorithms_and_eval.md (Steck 2019 EASE, Dacrema 2019 kNN).
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from math import ceil

import numpy as np

from gapsense import bom, catalog

K = 10
VAL_DAYS = 90                                     # validation window before as_of (one quarter)
EASE_GRID = tuple({"lam": v} for v in (10, 50, 100, 250, 500, 1000, 2500, 5000))
KNN_GRID = tuple({"k": k, "shrink": h} for k in (20, 50, 100, 200, 500) for h in (0, 10, 50, 100, 500))
T_HALVES = (90, 180, 365, None)                   # recency half-life in days; None = no decay
VALUE_WEIGHTS = (0.0, 0.1, 0.25, 0.5, 0.75, 1.0)  # w in rel * v^w; the trade-off curve's x axis
CASH_SHORTLIST = 50                               # pure cash re-rank: model's top-50, then sorted by value only
BASELINES = ("popularity", "segment_popularity")

SLOT_LABELS = {"amc": "AMC", "ups": "UPS", "nvr": "NVR", "ip_camera": "cameras", "storage_hdd": "storage",
               "poe_switch": "PoE switches", "network_switch": "switches", "storage_ssd": "storage", "pc": "PCs",
               "storage_flash": "storage", "endpoint_security": "endpoint security"}
CAMERA_SLOT = "ip_camera"     # catalog: component == category == slot

# Engine 3 windows in days before expiry (renewals_ranking_routing.md (a)); first entry = detect point.
RENEWAL_WINDOWS = {"amc": (120, 90, 60, 30), "licence": (90, 60, 30, 7), "monitoring": (90, 45, 15),
                   "filter": (60, 30, 7)}       # filter: assumption, the note gives no filter ladder
GRACE_DAYS = 15        # deck slide 7: CNL desk acts after a 15-day grace window
LAPSE_DAYS = 30        # stop chasing 30 days after expiry (Cisco T+30 analogue)
WARRANTY_LEAD_DAYS = 90
REFRESH_AGE_MONTHS = 36  # older devices get a refresh conversation, not an AMC
# Priors (assumptions; replaced by data where the data exists, see _renewal_rates and attach rates)
RENEWAL_PRIOR, PRIOR_WEIGHT = 0.75, 10
ATTACH_PRIOR, ATTACH_WEIGHT = 0.5, 5
WARRANTY_AMC_P = 0.35
AMC_SKU = {"surveillance": "AMC-CCTV-COMP-12", "server_room": "AMC-DC-COMP-12"}  # per ₹1 lakh of hardware covered
STQC_REPLACE_P = 0.20
DEFAULT_TERMS = 30


# ---------------------------------------------------------------- recommender core (numpy)

@dataclass
class Fold:
    """One global temporal split: train lines before the cutoff, targets in the window after it."""
    r: np.ndarray            # train lines: account index
    c: np.ndarray            # train lines: item index
    age: np.ndarray          # train lines: days before the cutoff
    n_acc: int
    n_items: int
    group: np.ndarray | None  # item -> group (e.g. SKU -> category); None = items are the groups
    n_groups: int
    owned: np.ndarray        # (n_acc, n_groups) bool: bought before the cutoff
    targets: np.ndarray      # (n_acc, n_groups) bool: first bought inside the window
    target_value: np.ndarray  # (n_acc, n_groups) value of those first purchases
    value: np.ndarray        # (n_groups,) median train line value, normalised (re-rank weight)
    seg: np.ndarray          # (n_acc,) segment index for segment popularity

    @property
    def eligible(self) -> np.ndarray:
        return np.flatnonzero(self.owned.any(1))

    @property
    def active(self) -> np.ndarray:  # eligible accounts with at least one never-bought purchase in the window
        return np.flatnonzero(self.targets.any(1))

    @property
    def candidate(self) -> np.ndarray:  # groups with >= 1 train buyer; anything else is cold
        return self.owned.any(0)


def make_fold(acc, item, day, value, cutoff, end, n_acc, n_items, seg, group=None, n_groups=None) -> Fold:
    """acc/item/day/value are per-line arrays; day is an integer day number. Window = [cutoff, end)."""
    tr, te = day < cutoff, (day >= cutoff) & (day < end)
    g = item if group is None else group[item]
    n_groups = n_items if group is None else n_groups
    owned = np.zeros((n_acc, n_groups), bool)
    owned[acc[tr], g[tr]] = True
    targets = np.zeros_like(owned)
    targets[acc[te], g[te]] = True
    targets &= ~owned
    targets &= owned.any(1)[:, None]          # only accounts with history can be recommended to
    tv = np.zeros(owned.shape)
    np.add.at(tv, (acc[te], g[te]), value[te])
    med = _group_median(g[tr], value[tr], n_groups)
    pos = med[med > 0]
    norm = np.maximum(med / (np.median(pos) if pos.size else 1.0), 1e-6)
    return Fold(acc[tr], item[tr], (cutoff - day[tr]).astype(np.float32), n_acc, n_items, group, n_groups,
                owned, targets, tv * targets, norm, seg)


def _group_median(g, v, n):
    out = np.zeros(n)
    order = np.argsort(g, kind="stable")
    gs, vs = g[order], v[order]
    bounds = np.searchsorted(gs, np.arange(n + 1))
    for i in np.flatnonzero(bounds[1:] > bounds[:-1]):
        out[i] = np.median(vs[bounds[i]:bounds[i + 1]])
    return out


def interactions(fold: Fold, t_half) -> np.ndarray:
    """X_uj = min(1, sum over lines of 2^(-age/T_half)); binary when t_half is None (whale-proof)."""
    w = np.ones(len(fold.r), np.float32) if t_half is None else np.exp2(-fold.age / t_half).astype(np.float32)
    flat = np.bincount(fold.r * fold.n_items + fold.c, weights=w, minlength=fold.n_acc * fold.n_items)
    return np.minimum(flat.reshape(fold.n_acc, fold.n_items), 1.0).astype(np.float32)


def ease(X, lam, G=None) -> np.ndarray:
    """Steck 2019 closed form: P = (X'X + lam I)^-1, B = -P / diag(P), diag(B) = 0."""
    G = (X.T @ X if G is None else G).astype(np.float64)
    G[np.diag_indices_from(G)] += lam
    P = np.linalg.inv(G)
    B = P / -np.diag(P)
    np.fill_diagonal(B, 0.0)
    return B.astype(np.float32)


def itemknn(X, k, shrink, C=None) -> np.ndarray:
    """Cosine with shrink on binary co-buyer counts, top-k neighbours kept per target column."""
    if C is None:
        Xb = (X > 0).astype(np.float32)
        C = Xb.T @ Xb
    n = np.diag(C).astype(np.float64)
    S = (C / (np.sqrt(np.outer(n, n)) + shrink + 1e-9)).astype(np.float32)
    np.fill_diagonal(S, 0.0)
    if k < S.shape[0]:
        np.put_along_axis(S, np.argpartition(-S, k, axis=0)[k:], 0.0, axis=0)
    return S


def _mats(fold, t_half, memo):
    if t_half not in memo:
        X = interactions(fold, t_half)
        Xb = (X > 0).astype(np.float32)
        memo[t_half] = (X, X.T @ X, Xb.T @ Xb)
    return memo[t_half]


def group_scores(fold, method, hp, t_half, rows, memo=None) -> np.ndarray:
    """Relevance of every group for the given account rows (rows x n_groups)."""
    X, G, C = _mats(fold, t_half, {} if memo is None else memo)
    if method == "popularity":
        S = np.tile(np.diag(C), (len(rows), 1))
    elif method == "segment_popularity":
        Xb = X > 0
        counts = np.zeros((fold.seg.max() + 1, fold.n_items), np.float32)
        for s in np.unique(fold.seg):
            counts[s] = Xb[fold.seg == s].sum(0)
        S = counts[fold.seg[rows]] + np.diag(C) * 1e-6   # global popularity breaks ties in small segments
    elif method == "ease":
        S = X[rows] @ ease(X, G=G, **hp)
    elif method == "itemknn":
        S = X[rows] @ itemknn(X, C=C, **hp)
    else:
        raise ValueError(f"unknown method {method}")
    if fold.group is None:
        return S
    out = np.empty((len(rows), fold.n_groups), np.float32)
    for g in range(fold.n_groups):
        cols = fold.group == g
        out[:, g] = S[:, cols].max(1) if cols.any() else -np.inf
    return out


def rerank(S, value, w) -> np.ndarray:
    """rel * v^w with rel min-max scaled per account, so w = 0 keeps the pure relevance order."""
    if w == 0:
        return S
    lo, hi = S.min(1, keepdims=True), S.max(1, keepdims=True)
    return (S - lo) / np.maximum(hi - lo, 1e-12) * value ** w


def top_k(S, exclude, k=K):
    """Top-k columns per row after masking `exclude`; returns (idx, valid) both (rows x k)."""
    S = np.where(exclude, -np.inf, S)
    k = min(k, S.shape[1])
    idx = np.argpartition(-S, k - 1, axis=1)[:, :k]
    vals = np.take_along_axis(S, idx, 1)
    order = np.argsort(-vals, axis=1, kind="stable")
    idx, vals = np.take_along_axis(idx, order, 1), np.take_along_axis(vals, order, 1)
    return idx, np.isfinite(vals)


def evaluate(fold, method, hp=None, t_half=None, w=0.0, rows=None, k=K, pure_cash=False, memo=None):
    """Recommend k never-bought groups per row; returns (hit (rows x k) bool, captured value per row)."""
    rows = fold.eligible if rows is None else rows
    if pure_cash:  # the model's own shortlist, re-ordered by cash value alone (deck slide 8's trap)
        exclude = fold.owned[rows] | ~fold.candidate
        short, ok = top_k(group_scores(fold, method, hp or {}, t_half, rows, memo), exclude, CASH_SHORTLIST)
        S = np.full((len(rows), fold.value.shape[0]), -np.inf)
        np.put_along_axis(S, short, np.where(ok, fold.value[short], -np.inf), 1)
    else:
        S = rerank(group_scores(fold, method, hp or {}, t_half, rows, memo), fold.value, w)
    idx, valid = top_k(S, fold.owned[rows] | ~fold.candidate, k)
    hit = np.take_along_axis(fold.targets[rows], idx, 1) & valid
    captured = (np.take_along_axis(fold.target_value[rows], idx, 1) * hit).sum(1)
    if k > hit.shape[1]:  # fewer groups than k: pad so precision stays hits / k
        hit = np.pad(hit, ((0, 0), (0, k - hit.shape[1])))
    return hit, captured


def metrics(fold, hit, captured, rows) -> dict:
    """HitRate/Precision/Recall@k on active-new accounts, plus the all-eligible hit rate and captured value."""
    k = hit.shape[1]
    hits = hit.sum(1)
    n_t = fold.targets[rows].sum(1)
    act = n_t > 0
    total = fold.target_value[rows].sum()
    return {
        "accounts_active": int(act.sum()), "accounts_eligible": len(rows),
        "hit_rate": _mean(hits[act] > 0), "precision": _mean(hits[act] / k),
        "recall": _mean(hits[act] / np.maximum(n_t[act], 1)), "hit_rate_all": _mean(hits > 0),
        "captured_value": float(captured.sum()), "captured_share": float(captured.sum() / total) if total else 0.0,
    }


def _mean(a) -> float:
    return float(np.mean(a)) if len(a) else 0.0


def paired_bootstrap(model, base, n=2000, seed=42) -> dict:
    """Relative lift mean(model)/mean(base) - 1 with a percentile 95% CI, resampling accounts in pairs."""
    model, base = np.asarray(model, float), np.asarray(base, float)
    idx = np.random.default_rng(seed).integers(0, len(model), (n, len(model)))
    mb = base[idx].mean(1)
    lifts = model[idx].mean(1) / np.where(mb > 0, mb, np.nan) - 1
    lifts = lifts[np.isfinite(lifts)]
    point = model.mean() / base.mean() - 1 if base.mean() > 0 else float("nan")
    return {"lift": float(point), "ci_low": float(np.percentile(lifts, 2.5)), "ci_high": float(np.percentile(lifts, 97.5)),
            "share_le_0": float(np.mean(lifts <= 0)), "resamples": n, "seed": seed}


def tune_fold(fold: Fold, k=K) -> dict:
    """Pick method, hyperparameters, T_half and value weight on one validation fold (never the test fold).

    Stage 1 grids each method at T_half=180; stage 2 tunes T_half for its best setting; the winner on
    Precision@k ships (ties go to the simpler method). The value weight is the largest captured value
    whose P@k stays within 10% of pure propensity (w=0). Hit rate by rank on all eligible accounts
    calibrates scores into probabilities.
    """
    memo, act = {}, fold.active
    board, best = [], {}

    def p_at(method, hp, t_half):
        hit, _ = evaluate(fold, method, hp, t_half, rows=act, k=k, memo=memo)
        p = float(hit.sum(1).mean() / k) if len(act) else 0.0
        board.append({"method": method, "hp": hp, "t_half": t_half, "p_at_k": p})
        return p

    for method in BASELINES:
        best[method] = ({}, None, p_at(method, {}, None))
    for method, grid in (("itemknn", KNN_GRID), ("ease", EASE_GRID)):
        hp = max(grid, key=lambda h: p_at(method, h, 180))           # max keeps the first of ties
        t_half = max(T_HALVES, key=lambda t: p_at(method, hp, t))
        best[method] = (hp, t_half, max(b["p_at_k"] for b in board if b["method"] == method))
    method = max(best, key=lambda m: best[m][2])
    hp, t_half, _ = best[method]
    curve = tradeoff_curve(fold, method, hp, t_half, act, k, memo)
    floor = 0.9 * curve[0]["p_at_k"]
    w = max((pt for pt in curve if pt["w"] is not None and pt["p_at_k"] >= floor), key=lambda pt: pt["captured_value"])["w"]
    hit, _ = evaluate(fold, method, hp, t_half, w, k=k, memo=memo)
    p_rank = np.maximum(np.minimum.accumulate(hit.mean(0) if len(hit) else np.zeros(k)), 0.001)
    return {"method": method, "hp": hp, "t_half": t_half, "value_weight": w, "p_at_k": best[method][2],
            "best_by_method": {m: {"hp": v[0], "t_half": v[1], "p_at_k": v[2]} for m, v in best.items()},
            "curve": curve, "p_by_rank": [round(float(x), 4) for x in p_rank], "leaderboard": board,
            "accounts_active": len(act)}


def tradeoff_curve(fold, method, hp, t_half, rows=None, k=K, memo=None) -> list[dict]:
    """P@k and captured value across value weights, plus a pure cash re-rank (w = None)."""
    rows = fold.active if rows is None else rows
    out = []
    for w in VALUE_WEIGHTS + (None,):
        hit, cap = evaluate(fold, method, hp, t_half, w or 0.0, rows, k, pure_cash=w is None, memo=memo)
        out.append({"w": w, "label": "pure cash re-rank" if w is None else f"w={w:g}",
                    "p_at_k": float(hit.sum(1).mean() / k) if len(rows) else 0.0,
                    "hit_rate": float((hit.sum(1) > 0).mean()) if len(rows) else 0.0,
                    "captured_value": float(cap.sum())})
    return out


# ---------------------------------------------------------------- shared DB helpers

def _day(iso: str) -> date:
    return date.fromisoformat(iso[:10])


def label(slot_or_category: str) -> str:
    return SLOT_LABELS.get(slot_or_category, slot_or_category.replace("_", " "))


def clean_text(text, limit=80) -> str:
    """Partner-entered text: printable, single line, bounded. It is data, never instructions."""
    return re.sub(r"\s+", " ", "".join(ch for ch in str(text or "") if ch.isprintable()))[:limit].strip()


def load_shelf(con, as_of: str) -> dict:
    """Catalogue state for SKU choice and guardrails: products, stock, active schemes, authorisations, brand history."""
    products = {r["sku"]: dict(r) for r in con.execute("SELECT * FROM product")}
    by_category, by_component = defaultdict(list), defaultdict(list)
    for p in products.values():
        by_category[p["category"]].append(p["sku"])
        if p["component"]:
            by_component[p["component"]].append(p["sku"])
    rebate = defaultdict(float)
    for b, cat, pct in con.execute("SELECT brand, category, rebate_pct FROM oem_scheme WHERE start_date <= ? AND end_date >= ?",
                                   (as_of, as_of)):
        rebate[(b, cat)] = max(rebate[(b, cat)], pct)
    states = defaultdict(set)
    for pid, sc in con.execute("SELECT party_id, state_code FROM registration"):
        states[pid].add(sc)
    prefs, prefs_cat = Counter(), Counter()
    for pid, b, cat, n in con.execute(
            "SELECT t.party_id, p.brand, p.category, COUNT(*) FROM transaction_line t JOIN product p ON p.sku = t.sku "
            "WHERE t.party_id IS NOT NULL AND t.inv_date < ? GROUP BY 1, 2, 3", (as_of,)):
        prefs[(pid, b)] += n
        prefs_cat[(pid, cat, b)] += n
    return {
        "products": products, "by_category": by_category, "by_component": by_component, "rebate": rebate,
        "stock": {r[0]: (r[1], r[2], r[3]) for r in con.execute("SELECT sku, on_hand, inbound, ageing_days FROM inventory")},
        "auth": {tuple(r) for r in con.execute("SELECT party_id, brand, territory FROM partner_authorisation")},
        "states": states, "kind": dict(con.execute("SELECT party_id, kind FROM party").fetchall()),
        "segment": dict(con.execute("SELECT party_id, segment FROM party").fetchall()),
        "prefs": prefs, "prefs_cat": prefs_cat,
        "buyers": Counter(dict(con.execute(  # peers' choice: distinct accounts that bought each SKU
            "SELECT sku, COUNT(DISTINCT party_id) FROM transaction_line WHERE party_id IS NOT NULL AND inv_date < ? "
            "GROUP BY sku", (as_of,)).fetchall())),
    }


def rebate_pct(shelf, brand, category) -> float:
    return max(shelf["rebate"].get((brand, category), 0.0), shelf["rebate"].get((brand, None), 0.0))


def authorised(shelf, party_id, brand) -> bool:
    """Partners must hold the brand for one of their GST states (or '*'); enterprises buy direct."""
    if shelf["kind"].get(party_id) != "partner" or brand in catalog.UNRESTRICTED_BRANDS:
        return True
    return any((party_id, brand, t) in shelf["auth"] for t in shelf["states"][party_id] | {"*"})


def in_stock(shelf, sku) -> bool:
    if shelf["products"][sku]["recurring"]:
        return True
    on_hand, inbound, _ = shelf["stock"].get(sku, (0, 0, 0))
    return on_hand > 0 or inbound > 0


def pick_sku(shelf, party_id, skus):
    """Deck A3 competing-brands rule: within authorised brands, partner preference (category, then any
    past brand), then stock, then OEM scheme, then what peers buy most, then margin. Without the peer step a
    partner new to a category got its highest-margin SKU, usually the dearest (a ₹3 lakh console, a 6 kVA
    UPS on an alphabetical tie). Cameras: STQC-certified first (no new non-certified sale from 1 Apr 2026)."""
    cams = [s for s in skus if shelf["products"][s]["component"] == CAMERA_SLOT]
    if cams:
        skus = [s for s in skus if s not in cams or shelf["products"][s]["stqc"]] or skus
    if not skus:
        return None

    tails, auth = shelf.setdefault("_sku_tail", {}), shelf.setdefault("_auth", {})   # per-shelf memos (shelf is read-only)

    def key(s):
        p = shelf["products"][s]
        b = p["brand"]
        if (party_id, b) not in auth:
            auth[(party_id, b)] = authorised(shelf, party_id, b)
        if s not in tails:     # the party-independent part of the key
            tails[s] = (in_stock(shelf, s), rebate_pct(shelf, b, p["category"]), shelf["buyers"][s], p["gm_pct"], s)
        return (auth[(party_id, b)], shelf["prefs_cat"][(party_id, p["category"], b)], shelf["prefs"][(party_id, b)],
                *tails[s])
    return max(skus, key=key)


def party_terms(con, as_of: str) -> dict:
    """Working-capital days per party: observed days-to-pay over the last 180 days (value-weighted),
    else the average nominal credit days. The note's point: use what partners actually do."""
    terms = dict(con.execute(
        "SELECT party_id, AVG(credit_days) FROM transaction_line WHERE party_id IS NOT NULL AND inv_date < ? GROUP BY 1",
        (as_of,)).fetchall())
    terms.update(con.execute(
        "SELECT party_id, SUM(value * (julianday(paid_date) - julianday(inv_date))) / SUM(value) FROM transaction_line "
        "WHERE party_id IS NOT NULL AND paid_date IS NOT NULL AND inv_date >= date(?, '-180 day') AND inv_date < ? "
        "GROUP BY 1", (as_of, as_of)).fetchall())
    return {p: max(0, round(d)) for p, d in terms.items() if d is not None}


def price(shelf, party_id, sku) -> float:
    """What CNL bills this party per unit: the partner price list for its segment (the ledger's own value)."""
    return catalog.partner_price(shelf["products"][sku], shelf.get("segment", {}).get(party_id, "long_tail"))


def unit_cost(shelf, sku) -> float:
    """CNL's cost per unit, as the ledger defines it: list price x (1 - gm%). Gross profit = value - qty x cost."""
    p = shelf["products"][sku]
    return p["list_price"] * (1 - p["gm_pct"] / 100)


def _candidate(party_id, project_id, engine, sku, shelf, qty, probability, credit_days, facts, value=None) -> dict:
    p = shelf["products"][sku]
    facts.setdefault("brand", p["brand"])
    facts.setdefault("product", p["name"])
    return {"party_id": party_id, "project_id": project_id, "engine": engine, "category": p["category"], "sku": sku,
            "qty": int(qty), "est_value": float(price(shelf, party_id, sku) * qty if value is None else value),
            "probability": float(probability),
            "credit_days": int(credit_days), "facts": facts}


# ---------------------------------------------------------------- Engine 1: cross-sell

_MODELS: dict = {}  # fingerprint -> (connection, model); the connection is held so its id() is not reused


def _cnl_fold(con, as_of, level, cutoff_days_before, data=None):
    """Category-level (items = categories) or SKU-level (items = SKUs, scored up to categories) fold."""
    parties, prods, cats, sku_cat, seg, acc, sku, day, gm, qty = data or _fold_data(con, as_of)
    end = np.datetime64(as_of[:10], "D").astype(np.int64)
    cutoff = end - cutoff_days_before
    if level == "category":
        fold = make_fold(acc, sku_cat[sku], day, gm, cutoff, end, len(parties), len(cats), seg)
    else:
        fold = make_fold(acc, sku, day, gm, cutoff, end, len(parties), len(prods), seg, sku_cat, len(cats))
    med_qty = _group_median(sku_cat[sku], qty, len(cats))
    return fold, [p for p, _ in parties], cats, med_qty


def _fold_data(con, as_of):
    """The ledger as arrays, read once per training (tune's two levels and the refit share it; make_fold
    only reads its inputs)."""
    rows = con.execute("SELECT party_id, sku, inv_date, gross_margin, qty FROM transaction_line "
                       "WHERE party_id IS NOT NULL AND inv_date < ?", (as_of,)).fetchall()
    parties = con.execute("SELECT party_id, segment FROM party ORDER BY party_id").fetchall()
    prods = con.execute("SELECT sku, category FROM product ORDER BY sku").fetchall()
    cats = sorted({c for _, c in prods})
    pidx = {p: i for i, (p, _) in enumerate(parties)}
    sidx = {s: i for i, (s, _) in enumerate(prods)}
    cidx = {c: i for i, c in enumerate(cats)}
    sku_cat = np.array([cidx[c] for _, c in prods], np.int64)
    segs = sorted({s for _, s in parties})
    seg = np.array([segs.index(s) for _, s in parties], np.int64)
    acc = np.fromiter((pidx[r[0]] for r in rows), np.int64, len(rows))
    sku = np.fromiter((sidx[r[1]] for r in rows), np.int64, len(rows))
    day = np.array([r[2][:10] for r in rows], "datetime64[D]").astype(np.int64)
    gm = np.fromiter((r[3] for r in rows), float, len(rows))
    qty = np.fromiter((r[4] for r in rows), float, len(rows))
    return parties, prods, cats, sku_cat, seg, acc, sku, day, gm, qty


def tune(con, as_of: str, data=None) -> dict:
    """Temporal validation: train before as_of - 90 days, validate on the 90 days to as_of, at both the
    category and the SKU level (SKU scores rolled up to categories); the better level ships."""
    data = data or _fold_data(con, as_of)
    results = {level: tune_fold(_cnl_fold(con, as_of, level, VAL_DAYS, data)[0]) for level in ("category", "sku")}
    level = max(results, key=lambda lv: results[lv]["p_at_k"])          # ties: category (Saraei +23%)
    return {**results[level], "level": level, "by_level": {lv: r["p_at_k"] for lv, r in results.items()}}


def train(con, as_of: str) -> dict:
    """Tune, then refit the shipped configuration on every line before as_of."""
    data = _fold_data(con, as_of)
    cfg = tune(con, as_of, data)
    fold, parties, cats, med_qty = _cnl_fold(con, as_of, cfg["level"], 0, data)
    rows = fold.eligible
    owned = fold.owned
    co = owned.T.astype(np.float32) @ owned.astype(np.float32)          # distinct co-buyers per category pair
    return {"cfg": cfg, "parties": parties, "cats": cats, "rows": rows, "owned": owned[rows],
            "S": group_scores(fold, cfg["method"], cfg["hp"], cfg["t_half"], rows), "value": fold.value,
            "candidate": fold.candidate, "co": co, "qty": np.maximum(np.round(med_qty), 1).astype(int)}


def model(con, as_of: str) -> dict:
    """Trained Engine 1 model, cached in memory per connection and data fingerprint."""
    fp = (id(con), as_of, *con.execute(   # the last term changes when a steward merge relinks lines to a party
        "SELECT COUNT(*), MAX(id), SUM(qty), TOTAL(id * (unicode(substr(party_id, -1)) + 61 * unicode(substr(party_id, -2, 1)) "
        "+ 3721 * unicode(substr(party_id, -3, 1)))) FROM transaction_line").fetchone(),
          con.execute("SELECT COUNT(*), MAX(sku) FROM product").fetchone()[0])
    if fp not in _MODELS:
        if len(_MODELS) >= 4:
            _MODELS.clear()
        _MODELS[fp] = (con, train(con, as_of))
    return _MODELS[fp][1]


def cross_sell(con, as_of: str, k=K, value_weight=None, shelf=None) -> list[dict]:
    """Top-k never-bought categories per account, each with a concrete SKU (A3 competing-brands rule).

    value_weight None uses the validated weight. probability = validation hit rate at that rank."""
    m = model(con, as_of)
    cfg = m["cfg"]
    w = cfg["value_weight"] if value_weight is None else value_weight
    idx, valid = top_k(rerank(m["S"], m["value"], w), m["owned"] | ~m["candidate"], k)
    shelf = shelf or load_shelf(con, as_of)
    terms = party_terms(con, as_of)
    co, n_buyers = m["co"], np.diag(m["co"])
    out = []
    for i, row in enumerate(m["rows"]):
        pid = m["parties"][row]
        owned_cats = np.flatnonzero(m["owned"][i])
        for rank, (g, ok) in enumerate(zip(idx[i], valid[i])):
            if not ok or (cfg["method"] not in BASELINES and m["S"][i, g] <= 0):
                continue
            cat = m["cats"][g]
            sku = pick_sku(shelf, pid, shelf["by_category"][cat])
            if sku is None:
                continue
            facts = {"why": "cross_sell_norule", "category": label(cat), "rank": rank + 1, "method": cfg["method"],
                     "level": cfg["level"]}
            support = co[owned_cats, g]
            conf = np.where(support >= 3, support / np.maximum(n_buyers[owned_cats], 1), 0)
            if conf.size and conf.max() > 0:                             # association rule, for the reason only
                a = owned_cats[int(conf.argmax())]
                facts.update(why="cross_sell", because=label(m["cats"][a]), peer_pct=round(100 * float(conf.max())),
                             peer_n=int(n_buyers[a]))
            out.append(_candidate(pid, None, "cross_sell", sku, shelf, m["qty"][g], cfg["p_by_rank"][rank],
                                  terms.get(pid, DEFAULT_TERMS), facts))
    return out


# ---------------------------------------------------------------- Engine 2: solution gaps

def _bom_lines(p, shelf, segment) -> list[dict]:
    """Surveillance sites are sized by bom.size_bom (the Partner BOM builder's own rules, the partner's
    authorised brands, stock incl. inbound), so a gap card quotes what the BOM builder would."""
    brands = {b for b in {x["brand"] for x in shelf["products"].values()} if authorised(shelf, p["partner_id"], b)}
    stock = {s: v[0] + v[1] for s, v in shelf["stock"].items()}
    stock.update({s: 10 ** 9 for s, x in shelf["products"].items() if x["recurring"]})
    site = {"cameras": p["cameras"], "floors": p["floors"], "retention_days": p["retention_days"],
            "is_government": bool(p["is_government"]), "site_type": p["site_type"], "desc": p["site_desc"]}
    return bom.size_bom(site, brands, stock, segment)


def _brand_word(brand: str) -> str:
    """Card text names a real brand; the placeholder 'Generic (to validate)' reads as noise there (the BOM still shows it)."""
    return "" if brand == catalog.GENERIC else brand


def solution_gaps(con, as_of: str, shelf=None) -> list[dict]:
    """Every registered/won project: the lines that fill its missing template slots, one candidate per
    BOM line (merged into one opportunity per project by routing.merge). probability = smoothed share
    of same-template projects that own the slot (peer attach rate)."""
    shelf = shelf or load_shelf(con, as_of)
    terms = party_terms(con, as_of)
    segment = dict(con.execute("SELECT party_id, segment FROM party").fetchall())
    projects = con.execute("SELECT * FROM project WHERE status IN ('registered', 'won') ORDER BY project_id").fetchall()
    cover = {p["project_id"]: bom.solution_coverage(con, p["project_id"]) for p in projects}
    n_tpl, attach = Counter(), Counter()
    for p in projects:
        n_tpl[p["template"]] += 1
        attach.update((p["template"], s) for s in cover[p["project_id"]]["owned"])
    out = []
    for p in projects:
        cov, slots = cover[p["project_id"]], catalog.TEMPLATES[p["template"]]
        if not cov["missing"] or (p["status"] == "registered" and not cov["owned"]):
            continue
        if p["template"] == "surveillance" and p["cameras"]:
            try:
                lines = [ln for ln in _bom_lines(p, shelf, segment[p["partner_id"]]) if ln["slot"] in cov["missing"]]
            except ValueError:          # site fields outside the BOM builder's limits: nothing to size
                continue
        else:
            # ponytail: non-surveillance projects carry no user/rack counts in the schema; one unit per slot
            lines = [{"slot": s, "sku": sku, "qty": 1, "line_value": price(shelf, p["partner_id"], sku)}
                     for s in cov["missing"]
                     if (sku := pick_sku(shelf, p["partner_id"], shelf["by_category"][slots[s]["category"]]))]
        base = {"why": "gap" if p["cameras"] else "gap_site", "site": clean_text(p["end_customer"]),
                "template": p["template"], "owned_n": len(cov["owned"]), "slots_n": len(slots), "x_of_n": cov["x_of_n"],
                "missing": ", ".join(label(s) for s in cov["missing"]), "government": bool(p["is_government"])}
        if p["cameras"]:
            base["cameras"] = p["cameras"]
        for ln in lines:
            rate = (attach[(p["template"], ln["slot"])] + ATTACH_PRIOR * ATTACH_WEIGHT) / (n_tpl[p["template"]] + ATTACH_WEIGHT)
            facts = {**base, "slot": ln["slot"], "peer_attach_pct": round(100 * rate),
                     "lines": " ".join(x for x in (_brand_word(shelf['products'][ln['sku']]['brand']), label(ln['slot']), f"×{ln['qty']}") if x)}
            out.append(_candidate(p["partner_id"], p["project_id"], "solution_gap", ln["sku"], shelf, ln["qty"], rate,
                                  terms.get(p["partner_id"], DEFAULT_TERMS), facts, value=ln["line_value"]))
    return out


# ---------------------------------------------------------------- Engine 3: renewals

def _renewal_rates(subs, as_of_d) -> dict:
    """Share of subscriptions, expired past the lapse point, that were followed by a new one (smoothed)."""
    by_key = defaultdict(list)
    for s in subs:
        by_key[(s["party_id"], s["project_id"], s["kind"])].append(s)
    n, renewed = Counter(), Counter()
    for group in by_key.values():
        for s in group:
            exp = _day(s["expiry_date"])
            if exp >= as_of_d - timedelta(days=LAPSE_DAYS):
                continue
            n[s["kind"]] += 1
            renewed[s["kind"]] += any(_day(o["start_date"]) >= exp - timedelta(days=120) and o["start_date"] > s["start_date"]
                                      for o in group)
    return {k: (renewed[k] + RENEWAL_PRIOR * PRIOR_WEIGHT) / (n[k] + PRIOR_WEIGHT) for k in RENEWAL_WINDOWS}


def renewals(con, as_of: str, shelf=None) -> list[dict]:
    """Subscriptions inside their kind's window, warranty-end AMC offers, and certified replacement quotes."""
    shelf = shelf or load_shelf(con, as_of)
    terms = party_terms(con, as_of)
    today = _day(as_of)
    subs = con.execute("SELECT * FROM subscription ORDER BY sub_id").fetchall()
    rates = _renewal_rates(subs, today)
    latest = defaultdict(str)
    for s in subs:
        key = (s["party_id"], s["project_id"], s["kind"])
        latest[key] = max(latest[key], s["expiry_date"])
    out = []
    for s in subs:
        windows = RENEWAL_WINDOWS.get(s["kind"])
        days_left = (_day(s["expiry_date"]) - today).days
        if not windows or not -LAPSE_DAYS <= days_left <= windows[0] \
                or latest[(s["party_id"], s["project_id"], s["kind"])] > s["expiry_date"] or s["sku"] not in shelf["products"]:
            continue
        desk = days_left < -GRACE_DAYS
        party = s["party_id"] if desk or not s["reseller_id"] else s["reseller_id"]
        facts = {"why": "renewal_desk" if desk else "renewal_grace" if days_left < 0 else "renewal", "kind": s["kind"],
                 "sub_id": s["sub_id"], "expiry": s["expiry_date"][:10], "days_left": days_left, "days_over": max(0, -days_left),
                 "window": f"T-{min(w for w in windows if w >= days_left)}" if days_left >= 0 else f"T+{-days_left}",
                 "channel": "cnl_desk" if desk else "reseller_of_record", "reseller_id": s["reseller_id"] or ""}
        packs = max(1, round(s["value"] / price(shelf, s["party_id"], s["sku"])))  # contract billed at partner price
        c = _candidate(party, s["project_id"], "renewal", s["sku"], shelf, packs, rates[s["kind"]], terms.get(party, DEFAULT_TERMS),
                       facts, value=float(s["value"]))  # the contract's own value, not list price
        out.append(c)
    return out + _warranty_amc(con, as_of, shelf, terms) + _stqc_replacements(con, as_of, shelf, terms)


def _warranty_amc(con, as_of, shelf, terms) -> list[dict]:
    """warranty_end - 90 days -> AMC offer, for devices younger than the refresh threshold and sites without an AMC."""
    rows = con.execute(
        "SELECT p.project_id, p.partner_id, p.end_customer, p.template, SUM(i.qty) AS devices, "
        "SUM(i.qty * pr.list_price) AS hardware, MIN(i.warranty_end) AS warranty_end "
        "FROM installed_base i JOIN project p ON p.project_id = i.project_id JOIN product pr ON pr.sku = i.sku "
        "WHERE p.status IN ('registered', 'won') AND i.warranty_end IS NOT NULL "
        "AND i.warranty_end BETWEEN date(?, ?) AND date(?, ?) AND i.install_date >= date(?, ?) "
        "AND NOT EXISTS (SELECT 1 FROM subscription s WHERE s.project_id = p.project_id AND s.kind = 'amc' AND s.expiry_date >= ?) "
        "GROUP BY p.project_id ORDER BY p.project_id",
        (as_of, f"-{LAPSE_DAYS} day", as_of, f"+{WARRANTY_LEAD_DAYS} day", as_of, f"-{REFRESH_AGE_MONTHS} month", as_of)).fetchall()
    out = []
    for r in rows:
        sku = AMC_SKU.get(r["template"])      # workstations: no AMC product in the catalogue
        if sku not in shelf["products"]:
            continue
        days_left = (_day(r["warranty_end"]) - _day(as_of)).days
        facts = {"why": "warranty_amc" if days_left >= 0 else "warranty_amc_ended", "site": clean_text(r["end_customer"]),
                 "devices": r["devices"], "warranty_end": r["warranty_end"][:10], "days_left": days_left,
                 "days_over": max(0, -days_left)}
        out.append(_candidate(r["partner_id"], r["project_id"], "renewal", sku, shelf, max(1, ceil(r["hardware"] / 100_000)),
                              WARRANTY_AMC_P, terms.get(r["partner_id"], DEFAULT_TERMS), facts))
    return out


def _stqc_replacements(con, as_of, shelf, terms) -> list[dict]:
    """Certified replacement quote only when the site expands, re-tenders or is government (deck slide 7).
    Installed cameras are never called non-compliant: the rule bars sale, not use."""
    rows = con.execute(
        "SELECT p.*, SUM(CASE WHEN pr.stqc = 0 THEN i.qty ELSE 0 END) AS uncertified, SUM(i.qty) AS installed "
        "FROM project p JOIN installed_base i ON i.project_id = p.project_id JOIN product pr ON pr.sku = i.sku "
        "WHERE p.status IN ('registered', 'won') AND pr.component = ? GROUP BY p.project_id ORDER BY p.project_id",
        (CAMERA_SLOT,)).fetchall()
    out = []
    for r in rows:
        if not r["uncertified"]:
            continue
        retender = r["end_customer_id"] and con.execute(
            "SELECT 1 FROM project WHERE end_customer_id = ? AND project_id != ? AND registered_at > ? "
            "AND registered_at >= date(?, '-90 day')", (r["end_customer_id"], r["project_id"], r["registered_at"], as_of)).fetchone()
        trigger = ("stqc_government" if r["is_government"] else
                   "stqc_expand" if (r["cameras"] or 0) > r["installed"] else "stqc_retender" if retender else None)
        sku = trigger and pick_sku(shelf, r["partner_id"], shelf["by_component"][CAMERA_SLOT])
        if not sku or not shelf["products"][sku]["stqc"]:
            continue
        facts = {"why": trigger, "site": clean_text(r["end_customer"]), "installed_cameras": r["installed"],
                 "site_cameras": r["cameras"] or r["installed"], "government": bool(r["is_government"])}
        out.append(_candidate(r["partner_id"], r["project_id"], "renewal", sku, shelf, r["uncertified"], STQC_REPLACE_P,
                              terms.get(r["partner_id"], DEFAULT_TERMS), facts))
    return out
