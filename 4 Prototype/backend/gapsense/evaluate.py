"""Blind test on the synthetic world (SPEC 'Evidence screen'); the only module besides synth that opens the truth.

Protocol mirrors scripts/backtest_uci.py on resolved transaction lines: methods tuned on a validation fold
(the 90 days before the test window), scored once on the test window from the sealed truth file (train to
its train_end), at the category level and at the SKU level rolled up to categories; 10 never-bought
categories per party; paired party-level bootstrap for lift over popularity. Then, against the truth:
planted-pair recall@10 on the planted target parties, decoy slots (a decoy's consequent recommended to
non-participants holding its antecedent), and Engine 2's coverage of the planted no-AMC projects.
The truth's SHA-256 is recorded and checked against the hash sealed before modelling.
"""
from __future__ import annotations

import hashlib
import json
import time
from datetime import date, timedelta
from pathlib import Path

import numpy as np

from . import engines

LEVELS = ("category", "sku")
BASELINES = ("popularity", "segment_popularity")


def _arrays(con):
    parties = con.execute("SELECT party_id, segment FROM party ORDER BY party_id").fetchall()
    prods = con.execute("SELECT sku, category FROM product ORDER BY sku").fetchall()
    rows = con.execute("SELECT party_id, sku, inv_date, gross_margin FROM transaction_line "
                       "WHERE party_id IS NOT NULL").fetchall()
    cats = sorted({c for _, c in prods})
    pidx = {p: i for i, (p, _) in enumerate(parties)}
    sidx = {s: i for i, (s, _) in enumerate(prods)}
    segs = sorted({s for _, s in parties})
    return {"parties": [p for p, _ in parties], "pidx": pidx, "cats": cats,
            "cidx": {c: i for i, c in enumerate(cats)}, "n_skus": len(prods),
            "sku_cat": np.array([cats.index(c) for _, c in prods], np.int64),
            "seg": np.array([segs.index(s) for _, s in parties], np.int64),
            "acc": np.fromiter((pidx[r[0]] for r in rows), np.int64, len(rows)),
            "sku": np.fromiter((sidx[r[1]] for r in rows), np.int64, len(rows)),
            "day": np.array([r[2][:10] for r in rows], "datetime64[D]").astype(np.int64),
            "gm": np.fromiter((r[3] for r in rows), float, len(rows))}


def _day(x: date) -> int:
    return int(np.datetime64(x.isoformat(), "D").astype(np.int64))


def _fold(a, level, cutoff: date, end: date):
    window = (_day(cutoff), _day(end), len(a["parties"]))
    n_cats = len(a["cats"])
    if level == "category":
        return engines.make_fold(a["acc"], a["sku_cat"][a["sku"]], a["day"], a["gm"], *window, n_cats, a["seg"])
    return engines.make_fold(a["acc"], a["sku"], a["day"], a["gm"], *window, a["n_skus"], a["seg"], a["sku_cat"], n_cats)


def _top(fold, method, hp, t_half, w, rows, k):
    S = engines.rerank(engines.group_scores(fold, method, hp, t_half, rows), fold.value, w)
    idx, valid = engines.top_k(S, fold.owned[rows] | ~fold.candidate, k)
    return np.where(valid, idx, -1)


def _level(a, level, val_start, test_start, test_end, k):
    val, test = _fold(a, level, val_start, test_start), _fold(a, level, test_start, test_end + timedelta(days=1))
    cfg = engines.tune_fold(val, k)
    configs = {m: (b["hp"], b["t_half"], 0.0) for m, b in cfg["best_by_method"].items()}
    shipped = f"{cfg['method']}_value_weighted"
    configs[shipped] = (cfg["hp"], cfg["t_half"], cfg["value_weight"])
    elig, act = test.eligible, test.active
    on_act = np.isin(elig, act)
    results, per, tops = {}, {}, {}
    for name, (hp, t_half, w) in configs.items():
        method = name.removesuffix("_value_weighted")
        hit, cap = engines.evaluate(test, method, hp, t_half, w, rows=elig, k=k)
        results[name] = {**engines.metrics(test, hit, cap, elig), "hp": hp, "t_half": t_half, "value_weight": w}
        per[name] = {"precision": hit[on_act].sum(1) / k, "hit_rate": hit[on_act].any(1).astype(float), "captured": cap}
        if name in (shipped, *BASELINES):
            tops[name] = _top(test, method, hp, t_half, w, elig, k)
    lift = {name: {m: engines.paired_bootstrap(per[name][m], per["popularity"][m]) for m in ("precision", "hit_rate", "captured")}
            for name in configs if name != "popularity"}
    return {"validation": {"method": cfg["method"], "p_at_k": cfg["p_at_k"], "value_weight": cfg["value_weight"],
                           "best_by_method": cfg["best_by_method"], "curve": cfg["curve"]},
            "test": results, "lift_vs_popularity": lift, "shipped": shipped,
            "tradeoff_curve": engines.tradeoff_curve(test, cfg["method"], cfg["hp"], cfg["t_half"], act, k),
            "accounts": {"eligible": len(elig), "active_new": len(act)}}, test, elig, tops


