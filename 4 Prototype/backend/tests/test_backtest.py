"""The UCI script on fabricated frames (the real dataset is not downloaded in tests)."""
import json

import numpy as np
import pandas as pd

from scripts import backtest_uci as bt


def row(inv, code, qty, when, price, cust, country="United Kingdom"):
    return {"Invoice": inv, "StockCode": code, "Description": code, "Quantity": qty, "InvoiceDate": when, "Price": price,
            "Customer ID": cust, "Country": country}


def test_cleaning_ledger_drops_each_rule_in_order():
    ok = row("536365", "85123A", 6, "2010-12-01 08:26", 2.55, 17850.0)
    df = pd.DataFrame([ok, ok,                                              # exact duplicate
                       row("C536379", "85123A", -1, "2010-12-01 09:41", 2.55, 17850.0),
                       row("A563185", "B", 1, "2011-08-12 14:50", 11062.06, None),
                       row("536366", "22633", 6, "2010-12-01 08:28", 1.85, None),
                       row("536367", "84879", 0, "2010-12-01 08:34", 1.69, 13047.0),
                       row("536368", "22960", 6, "2010-12-01 08:34", 0.0, 13047.0),
                       row("536369", "POST", 1, "2010-12-01 08:35", 18.0, 13047.0),
                       row("536370", "21730", 6, "2010-12-01 08:45", 4.25, 13047.0)])
    clean, ledger = bt.clean(df)
    assert [s["removed"] for s in ledger] == [0, 2, 1, 2, 1, 1]
    assert len(clean) == 2 and ledger[-1]["rows_out"] == 2


def fabricated(seed=42):
    """250 wholesalers, 40 items, Dec 2009 - Dec 2011, planted pairs (2i -> 2i+1) and Zipf background."""
    rng = np.random.default_rng(seed)
    start, days = np.datetime64("2009-12-01"), 738
    w = 1 / np.arange(1, 41)
    rows, inv = [], 500000
    for c in range(250):
        cust, country = 12000.0 + c, ("United Kingdom", "France", "Germany")[c % 3]
        for _ in range(rng.integers(3, 8)):
            inv += 1
            when = start + np.timedelta64(int(rng.integers(0, days)), "D")
            items = set(rng.choice(40, rng.integers(1, 4), replace=False, p=w / w.sum()).tolist())
            a = 2 * int(rng.integers(0, 20))
            items.add(a)
            for j in items:
                rows.append(row(str(inv), f"{20000 + j}", int(rng.integers(1, 24)), str(when), round(1 + j * 0.37, 2), cust, country))
            if rng.random() < 0.6:
                inv += 1
                rows.append(row(str(inv), f"{20000 + a + 1}", int(rng.integers(1, 24)),
                                str(min(when + np.timedelta64(int(rng.integers(1, 120)), "D"), start + np.timedelta64(days, "D"))), round(1 + (a + 1) * 0.37, 2), cust, country))
    return pd.DataFrame(rows)


def test_run_writes_the_full_evaluation(tmp_path):
    src, out = tmp_path / "retail.csv", tmp_path / "eval_uci.json"
    fabricated().rename(columns={"Invoice": "InvoiceNo", "Price": "UnitPrice", "Customer ID": "CustomerID"}).to_csv(src, index=False)
    r = bt.run(src, out)
    assert json.loads(out.read_text())["shipped"] == r["shipped"]
    assert set(r["test"]) == {"popularity", "segment_popularity", "itemknn", "ease", "ease_value_weighted"}
    shipped = r["test"][r["shipped"]]
    assert r["shipped"] in ("itemknn", "ease") and shipped["precision"] > r["test"]["popularity"]["precision"]
    for m in ("hit_rate", "precision", "recall", "hit_rate_all", "captured_value", "captured_share"):
        assert m in shipped
    boot = r["lift_vs_popularity"][r["shipped"]]["precision"]
    assert boot["resamples"] == 2000 and boot["seed"] == 42 and boot["ci_low"] <= boot["lift"] <= boot["ci_high"]
    curve = r["tradeoff_curve"]
    assert [pt["w"] for pt in curve] == [0.0, 0.1, 0.25, 0.5, 0.75, 1.0, None] and curve[-1]["label"] == "pure cash re-rank"
    assert r["validation"]["value_weight"] in (0.0, 0.1, 0.25, 0.5, 0.75, 1.0)
    assert r["dataset"]["ledger"][0]["step"] == "raw" and r["provenance"] == "real"
    assert r["dataset"]["test_accounts_active_new"] > 0


def test_xlsx_with_two_sheets_is_concatenated(tmp_path):
    df = fabricated().head(400)
    path = tmp_path / "online_retail_II.xlsx"
    with pd.ExcelWriter(path) as xw:
        df.iloc[:200].to_excel(xw, sheet_name="Year 2009-2010", index=False)
        df.iloc[200:].to_excel(xw, sheet_name="Year 2010-2011", index=False)
    loaded = bt.load(path)
    assert len(loaded) == 400 and pd.api.types.is_string_dtype(loaded["Invoice"])
