import json

from gapsense import evaluate


def test_blind_test_scores_against_the_sealed_truth(synthetic_world, tmp_path):
    con, world, folder = synthetic_world
    out = tmp_path / "eval_synthetic.json"
    r = evaluate.run(con, folder / "truth.sealed.json", out)
    assert json.loads(out.read_text()) == json.loads(json.dumps(r))
    assert r["provenance"] == "synthetic"
    assert r["truth"]["sha256"] == world.truth_sha256 and r["truth"]["sealed_hash_matches"]
    assert r["protocol"]["train_end"] < r["protocol"]["test_window"][0]
    assert r["protocol"]["validation_window"][1] < r["protocol"]["test_window"][0]

    for level in evaluate.LEVELS:
        lv = r["levels"][level]
        assert {"popularity", "segment_popularity", "itemknn", "ease", lv["shipped"]} <= set(lv["test"])
        ci = lv["lift_vs_popularity"][lv["shipped"]]["precision"]
        assert ci["ci_low"] <= ci["lift"] <= ci["ci_high"]
        assert lv["tradeoff_curve"][-1]["w"] is None                 # the pure cash re-rank point
    shipped = r["shipped"]["config"]
    assert r["planted_recall"].keys() == {"camera_to_honeywell_cabling", "camera_to_recorder", "workstation_to_kaspersky",
                                          "workstation_to_flash"}
    for p in r["planted_recall"].values():
        assert p["scored"] > 0 and all(0 <= v <= 1 for v in p["recall_at_k"].values())
    assert r["decoys"].keys() == {"whale_pair", "march_only_pair", "region_only_pair"}
    for d in r["decoys"].values():  # excess is exposure over the control group, so best-sellers cannot be "fooled"
        assert d["excess"].keys() == d["shown_share"].keys() == d["control_share"].keys()
        pop = d["excess"]["popularity"]
        # Popularity cannot be fooled by a decoy, but on the 5% test world a pair has a few dozen accounts, so the
        # share difference is noise. Hold it to 0.2 only where both groups are large (the full world: |excess| < 0.08).
        big_enough = d["accounts"] >= 100 and d["control_accounts"] >= 100
        assert pop is None or abs(pop) < (0.2 if big_enough else 1)
    assert 0 <= r["decoy_slot_share"][shipped] <= 1
    gap = r["solution_gaps"]["camera_projects_40plus_no_amc"]
    assert gap["projects"] > 0 and gap["found_by_engine2"] <= gap["projects"]


def test_a_changed_truth_no_longer_matches_its_seal(synthetic_world, tmp_path):
    con, _, folder = synthetic_world
    tampered = tmp_path / "truth.sealed.json"
    tampered.write_bytes((folder / "truth.sealed.json").read_bytes().replace(b'"seed":42', b'"seed":43'))
    (tmp_path / "truth.sha256").write_text((folder / "truth.sha256").read_text())
    assert not evaluate.run(con, tampered, tmp_path / "out.json")["truth"]["sealed_hash_matches"]
