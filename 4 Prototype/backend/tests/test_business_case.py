import pytest

from gapsense import business_case as bc


def test_deck_scenarios_reproduce():
    got = {s["name"]: s["result_cr"] for s in bc.scenarios()}
    assert got == pytest.approx({"worst": -0.61, "conservative": -0.04, "base": 1.15, "upside": 3.02}, abs=0.006)


def test_base_breakdown_shows_annuity():
    base = next(s for s in bc.scenarios() if s["name"] == "base")
    parts = base["parts"]
    assert parts["incremental_revenue"] == 25
    assert parts["gross_margin"] == pytest.approx(25 * 0.0675)
    assert parts["funding_cost"] == pytest.approx(-25 * 55 / 365 * 0.09)  # 1.36% of revenue
    assert parts["solution_overlay"] == pytest.approx(-0.0375)
    assert parts["annuity"] == pytest.approx(0.64)  # 800 contracts x ₹40,000 x 20%
    assert base["result_cr"] == pytest.approx(sum(v for k, v in parts.items() if k != "incremental_revenue"))


def test_solution_margin_sensitivity():
    s = bc.solution_margin_sensitivity()
    assert s[0.07] == pytest.approx(0.93, abs=0.005)
    assert s[0.13] == pytest.approx(1.38, abs=0.005)  # computes to 1.376; deck shows 1.38


def test_worst_case_reproduces_the_deck_from_its_stated_assumptions():
    w = bc.worst_case()
    assert w["label"] == "scenario worst case" and w["provenance"] == "assumption"
    assert w["result_cr"] == pytest.approx(-0.6056, abs=1e-4)  # deck: -₹0.61 Cr
    assert (w["lift_pct"], w["annuity_contracts"]) == (2, 100)


def test_max_loss_if_stopped_is_a_separate_assumption():
    m = bc.max_loss_if_stopped()
    assert m["label"] != bc.worst_case()["label"] and m["provenance"] == "assumption"
    assert m["loss_cr"] == pytest.approx(0.9)


def test_sample_size_and_mde_table():
    assert bc.sample_size() == 2943
    assert [r["per_group"] for r in bc.mde_table()] == [25582, 6509, 2943]
    assert [round(r["relative_lift"], 2) for r in bc.mde_table()] == [0.05, 0.10, 0.15]
