import time

import numpy as np
import pytest
from conftest import AS_OF, SAI, _day, add_line, add_party, add_project

from gapsense import catalog, engines


# ---------------------------------------------------------------- recommender core

def test_ease_matches_the_constrained_least_squares_solution():
    rng = np.random.default_rng(42)
    X = (rng.random((60, 8)) < 0.3).astype(np.float32)
    lam = 5.0
    B = engines.ease(X, lam)
    assert np.allclose(np.diag(B), 0)
    for j in range(8):                                   # column j: ridge regression of x_j on the other items
        others = [i for i in range(8) if i != j]
        Xo = X[:, others].astype(np.float64)
        b = np.linalg.solve(Xo.T @ Xo + lam * np.eye(7), Xo.T @ X[:, j])
        assert np.allclose(B[others, j], b, atol=1e-4)


def test_itemknn_keeps_k_neighbours_per_item_and_shrinks_rare_pairs():
    rng = np.random.default_rng(1)
    X = (rng.random((200, 30)) < 0.2).astype(np.float32)
    S = engines.itemknn(X, k=5, shrink=0)
    assert ((S > 0).sum(0) <= 5).all() and np.allclose(np.diag(S), 0)
    assert engines.itemknn(X, k=30, shrink=100).max() < engines.itemknn(X, k=30, shrink=0).max()


def planted_fold(seed=42):
    """400 accounts x 30 items: Zipf background plus planted pairs (2i -> 2i+1), B bought after A."""
    rng = np.random.default_rng(seed)
    acc, item, day = [], [], []
    for u in range(400):
        for j in rng.choice(30, 3, replace=False, p=(w := 1 / np.arange(1, 31)) / w.sum()):
            acc.append(u), item.append(j), day.append(rng.integers(0, 300))
        a, d = 2 * rng.integers(0, 15), rng.integers(0, 300)
        acc.append(u), item.append(a), day.append(d)
        if rng.random() < 0.6:                            # B follows A by 1-150 days: some in train, some in the window
            acc.append(u), item.append(a + 1), day.append(d + rng.integers(1, 150))
    acc, item, day = map(np.array, (acc, item, day))
    return engines.make_fold(acc, item, day, rng.uniform(100, 1000, len(acc)), 300, 390, 400, 30, rng.integers(0, 3, 400))


def test_tuning_ships_a_personalised_method_when_it_beats_popularity():
    cfg = engines.tune_fold(planted_fold())
    pop = cfg["best_by_method"]["popularity"]["p_at_k"]
    assert cfg["method"] in ("itemknn", "ease") and cfg["p_at_k"] > 1.5 * pop
    assert set(cfg["best_by_method"]) == {"popularity", "segment_popularity", "itemknn", "ease"}
    assert [pt["w"] for pt in cfg["curve"]] == [*engines.VALUE_WEIGHTS, None]
    assert cfg["curve"][-1]["label"] == "pure cash re-rank" and cfg["curve"][-1]["p_at_k"] < cfg["curve"][0]["p_at_k"]
    assert cfg["value_weight"] in engines.VALUE_WEIGHTS
    assert all(a >= b for a, b in zip(cfg["p_by_rank"], cfg["p_by_rank"][1:]))   # calibrated, non-increasing


def test_evaluation_never_recommends_owned_or_cold_items():
    fold = planted_fold()
    hit, cap = engines.evaluate(fold, "popularity")
    S = engines.group_scores(fold, "popularity", {}, None, fold.eligible)
    idx, valid = engines.top_k(S, fold.owned[fold.eligible] | ~fold.candidate)
    assert not np.take_along_axis(fold.owned[fold.eligible], idx, 1)[valid].any()
    assert hit.shape == (len(fold.eligible), 10) and (cap >= 0).all()


def test_paired_bootstrap_brackets_the_point_lift():
    rng = np.random.default_rng(0)
    base = rng.binomial(1, 0.3, 2000).astype(float)
    model = np.maximum(base, rng.binomial(1, 0.15, 2000))
    r = engines.paired_bootstrap(model, base)
    assert r["ci_low"] < r["lift"] < r["ci_high"] and r["ci_low"] > 0 and r["resamples"] == 2000
    assert r == engines.paired_bootstrap(model, base)          # seed 42: deterministic


