import hashlib
import json
import os
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

from gapsense import bom, catalog, db, ids, synth

VERIFIED = {"AOC", "Dahua", "Cricut", "Cooler Master", "Honeywell", "Lexar", "Zion", "Instax Fujifilm", "Super Micro",
            "Ruark", "Lenco", "OM Systems", "CyberPower PC", "PNY", "BRYT", "Samsung", "Colorful", "ViewSonic", "Sparsh",
            "Matrix", "Kaspersky", "EIZO", "PDRL", "Corsair"}
SAI = "P000001"  # surrogate party_id: Sai is the first party generated; its PAN is synth.SAI_PAN


BUILD = ("from gapsense import catalog, db, synth; import sys; con = db.connect(':memory:'); db.init(con); "
         "catalog.load_catalog(con); print(synth.generate(con, sys.argv[1], seed=int(sys.argv[2]), scale=0.02).truth_sha256)")


def _truth_hash(folder, seed, hash_seed):
    """In a fresh interpreter with its own PYTHONHASHSEED: set iteration order must never reach the rng."""
    env = {**os.environ, "PYTHONHASHSEED": str(hash_seed)}
    root = Path(synth.__file__).resolve().parent.parent
    return subprocess.run([sys.executable, "-c", BUILD, str(folder), str(seed)], cwd=root, env=env, check=True,
                          capture_output=True, text=True).stdout.strip()


def _truth(folder):
    return json.loads((Path(folder) / "truth.sealed.json").read_bytes())


def _bc_customers(folder):
    root = Path(folder) / "bc"
    companies = json.loads((root / "companies.json").read_text())["value"]
    return [c for comp in companies for c in json.loads((root / comp["id"] / "customers.json").read_text())["value"]]


