import random
import time

import pytest

from gapsense import db, ids

KNOWN_GOOD = ["09AAAUP8175A1ZG", "27AAPFU0939F1ZV"]


def gst(state, pan, n="1"):
    first14 = f"{state}{pan}{n}Z"
    return first14 + ids.gstin_check_char(first14)


# ---------------------------------------------------------------- validators

@pytest.mark.parametrize("g", KNOWN_GOOD)
def test_known_good_gstins(g):
    assert ids.gstin_check_char(g[:14]) == g[14]
    assert ids.valid_gstin(g)
    assert ids.valid_gstin(g.lower()[:2] + " " + g.lower()[2:])  # spaces/case are cleaned


@pytest.mark.parametrize("g", KNOWN_GOOD)
def test_every_single_char_typo_rejected(g):
    for i in range(15):
        for c in ids.ALPHABET:
            if c != g[i]:
                assert not ids.valid_gstin(g[:i] + c + g[i + 1:]), (i, c)
    for i in range(14):
        if g[i] != g[i + 1]:
            assert not ids.valid_gstin(g[:i] + g[i + 1] + g[i] + g[i + 2:])


def test_gstin_parts_and_states():
    assert ids.pan_from_gstin("27AAPFU0939F1ZV") == "AAPFU0939F"
    assert ids.state_of("27AAPFU0939F1ZV") == "Maharashtra"
    for code in ("38", "97", "99"):
        assert ids.valid_gstin(gst(code, "AAACS1234F"))
    for code in ("25", "28", "00", "40"):
        assert not ids.valid_gstin(gst(code, "AAACS1234F"))
    assert not ids.valid_gstin(gst("27", "MUMA12345B"))  # TAN-based TDS registration: not a party key
    assert not ids.valid_gstin(gst("27", "AAACS1234F", "0"))  # 13th char 0 is not a count


def test_suggest_gstin_fix():
    good = "27AAPFU0939F1ZV"
    assert good in ids.suggest_gstin_fix("27AAPFU0939F1ZX")   # wrong check char
    assert good in ids.suggest_gstin_fix("27AAPFU0399F1ZV")   # adjacent swap
    assert good in ids.suggest_gstin_fix("27AAPFU0939F1ZV"[:7] + "8" + good[8:])
    assert all(ids.valid_gstin(c) for c in ids.suggest_gstin_fix("27AAPFU0939F1ZX"))
    assert ids.suggest_gstin_fix("27AAPFU") == []


@pytest.mark.parametrize("pan,ok", [
    ("AAACS1234F", True), ("aaacs1234f", True), ("ABCPK1234Z", True), ("AAAGH0001A", True),
    ("AAAXS1234F", False),  # X is not a holder type
    ("AAACS12345", False), ("AAAC1234FF", False), ("AAACS1234", False), ("", False), (None, False),
])
def test_pan_regex(pan, ok):
    assert ids.valid_pan(pan) is ok


def test_pan_constitution_and_natural_person():
    assert ids.pan_constitution("AAACS1234F") == "company"
    assert ids.pan_constitution("AAPFU0939F") == "firm"
    assert ids.is_natural_person("ABCPK1234Z") and ids.is_natural_person("ABCHK1234Z")
    assert not ids.is_natural_person("AAACS1234F") and not ids.is_natural_person("AAPFU0939F")


@pytest.mark.parametrize("raw,core", [
    ("M/s. ABC Infotech Pvt. Ltd. - Pune Branch", "ABC INFOTECH"),
    ("ABC INFO TECH PRIVATE LIMITED (BANGALORE)", "ABC INFOTECH"),
    ("abc infotech (p) ltd", "ABC INFOTECH"),
    ("Messrs Kumar & Sons", "KUMAR AND SONS"),
    ("Kumar and Co.", "KUMAR"),
    ("XYZ Infra L.L.P.", "XYZ INFRA"),
    ("XYZ Infra OPC Private Limited", "XYZ INFRA"),
    ("Sri Lakshmi Enterprises", "SHRI LAXMI ENTP"),
    ("Shree Laxmi Enterprise", "SHRI LAXMI ENTP"),
    ("Global Systems Corporation Ltd, Mumbai Unit", "GLOBAL SYS"),
    ("Pune Traders", "PUNE TRADERS"),  # a leading city is part of the name
])
def test_normalise_name(raw, core):
    assert ids.normalise_name(raw) == core


# ---------------------------------------------------------------- resolution

