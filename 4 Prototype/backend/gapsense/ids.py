"""Identity: PAN/GSTIN validation, company-name normalisation, party resolution, steward queue.

Spec: research_notes/GapSense engine mechanisms and security/identity_resolution.md (§1 GSTIN, §2 PAN,
§3 tiered resolver + Fellegi-Sunter scoring, §4 name normalisation, §6 failure modes).
"""
import functools
import math
import re
import sqlite3
import unicodedata
from collections import defaultdict
from datetime import UTC, datetime

from rapidfuzz import fuzz
from rapidfuzz.distance import JaroWinkler

ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# GSTIN state codes (note §1). 25 and 28 are retired; 38 Ladakh, 97 and 99 are missing from python-stdnum.
STATES = {
    "01": "Jammu and Kashmir", "02": "Himachal Pradesh", "03": "Punjab", "04": "Chandigarh",
    "05": "Uttarakhand", "06": "Haryana", "07": "Delhi", "08": "Rajasthan", "09": "Uttar Pradesh",
    "10": "Bihar", "11": "Sikkim", "12": "Arunachal Pradesh", "13": "Nagaland", "14": "Manipur",
    "15": "Mizoram", "16": "Tripura", "17": "Meghalaya", "18": "Assam", "19": "West Bengal",
    "20": "Jharkhand", "21": "Odisha", "22": "Chhattisgarh", "23": "Madhya Pradesh", "24": "Gujarat",
    "26": "Dadra and Nagar Haveli and Daman and Diu", "27": "Maharashtra", "29": "Karnataka",
    "30": "Goa", "31": "Lakshadweep", "32": "Kerala", "33": "Tamil Nadu", "34": "Puducherry",
    "35": "Andaman and Nicobar Islands", "36": "Telangana", "37": "Andhra Pradesh", "38": "Ladakh",
    "97": "Other Territory", "99": "Centre Jurisdiction",
}

CONSTITUTION = {
    "P": "individual", "C": "company", "H": "huf", "F": "firm", "A": "aop", "T": "trust",
    "B": "boi", "L": "local_authority", "J": "artificial_juridical_person", "G": "government",
}

PAN_RE = re.compile(r"^[A-Z]{3}[ABCFGHJLPT][A-Z]\d{4}[A-Z]$")
# Position 14 deliberately not pinned to 'Z' (TDS/TCS registrations use other letters).
GSTIN_RE = re.compile(r"^\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z][A-Z][0-9A-Z]$")
PIN_RE = re.compile(r"^[1-9]\d{5}$")

# Fellegi-Sunter m = P(level | match), u = P(level | non-match). Starting assumptions from the note
# (not sourced numbers): re-estimate on ~500 labelled pairs stratified by score decile (steward
# decisions are those labels), then re-pick the bands for precision >= 0.98 above AUTO_LINK.
M_U = {
    "name": {"exact": (0.60, 0.001), "close": (0.25, 0.01), "near": (0.10, 0.05), "else": (0.05, 0.94)},
    "pin": {"exact": (0.85, 0.02), "district": (0.10, 0.10), "else": (0.05, 0.88)},
}
WEIGHT = {f: {lvl: math.log2(m / u) for lvl, (m, u) in levels.items()} for f, levels in M_U.items()}
AUTO_LINK = 7.0   # match weight >= 7  (p >= 0.99): link automatically as 'fuzzy'
STEWARD = 2.0     # 2 <= weight < 7 (0.8 <= p < 0.99): steward queue; below: no link
PAN_NAME_FLOOR = 0.6  # T1: same PAN but JW below this and no shared token -> pan_conflict, steward


def _clean(s):
    return re.sub(r"[\s.\-]", "", s or "").upper()


# ---------------------------------------------------------------- PAN

def valid_pan(s) -> bool:
    return bool(PAN_RE.match(_clean(s)))


def pan_constitution(pan) -> str:
    return CONSTITUTION.get(_clean(pan)[3:4], "unknown")