def _planted(truth, a, elig, tops):
    """recall@k of each planted pair on its target parties that the model can score (history before the cut)."""
    row = {int(r): i for i, r in enumerate(elig)}
    out = {}
    for p in truth["patterns"]:
        b = a["cidx"][p["consequent"]["category"]]
        scored = [row[a["pidx"][pid]] for pid in p["targets"] if a["pidx"].get(pid) in row]
        out[p["name"]] = {"targets": len(p["targets"]), "scored": len(scored),
                          "recall_at_k": {n: round(float(np.mean([(t[i] == b).any() for i in scored])), 4) if scored else None
                                          for n, t in tops.items()}}
    return out


def _decoys(truth, a, test, elig, tops, k):
    """How far each decoy fooled each method (truth lists antecedent first). shown_share: the consequent category
    in the top-k of exposed parties (hold the antecedent, not the consequent, not the decoy's own buyers);
    control_share: the same for parties without the antecedent; excess = shown - control, the exposure the
    spurious pair itself caused (0 = not fooled). Also the share of all top-k slots that complete a decoy."""
    out, slots = {}, {n: 0 for n in tops}
    for d in truth["decoys"]:
        ca, cb = (a["cidx"][c] for c in d["categories"])
        buyers = {d["party_id"]} if "party_id" in d else {p for ps in d["parties"].values() for p in ps}
        own = test.owned[elig]
        clean = ~own[:, cb] & ~np.isin(elig, [a["pidx"][p] for p in buyers if p in a["pidx"]])
        mask, control = own[:, ca] & clean, ~own[:, ca] & clean

        def share(m, t):
            return round(float((t[m] == cb).any(1).mean()), 4) if m.any() else None
        shown = {n: share(mask, t) for n, t in tops.items()}
        ctrl = {n: share(control, t) for n, t in tops.items()}
        out[d["name"]] = {"antecedent": d["categories"][0], "consequent": d["categories"][1], "accounts": int(mask.sum()),
                          "control_accounts": int(control.sum()), "shown_share": shown, "control_share": ctrl,
                          "excess": {n: None if shown[n] is None or ctrl[n] is None else round(shown[n] - ctrl[n], 4)
                                     for n in tops}}
        for n, t in tops.items():
            slots[n] += int((t[mask] == cb).sum())
    return out, {n: round(s / (len(elig) * k), 6) if len(elig) else 0.0 for n, s in slots.items()}


def run(con, truth_path, out_path, k=engines.K) -> dict:
    t0 = time.perf_counter()
    truth_path = Path(truth_path)
    raw = truth_path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    sealed = truth_path.with_name("truth.sha256")
    truth = json.loads(raw)
    test_start, test_end = (date.fromisoformat(x) for x in truth["test_window"])
    val_start = test_start - timedelta(days=engines.VAL_DAYS)
    a = _arrays(con)

    levels, ctx = {}, {}
    for level in LEVELS:
        levels[level], *ctx[level] = _level(a, level, val_start, test_start, test_end, k)
    shipped_level = max(LEVELS, key=lambda lv: levels[lv]["validation"]["p_at_k"])    # ties: category
    test, elig, tops = ctx[shipped_level]
    decoys, decoy_slot_share = _decoys(truth, a, test, elig, tops, k)
    gaps = truth["solution_gaps"][0]
    found = {c["project_id"] for c in engines.solution_gaps(con, truth["as_of"]) if c["facts"].get("slot") == gaps["slot"]}
    hit = found & set(gaps["projects"])
    report = {
        "provenance": "synthetic",
        "truth": {"sha256": digest, "sealed_hash_matches": sealed.exists() and sealed.read_text().split()[0] == digest,
                  "seed": truth["seed"], "as_of": truth["as_of"]},
        "protocol": {"train_end": truth["train_end"], "test_window": truth["test_window"],
                     "validation_window": [val_start.isoformat(), (test_start - timedelta(days=1)).isoformat()],
                     "k": k, "recommend": "never-bought categories only",
                     "bootstrap": {"resamples": 2000, "seed": 42, "unit": "party, paired"},
                     "selection_metric": f"precision@{k} on the validation fold", "levels": list(LEVELS)},
        "levels": levels,
        "shipped": {"level": shipped_level, "config": levels[shipped_level]["shipped"]},
        "planted_recall": _planted(truth, a, elig, tops),
        "decoys": decoys,
        "decoy_slot_share": decoy_slot_share,
        "repeat_purchases": {r["name"]: {"targets": len(r["targets"]),
                                         "note": "re-buys of an owned category: not an Engine 1 target (Engine 3 renewals)"}
                             for r in truth["repeat"]},
        "solution_gaps": {gaps["name"]: {"projects": len(gaps["projects"]), "found_by_engine2": len(hit),
                                         "recall": round(len(hit) / len(gaps["projects"]), 4) if gaps["projects"] else None}},
        "seconds": round(time.perf_counter() - t0, 1),
    }
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2))
    return report