SAI = "AAACS1234F"    # Sai Secure Systems Pvt Ltd, Mumbai + Bengaluru
KUMAR = "AAACK1111A"  # Kumar Electricals Pvt Ltd, Bengaluru
XYZ_PVT = "AAACX2222B"  # group companies, same name core, same PIN
XYZ_LLP = "AAFFX3333C"


@pytest.fixture
def con():
    c = db.connect(":memory:")
    db.init(c)
    parties = [(SAI, "Sai Secure Systems Pvt Ltd", "Mumbai", [("27", "400053")]),
               (KUMAR, "Kumar Electricals Pvt Ltd", "Bengaluru", [("29", "560001")]),
               (XYZ_PVT, "XYZ Infra Pvt Ltd", "Pune", [("27", "411001")]),
               (XYZ_LLP, "XYZ Infra LLP", "Pune", [("27", "411001")])]
    for pan, name, city, regs in parties:
        c.execute("INSERT INTO party VALUES (?,?,?,?,?,?,?,?,?,?)",
                  (pan, name, ids.pan_constitution(pan), 0, "partner", "mid", city, "s.rao", city, 0))
        for state, pin in regs:
            g = gst(state, pan)
            c.execute("INSERT INTO registration VALUES (?,?,?)", (g, pan, state))
            c.execute("INSERT INTO site VALUES (?,?,?,?,?)", (f"S-{g}", g, name, pin, city))
    src = [
        # same GSTIN across divisions, names and formatting all over the place
        ("A1", "market_entry", "SAI SECURE SYSTEMS", gst("27", SAI), None, "400053"),
        ("A2", "brand", "Sai Secure Sys. Pvt Ltd", gst("27", SAI).lower(), None, None),
        ("A3", "enterprise", "Zenith Facilities (Andheri)", " " + gst("27", SAI)[:5] + "-" + gst("27", SAI)[5:], None, "400053"),
        # same PAN, other state: unregistered Karnataka GSTIN and a bare PAN
        ("B1", "enterprise", "Sai Secure Systems Private Limited - Bangalore Branch", gst("29", SAI, "2"), None, "560038"),
        ("B2", "brand", "M/s Sai Secure Systems", None, SAI.lower(), None),
        # no tax ID, near-identical name, same PIN
        ("C1", "market_entry", "M/s. Kumar Electrcals Pvt. Ltd.", None, None, "560001"),
        # ambiguous: matches both group companies equally
        ("D1", "market_entry", "XYZ Infra", None, None, "411001"),
        # group companies: each linked by its own PAN, a third sister PAN never fuzzy-merged
        ("E1", "brand", "XYZ INFRA PRIVATE LIMITED", None, XYZ_PVT, "411001"),
        ("E2", "enterprise", "XYZ Infra L.L.P.", gst("27", XYZ_LLP), None, "411001"),
        ("E3", "market_entry", "XYZ Infra Projects LLP", None, "AAFFX9999Z", "411001"),
        # PAN keyed onto the wrong company: names disagree -> steward, not linked
        ("F1", "brand", "Orbit Cold Chain", None, SAI, "110001"),
        # GSTIN typo -> steward suggestion, never auto-fixed
        ("G1", "brand", "Sai Secure", gst("27", SAI)[:-1] + ("A" if gst("27", SAI)[-1] != "A" else "B"), None, None),
        # nothing to go on
        ("H1", "market_entry", "Unknown Buyer", None, None, None),
    ]
    c.executemany("INSERT INTO source_account (src_id, division, raw_name, raw_gstin, raw_pan, pin) "
                  "VALUES (?,?,?,?,?,?)", src)
    c.commit()
    yield c
    c.close()


def links(con):
    return {r["src_id"]: (r["party_id"], r["match_method"]) for r in con.execute("SELECT * FROM source_account")}


def queue(con, status="open"):
    return sorted((r["src_id"], r["candidate_party_id"]) for r in
                  con.execute("SELECT * FROM steward_queue WHERE status=?", (status,)))