def is_natural_person(pan) -> bool:
    """P individual and H HUF identify natural persons: personal data under DPDP (note §2)."""
    return _clean(pan)[3] in "PH"


# ---------------------------------------------------------------- GSTIN

def gstin_check_char(first14) -> str:
    """Luhn mod-36: weights 1,2,1,2..., sum p//36 + p%36, check = ALPHABET[(36 - total%36) % 36]."""
    total = 0
    for i, ch in enumerate(first14.upper()):
        p = ALPHABET.index(ch) * (1 if i % 2 == 0 else 2)
        total += p // 36 + p % 36
    return ALPHABET[(36 - total % 36) % 36]


def valid_gstin(s) -> bool:
    """Format (embeds a PAN-shaped id, so TAN-based TDS GSTINs fail: never a party key), state, checksum.

    The embedded PAN's holder type is not checked: the published sample 09AAAUP8175A1ZG carries 'U'.
    """
    g = _clean(s)
    return bool(GSTIN_RE.match(g)) and g[:2] in STATES and gstin_check_char(g[:14]) == g[14]


def pan_from_gstin(g) -> str:
    return _clean(g)[2:12]


def state_of(g) -> str | None:
    return STATES.get(_clean(g)[:2])


_VALUE = {c: i for i, c in enumerate(ALPHABET)}
# gstin_check_char's per-position term p // 36 + p % 36, tabulated: _TERM[i][value of char i]
_TERM = [[p // 36 + p % 36 for p in (v * (1 if i % 2 == 0 else 2) for v in range(36))] for i in range(14)]


def suggest_gstin_fix(s) -> list[str]:
    """Valid GSTINs one substitution or one adjacent swap away. For the steward only; never auto-applied."""
    return list(_gstin_fixes(_clean(s)))


@functools.lru_cache(maxsize=4096)
def _gstin_fixes(g: str) -> tuple[str, ...]:
    """valid_gstin over every candidate, inlined: candidates are already clean, so format and state first,
    then the check character from the tabulated terms (pure function of g, hence cached)."""
    if len(g) != 15:
        return ()
    cands = {g[:i] + c + g[i + 1:] for i in range(15) for c in ALPHABET if c != g[i]}
    cands |= {g[:i] + g[i + 1] + g[i] + g[i + 2:] for i in range(14) if g[i] != g[i + 1]}
    match, out = GSTIN_RE.match, []
    for c in cands:
        if match(c) and c[:2] in STATES:
            total = 0
            for i in range(14):
                total += _TERM[i][_VALUE[c[i]]]
            if ALPHABET[(36 - total % 36) % 36] == c[14]:
                out.append(c)
    return tuple(sorted(out))


# ---------------------------------------------------------------- names

_PREFIX = re.compile(r"^\s*(M\s*/\s*S\b\.?|MESSRS\b\.?|MS\.)\s*")
_LEGAL = re.compile(  # stripped: a legal form never decides a match (note §4); PAN does
    r"\b(OPC( PRIVATE LIMITED| PVT LIMITED| PVT LTD| P LTD)?|(PRIVATE|PVT|P) (LIMITED|LTD)"
    r"|LIMITED|LTD|LLP|L L P|CO|COMPANY|CORPN|CORPORATION|CORP)\b")
_SITE_WORDS = re.compile(r"\b(BRANCH|UNIT|DIVISION|DEPOT|WAREHOUSE)\b")
_CANON = {  # kept but canonical; GENERIC tokens carry little identity
    "ENTERPRISES": "ENTP", "ENTERPRISE": "ENTP", "INDUSTRIES": "INDS", "TECHNOLOGIES": "TECH",
    "TECHNOLOGY": "TECH", "SOLUTIONS": "SOLN", "SOLUTION": "SOLN", "SYSTEMS": "SYS", "SYSTEM": "SYS",
    "INTERNATIONAL": "INTL", "SHREE": "SHRI", "SRI": "SHRI", "SREE": "SHRI", "LAKSHMI": "LAXMI",
}
GENERIC = {"ENTP", "INDS", "TECH", "SOLN", "SYS", "INFOTECH", "INTL", "INDIA", "AND", "THE",
           "TRADERS", "TRADING", "SERVICES"}
COMMON = {"SHRI", "BALAJI", "GANESH", "SAI", "LAXMI", "NEW"}  # frequent first words: weak evidence
_CITIES = ["NAVI MUMBAI", "NEW DELHI", "MUMBAI", "BOMBAY", "BENGALURU", "BANGALORE", "GURUGRAM",
           "GURGAON", "KOLKATA", "CALCUTTA", "CHENNAI", "MADRAS", "THIRUVANANTHAPURAM", "TRIVANDRUM",
           "DELHI", "PUNE", "HYDERABAD", "AHMEDABAD", "NOIDA", "THANE", "JAIPUR", "LUCKNOW", "KOCHI",
           "COCHIN", "INDORE", "NAGPUR", "SURAT", "CHANDIGARH", "COIMBATORE", "BHUBANESWAR", "PATNA",
           "VADODARA", "GOA"]
_TRAILING_CITY = re.compile(r"(?<=\S)( (" + "|".join(_CITIES) + r"))+$")


def normalise_name(s) -> str:
    """name_core for matching: 'M/s. ABC Infotech Pvt. Ltd. - Pune Branch' -> 'ABC INFOTECH'."""
    s = unicodedata.normalize("NFKC", s or "").upper()
    s = _PREFIX.sub("", s).replace("&", " AND ")
    s = re.sub(r"[^\w\s]|_", " ", s)
    s = " ".join(_CANON.get(t, t) for t in s.split())
    s = s.replace("INFO TECH", "INFOTECH")
    s = _SITE_WORDS.sub(" ", _LEGAL.sub(" ", s))
    s = " ".join(s.split())
    s = _TRAILING_CITY.sub("", s)
    return re.sub(r"( AND)+$", "", s)


def _distinct(core):
    return [t for t in core.split() if t not in GENERIC and t not in COMMON]


def _block_token(core):
    toks = _distinct(core) or core.split()
    return toks[0] if toks else None


def _name_level(a, names):
    """Best Fellegi-Sunter name level of core `a` against any of a party's known name cores."""
    best = "else"
    da = " ".join(_distinct(a))
    for b in names:
        if a == b:
            return "exact"
        jw = JaroWinkler.similarity(a, b)
        db = " ".join(_distinct(b))
        if jw >= 0.94 or (da and db and fuzz.token_set_ratio(da, db) >= 95):
            best = "close"
        elif jw >= 0.88 and best == "else":
            best = "near"
    return best


def _names_agree(a, names):
    """T1 floor: JW >= PAN_NAME_FLOOR or at least one shared distinctive token."""
    da = set(_distinct(a))
    return any(JaroWinkler.similarity(a, b) >= PAN_NAME_FLOOR or da & set(_distinct(b)) for b in names)


def _pin_level(pin, pins):
    if pin in pins:
        return "exact"
    return "district" if any(p[:3] == pin[:3] for p in pins) else "else"


def _prob(w):
    return 1.0 / (1.0 + 2.0 ** -w)


# ---------------------------------------------------------------- resolution

def resolve(con: sqlite3.Connection) -> dict:
    """Link every source_account to a party: T0 GSTIN -> T1 PAN -> T2 Fellegi-Sunter. Idempotent.

    Steward merges are kept, rejected pairs are never re-linked or re-asked, open queue rows keep their id.
    match_score is P(match): 1.0 for GSTIN/PAN/steward, 2^M/(1+2^M) for fuzzy; the queue score likewise.
    T3 (no link) leaves party_id NULL: party rows need owner/segment data this module does not have.
    """
    party = {r["party_id"]: {"names": {normalise_name(r["legal_name"])}, "pins": set(), "states": set()}
             for r in con.execute("SELECT party_id, legal_name FROM party")}
    reg, by_pan = {}, {}  # party_id is an opaque key; the PAN is read from the party's GSTINs (chars 3-12)
    for r in con.execute("SELECT gstin, party_id, state_code FROM registration"):
        reg[r["gstin"]] = by_pan[pan_from_gstin(r["gstin"])] = r["party_id"]
        party[r["party_id"]]["states"].add(r["state_code"])
    pin_state = {}
    for r in con.execute("SELECT s.pin, s.gstin FROM site s"):
        pid = reg.get(r["gstin"])
        if pid and PIN_RE.match(r["pin"] or ""):
            party[pid]["pins"].add(r["pin"])
            pin_state[r["pin"]] = r["gstin"][:2]
    rejected = {(r["src_id"], r["candidate_party_id"])
                for r in con.execute("SELECT src_id, candidate_party_id FROM steward_queue WHERE status='rejected'")}

    recs = []
    for r in con.execute("SELECT * FROM source_account ORDER BY src_id"):
        g = _clean(r["raw_gstin"])
        g_ok = valid_gstin(g)
        pan = _clean(r["raw_pan"]) if valid_pan(r["raw_pan"]) else (g[2:12] if g_ok else None)
        pin = r["pin"] if PIN_RE.match(r["pin"] or "") else None
        state = g[:2] if g[:2] in STATES else pin_state.get(pin)
        recs.append({"src": r["src_id"], "core": normalise_name(r["raw_name"]), "gstin": g, "g_ok": g_ok,
                     "pan": pan, "pin": pin, "state": state, "kept": r["match_method"] == "steward",
                     "party": r["party_id"], "method": r["match_method"], "score": r["match_score"]})

    def learn(rec, pid):  # hard-key and steward links teach the party its aliases, PINs and states
        p = party[pid]
        if rec["core"]:
            p["names"].add(rec["core"])
        if rec["pin"]:
            p["pins"].add(rec["pin"])
        if rec["g_ok"]:
            p["states"].add(rec["gstin"][:2])

    for rec in recs:  # T0: valid GSTIN already registered to a party
        if rec["kept"]:
            learn(rec, rec["party"])
        elif rec["g_ok"] and rec["gstin"] in reg:
            rec.update(party=reg[rec["gstin"]], method="gstin", score=1.0)
            learn(rec, rec["party"])
        else:
            rec.update(party=None, method=None, score=None)

    forced = defaultdict(set)  # src -> parties that must go to the steward (pan_conflict, gstin typo)
    for rec in recs:  # T1: same PAN, with a name floor against a sister company's PAN keyed by mistake
        pid = by_pan.get(rec["pan"])
        if rec["party"] or not pid or (rec["src"], pid) in rejected:
            continue
        if not rec["core"] or _names_agree(rec["core"], party[pid]["names"]):
            rec.update(party=pid, method="pan", score=1.0)
            learn(rec, pid)
        else:
            forced[rec["src"]].add(pid)

    by_pin, by_token = defaultdict(set), defaultdict(set)
    for pid, p in party.items():
        for pin in p["pins"]:
            by_pin[pin].add(pid)
        for tok in {_block_token(n) for n in p["names"]} - {None}:
            for st in p["states"]:
                by_token[(tok, st)].add(pid)

    queue = {}  # (src, party) -> P(match)
    for rec in recs:  # T2: blocked Fellegi-Sunter for records without a usable tax ID
        if rec["party"] or not rec["core"]:
            continue
        src = rec["src"]
        if rec["gstin"] and not rec["g_ok"]:
            forced[src] |= {by_pan[f[2:12]] for f in suggest_gstin_fix(rec["gstin"]) if f[2:12] in by_pan}
        cands = set(forced[src]) | by_pin.get(rec["pin"], set()) | by_token.get(
            (_block_token(rec["core"]), rec["state"]), set())
        cands = {c for c in cands if (src, c) not in rejected}
        if not cands:
            continue
        prior = -math.log2(len(cands))  # lambda = 1/(k+1): one of k candidates, or none
        scored = sorted(((prior + WEIGHT["name"][_name_level(rec["core"], party[c]["names"])]
                          + (WEIGHT["pin"][_pin_level(rec["pin"], party[c]["pins"])]
                             if rec["pin"] and party[c]["pins"] else 0.0), c) for c in cands), reverse=True)
        (w1, best), w2 = scored[0], scored[1][0] if len(scored) > 1 else -math.inf
        # Fuzzy auto-link only without a valid PAN (a different valid PAN is never merged on name),
        # without pending GSTIN-typo / PAN-conflict evidence, and when no runner-up is plausible.
        if w1 >= AUTO_LINK and w2 < STEWARD and not rec["pan"] and not forced[src]:
            rec.update(party=best, method="fuzzy", score=round(_prob(w1), 6))
        else:
            for w, c in scored:
                if w >= STEWARD or c in forced[src]:
                    queue[(src, c)] = round(_prob(w), 6)

    con.executemany("UPDATE source_account SET party_id=?, match_method=?, match_score=? WHERE src_id=?",
                    [(r["party"], r["method"], r["score"], r["src"]) for r in recs if not r["kept"]])
    open_rows = {(r["src_id"], r["candidate_party_id"]): r["id"] for r in con.execute(
        "SELECT id, src_id, candidate_party_id FROM steward_queue WHERE status='open'")}
    con.executemany("DELETE FROM steward_queue WHERE id=?",
                    [(i,) for k, i in open_rows.items() if k not in queue])
    con.executemany("UPDATE steward_queue SET score=? WHERE id=?",
                    [(s, open_rows[k]) for k, s in queue.items() if k in open_rows])
    con.executemany("INSERT INTO steward_queue (src_id, candidate_party_id, score) VALUES (?,?,?)",
                    [(*k, s) for k, s in sorted(queue.items()) if k not in open_rows])
    con.commit()

    by_method = defaultdict(int)
    for r in recs:
        by_method[r["method"] or "unlinked"] += 1
    linked = len(recs) - by_method["unlinked"]
    return {"total": len(recs), **{m: by_method[m] for m in ("gstin", "pan", "fuzzy", "steward", "unlinked")},
            "steward_queue": len(queue), "clean_share": round(linked / len(recs), 4) if recs else 0.0}


def steward_decide(con: sqlite3.Connection, queue_id: int, action: str, user: str) -> dict:
    """merge: link the source record and its past transaction lines to the candidate party (other open pairs
    for it are rejected); reject: record the pair as different so resolve() never links or asks it again."""
    if action not in ("merge", "reject"):
        raise ValueError(f"action must be merge or reject, not {action!r}")
    row = con.execute("SELECT * FROM steward_queue WHERE id=?", (queue_id,)).fetchone()
    if row is None:
        raise LookupError(f"steward queue item {queue_id} not found")
    if row["status"] != "open":
        raise ValueError(f"steward queue item {queue_id} is already {row['status']}")
    now = datetime.now(UTC).isoformat(timespec="seconds")
    status = "merged" if action == "merge" else "rejected"
    con.execute("UPDATE steward_queue SET status=?, decided_by=?, decided_at=? WHERE id=?",
                (status, user, now, queue_id))
    if action == "merge":
        con.execute("UPDATE source_account SET party_id=?, match_method='steward', match_score=1.0 "
                    "WHERE src_id=?", (row["candidate_party_id"], row["src_id"]))
        # history counts at once (360, coverage, next engine run), not only after the next full rebuild
        con.execute("UPDATE transaction_line SET party_id=? WHERE src_id=?", (row["candidate_party_id"], row["src_id"]))
        con.execute("UPDATE steward_queue SET status='rejected', decided_by=?, decided_at=? "
                    "WHERE src_id=? AND status='open'", (user, now, row["src_id"]))
    con.commit()
    return {"id": queue_id, "status": status, "src_id": row["src_id"], "party_id": row["candidate_party_id"]}
