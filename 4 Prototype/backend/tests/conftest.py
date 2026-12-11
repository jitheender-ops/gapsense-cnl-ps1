"""Shared in-memory worlds for the engine, rank and routing tests.

a0_world: the deck's A0 story on the real catalogue. Sai Secure Systems (Mumbai) owns 6 of 9
surveillance slots on a registered 40-camera Andheri office; an overdue partner sits beside it;
background partners carry a planted cameras -> cabling pattern for Engine 1.
big_world: 3,000 parties x ~100k lines for the performance targets.
synthetic_world: a 5% synth.generate world, ingested and resolved (synth, erp and evaluate tests).
"""
import random
from datetime import date, timedelta

import pytest

from gapsense import catalog, db, erp, ids, synth

AS_OF = "2026-12-01"
SAI, OVERDUE = "AAFCS1234K", "AAFCO5678L"
A0_INSTALLED = {"MTX-CAM-D4": 40, "GEN-NVR-64C8B": 1, "GEN-HDD-8T": 6, "GEN-POE-16U": 3, "AOC-MON-24F": 1, "GEN-UPS-ON1K": 1}
BACKGROUND_SKUS = {"ip_camera": "MTX-CAM-D2", "cabling": "HON-C6U305", "display": "AOC-MON-24F", "nvr": "GEN-NVR-16C2B",
                   "storage_hdd": "GEN-HDD-4T", "ups": "GEN-UPS-LI600", "poe_switch": "GEN-POE-8U"}


def _day(offset):
    return (date.fromisoformat(AS_OF) + timedelta(days=offset)).isoformat()


def base_world():
    con = db.connect(":memory:")
    db.init(con)
    catalog.load_catalog(con)
    con.executemany("INSERT INTO inventory VALUES (?, 500, 0, 30)", [(s["sku"],) for s in catalog.SKUS if not s["recurring"]])
    con.executemany("INSERT INTO users (user_id, name, role, pw_hash, party_id, branch) VALUES (?,?,?,?,?,?)", [
        ("s.rao", "S Rao", "seller", "x", None, "Mumbai"), ("a.khan", "A Khan", "seller", "x", None, "Bengaluru"),
        ("sl.surveillance", "Surveillance Lead", "solution_lead", "x", None, None),
        ("head", "Sales Head", "sales_head", "x", None, "Mumbai")])
    return con


def add_party(con, pid, name, segment="long_tail", kind="partner", owner="s.rao", state="27", brands=("*",)):
    con.execute("INSERT INTO party VALUES (?,?,?,?,?,?,?,?,?,?)",
                (pid, name, pid[3], int(pid[3] == "P"), kind, segment, "Mumbai", owner, "Mumbai", 1))
    con.execute("INSERT INTO registration VALUES (?,?,?)", (f"{state}{pid}1Z5", pid, state))
    con.execute("INSERT INTO source_account (src_id, division, raw_name, party_id) VALUES (?,?,?,?)",
                (f"SRC-{pid}", "market_entry", name, pid))
    for b in brands:
        con.executemany("INSERT INTO partner_authorisation VALUES (?,?,?)",
                        [(pid, brand, state) for brand in ({s["brand"] for s in catalog.SKUS} if b == "*" else {b})])


def add_line(con, pid, sku, inv_date, qty=1, project=None, credit_days=30, paid_after=30):
    s = catalog.BY_SKU[sku]
    seg = con.execute("SELECT segment FROM party WHERE party_id = ?", (pid,)).fetchone()
    value = catalog.partner_price(s, seg[0] if seg else "long_tail") * qty      # billed at the partner price
    margin = value - qty * s["list_price"] * (1 - s["gm_pct"] / 100)            # the ledger's definition
    paid = (date.fromisoformat(inv_date) + timedelta(days=paid_after)).isoformat()
    con.execute("INSERT INTO transaction_line (src_id, party_id, project_id, division, sku, inv_date, qty, value, "
                "gross_margin, credit_days, paid_date) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (f"SRC-{pid}", pid, project, "market_entry", sku, inv_date, qty, value, margin,
                 credit_days, paid if paid < AS_OF else None))


def add_project(con, pid, partner, end_customer, cameras, installed, gov=0, status="registered", floors=3, install_offset=-20,
                warranty_days=365, end_customer_id=None):
    con.execute("INSERT INTO project VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (pid, partner, end_customer, end_customer_id, f"{end_customer}, {cameras} cameras", "office",
                 "surveillance", cameras, floors, 30, gov, _day(install_offset), _day(-10), _day(80), status, 500_000))
    for sku, qty in installed.items():
        con.execute("INSERT INTO installed_base (project_id, sku, qty, install_date, warranty_end) VALUES (?,?,?,?,?)",
                    (pid, sku, qty, _day(install_offset), _day(install_offset + warranty_days)))
        add_line(con, partner, sku, _day(install_offset), qty, project=pid)