def test_resolve_scenarios(con):
    summary = ids.resolve(con)
    got = links(con)
    assert got["A1"] == got["A2"] == got["A3"] == (SAI, "gstin")
    assert got["B1"] == got["B2"] == (SAI, "pan")
    assert got["C1"] == (KUMAR, "fuzzy")
    assert got["D1"] == (None, None)
    assert got["E1"] == (XYZ_PVT, "pan") and got["E2"] == (XYZ_LLP, "gstin")
    assert got["E3"] == (None, None)
    assert got["F1"] == (None, None)
    assert got["G1"] == (None, None)
    assert got["H1"] == (None, None)
    q = queue(con)
    assert ("D1", XYZ_PVT) in q and ("D1", XYZ_LLP) in q
    assert ("F1", SAI) in q and ("G1", SAI) in q
    score = con.execute("SELECT match_score FROM source_account WHERE src_id='C1'").fetchone()[0]
    assert 0.99 <= score < 1.0
    assert summary == {"total": 13, "gstin": 4, "pan": 3, "fuzzy": 1, "steward": 0, "unlinked": 5,
                       "steward_queue": len(q), "clean_share": round(8 / 13, 4)}


def test_resolve_idempotent_and_steward(con):
    first = ids.resolve(con)
    ids_before = {r["id"] for r in con.execute("SELECT id FROM steward_queue")}
    assert ids.resolve(con) == first
    assert {r["id"] for r in con.execute("SELECT id FROM steward_queue")} == ids_before

    qid = {(r["src_id"], r["candidate_party_id"]): r["id"] for r in con.execute("SELECT * FROM steward_queue")}
    out = ids.steward_decide(con, qid[("D1", XYZ_PVT)], "merge", "fin")
    assert out["status"] == "merged"
    ids.steward_decide(con, qid[("F1", SAI)], "reject", "fin")
    with pytest.raises(ValueError):
        ids.steward_decide(con, qid[("D1", XYZ_LLP)], "merge", "fin")  # sibling auto-rejected
    with pytest.raises(ValueError):
        ids.steward_decide(con, qid[("G1", SAI)], "delete", "fin")
    with pytest.raises(LookupError):
        ids.steward_decide(con, 9999, "merge", "fin")

    summary = ids.resolve(con)
    got = links(con)
    assert got["D1"] == (XYZ_PVT, "steward")
    assert got["F1"] == (None, None)
    q = queue(con)
    assert not any(src in ("D1", "F1") for src, _ in q)  # decided pairs are never re-asked
    assert summary["steward"] == 1 and summary["unlinked"] == 4


def test_resolve_5000_records_under_2s():
    rnd = random.Random(42)
    c = db.connect(":memory:")
    db.init(c)
    words = ["Apex", "Nova", "Sai", "Shree", "Balaji", "Orbit", "Vertex", "Delta", "Prime", "Zen",
             "Kumar", "Galaxy", "Metro", "Unity", "Royal", "Star", "Om", "Neel", "Silver", "Crest"]
    kinds = ["Systems", "Infotech", "Enterprises", "Solutions", "Traders", "Technologies", "Electricals"]
    pins = [f"{p}{i:03d}" for p in ("400", "411", "560", "110", "600") for i in range(1, 30)]
    parties = []
    for n in range(3000):
        pan = f"AAA{'CF'[n % 2]}{chr(65 + n % 26)}{n:04d}{chr(65 + n // 26 % 26)}"
        name = f"{rnd.choice(words)} {rnd.choice(words)} {rnd.choice(kinds)} Pvt Ltd"
        pin = rnd.choice(pins)
        g = gst("27", pan)
        parties.append((pan, name, g, pin))
        c.execute("INSERT INTO party VALUES (?,?,?,?,?,?,?,?,?,?)",
                  (pan, name, "company", 0, "partner", "mid", "Mumbai", "s.rao", "Mumbai", 0))
        c.execute("INSERT INTO registration VALUES (?,?,?)", (g, pan, "27"))
        c.execute("INSERT INTO site VALUES (?,?,?,?,?)", (f"S{n}", g, name, pin, "Mumbai"))
    rows = []
    for n in range(5000):
        pan, name, g, pin = rnd.choice(parties)
        r = rnd.random()
        rows.append((f"X{n:05d}", "brand", name if r < 0.8 else "M/s " + name.replace("Pvt Ltd", ""),
                     g if r < 0.5 else None, pan if 0.5 <= r < 0.65 else None, pin))
    c.executemany("INSERT INTO source_account (src_id, division, raw_name, raw_gstin, raw_pan, pin) "
                  "VALUES (?,?,?,?,?,?)", rows)
    c.commit()
    t = time.perf_counter()
    summary = ids.resolve(c)
    elapsed = time.perf_counter() - t
    assert summary["total"] == 5000 and summary["gstin"] + summary["pan"] >= 3000
    assert elapsed < 2.0, elapsed
