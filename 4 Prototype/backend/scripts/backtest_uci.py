"""UCI Online Retail II backtest (crosssell_algorithms_and_eval.md Q3-Q4), same recommender core as Engine 1.

    python -m scripts.backtest_uci path/to/online_retail_II.xlsx [--out data/eval_uci.json]

Protocol: row-local cleaning ledger; global temporal split; methods tuned only on the validation fold
(train < 2011-06-01, targets Jun-Aug 2011), refit on everything before 2011-09-01 and scored once on
2011-09-01..2011-12-09; 10 never-bought items per customer; HitRate/Precision/Recall@10 and captured
revenue; paired customer-level bootstrap (2,000 resamples, seed 42) for lift over popularity.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from gapsense import engines

T_VAL, T_TEST, LAST_DAY = "2011-06-01", "2011-09-01", "2011-12-09"
NON_PRODUCT = re.compile(r"^(POST|DOT|M|C2|D|S|B|CRUK|PADS|BANK CHARGES|AMAZONFEE|ADJUST\d*|TEST\d+|gift_.*|SP1002|"
                         r"15056BL|79323LP|79323GR)$", re.IGNORECASE)
RENAME = {"InvoiceNo": "Invoice", "UnitPrice": "Price", "CustomerID": "Customer ID"}   # UCI page names -> workbook headers
DEFAULT_OUT = Path(__file__).resolve().parent.parent / "data" / "eval_uci.json"


def load(path) -> pd.DataFrame:
    """Both workbook sheets concatenated, or a CSV export."""
    path = Path(path)
    if path.suffix.lower() in (".xlsx", ".xls"):
        df = pd.concat(pd.read_excel(path, sheet_name=None, dtype={"Invoice": str, "StockCode": str}).values(),
                       ignore_index=True)
    else:
        df = pd.read_csv(path, dtype={"Invoice": str, "StockCode": str}, encoding_errors="replace")
    return df.rename(columns=RENAME)


def clean(df: pd.DataFrame):
    """Five row-local steps (Shao 2026 ledger order); returns (clean frame, ledger)."""
    ledger = []

    def step(name, keep):
        nonlocal df
        before = len(df)
        df = df[keep]
        ledger.append({"step": name, "rows_in": before, "rows_out": len(df), "removed": before - len(df)})

    ledger.append({"step": "raw", "rows_in": len(df), "rows_out": len(df), "removed": 0})
    step("cancelled or adjustment invoice (C/A)", ~df["Invoice"].astype(str).str.upper().str.startswith(("C", "A")))
    step("missing Customer ID", df["Customer ID"].notna())
    step("quantity <= 0 or price <= 0", (df["Quantity"] > 0) & (df["Price"] > 0))
    step("non-product StockCode", ~df["StockCode"].astype(str).str.strip().str.match(NON_PRODUCT))
    step("exact duplicates", ~df.duplicated())
    return df, ledger


def folds(df: pd.DataFrame):
    """Validation and test folds over the same customer/item index."""
    cust = df["Customer ID"].astype(float).astype(int).astype(str)
    acc, customers = pd.factorize(cust)
    item, items = pd.factorize(df["StockCode"].astype(str).str.strip())
    country = df.groupby(acc)["Country"].first()
    seg, _ = pd.factorize(country.reindex(range(len(customers))).fillna("unknown"))
    day = pd.to_datetime(df["InvoiceDate"]).to_numpy().astype("datetime64[D]").astype(np.int64)
    rev = (df["Quantity"] * df["Price"]).to_numpy(float)
    d = lambda iso: np.datetime64(iso, "D").astype(np.int64)
    args = (acc, item, day, rev)
    val = engines.make_fold(*args, d(T_VAL), d(T_TEST), len(customers), len(items), seg)
    test = engines.make_fold(*args, d(T_TEST), d(LAST_DAY) + 1, len(customers), len(items), seg)
    return val, test, len(customers), len(items)


def run(path, out=DEFAULT_OUT, k=engines.K) -> dict:
    t0 = time.perf_counter()
    df, ledger = clean(load(path))
    val, test, n_cust, n_items = folds(df)
    cfg = engines.tune_fold(val, k)
    configs = {m: (b["hp"], b["t_half"], 0.0) for m, b in cfg["best_by_method"].items()}
    configs["ease_value_weighted"] = (*configs["ease"][:2], cfg["value_weight"])
    act, elig = test.active, test.eligible
    results, per = {}, {}
    for name, (hp, t_half, w) in configs.items():
        hit, cap = engines.evaluate(test, name.removesuffix("_value_weighted"), hp, t_half, w, rows=elig, k=k)
        results[name] = {**engines.metrics(test, hit, cap, elig), "hp": hp, "t_half": t_half, "value_weight": w}
        on_act = np.isin(elig, act)
        per[name] = {"precision": hit[on_act].sum(1) / k, "hit_rate": hit[on_act].any(1).astype(float), "captured": cap}
    lift = {name: {metric: engines.paired_bootstrap(per[name][metric], per["popularity"][metric])
                   for metric in ("precision", "hit_rate", "captured")}
            for name in configs if name != "popularity"}
    shipped = cfg["method"]
    targets = test.targets.sum()
    report = {
        "provenance": "real",
        "dataset": {"name": "UCI Online Retail II", "licence": "CC BY 4.0", "doi": "10.24432/C5CG6D", "source": Path(path).name,
                    "ledger": ledger, "rows_clean": len(df), "customers": n_cust, "items": n_items,
                    "test_accounts_eligible": len(elig), "test_accounts_active_new": len(act),
                    "cold_target_share": float(test.targets[:, ~test.candidate].sum() / targets) if targets else 0.0},
        "protocol": {"train_before": T_TEST, "test_window": [T_TEST, LAST_DAY], "validation_train_before": T_VAL,
                     "validation_window": [T_VAL, "2011-08-31"], "k": k, "recommend": "never-bought items only",
                     "bootstrap": {"resamples": 2000, "seed": 42, "unit": "customer, paired"},
                     "selection_metric": f"precision@{k} on the validation fold"},
        "validation": {"shipped": shipped, "value_weight": cfg["value_weight"], "best_by_method": cfg["best_by_method"],
                       "curve": cfg["curve"], "leaderboard": cfg["leaderboard"]},
        "test": results,
        "lift_vs_popularity": lift,
        "tradeoff_curve": engines.tradeoff_curve(test, shipped, cfg["hp"], cfg["t_half"], act, k),
        "shipped": shipped,
        "seconds": round(time.perf_counter() - t0, 1),
    }
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2))
    return report


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("path", help="online_retail_II.xlsx (both sheets) or a CSV export")
    ap.add_argument("--out", default=DEFAULT_OUT)
    a = ap.parse_args(argv)
    r = run(a.path, a.out)
    best = r["test"][r["shipped"]]
    print(f"shipped {r['shipped']}: P@10 {best['precision']:.4f}, HitRate@10 {best['hit_rate']:.4f} "
          f"vs popularity P@10 {r['test']['popularity']['precision']:.4f} -> {a.out}")


if __name__ == "__main__":
    sys.exit(main())