# ---------------------------------------------------------------- Engine 1

def test_cross_sell_recommends_never_bought_categories_with_a_concrete_sku(a0):
    cands = engines.cross_sell(a0, AS_OF, k=5)
    owned = {(r[0], r[1]) for r in a0.execute(
        "SELECT t.party_id, p.category FROM transaction_line t JOIN product p ON p.sku = t.sku")}
    assert cands
    for c in cands:
        assert (c["party_id"], c["category"]) not in owned
        assert a0.execute("SELECT category FROM product WHERE sku = ?", (c["sku"],)).fetchone()[0] == c["category"]
        assert 0 < c["probability"] <= 1 and c["qty"] >= 1 and c["est_value"] > 0
        assert set(c) == {"party_id", "project_id", "engine", "category", "sku", "qty", "est_value", "probability",
                          "credit_days", "facts"}
    assert engines.model(a0, AS_OF) is engines.model(a0, AS_OF)          # cached


def test_cross_sell_explains_with_the_planted_rule(a0):
    cands = [c for c in engines.cross_sell(a0, AS_OF, k=10) if c["category"] == "cabling" and c["facts"]["why"] == "cross_sell"]
    assert cands and all(c["facts"]["peer_pct"] > 0 and c["facts"]["peer_n"] >= 3 for c in cands)


def test_sku_choice_prefers_past_brands_then_stock_then_scheme(a0):
    shelf = engines.load_shelf(a0, AS_OF)
    displays = shelf["by_category"]["display"]
    assert shelf["products"][engines.pick_sku(shelf, SAI, displays)]["brand"] == "AOC"     # Sai bought AOC
    a0.execute("UPDATE inventory SET on_hand = 0 WHERE sku LIKE 'AOC-%'")
    a0.execute("INSERT INTO oem_scheme (brand, category, rebate_pct, start_date, end_date) VALUES ('AOC', NULL, 3, ?, ?)",
               (_day(-30), _day(30)))
    shelf = engines.load_shelf(a0, AS_OF)
    assert shelf["products"][engines.pick_sku(shelf, SAI, displays)]["brand"] == "AOC"     # preference beats stock
    assert engines.rebate_pct(shelf, "AOC", "display") == 3


def test_a_partner_new_to_a_category_gets_what_peers_buy_not_the_dearest_sku(a0):
    add_party(a0, "AAACN4321A", "New to UPS")         # every UPS has the same margin: the old tie-break was the SKU code
    shelf = engines.load_shelf(a0, AS_OF)
    ups = [s for s in shelf["by_category"]["ups"] if engines.in_stock(shelf, s)]
    most_bought = max(ups, key=lambda s: shelf["buyers"][s])
    dearest = max(ups, key=lambda s: shelf["products"][s]["list_price"])
    assert shelf["buyers"][most_bought] > shelf["buyers"][dearest]
    assert engines.pick_sku(shelf, "AAACN4321A", ups) == most_bought


def test_train_meets_the_3_second_budget(big):
    t = time.perf_counter()
    m = engines.train(big, AS_OF)
    assert time.perf_counter() - t < 3.0
    assert m["S"].shape == (len(m["rows"]), len(m["cats"])) and m["cfg"]["level"] in ("category", "sku")


# ---------------------------------------------------------------- Engine 2

def test_a0_gap_lines_are_sized_by_the_bom_builder(a0):
    lines = [c for c in engines.solution_gaps(a0, AS_OF) if c["project_id"] == "P-ANDHERI"]
    slots = {c["facts"]["slot"] for c in lines}
    assert slots == {"cabling", "amc", "monitoring"}
    f = lines[0]["facts"]
    assert (f["x_of_n"], f["owned_n"], f["slots_n"], f["cameras"]) == ("6 of 9", 6, 9, 40)
    box = next(c for c in lines if c["sku"] == "HON-C6U305")
    assert box["qty"] == 6 and box["party_id"] == SAI                  # 40 x 40 m x 1.1 / 305 m
    assert all(0 < c["probability"] < 1 for c in lines)