def test_same_seed_same_sealed_truth(tmp_path):
    a, b = _truth_hash(tmp_path / "a", 42, 1), _truth_hash(tmp_path / "b", 42, 2)
    assert a == b != _truth_hash(tmp_path / "c", 7, 1)
    raw = (tmp_path / "a" / "truth.sealed.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == a == (tmp_path / "a" / "truth.sha256").read_text().split()[0]


def test_sai_three_division_records_collapse_and_the_typo_waits_for_the_steward(synthetic_world):
    con, world, _ = synthetic_world
    party = con.execute("SELECT * FROM party WHERE party_id = ?", (SAI,)).fetchone()
    assert (party["legal_name"], party["city"], party["owner_user"], party["segment"], party["opted_in"], party["kind"]) == \
        ("Sai Secure Systems Pvt Ltd", "Mumbai", "s.rao", "long_tail", 1, "partner")
    rows = {r["division"]: r for r in con.execute("SELECT * FROM source_account WHERE raw_name LIKE '%sai secure sys%'")}
    assert {d: r["raw_name"] for d, r in rows.items()} == {
        "market_entry": "Sai Secure Systems Pvt. Ltd.", "brand": "M/s Sai Secure Systems", "enterprise": "SAI SECURE SYS PVT LTD"}

    me, brand, ent = rows["market_entry"], rows["brand"], rows["enterprise"]
    assert ids.valid_gstin(me["raw_gstin"]) and (me["party_id"], me["match_method"]) == (SAI, "gstin")
    assert (ent["raw_gstin"], ent["raw_pan"], ent["party_id"], ent["match_method"]) == (None, synth.SAI_PAN, SAI, "pan")

    typo = brand["raw_gstin"]
    assert brand["party_id"] is None and brand["raw_pan"] is None and not ids.valid_gstin(typo)
    assert sum(a != b for a, b in zip(typo, me["raw_gstin"], strict=True)) == 1
    assert ids.gstin_check_char(typo[:14]) != typo[14]                       # caught by the check character
    registered = {r[0] for r in con.execute("SELECT gstin FROM registration")}
    assert set(ids.suggest_gstin_fix(typo)) & registered == {me["raw_gstin"]}  # the one right fix
    queued = con.execute("SELECT candidate_party_id, status FROM steward_queue WHERE src_id = ?", (brand["src_id"],)).fetchall()
    assert (SAI, "open") in [tuple(q) for q in queued]


def test_andheri_project_owns_six_of_nine_and_the_story_guardrails_pass(synthetic_world):
    con, world, _ = synthetic_world
    p = con.execute("SELECT * FROM project WHERE project_id = ?", (world.fixtures["andheri"],)).fetchone()
    assert (p["partner_id"], p["end_customer"], p["site_type"], p["floors"], p["cameras"], p["retention_days"],
            p["is_government"], p["status"]) == (SAI, "Andheri office", "office", 3, 40, 30, 0, "won")
    assert p["install_date"].startswith("2026-10")
    cov = bom.solution_coverage(con, p["project_id"])
    assert cov["x_of_n"] == "6 of 9" and set(cov["missing"]) == {"cabling", "amc", "monitoring"}

    assert con.execute("SELECT 1 FROM partner_authorisation WHERE party_id = ? AND brand = 'Honeywell'", (SAI,)).fetchone()
    stock = dict(con.execute("SELECT sku, on_hand FROM inventory WHERE sku LIKE 'HON-%'").fetchall())
    assert all(stock[s["sku"]] > 0 for s in catalog.SKUS if s["brand"] == "Honeywell" and s["category"] == "cabling")
    credit = con.execute("SELECT * FROM credit WHERE party_id = ?", (SAI,)).fetchone()
    assert credit["overdue_days"] == 0 and credit["utilised"] < credit["limit_amt"] and not credit["kill_switch"]

    shree = con.execute("SELECT p.*, c.overdue_days FROM party p JOIN credit c USING (party_id) WHERE legal_name = ?",
                        (synth.SHREE_NAME,)).fetchone()
    assert (shree["city"], shree["owner_user"], shree["kind"]) == ("Mumbai", "s.rao", "partner") and shree["overdue_days"] > 30

    as_of = date.fromisoformat(world.as_of)
    lic = con.execute("SELECT * FROM subscription WHERE party_id = ? AND kind = 'licence' AND expiry_date > ? "
                      "AND expiry_date <= ?", (SAI, world.as_of, (as_of + timedelta(days=30)).isoformat())).fetchall()
    assert len(lic) == 1 and lic[0]["sku"].startswith("KAS-") and lic[0]["reseller_id"] == SAI


def test_gstins_are_valid_except_the_planted_typos(synthetic_world):
    con, _, folder = synthetic_world
    assert all(ids.valid_gstin(g) for (g,) in con.execute("SELECT gstin FROM registration"))
    bad = {c["gstRegistrationNo"] for c in _bc_customers(folder)
           if c["gstRegistrationNo"] and not ids.valid_gstin(c["gstRegistrationNo"])}
    assert bad == {t["raw_gstin"] for t in _truth(folder)["identity"]["gstin_typos"]}
    assert all(ids.valid_pan(p) and p[3] == c and proprietor == (c == "P")
               for p, c, proprietor in con.execute("SELECT DISTINCT substr(r.gstin, 3, 10), constitution, is_proprietor "
                                                   "FROM party JOIN registration r USING (party_id)"))


def test_only_verified_brands_reach_the_world(synthetic_world):
    con, _, _ = synthetic_world
    used = {r[0] for r in con.execute(
        "SELECT p.brand FROM product p WHERE p.sku IN (SELECT sku FROM transaction_line UNION SELECT sku FROM installed_base "
        "UNION SELECT sku FROM subscription) UNION SELECT brand FROM partner_authorisation UNION SELECT brand FROM oem_scheme")}
    assert used <= VERIFIED | catalog.UNRESTRICTED_BRANDS


def test_planted_pairs_are_temporal(synthetic_world):
    """Every target bought A by the train end, no B category by then, and first B inside the test window."""
    con, _, folder = synthetic_world
    truth = _truth(folder)
    owner = truth["identity"]["src_party"]                     # oracle: unaffected by resolution gaps
    first = {}
    for src, sku, d in con.execute("SELECT src_id, sku, inv_date FROM transaction_line ORDER BY inv_date"):
        first.setdefault((owner[src], catalog.BY_SKU[sku]["category"]), d)
    start, end = truth["test_window"]
    for p in truth["patterns"]:
        assert p["targets"]
        for pid in p["targets"]:
            assert first[(pid, p["antecedent"]["category"])] <= truth["train_end"]
            assert start <= first[(pid, p["consequent"]["category"])] <= end
    assert truth["solution_gaps"][0]["projects"] and truth["repeat"][0]["targets"]
    assert {d["name"] for d in truth["decoys"]} == {"whale_pair", "march_only_pair", "region_only_pair"}


def test_truth_is_read_only_by_synth_and_the_evaluator():
    src = Path(synth.__file__).parent
    readers = {f.name for f in src.glob("*.py") if "truth.sealed" in f.read_text() or "truth.sha256" in f.read_text()}
    assert readers <= {"synth.py", "evaluate.py", "api.py"}
    api = (src / "api.py").read_text()                          # the Evidence screen shows the hash, never the content
    assert "sha256(truth.read_bytes())" in api and "loads(truth" not in api and "truth.read_text" not in api
    importers = {f.name for f in src.glob("*.py") for line in f.read_text().splitlines()
                 if line.startswith(("from ", "import ")) and "evaluate" in line}
    assert not importers                                        # no engine reaches the truth through the evaluator


def test_no_party_id_is_a_pan(synthetic_world):
    """A proprietor's PAN is personal data (DPDP): keys, card payloads and URLs carry an opaque id instead."""
    con, world, _ = synthetic_world
    keys = [r[0] for r in con.execute("SELECT party_id FROM party")]
    assert keys and not any(ids.valid_pan(k) for k in keys) and world.fixtures["sai"] == SAI
    assert con.execute("SELECT COUNT(*) FROM registration WHERE substr(gstin, 3, 10) = ?", (synth.SAI_PAN,)).fetchone()[0]


def test_no_non_certified_camera_sold_after_the_stqc_ban(synthetic_world):
    con, _, _ = synthetic_world
    late = con.execute("SELECT COUNT(*) FROM transaction_line t JOIN product p USING (sku) WHERE p.category = 'ip_camera' "
                       "AND p.stqc = 0 AND t.inv_date >= ?", (synth.STQC_FROM.isoformat(),)).fetchone()[0]
    andheri = con.execute("SELECT MIN(p.stqc) FROM installed_base i JOIN product p USING (sku) "
                          "WHERE i.project_id = ? AND p.category = 'ip_camera'", (synth.ANDHERI,)).fetchone()[0]
    assert late == 0 and andheri == 1


def test_uncertified_cameras_are_only_installed_on_legacy_government_sites(synthetic_world):
    con, _, _ = synthetic_world
    rows = con.execute("SELECT p.is_government, i.install_date FROM installed_base i JOIN product pr ON pr.sku = i.sku "
                       "JOIN project p ON p.project_id = i.project_id WHERE pr.component = 'ip_camera' AND pr.stqc = 0").fetchall()
    assert all(gov and day < synth.STQC_FROM.isoformat() for gov, day in rows)


def test_credit_limits_cover_open_receivables_except_the_planted_few(synthetic_world):
    con, _, _ = synthetic_world
    n, over = con.execute("SELECT COUNT(*), SUM(utilised > limit_amt) FROM credit").fetchone()
    assert over / n < 0.05
