"""Business case (deck slide 12, appendix A7) and the power calculation for the randomised test.

Every input is an A7 assumption meant to be replaced with CNL data. Result in ₹ Cr a year:

    result = R x blended GM  -  R x wc_days/365 x cof  -  overlay x solution revenue
             + contracts x annuity_value x annuity_margin  -  running cost,    R = base x lift

This reproduces the deck: conservative -0.04, base +1.15, upside +3.02, base with solution margin
7% / 13% -> +0.93 / +1.38 (the 13% case computes to 1.376, rounded to 1.38 in the deck and the app).

Worst case -0.61 (computes to -0.606): lift only 2%, all of it enterprise box sales at 2.5%, and only
100 annuity contracts (Zicom and Honeywell both lost). It is a full-year outcome, a different figure
from the "committed cost if stopped at month 6 ≈ ₹0.9 Cr" (`max_loss_if_stopped()`, name kept for the API).
"""
from math import sqrt
from statistics import NormalDist

MIX = {"channel": 0.50, "solution": 0.30, "enterprise": 0.20}   # share of incremental revenue
GM = {"channel": 0.065, "solution": 0.10, "enterprise": 0.025}    # incremental gross margin
BOX_ONLY = {"channel": 0.0, "solution": 0.0, "enterprise": 1.0}
CR = 1e7  # rupees per crore


def scenario(lift_pct, base_cr=500.0, mix=None, gm=None, wc_days=55, cof=0.09, overlay=0.005,
             annuity_contracts=0, annuity_value=40_000, annuity_margin=0.20, running_cost_cr=0.8) -> dict:
    """Annual profit after running cost, each component broken out (₹ Cr; costs negative)."""
    mix, gm = mix or MIX, gm or GM
    revenue = base_cr * lift_pct / 100
    parts = {
        "incremental_revenue": revenue,
        "gross_margin": sum(revenue * share * gm[seg] for seg, share in mix.items()),
        "funding_cost": -revenue * wc_days / 365 * cof,
        "solution_overlay": -revenue * mix["solution"] * overlay,
        "annuity": annuity_contracts * annuity_value * annuity_margin / CR,
        "running_cost": -running_cost_cr,
    }
    result = sum(v for k, v in parts.items() if k != "incremental_revenue")
    return {"lift_pct": lift_pct, "annuity_contracts": annuity_contracts, "result_cr": result, "parts": parts}


SCENARIOS = {  # name: (lift %, annuity contracts, incremental mix) per slide 12 / A7
    "worst": (2, 100, BOX_ONLY),
    "conservative": (2, 300, None),
    "base": (5, 800, None),
    "upside": (10, 1500, None),
}


def scenarios(**overrides) -> list[dict]:
    return [{"name": name, **scenario(lift, annuity_contracts=n, mix=mix, **overrides)}
            for name, (lift, n, mix) in SCENARIOS.items()]


def solution_margin_sensitivity(margins=(0.07, 0.13)) -> dict:
    """Base scenario re-run with the solution margin at each value (A7: 7-13%)."""
    lift, n, _ = SCENARIOS["base"]
    return {m: scenario(lift, annuity_contracts=n, gm={**GM, "solution": m})["result_cr"] for m in margins}


def worst_case(**overrides) -> dict:
    """Slide 12's worst case: every assumption against us for a full year."""
    lift, n, mix = SCENARIOS["worst"]
    return {"label": "scenario worst case", "provenance": "assumption",
            "result_cr": scenario(lift, annuity_contracts=n, mix=mix, **overrides)["result_cr"],
            "lift_pct": lift, "annuity_contracts": n,
            "note": "2% lift, all of it enterprise box sales at 2.5% margin, only 100 annuity contracts."}


def max_loss_if_stopped(build_lakh=(40, 60), months=6, running_cost_cr=0.8) -> dict:
    """Deck: 'committed cost if stopped at month 6 ≈ ₹0.9 Cr' = build cost (A7 ₹40-60 lakh, midpoint)
    + running cost for the months run, assuming no gain at all before stopping."""
    build_cr = sum(build_lakh) / 2 / 100
    return {"label": "committed cost if stopped at month 6", "provenance": "assumption",
            "loss_cr": build_cr + running_cost_cr * months / 12,
            "parts": {"build": build_cr, "running_cost": running_cost_cr * months / 12}}


def sample_size(p1=0.20, p2=0.23, alpha=0.05, power=0.80) -> int:
    """Accounts per arm for a two-sided two-proportion z-test (pooled variance under H0).

    Rounded to the nearest account, as the deck quotes (ceil would add 1 to the 21% and 22% rows).
    """
    z = NormalDist().inv_cdf
    pbar = (p1 + p2) / 2
    n = (z(1 - alpha / 2) * sqrt(2 * pbar * (1 - pbar))
         + z(power) * sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / (p2 - p1) ** 2
    return round(n)


def mde_table(p1=0.20, targets=(0.21, 0.22, 0.23), alpha=0.05, power=0.80) -> list[dict]:
    """Minimum-detectable-effect table: accounts per arm needed to detect p1 -> each target."""
    return [{"p1": p1, "p2": p2, "relative_lift": (p2 - p1) / p1,
             "per_group": sample_size(p1, p2, alpha, power)} for p2 in targets]