def test_government_gap_quotes_certified_cameras_only(a0):
    add_project(a0, "P-GOV", SAI, "Ward office", 12, {"GEN-NVR-16C2B": 1}, gov=1)
    cams = [c for c in engines.solution_gaps(a0, AS_OF) if c["project_id"] == "P-GOV" and c["category"] == "ip_camera"]
    assert cams and all(a0.execute("SELECT stqc FROM product WHERE sku = ?", (c["sku"],)).fetchone()[0] for c in cams)


# ---------------------------------------------------------------- Engine 3

def _sub(con, sub_id, kind, sku, expiry_offset, reseller=SAI, party=SAI, project="P-ANDHERI", start_offset=None):
    con.execute("INSERT INTO subscription VALUES (?,?,?,?,?,?,?,?,?)",
                (sub_id, party, project, sku, kind, reseller, _day(start_offset if start_offset is not None else expiry_offset - 365),
                 _day(expiry_offset), 50_000))


def test_renewal_windows_follow_the_kind(a0):
    _sub(a0, "AMC-100", "amc", "AMC-CCTV-COMP-12", 100)                # inside T-120
    _sub(a0, "LIC-100", "licence", "AMC-UPS-BATT-12", 100, project=None)   # outside T-90
    _sub(a0, "MON-80", "monitoring", "ZIC-MON-12", 80, project="P-OVERDUE")  # inside T-90
    _sub(a0, "MON-95", "monitoring", "ZIC-MON-24", 95, project=None)       # outside T-90
    found = {c["facts"]["sub_id"]: c for c in engines.renewals(a0, AS_OF) if "sub_id" in c["facts"]}
    assert set(found) == {"AMC-100", "MON-80"}
    assert found["AMC-100"]["facts"]["window"] == "T-120" and found["MON-80"]["facts"]["window"] == "T-90"
    assert found["AMC-100"]["est_value"] == 50_000 and 0 < found["AMC-100"]["probability"] < 1


def test_reseller_of_record_first_then_cnl_desk_after_grace(a0):
    _sub(a0, "AMC-G", "amc", "AMC-CCTV-COMP-12", -10, party="AAFCO5678L", reseller=SAI)
    _sub(a0, "AMC-D", "amc", "AMC-CCTV-NONCOMP-12", -20, party="AAFCO5678L", reseller=SAI, project="P-OVERDUE")
    found = {c["facts"]["sub_id"]: c for c in engines.renewals(a0, AS_OF) if "sub_id" in c["facts"]}
    assert found["AMC-G"]["party_id"] == SAI and found["AMC-G"]["facts"]["why"] == "renewal_grace"
    assert found["AMC-D"]["party_id"] == "AAFCO5678L" and found["AMC-D"]["facts"]["channel"] == "cnl_desk"


def test_renewed_subscriptions_are_not_chased(a0):
    _sub(a0, "AMC-OLD", "amc", "AMC-CCTV-COMP-12", 30)
    _sub(a0, "AMC-NEW", "amc", "AMC-CCTV-COMP-12", 395, start_offset=30)
    assert not [c for c in engines.renewals(a0, AS_OF) if c["facts"].get("sub_id") in ("AMC-OLD", "AMC-NEW")]


def test_warranty_end_triggers_amc_only_for_young_devices(a0):
    add_project(a0, "P-YOUNG", SAI, "Thane godown", 8, {"MTX-CAM-D2": 8}, install_offset=-300, warranty_days=360)
    add_project(a0, "P-OLD", SAI, "Vashi shop", 8, {"MTX-CAM-D2": 8}, install_offset=-1400, warranty_days=1430)
    amc = {c["project_id"]: c for c in engines.renewals(a0, AS_OF) if c["facts"]["why"] == "warranty_amc"}
    assert set(amc) == {"P-YOUNG"}
    assert amc["P-YOUNG"]["facts"]["devices"] == 8 and amc["P-YOUNG"]["category"] == "amc"