@pytest.fixture
def a0():
    con = base_world()
    add_party(con, SAI, "Sai Secure Systems", segment="key",
              brands=("Honeywell", "Matrix", "Sparsh", "AOC", catalog.GENERIC))
    add_party(con, OVERDUE, "Om Vision Traders", segment="key", brands=("Honeywell", "Matrix", "AOC"))
    con.execute("INSERT INTO credit VALUES (?, 2000000, 200000, 0, 0)", (SAI,))
    con.execute("INSERT INTO credit VALUES (?, 1500000, 400000, 45, 0)", (OVERDUE,))
    add_project(con, "P-ANDHERI", SAI, "Andheri office", 40, A0_INSTALLED)
    add_project(con, "P-OVERDUE", OVERDUE, "Powai clinic", 16, {"MTX-CAM-D4": 16, "GEN-NVR-32C4B": 1})
    rng = random.Random(42)
    for i in range(60):
        pid = f"AAFC{chr(65 + i // 26)}{i:04d}{chr(65 + i % 26)}"
        add_party(con, pid, f"Background Partner {i}")
        cats = rng.sample(sorted(BACKGROUND_SKUS), rng.randint(2, 4))
        if "ip_camera" in cats and "cabling" not in cats and rng.random() < 0.8:
            cats.append("cabling")                       # planted: camera buyers also buy cabling
        for cat in cats:
            for _ in range(rng.randint(1, 3)):
                add_line(con, pid, BACKGROUND_SKUS[cat], _day(-rng.randint(1, 400)), rng.randint(1, 8))
    con.commit()
    return con


@pytest.fixture(scope="session")
def big():
    """3,000 parties, every catalogue SKU, 100,000 lines over two years."""
    con = base_world()
    rng = random.Random(42)
    skus = [s["sku"] for s in catalog.SKUS]
    cats = sorted({s["category"] for s in catalog.SKUS})
    by_cat = {c: [s["sku"] for s in catalog.SKUS if s["category"] == c] for c in cats}
    parties = [f"AAFC{chr(65 + (i // 676) % 26)}{i:04d}{chr(65 + i % 26)}" for i in range(3000)]
    for i, pid in enumerate(parties):
        con.execute("INSERT INTO party VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (pid, f"P{i}", "C", 0, "partner", ("long_tail", "mid", "key")[i % 3], "Mumbai", "s.rao", "Mumbai", 0))
        con.execute("INSERT INTO registration VALUES (?,?,?)", (f"27{pid}1Z5", pid, "27"))
        con.execute("INSERT INTO source_account (src_id, division, raw_name, party_id) VALUES (?,?,?,?)",
                    (f"SRC-{pid}", "brand", f"P{i}", pid))
    rows = []
    base = date.fromisoformat(AS_OF)
    for n in range(100_000):
        pid = parties[int(rng.paretovariate(1.2)) % 3000]
        cat = cats[min(int(rng.expovariate(0.15)), len(cats) - 1)]
        sku = rng.choice(by_cat[cat])
        s = catalog.BY_SKU[sku]
        d = (base - timedelta(days=rng.randint(1, 730))).isoformat()
        rows.append((f"SRC-{pid}", pid, "brand", sku, d, 1, s["list_price"], s["list_price"] * s["gm_pct"] / 100, 30, d))
    con.executemany("INSERT INTO transaction_line (src_id, party_id, division, sku, inv_date, qty, value, gross_margin, "
                    "credit_days, paid_date) VALUES (?,?,?,?,?,?,?,?,?,?)", rows)
    con.executemany("INSERT INTO partner_authorisation VALUES (?,?,?)",
                    [(p, b, "*") for p in parties[:1500] for b in {catalog.BY_SKU[s]["brand"] for s in skus}])
    con.commit()
    return con


@pytest.fixture(scope="session")
def synthetic_world(tmp_path_factory):
    """A 5% synthetic world, built and resolved the way scripts.build_world builds the real one."""
    folder = tmp_path_factory.mktemp("world")
    con = db.connect(":memory:")
    db.init(con)
    catalog.load_catalog(con)
    world = synth.generate(con, folder, scale=0.05)
    erp.ingest_bc(con, folder / "bc")
    ids.resolve(con)
    erp.propagate_party_ids(con)
    return con, world, folder