@pytest.mark.parametrize("gov,cameras,expected", [(1, 10, "stqc_government"), (0, 20, "stqc_expand"), (0, 10, None)])
def test_certified_replacement_only_on_expansion_retender_or_government(a0, gov, cameras, expected):
    add_project(a0, "P-DAH", SAI, "Kurla store", cameras, {"DAH-CAM-D4": 10}, gov=gov)
    found = [c for c in engines.renewals(a0, AS_OF) if c["project_id"] == "P-DAH"]
    assert [c["facts"]["why"] for c in found] == ([expected] if expected else [])
    for c in found:
        assert c["qty"] == 10 and a0.execute("SELECT stqc FROM product WHERE sku = ?", (c["sku"],)).fetchone()[0]


def test_retender_triggers_a_certified_quote(a0):
    add_project(a0, "P-DAH", SAI, "Kurla store", 10, {"DAH-CAM-D4": 10}, end_customer_id="AAACK1111A")
    a0.execute("UPDATE project SET registered_at = ? WHERE project_id = 'P-DAH'", (_day(-400),))
    add_party(a0, "AAFCT9999Z", "Tender Rival")
    add_project(a0, "P-TENDER", "AAFCT9999Z", "Kurla store", 10, {}, end_customer_id="AAACK1111A")
    assert [c["facts"]["why"] for c in engines.renewals(a0, AS_OF) if c["project_id"] == "P-DAH"] == ["stqc_retender"]


def test_party_terms_use_observed_days_to_pay(a0):
    add_party(a0, "AAFCL4242L", "Late Payer")
    add_line(a0, "AAFCL4242L", "AOC-MON-24F", _day(-120), credit_days=30, paid_after=55)
    assert engines.party_terms(a0, AS_OF)["AAFCL4242L"] == 55


def test_bulk_licence_renewal_counts_packs_not_one(a0):
    # a reseller's licence contract worth 50,000 on a 3-device pack: the card must say how many packs
    _sub(a0, "LIC-BULK", "licence", "KAS-PRE-3D1Y", 20, project=None)
    c = next(c for c in engines.renewals(a0, AS_OF) if c["facts"].get("sub_id") == "LIC-BULK")
    seg = a0.execute("SELECT segment FROM party WHERE party_id = ?", (SAI,)).fetchone()[0]
    price = catalog.partner_price(catalog.BY_SKU["KAS-PRE-3D1Y"], seg)   # contracts are billed at the partner price
    assert c["qty"] == round(50_000 / price) > 1 and c["est_value"] == 50_000


def test_warranty_amc_quotes_the_template_amc_per_lakh_of_hardware(a0):
    add_project(a0, "P-YOUNG", SAI, "Thane godown", 30, {"MTX-CAM-D4": 30}, install_offset=-300, warranty_days=360)
    add_project(a0, "P-ENDED", SAI, "Vashi shop", 8, {"MTX-CAM-D2": 8}, install_offset=-370, warranty_days=365)
    amc = {c["project_id"]: c for c in engines.renewals(a0, AS_OF) if c["facts"]["why"].startswith("warranty_amc")}
    young = amc["P-YOUNG"]
    assert young["sku"] == "AMC-CCTV-COMP-12" and young["qty"] == 2           # 30 x ₹6,160 = ₹1.85 lakh -> 2 blocks
    ended = amc["P-ENDED"]
    assert ended["facts"]["why"] == "warranty_amc_ended" and ended["facts"]["days_over"] == 5


def test_a_registered_design_with_nothing_bought_is_not_a_gap(a0):
    add_project(a0, "P-DESIGN", SAI, "Powai tower", 40, {})
    assert not [c for c in engines.solution_gaps(a0, AS_OF) if c["project_id"] == "P-DESIGN"]


def test_the_model_refreshes_after_a_steward_relinks_lines(a0):
    before = engines.model(a0, AS_OF)
    line = a0.execute("SELECT id FROM transaction_line WHERE party_id IS NOT NULL AND party_id != ? LIMIT 1", (SAI,)).fetchone()[0]
    a0.execute("UPDATE transaction_line SET party_id = ? WHERE id = ?", (SAI, line))
    assert engines.model(a0, AS_OF) is not before
