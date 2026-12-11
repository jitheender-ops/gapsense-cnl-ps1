"""Seeded synthetic CNL world (SPEC 'Deadline and demo story', 'ERP adapter'); every figure is provenance 'synthetic'.

generate() builds the world in memory, seals the planted truth (data/truth.sealed.json + its SHA-256) before
anything can read the world, then writes Business Central API v2.0-shaped JSON (one company per division) for
erp.ingest_bc and the non-ERP tables straight into SQLite: the KYC party master (party, registration, site),
projects and installed base from the BOM builder, subscriptions, credit, inventory, OEM schemes and partner
authorisations. Volumes and mixes are illustrative planning values, not calibrated to CNL.

Planted truth (crosssell_algorithms_and_eval.md Q6), temporal: train to the end of the month four months before
as_of, test the three months after. True pairs A -> B with a lag, Honeywell filter re-buys every ~180 days and
40+ camera projects with no AMC; decoys: a whale buying one pair 400 times, a March-only pair and a West
Bengal-only pair. Identity noise (identity_resolution.md §6): duplicate customer cards with name noise, mistyped
GSTINs and missing tax IDs. Engines never read the truth; only the blind-test evaluator opens the file by path.
"""
import calendar
import hashlib
import json
import math
import random
import shutil
import sqlite3
import string
import uuid
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

from . import bom, ids
from .catalog import BY_SKU, SKUS, UNRESTRICTED_BRANDS, partner_price
from .db import DB_PATH
from .erp import DIVISIONS, src_id

DATA_DIR = DB_PATH.parent
AS_OF = "2026-12-08"
N_PARTIES, N_PROJECTS, WHALE_ORDERS = 3000, 600, 400
HISTORY_DAYS = 730
GST_PCT = 18
UPPER = string.ascii_uppercase

# city, GST state code, PIN prefix, branch, weight
CITIES = [("Mumbai", "27", "400", "Mumbai", 20), ("Thane", "27", "400", "Mumbai", 3), ("Pune", "27", "411", "Pune", 7),
          ("Bengaluru", "29", "560", "Bengaluru", 15), ("Hyderabad", "36", "500", "Hyderabad", 10),
          ("Chennai", "33", "600", "Chennai", 10), ("Delhi", "07", "110", "Delhi", 12), ("Noida", "09", "201", "Delhi", 4),
          ("Lucknow", "09", "226", "Delhi", 3), ("Ahmedabad", "24", "380", "Ahmedabad", 6),
          ("Surat", "24", "395", "Ahmedabad", 3), ("Kolkata", "19", "700", "Kolkata", 7)]
SELLERS = (("s.rao", "Suresh Rao", "Mumbai"), ("s.kulkarni", "Sneha Kulkarni", "Mumbai"), ("n.joshi", "Nikhil Joshi", "Pune"),
           ("a.khan", "Ayesha Khan", "Bengaluru"), ("v.menon", "Vivek Menon", "Bengaluru"),
           ("r.reddy", "Ravi Reddy", "Hyderabad"), ("l.naidu", "Lakshmi Naidu", "Hyderabad"),
           ("m.iyer", "Meena Iyer", "Chennai"), ("p.sharma", "Pooja Sharma", "Delhi"), ("a.verma", "Amit Verma", "Delhi"),
           ("k.patel", "Kiran Patel", "Ahmedabad"), ("d.bose", "Debashish Bose", "Kolkata"))
AREAS = {"Mumbai": ["Andheri", "Powai", "Lower Parel", "BKC", "Malad", "Vashi"], "Thane": ["Ghodbunder", "Wagle Estate"],
         "Pune": ["Hinjewadi", "Kharadi", "Baner"], "Bengaluru": ["Whitefield", "Koramangala", "Electronic City", "Hebbal"],
         "Hyderabad": ["Gachibowli", "HITEC City", "Begumpet"], "Chennai": ["Guindy", "OMR", "Ambattur"],
         "Delhi": ["Okhla", "Dwarka", "Connaught Place"], "Noida": ["Sector 62", "Sector 18"], "Lucknow": ["Gomti Nagar"],
         "Ahmedabad": ["SG Highway", "Naroda"], "Surat": ["Udhna", "Adajan"], "Kolkata": ["Salt Lake", "Park Street"]}

PREFIX = ["Apex", "Vision", "Nexus", "Prime", "Bright", "Star", "Galaxy", "Metro", "Royal", "Omni", "Zenith", "Pioneer",
          "Unity", "Trident", "Falcon", "Eagle", "Orbit", "Pinnacle", "Crystal", "Silverline", "Bluewave", "Greenfield",
          "Sunrise", "Skyline", "Coral", "Lotus", "Vertex", "Quantum", "Infinity", "Supreme", "Excel", "Elite", "Alpha",
          "Delta", "Sigma", "Kaveri", "Ganga", "Sahyadri", "Deccan", "Konark", "Ajanta", "Everest", "Nilgiri", "Malabar",
          "Coromandel", "Indus", "Aravali", "Narmada", "Vindhya", "Horizon", "Spectrum", "Radiant", "Sterling", "Paramount",
          "Summit", "Beacon", "Cosmos", "Polaris", "Meridian", "Vanguard"]
SURNAMES = ["Patel", "Shah", "Mehta", "Reddy", "Rao", "Iyer", "Nair", "Gupta", "Agarwal", "Jain", "Kapoor", "Malhotra",
            "Bose", "Das", "Chatterjee", "Kulkarni", "Deshmukh", "Joshi", "Naidu", "Pillai", "Menon", "Verma", "Sinha",
            "Bansal", "Goyal", "Khanna", "Saxena", "Mishra", "Pandey", "Bhatt"]
DEVOTIONAL = ["Shree", "Sri", "Sai", "Om", "Jai"]
CORE = ["Surveillance", "Infotech", "Networks", "Computers", "Digital", "Datacom", "Netcom", "Telecom", "Automation",
        "Optics", "Power", "Communications", "Micro", "Peripherals", "Infra", "Cyber", "Imaging", "Technocrats",
        "Smart", "Signals", "Electricals", "Controls", "Devices", "Instruments", "Connect", "Logic"]
GENERIC_WORDS = ["Systems", "Solutions", "Technologies", "Services"]
ENT_CORE = ["Hospitals", "Realty", "Logistics", "Pharma", "Textiles", "Retail", "Foods", "Engineering", "Infra Projects",
            "Finance", "Education", "Hotels", "Motors", "Steel", "Chemicals"]
SUFFIX = {"C": ["Pvt Ltd"] * 6 + ["Private Limited", "Ltd"], "F": ["Enterprises", "& Co", "LLP", "Associates", "Traders"],
          "P": ["Enterprises", "Traders", "Agencies", "Distributors"], "H": ["(HUF)"], "T": ["Trust"], "A": ["Association"]}
CONSTITUTION = {"partner": (("P", .30), ("C", .45), ("F", .23), ("H", .02)), "enterprise": (("C", .88), ("T", .09), ("A", .03))}

# background category weights per buyer profile. Planted consequents stay out of the profiles that hold their
# antecedent (brand resellers sell Kaspersky but never PCs); filters and cooling come only from planting.
PROFILES = {"surveillance": {"ip_camera": 10, "storage_hdd": 4, "poe_switch": 4, "display": 2, "ups": 3, "network_switch": 1,
                             "rack": 1},
            "it": {"pc": 6, "display": 5, "pc_component": 8, "peripherals": 6, "ups": 1, "network_switch": 1},
            "brand": {"consumer_electronics": 8, "endpoint_security": 1.5, "air_purifier": 2, "display": 1},
            "enterprise": {"server": 4, "storage_ssd": 4, "network_switch": 4, "display": 3, "pc": 3, "ups": 2, "rack": 1}}
PARTNER_PROFILES = (("surveillance", .45), ("it", .35), ("brand", .20))
CAT_QTY = {"ip_camera": (4, 24), "storage_hdd": (1, 6), "poe_switch": (1, 3), "display": (1, 6), "ups": (1, 3),
           "network_switch": (1, 2), "rack": (1, 2), "pc": (1, 8), "pc_component": (2, 16), "peripherals": (2, 20),
           "consumer_electronics": (1, 6), "air_purifier": (1, 4), "server": (1, 2), "storage_ssd": (2, 8), "nvr": (1, 2),
           "cabling": (1, 8), "endpoint_security": (5, 40), "storage_flash": (5, 40), "cooling": (1, 3)}
SEGMENT_MULT = {"long_tail": 1, "mid": 2, "key": 4}
LINES = {"long_tail": (2.75, 0.7), "mid": (4.7, 0.5), "key": (6.3, 0.4)}  # lognormal mu, sigma of lines per party
OCCASIONAL = {"brand": ("consumer_electronics",), "enterprise": ("rack", "network_switch"),  # one-off buys from
              "market_entry": ("display", "peripherals")}                                  # a division outside the profile
OCCASIONAL_P = 0.3
TERMS = {"long_tail": (15, 30, 30, 30), "mid": (30, 30, 45), "key": (45, 60), "enterprise": (45, 60, 90)}

# planted true pairs: name, antecedent category, consequent SKUs, P(B | A), lag days
PATTERNS = [("camera_to_honeywell_cabling", "ip_camera",
             [s["sku"] for s in SKUS if s["brand"] == "Honeywell" and s["category"] == "cabling"], .50, (20, 120)),
            ("camera_to_recorder", "ip_camera", [s["sku"] for s in SKUS if s["category"] == "nvr"], .60, (7, 60)),
            ("workstation_to_kaspersky", "pc", [s["sku"] for s in SKUS if s["brand"] == "Kaspersky"], .45, (15, 90)),
            ("workstation_to_flash", "pc",
             [s["sku"] for s in SKUS if s["category"] == "storage_flash" and s["brand"] in ("Lexar", "PNY")], .40, (15, 120))]
CONSEQUENTS = {"cabling", "nvr", "endpoint_security", "storage_flash"}
NOISE = 0.03            # P(a party buys a consequent category once, independently of everything)
TARGET_SHARE = 0.025    # parties per pattern given a fresh A in train and B in the test window
FILTER_DAYS, FILTER_JITTER, FILTER_REBUYERS = 180, 12, 0.8
RENEW_P = 0.7
# Decoy consequents are rare categories: a top-10 shows any common category to nearly everyone, so a decoy
# pointing at one (peripherals, consumer electronics) could not tell a fooled model from best-sellers.
WHALE_PAIR = ("HON-AP-V1", "PNY-ESSD-N96")          # air_purifier + storage_ssd, one account, 400 orders
MARCH_PAIR = ("GEN-UPS-LI600", "GEN-COOL-SPLIT15")  # bought independently, March only
REGION_PAIR, REGION_STATE = ("EIZ-MON-EV24", "SMC-EDGE-1U"), "19"  # display + server, West Bengal only
DECOY_SKUS = {*WHALE_PAIR, *MARCH_PAIR, *REGION_PAIR}
STQC_FROM = date(2026, 4, 1)
DUP_SHARE = 0.06
DUP_KINDS = (("gstin_other", .35), ("pan_only", .20), ("no_tax_id", .25), ("gstin_typo", .20))
BRAND_DIVISION = {"Honeywell", "Kaspersky", "Instax Fujifilm", "Ruark", "Lenco", "OM Systems", "Cricut"}
ENTERPRISE_CATEGORIES = {"server", "storage_ssd", "network_switch", "rack", "cooling", "amc", "monitoring"}
VERIFIED_BRANDS = sorted({s["brand"] for s in SKUS} - UNRESTRICTED_BRANDS)

# demo fixtures (SPEC demo story steps 2-4)
SAI_PAN, SAI_PIN, SAI_NAME = "AABCS4826M", "400069", "Sai Secure Systems Pvt Ltd"
SAI_GSTIN = f"27{SAI_PAN}1Z" + ids.gstin_check_char(f"27{SAI_PAN}1Z")
SAI_TYPO = SAI_GSTIN[:8] + "3" + SAI_GSTIN[9:]   # 4826 -> 4326: one mistyped digit, fails the check character
SAI_CARDS = (("market_entry", "Sai Secure Systems Pvt. Ltd.", SAI_GSTIN, None),
             ("brand", "M/s Sai Secure Systems", SAI_TYPO, None),
             ("enterprise", "SAI SECURE SYS PVT LTD", None, SAI_PAN))
SHREE_PAN, SHREE_NAME = "AAEFS7314Q", "Shree Ganesh Electronics"
ANDHERI = "PRJ-000001"
ANDHERI_SITE = {"desc": "office, 3 floors, 40 cameras, 30-day recording", "cameras": 40, "floors": 3,
                "retention_days": 30, "site_type": "office", "is_government": False}
ANDHERI_MISSING = {"cabling", "amc", "monitoring"}


@dataclass(frozen=True)
class World:
    seed: int
    as_of: str
    scale: float
    counts: dict
    truth_sha256: str
    sellers: tuple          # (user_id, name, branch)
    fixtures: dict
    provenance: str = "synthetic"


def windows(as_of: date):
    """(train end, test start, test end): the three whole months before as_of's month are the test window."""
    first = as_of.replace(day=1)
    y, m = divmod(first.month - 4, 12)
    test_start = date(first.year + y, m + 1, 1)
    return test_start - timedelta(days=1), test_start, first - timedelta(days=1)


def add_months(d: date, n: int) -> date:
    y, m = divmod(d.month - 1 + n, 12)
    y += d.year
    return date(y, m + 1, min(d.day, calendar.monthrange(y, m + 1)[1]))


def division_of(sku: str) -> str:
    s = BY_SKU[sku]
    return "brand" if s["brand"] in BRAND_DIVISION else "enterprise" if s["category"] in ENTERPRISE_CATEGORIES \
        else "market_entry"


def _pick(rng, table):
    (value, _), = rng.choices(table, cum_weights=[c for _, c in _cum(table)])
    return value


def _cum(table):
    total, out = 0.0, []
    for v, w in table:
        total += w
        out.append((v, total))
    return out


def _zipf_pool(rng, skus):
    """SKUs in a seeded popularity order with Zipf(1.1) weights, as (skus, cumulative weights)."""
    skus = sorted(skus)
    rng.shuffle(skus)
    cum, total = [], 0.0
    for i in range(len(skus)):
        total += 1 / (i + 1) ** 1.1
        cum.append(total)
    return skus, cum


class _Gen:
    """One generation run; methods fill self in order, generate() drives them."""

    def __init__(self, seed, as_of, scale):
        self.rng = rng = random.Random(seed)
        self.seed, self.as_of, self.scale = seed, date.fromisoformat(as_of), scale
        self.start = self.as_of - timedelta(days=HISTORY_DAYS)
        self.cutoff, self.test_start, self.test_end = windows(self.as_of)
        self.pans = {SAI_PAN, SHREE_PAN, SAI_TYPO[2:12]}
        self.pools = {c: _zipf_pool(rng, [s["sku"] for s in SKUS if s["category"] == c and s["sku"] not in DECOY_SKUS])
                      for c in sorted({c for w in PROFILES.values() for c in w} | CONSEQUENTS)}
        self.b_pools = {name: _zipf_pool(rng, skus) for name, _, skus, _, _ in PATTERNS}
        self.events = defaultdict(list)       # pid -> [(date, sku, qty)]
        self.sites, self.parties = [], []
        self.truth = {}

    # ------------------------------------------------------------ parties (KYC master)

    def day(self, lo=None, hi=None):
        lo, hi = lo or self.start, hi or self.as_of - timedelta(days=1)
        return lo + timedelta(days=self.rng.randrange((hi - lo).days + 1))

    def pin(self, prefix):
        while (p := f"{prefix}{self.rng.randint(1, 299):03d}") == SAI_PIN:
            pass
        return p

    def pan(self, const, name):
        rng = self.rng
        while True:
            p = "".join(rng.choices(UPPER, k=3)) + const + (rng.choice(UPPER) if const == "P" else name[0].upper()) \
                + f"{rng.randrange(10_000):04d}" + rng.choice(UPPER)
            if p not in self.pans:
                self.pans.add(p)
                return p

    def gstin(self, state, pan, n=1):
        g = f"{state}{pan}{n}Z"
        return g + ids.gstin_check_char(g)

    def add_site(self, p, gstin, city, prefix, pin=None):
        site = (f"S{len(self.sites) + 1:06d}", gstin, f"{city} {self.rng.choice(['office', 'warehouse', 'showroom'])}",
                pin or self.pin(prefix), city)
        self.sites.append(site)
        p["sites"].append(site)

    def new_party(self, pid, name, const, kind, segment, profile, city_row, owner=None, opted_in=None, pin=None):
        rng = self.rng
        city, state, prefix, branch, _ = city_row
        sellers = [s for s, _, b in SELLERS if b == branch]
        p = {"pid": pid, "name": name, "const": const, "kind": kind, "segment": segment, "profile": profile,
             "city": city, "state": state, "branch": branch, "owner": owner or rng.choice(sellers),
             "opted_in": int(kind == "partner" and rng.random() < 0.7) if opted_in is None else opted_in,
             "regs": [(self.gstin(state, pid), state)], "sites": [],
             "terms": rng.choice(TERMS["enterprise" if kind == "enterprise" else segment]),
             "delay": max(-10.0, min(25.0, rng.gauss(-2, 3) if rng.random() < 0.6 else rng.gauss(6, 7))),
             "slow": False, "fixture": False}
        self.add_site(p, p["regs"][0][0], city, prefix, pin)
        if segment == "key":
            self.add_site(p, p["regs"][0][0], city, prefix)
        self.parties.append(p)
        return p

    def build_parties(self):
        rng = self.rng
        city_rows = [(c, c[4]) for c in CITIES]
        sai = self.new_party(SAI_PAN, SAI_NAME, "C", "partner", "long_tail", "surveillance", CITIES[0], "s.rao", 1, SAI_PIN)
        shree = self.new_party(SHREE_PAN, SHREE_NAME, "F", "partner", "mid", "it", CITIES[0], "s.rao", 1)
        sai["fixture"] = shree["fixture"] = True
        shree["slow"], sai["delay"], sai["terms"] = True, -3.0, 30
        keys = {self.name_key(SAI_NAME), self.name_key(SHREE_NAME)}
        for _ in range(max(40, round(N_PARTIES * self.scale)) - 2):
            kind = "enterprise" if rng.random() < 0.15 else "partner"
            const = _pick(rng, CONSTITUTION[kind])
            while True:
                head = rng.choice(PREFIX + SURNAMES)
                if rng.random() < 0.12:
                    head = f"{rng.choice(DEVOTIONAL)} {head}"
                core = rng.choice(ENT_CORE if kind == "enterprise" else CORE)
                if kind == "partner" and rng.random() < 0.5:
                    core += " " + rng.choice(GENERIC_WORDS)
                if (key := self.name_key(f"{head} {core}")) not in keys:
                    break
            keys.add(key)
            name = f"{head} {core} {rng.choice(SUFFIX[const])}"
            segment = _pick(rng, (("long_tail", .80), ("mid", .18), ("key", .02)))
            profile = "enterprise" if kind == "enterprise" else _pick(rng, PARTNER_PROFILES)
            p = self.new_party(self.pan(const, name), name, const, kind, segment, profile, _pick(rng, city_rows))
            p["slow"] = rng.random() < 0.08
            extra = {"long_tail": int(rng.random() < 0.1), "mid": int(rng.random() < 0.6) + int(rng.random() < 0.3),
                     "key": rng.randint(2, 5)}[segment]
            for row in rng.sample([c for c in CITIES if c[1] != p["state"]], extra):
                if row[1] not in {s for _, s in p["regs"]}:
                    p["regs"].append((self.gstin(row[1], p["pid"]), row[1]))
                    self.add_site(p, p["regs"][-1][0], row[0], row[2])
            if rng.random() < 0.03:  # second GSTIN in the home state (13th character 2)
                p["regs"].append((self.gstin(p["state"], p["pid"], 2), p["state"]))
                self.add_site(p, p["regs"][-1][0], p["city"], next(c[2] for c in CITIES if c[0] == p["city"]))
        self.by_pid = {p["pid"]: p for p in self.parties}

    @staticmethod
    def name_key(text):
        """Distinctive tokens of a name: two parties never share them, so no accidental near-duplicates."""
        return frozenset(t for t in ids.normalise_name(text).split() if t not in ids.GENERIC and t not in ids.COMMON)

    # ------------------------------------------------------------ purchases

    def line(self, pid, d, sku, qty=None):
        if sku.startswith("DAH-CAM-") and d >= STQC_FROM:  # non-certified CCTV may not be sold from 1 Apr 2026
            sku = sku.replace("DAH-", "MTX-")
        cat = BY_SKU[sku]["category"]
        if qty is None:
            lo, hi = CAT_QTY[cat]
            qty = self.rng.randint(lo, hi) * SEGMENT_MULT[self.by_pid[pid]["segment"]]
        self.events[pid].append((d, sku, qty))

    def sku_of(self, pool):
        skus, cum = pool
        return self.rng.choices(skus, cum_weights=cum)[0]

    def background(self):
        rng = self.rng
        for p in self.parties:
            if p["pid"] == SAI_PAN:
                continue
            weights = PROFILES[p["profile"]]
            cats, chosen = sorted(weights), []
            for _ in range(min(len(cats), 2 + int(rng.expovariate(0.7)))):
                c = rng.choices(cats, [weights[c] for c in cats])[0]
                cats.remove(c)
                chosen.append(c)
            n = max(1, round(rng.lognormvariate(*LINES[p["segment"]])))
            dates = [self.day() for _ in range(max(1, round(n / 2.8)))]
            for _ in range(n):
                c = rng.choices(chosen, [weights[c] for c in chosen])[0]
                self.line(p["pid"], rng.choice(dates), self.sku_of(self.pools[c]))
            have = {division_of(s) for _, s, _ in self.events[p["pid"]]}
            for division, cats in OCCASIONAL.items():
                if division not in have and rng.random() < OCCASIONAL_P:
                    for _ in range(rng.randint(1, 2)):
                        self.line(p["pid"], self.day(), self.sku_of(self.pools[rng.choice(cats)]))

    def first(self, pid, cat):
        return min((d for d, s, _ in self.events[pid] if BY_SKU[s]["category"] == cat), default=None)

    def plant_pairs(self):
        rng = self.rng
        free = [p for p in self.parties if not p["fixture"]]
        self.planted = {}
        for name, a_cat, _, p_learn, (lo, hi) in PATTERNS:
            planted = set()
            for p in free:
                a = self.first(p["pid"], a_cat)
                if a and rng.random() < p_learn and (d := a + timedelta(days=rng.randint(lo, hi))) < self.as_of:
                    self.line(p["pid"], d, self.sku_of(self.b_pools[name]))
                    planted.add(p["pid"])
            pool = [p for p in free if a_cat in PROFILES[p["profile"]] and p["pid"] not in planted]
            for p in rng.sample(pool, min(len(pool), max(6, round(TARGET_SHARE * len(self.parties))))):
                d_a = self.day(max(self.cutoff - timedelta(days=110), self.test_start - timedelta(days=hi - 1)),
                               self.cutoff - timedelta(days=1))
                self.line(p["pid"], d_a, self.sku_of(self.pools[a_cat]))
                self.line(p["pid"], self.day(max(d_a + timedelta(days=lo), self.test_start),
                                             min(d_a + timedelta(days=hi), self.test_end)), self.sku_of(self.b_pools[name]))
                planted.add(p["pid"])
            self.planted[name] = planted
        for cat in sorted(CONSEQUENTS):
            for p in free:
                if rng.random() < NOISE:
                    self.line(p["pid"], self.day(), self.sku_of(self.pools[cat]))

    def plant_filters(self):
        """Purifier buyers re-buy the matching HEPA filter every ~180 days from their first purifier of a family."""
        rng, due = self.rng, []
        for p in self.parties:
            if p["fixture"] or rng.random() >= FILTER_REBUYERS:
                continue
            first = {}
            for d, sku, qty in sorted(e for e in self.events[p["pid"]] if BY_SKU[e[1]]["category"] == "air_purifier"):
                first.setdefault(BY_SKU[sku]["spec"]["filter_family"], (d, qty))
            for family, (d, qty) in sorted(first.items()):
                hepa = f"HON-FLT-HEPA-{family}"
                while (d := d + timedelta(days=FILTER_DAYS + rng.randint(-FILTER_JITTER, FILTER_JITTER))) < self.as_of:
                    self.line(p["pid"], d, hepa, qty)
                    if self.test_start <= d <= self.test_end:
                        due.append({"party_id": p["pid"], "sku": hepa, "date": d.isoformat()})
        self.truth["repeat"] = [{"name": "honeywell_filter_rebuy", "category": "air_filter", "interval_days": FILTER_DAYS,
                                 "jitter_days": FILTER_JITTER, "targets": sorted(due, key=lambda t: (t["party_id"], t["date"]))}]

    def renew_licences(self):
        """Kaspersky licences are re-bought at expiry with P = RENEW_P (chains), fixtures excluded."""
        rng = self.rng
        queue = [(p["pid"], *e) for p in self.parties if not p["fixture"] for e in self.events[p["pid"]]
                 if BY_SKU[e[1]]["category"] == "endpoint_security"]
        while queue:
            pid, d, sku, qty = queue.pop()
            nd = add_months(d, BY_SKU[sku]["term_months"]) - timedelta(days=rng.randint(0, 14))
            if rng.random() < RENEW_P and nd < self.as_of:
                self.events[pid].append((nd, sku, qty))
                queue.append((pid, nd, sku, qty))

    def plant_decoys(self):
        rng = self.rng
        free = [p for p in self.parties if not p["fixture"]]
        whale = next((p for p in free if p["segment"] == "key" and p["kind"] == "partner"), free[0])
        for _ in range(WHALE_ORDERS):
            d = self.day()
            for sku in WHALE_PAIR:
                self.line(whale["pid"], d, sku, rng.randint(20, 80))
        marches = [date(y, 3, 1) for y in range(self.start.year, self.as_of.year + 1)
                   if self.start <= date(y, 3, 1) and date(y, 3, 31) < self.as_of]
        march = {sku: [] for sku in MARCH_PAIR}
        region = {sku: [] for sku in REGION_PAIR}
        for p in free:
            for sku in MARCH_PAIR:
                if marches and rng.random() < 0.05:
                    m = rng.choice(marches)
                    self.line(p["pid"], m + timedelta(days=rng.randrange(31)), sku)
                    march[sku].append(p["pid"])
            for sku in REGION_PAIR:
                if p["state"] == REGION_STATE and rng.random() < 0.35:
                    self.line(p["pid"], self.day(), sku)
                    region[sku].append(p["pid"])

        def pair(skus):
            return {"skus": list(skus), "categories": [BY_SKU[s]["category"] for s in skus]}
        self.truth["decoys"] = [
            {"name": "whale_pair", **pair(WHALE_PAIR), "party_id": whale["pid"], "orders": WHALE_ORDERS},
            {"name": "march_only_pair", **pair(MARCH_PAIR), "months": [3], "parties": march},
            {"name": "region_only_pair", **pair(REGION_PAIR), "state_code": REGION_STATE, "parties": region}]

    def pattern_truth(self):
        """Targets: planted parties with A by the train end, no B category by then, first B in the test window."""
        out = []
        for name, a_cat, skus, p_learn, lag in PATTERNS:
            b_cat = BY_SKU[skus[0]]["category"]
            targets = []
            for pid in sorted(self.planted[name]):
                a, b = self.first(pid, a_cat), self.first(pid, b_cat)
                if a and a <= self.cutoff and b and self.test_start <= b <= self.test_end:
                    targets.append(pid)
            out.append({"name": name, "antecedent": {"category": a_cat},
                        "consequent": {"category": b_cat, "brands": sorted({BY_SKU[s]["brand"] for s in skus})},
                        "p": p_learn, "lag_days": list(lag), "planted_parties": len(self.planted[name]), "targets": targets})
        self.truth["patterns"] = out

    # ------------------------------------------------------------ fixtures

    def sai_history(self):
        a = self.as_of
        kas = add_months(a + timedelta(days=21), -12)     # 1-year licence expiring 21 days after as_of
        for d, sku, qty in [(add_months(kas, -12), "KAS-KSOS-1Y", 10), (a - timedelta(days=640), "DAH-CAM-D2", 8),
                            (a - timedelta(days=640), "GEN-NVR-8C1B", 1), (a - timedelta(days=640), "GEN-HDD-4T", 2),
                            (a - timedelta(days=505), "DAH-CAM-B4", 6), (a - timedelta(days=505), "GEN-POE-8U", 1),
                            (a - timedelta(days=461), "GEN-SW-M24", 1), (kas, "KAS-KSOS-1Y", 12),
                            (a - timedelta(days=301), "GEN-HDD-8T", 2), (a - timedelta(days=301), "AOC-MON-24F", 1)]:
            self.line(SAI_PAN, d, sku, qty)
        shree = self.by_pid[SHREE_PAN]
        self.line(SHREE_PAN, a - timedelta(days=75), "AOC-MON-24F", 6)  # unpaid since: >30 days past due
        shree["terms"] = 30

    # ------------------------------------------------------------ projects, installed base, annuities

    def build_projects(self):
        rng, a = self.rng, self.as_of
        self.projects, self.installed, self.annuity = [], [], []
        partners = [p for p in self.parties if p["kind"] == "partner" and not p["fixture"]]
        weight = {"surveillance": 5, "it": 2, "brand": 0.3}
        weights = [weight[p["profile"]] * (3 if p["segment"] == "key" else 1) for p in partners]

        def site_gstin(state):
            return self.gstin(state, self.pan("C", rng.choice(UPPER)))

        sai = self.by_pid[SAI_PAN]
        q = bom.quote(ANDHERI_SITE, set(sai["brands"]))
        install = a - timedelta(days=55)
        lines = [ln for ln in q["lines"] if ln["slot"] not in ANDHERI_MISSING]
        self.add_project(ANDHERI, sai, "Andheri office", site_gstin("27"), ANDHERI_SITE, "surveillance",
                         a - timedelta(days=110), install, "won", q["hardware_total"] + q["recurring_total"])
        for ln in lines:
            self.installed.append((ANDHERI, ln["sku"], ln["qty"], install.isoformat(),
                                   add_months(install, 12).isoformat()))
            self.line(SAI_PAN, install - timedelta(days=6), ln["sku"], ln["qty"])

        for i in range(2, max(10, round(N_PROJECTS * self.scale)) + 1):
            p = rng.choices(partners, weights)[0]
            template = "surveillance" if p["profile"] != "it" else rng.choice(["workstation", "server_room"])
            city = next(c for c in CITIES if c[0] == p["city"])
            area = rng.choice(AREAS[p["city"]])
            status = _pick(rng, (("won", .80), ("registered", .12), ("expired", .08)))
            if status == "won":
                install = self.day(a - timedelta(days=900), a - timedelta(days=7))
                registered = install - timedelta(days=rng.randint(20, 80))
            elif status == "registered":
                registered = self.day(a - timedelta(days=60))
                install = registered + timedelta(days=rng.randint(14, 90))
            else:
                registered = self.day(a - timedelta(days=500), a - timedelta(days=100))
                install = registered + timedelta(days=rng.randint(14, 90))
            pid = f"PRJ-{i:06d}"
            if template == "surveillance":
                cams = min(400, max(4, round(rng.lognormvariate(3.3, 0.7))))
                site = {"cameras": cams, "floors": rng.randint(1, max(1, min(8, cams // 15))),
                        "retention_days": rng.choice([7, 15, 30, 30, 30, 45, 60, 90]), "is_government": rng.random() < 0.12,
                        "site_type": rng.choice(["office", "retail", "warehouse", "school", "hospital", "factory", "hotel"])}
                site["desc"] = (f"{site['site_type']}, {site['floors']} floors, {cams} cameras, "
                                f"{site['retention_days']}-day recording"
                                + (", government site" if site["is_government"] else ""))
                legacy = site["is_government"] and rng.random() < 0.3  # installed before the STQC rule: uncertified
                q = bom.quote({**site, "is_government": False} if legacy else site, set(p["brands"]))
                hw = [ln for ln in q["lines"] if not ln["recurring"]]
                value = q["hardware_total"] + q["recurring_total"]
                drop = {"cabling": .5, "ups": .3, "display": .25, "poe_switch": .1, "storage_hdd": .05}
                hw = [ln for ln in hw if rng.random() >= drop.get(ln["slot"], 0)]
            else:
                legacy = False
                site = {"site_type": "office", "floors": rng.randint(1, 4), "is_government": False,
                        "desc": f"{template.replace('_', ' ')}, {area}"}
                hw = self.other_template(template, p)
                value = sum(ln["line_value"] for ln in hw)
            self.add_project(pid, p, f"{area} {site['site_type']}", site_gstin(city[1]), site, template,
                             registered, install, status, value)
            if status != "won":
                continue
            years = 3 if template == "server_room" else 1
            for ln in hw:
                sku = ln["sku"]
                if template == "surveillance" and legacy and install < STQC_FROM and BY_SKU[sku]["component"] == "ip_camera":
                    sku = "DAH-" + sku.split("-", 1)[1]   # bought before the rule: the uncertified equivalent
                self.installed.append((pid, sku, ln["qty"], install.isoformat(),
                                       add_months(install, 12 * years).isoformat()))
            hardware = sum(ln["line_value"] for ln in hw)
            if template != "workstation" and rng.random() < (0.45 if template == "surveillance" else 0.6):
                amc = "AMC-CCTV-COMP-12" if template == "surveillance" else "AMC-DC-COMP-12"
                self.chain(p, pid, "amc", amc, max(1, math.ceil(hardware / 100_000)), install)
            if template == "surveillance" and rng.random() < 0.2:
                self.chain(p, pid, "monitoring", "ZIC-MON-12", site["cameras"], install)

    def add_project(self, pid, p, end_customer, end_customer_id, site, template, registered, install, status, value):
        expires = registered + timedelta(days=bom.PROTECTION_DAYS)
        if status == "registered" and value > bom.VERIFY_ABOVE:
            status = "pending_verification"
        self.projects.append((pid, p["pid"], end_customer, end_customer_id, site["desc"], site["site_type"], template,
                              site.get("cameras"), site.get("floors"), site.get("retention_days"),
                              int(site["is_government"]), install.isoformat(), registered.isoformat(),
                              expires.isoformat(), status, round(value, 2)))

    def other_template(self, template, p):
        """Server-room and workstation installs: a random subset of the template's hardware slots."""
        rng = self.rng
        picks = {"server_room": [("rack", "GEN-RACK-24U", 1), ("server", None, 2), ("network_switch", "GEN-SW-M24", 2),
                                 ("storage_ssd", None, 4), ("cabling", "HON-C6A305", 3), ("ups", "GEN-UPS-ON6K", 1),
                                 ("cooling", "GEN-COOL-PAC35", 1), ("display", None, 1)],
                 "workstation": [("pc", None, 20), ("display", None, 20), ("ups", "GEN-UPS-LI1000", 20),
                                 ("storage_flash", None, 20), ("cabling", "HON-C6U305", 2)]}[template]
        lines = []
        for cat, sku, qty in picks:
            if rng.random() < 0.7:
                sku = sku or self.sku_of(self.pools[cat])
                if BY_SKU[sku]["brand"] in UNRESTRICTED_BRANDS or BY_SKU[sku]["brand"] in p["brands"]:
                    lines.append({"sku": sku, "qty": qty, "line_value": partner_price(BY_SKU[sku], p["segment"]) * qty})
        return lines

    def chain(self, p, project_id, kind, sku, qty, start):
        """Yearly service contract from install, renewed with P = 0.75 while it starts before as_of."""
        value = round(partner_price(BY_SKU[sku], p["segment"]) * qty, 2)
        while start < self.as_of:
            end = add_months(start, BY_SKU[sku]["term_months"])
            self.annuity.append((p["pid"], project_id, sku, kind, p["pid"], start.isoformat(), end.isoformat(), value))
            if self.rng.random() >= 0.75:
                break
            start = end

    def gap_truth(self):
        amc = {row[1] for row in self.annuity if row[3] == "amc"}
        big = [r[0] for r in self.projects if r[6] == "surveillance" and r[14] == "won" and (r[7] or 0) >= 40
               and r[0] not in amc]
        self.truth["solution_gaps"] = [{"name": "camera_projects_40plus_no_amc", "slot": "amc", "projects": big}]

    # ------------------------------------------------------------ ERP cards, invoices, payments

    def division_name(self, name, division):
        rng = self.rng
        if division == "market_entry":
            return name.replace("Pvt Ltd", rng.choice(["Pvt Ltd", "Pvt. Ltd.", "Private Limited"]))
        if division == "brand":
            return f"M/s {name}" if rng.random() < 0.5 else name
        return name.upper().replace("PRIVATE LIMITED", "PVT LTD")

    def noisy(self, name, city):
        rng = self.rng
        for op in rng.sample(["typo", "city", "legal", "prefix", "case"], rng.randint(1, 2)):
            if op == "typo":
                words = name.split()
                i = rng.choice([k for k, w in enumerate(words) if len(w) >= 5] or [0])
                w = words[i]
                j = rng.randrange(1, max(2, len(w) - 1))
                words[i] = rng.choice([w[:j] + w[j + 1:], w[:j] + w[j] + w[j:], w[:j - 1] + w[j] + w[j - 1] + w[j + 1:]])
                name = " ".join(words)
            elif op == "city":
                name = rng.choice([f"{name} - {city} Branch", f"{name} ({city})"])
            elif op == "legal":
                name = name.replace("Pvt Ltd", rng.choice(["P Ltd", "Pvt. Ltd", "Private Ltd"])).replace("Ltd", "Limited", 1)
            elif op == "prefix":
                name = f"M/s. {name}"
            else:
                name = name.upper()
        return name

    def card(self, p, division, name, gstin, pan, pin):
        code = DIVISIONS[division][0]
        self.numbers[division] += 1
        c = {"src": src_id(code, f"C{self.numbers[division]:05d}"), "number": f"C{self.numbers[division]:05d}",
             "pid": p["pid"], "division": division, "name": name, "gstin": gstin, "pan": pan, "pin": pin,
             "city": p["city"], "state": p["state"], "type": "Person" if p["const"] == "P" else "Company",
             "id": self.guid()}
        self.cards[(p["pid"], division)].append(c)
        return c

    def guid(self):
        return str(uuid.UUID(int=self.rng.getrandbits(128), version=4))

    def build_cards(self):
        rng = self.rng
        self.numbers, self.cards = defaultdict(int), defaultdict(list)
        self.dups, self.typos = [], []
        pin_of = {g: pin for p in self.parties for _, g, _, pin, _ in p["sites"]}
        for p in self.parties:
            divisions = sorted({division_of(s) for _, s, _ in self.events[p["pid"]]})
            if p["pid"] == SAI_PAN:
                for division, name, gstin, pan in SAI_CARDS:
                    self.card(p, division, name, gstin, pan, SAI_PIN)
                continue
            for division in divisions:
                gstin = rng.choice(p["regs"])[0] if p["segment"] == "key" else p["regs"][0][0]
                kind = _pick(rng, (("gstin", .88), ("pan_only", .10), ("no_tax_id", .02)))
                self.card(p, division, self.division_name(p["name"], division),
                          gstin if kind == "gstin" else None,
                          p["pid"] if kind == "pan_only" or (kind == "gstin" and rng.random() < 0.7) else None,
                          pin_of[gstin] if kind == "gstin" else p["sites"][0][3])
        whale = self.truth["decoys"][0]["party_id"]
        base = [k for k, v in self.cards.items() if k[0] not in (SAI_PAN, SHREE_PAN, whale)]
        for pid, division in sorted(rng.sample(base, round(DUP_SHARE * len(base) / (1 - DUP_SHARE)))):
            p, kind = self.by_pid[pid], _pick(rng, DUP_KINDS)
            gstin, state = rng.choice(p["regs"])
            name = self.noisy(self.division_name(p["name"], division), next(s[4] for s in p["sites"] if s[1] == gstin))
            raw_gstin = {"gstin_other": gstin, "gstin_typo": self.typo(gstin)}.get(kind)
            c = self.card(p, division, name, raw_gstin, p["pid"] if kind == "pan_only" else None, pin_of[gstin])
            self.dups.append({"src_id": c["src"], "party_id": pid, "tax_ids": kind, "raw_name": name})
            if kind == "gstin_typo":
                self.typos.append({"src_id": c["src"], "raw_gstin": raw_gstin, "correct_gstin": gstin})
        sai_brand = self.cards[(SAI_PAN, "brand")][0]
        self.typos.insert(0, {"src_id": sai_brand["src"], "raw_gstin": SAI_TYPO, "correct_gstin": SAI_GSTIN})

    def typo(self, gstin):
        """One digit of the embedded PAN mistyped: the check character always catches a single substitution."""
        while True:
            i = self.rng.randint(7, 10)
            t = gstin[:i] + self.rng.choice([d for d in string.digits if d != gstin[i]]) + gstin[i + 1:]
            if t[2:12] not in self.pans and not ids.valid_gstin(t):
                return t

    def build_invoices(self):
        rng = self.rng
        self.invoices = []
        for p in self.parties:
            groups = defaultdict(list)
            for d, sku, qty in sorted(self.events[p["pid"]]):
                groups[(d, division_of(sku))].append((sku, qty))
            invs = []
            for (d, division), lines in sorted(groups.items()):
                cards = self.cards[(p["pid"], division)]
                c = cards[1] if len(cards) > 1 and rng.random() < 0.3 else cards[0]
                priced = []
                for sku, qty in lines:
                    unit = partner_price(BY_SKU[sku], p["segment"])
                    priced.append((sku, qty, unit, round(unit * qty, 2), round((BY_SKU[sku]["list_price"] - unit) * qty, 2)))
                invs.append({"card": c, "date": d, "due": d + timedelta(days=p["terms"]), "lines": priced,
                             "net": round(sum(x[3] for x in priced), 2), "paid": None})
            self.pay(p, invs)
            self.invoices += invs

    def pay(self, p, invs):
        """Good payers settle near the due date (never > 25 days late); slow payers leave everything from one
        invoice at least 35 days past due onwards unpaid, so their oldest unpaid item is > 30 days overdue."""
        rng = self.rng
        open_from = len(invs)
        if p["slow"]:
            late = [i for i, v in enumerate(invs) if v["due"] <= self.as_of - timedelta(days=35)]
            open_from = late[-1] if late else len(invs)
        for i, v in enumerate(invs):
            if i >= open_from:
                continue
            delay = rng.randint(30, 70) if p["slow"] else round(p["delay"] + (0 if p["fixture"] else rng.gauss(0, 3)))
            paid = max(v["date"] + timedelta(days=1), v["due"] + timedelta(days=min(25, delay) if not p["slow"] else delay))
            v["paid"] = paid if paid < self.as_of else None

    def credit(self):
        rows = []
        by_party = defaultdict(list)
        for v in self.invoices:
            by_party[v["card"]["pid"]].append(v)
        year_ago = self.as_of - timedelta(days=365)
        for p in self.parties:
            invs = by_party[p["pid"]]
            gross = [round(v["net"] * (1 + GST_PCT / 100), 2) for v in invs]
            utilised = round(sum(g for v, g in zip(invs, gross, strict=True) if v["paid"] is None), 2)
            overdue = max([(self.as_of - v["due"]).days for v in invs if v["paid"] is None and v["due"] < self.as_of],
                          default=0)
            monthly = sum(g for v, g in zip(invs, gross, strict=True) if v["date"] >= year_ago) / 12
            # 1.5 months of sales, but never below today's open receivables + 10%: 30-60-day terms plus late payers
            # often carry more than 1.5 months open; only the planted ~2% below are over their limit
            limit = max(50_000, math.ceil(max(monthly * 1.5, utilised * 1.1) / 10_000) * 10_000)
            if p["pid"] == SAI_PAN:
                limit = 1_500_000
            elif not p["fixture"] and utilised and self.rng.random() < 0.02:
                limit = math.floor(utilised * 0.9)            # over limit
            rows.append((p["pid"], float(limit), utilised, overdue, 0))
        return rows

    # ------------------------------------------------------------ catalogue-side tables

    def authorise(self):
        """All verified brands in the partner's GST states ('*' for key partners); ~15% of partners lack
        Honeywell and/or Super Micro."""
        rng = self.rng
        for p in self.parties:
            brands = set(VERIFIED_BRANDS)
            if p["kind"] == "partner" and not p["fixture"] and rng.random() < 0.15:
                brands -= _pick(rng, (({"Honeywell"}, .5), ({"Super Micro"}, .3), ({"Honeywell", "Super Micro"}, .2)))
            p["brands"] = sorted(brands)

    def inventory(self):
        rng = self.rng
        protected = set(PATTERNS[0][2])        # Honeywell cabling: the demo card must stay in stock
        rows = []
        for s in SKUS:
            if s["recurring"]:
                continue
            on_hand, inbound = rng.randint(5, 600), rng.randint(20, 200) if rng.random() < 0.15 else 0
            if s["sku"] not in protected and rng.random() < 0.07:
                on_hand, inbound = 0, rng.randint(20, 200) if rng.random() < 0.5 else 0
            ageing = rng.randint(121, 300) if rng.random() < 0.08 else rng.randint(5, 110)
            rows.append((s["sku"], on_hand, inbound, ageing))
        return rows

    def schemes(self):
        rng = self.rng
        quarters = [add_months(self.as_of.replace(day=1), -3 * k - (self.as_of.month - 1) % 3) for k in range(-1, 4)]
        rows = [("Honeywell", "cabling", 2.0, quarters[1], add_months(quarters[1], 3) - timedelta(days=1)),
                ("Kaspersky", None, 3.0, quarters[1], add_months(quarters[1], 3) - timedelta(days=1))]
        cats = sorted({(s["brand"], s["category"]) for s in SKUS if s["brand"] in VERIFIED_BRANDS})
        while len(rows) < 25:
            brand, cat = rng.choice(cats)
            q = rng.choice(quarters)
            rows.append((brand, cat if rng.random() < 0.7 else None, round(rng.uniform(0.5, 4.0), 1), q,
                         add_months(q, 3) - timedelta(days=1)))
        return [(b, c, pct, s.isoformat(), e.isoformat()) for b, c, pct, s, e in rows]

    def subscriptions(self):
        """Licences and filters from their invoice lines, plus project AMC and monitoring contracts."""
        rng = self.rng
        partners_by_branch = defaultdict(list)
        for p in self.parties:
            if p["kind"] == "partner":
                partners_by_branch[p["branch"]].append(p["pid"])
        rows = []
        for v in self.invoices:
            p = self.by_pid[v["card"]["pid"]]
            for sku, _, _, net, _ in v["lines"]:
                kind = {"endpoint_security": "licence", "air_filter": "filter"}.get(BY_SKU[sku]["category"])
                if not kind:
                    continue
                reseller = p["pid"] if p["kind"] == "partner" else (
                    rng.choice(partners_by_branch[p["branch"]]) if rng.random() < 0.4 else None)
                rows.append((p["pid"], None, sku, kind, reseller, v["date"].isoformat(),
                             add_months(v["date"], BY_SKU[sku]["term_months"]).isoformat(), net))
        rows += self.annuity
        return [(f"SUB-{i:06d}", *r) for i, r in enumerate(sorted(rows, key=lambda r: (r[5], r[0], r[2])), 1)]

    # ------------------------------------------------------------ output

    def bc_documents(self):
        """{division: (company, customers, items, salesInvoices)} in BC API v2.0 shape."""
        stamp = f"{self.as_of.isoformat()}T00:00:00Z"
        out = {}
        for division, (_, name) in DIVISIONS.items():
            items = {s["sku"]: {"id": self.guid(), "number": s["sku"], "displayName": s["name"],
                                "type": "Service" if s["recurring"] else "Inventory", "itemCategoryCode": s["category"],
                                "unitPrice": s["list_price"], "unitCost": round(s["list_price"] * (1 - s["gm_pct"] / 100), 2),
                                "baseUnitOfMeasureCode": "PCS", "blocked": False, "lastModifiedDateTime": stamp}
                     for s in SKUS if division_of(s["sku"]) == division}
            customers = [{"id": c["id"], "number": c["number"], "displayName": c["name"], "type": c["type"],
                          "city": c["city"], "state": ids.STATES[c["state"]], "country": "IN", "postalCode": c["pin"],
                          "currencyCode": "INR", "gstCustomerType": "Registered" if c["gstin"] else "Unregistered",
                          "gstRegistrationNo": c["gstin"], "panNo": c["pan"], "panStatus": "" if c["pan"] else "PANNOTAVBL",
                          "blocked": " ", "lastModifiedDateTime": stamp}
                         for cards in self.cards.values() for c in cards if c["division"] == division]
            out[division] = ({"id": self.guid(), "name": name, "displayName": name}, customers, list(items.values()), [])
        n = defaultdict(int)
        item_ids = {d: {i["number"]: i["id"] for i in docs[2]} for d, docs in out.items()}
        for v in sorted(self.invoices, key=lambda v: (v["date"], v["card"]["src"])):
            division, c = v["card"]["division"], v["card"]
            items = item_ids[division]
            n[division] += 1
            doc, tax = self.guid(), round(v["net"] * GST_PCT / 100, 2)
            lines = [{"id": self.guid(), "documentId": doc, "sequence": 10_000 * k, "itemId": items[sku], "lineType": "Item",
                      "lineObjectNumber": sku, "description": BY_SKU[sku]["name"], "unitOfMeasureCode": "PCS",
                      "quantity": qty, "unitPrice": unit, "discountAmount": disc, "amountExcludingTax": net,
                      "taxPercent": GST_PCT, "amountIncludingTax": round(net * (1 + GST_PCT / 100), 2)}
                     for k, (sku, qty, unit, net, disc) in enumerate(v["lines"], 1)]
            paid = v["paid"].isoformat() if v["paid"] else None
            out[division][3].append({
                "id": doc, "number": f"PSI-{DIVISIONS[division][0]}-{n[division]:06d}", "invoiceDate": v["date"].isoformat(),
                "postingDate": v["date"].isoformat(), "dueDate": v["due"].isoformat(), "customerId": c["id"],
                "customerNumber": c["number"], "customerName": c["name"], "currencyCode": "INR",
                "status": "Paid" if paid else "Open", "totalAmountExcludingTax": v["net"], "totalTaxAmount": tax,
                "totalAmountIncludingTax": round(v["net"] + tax, 2), "remainingAmount": 0.0 if paid else round(v["net"] + tax, 2),
                "closedAtDate": paid, "lastModifiedDateTime": f"{(v['paid'] or v['date']).isoformat()}T00:00:00Z",
                "salesInvoiceLines": lines})
        return out


def _seal(data_dir: Path, truth: dict) -> str:
    """Write the truth and its SHA-256 (sha256sum format) before anything reads the world."""
    raw = json.dumps(truth, sort_keys=True, separators=(",", ":")).encode()
    digest = hashlib.sha256(raw).hexdigest()
    (data_dir / "truth.sealed.json").write_bytes(raw)
    (data_dir / "truth.sha256").write_text(f"{digest}  truth.sealed.json\n")
    return digest


def _write_bc(folder: Path, docs: dict) -> None:
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)

    def dump(path, rows):
        path.write_text(json.dumps({"value": rows}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    dump(folder / "companies.json", [company for company, *_ in docs.values()])
    for company, customers, items, invoices in docs.values():
        (folder / company["id"]).mkdir()
        dump(folder / company["id"] / "customers.json", customers)
        dump(folder / company["id"] / "items.json", items)
        dump(folder / company["id"] / "salesInvoices.json", invoices)


def generate(con: sqlite3.Connection, data_dir=DATA_DIR, *, seed: int = 42, as_of: str = AS_OF,
             scale: float = 1.0) -> World:
    """Build the world; needs db.init and catalog.load_catalog first. Writes data_dir/truth.sealed.json,
    data_dir/truth.sha256 (first), data_dir/bc/ and the non-ERP tables. scale shrinks volumes for tests."""
    data_dir = Path(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    g = _Gen(seed, as_of, scale)
    g.build_parties()
    g.authorise()
    g.background()
    g.sai_history()
    g.plant_pairs()
    g.plant_filters()
    g.renew_licences()
    g.plant_decoys()
    g.build_projects()
    g.pattern_truth()
    g.gap_truth()
    g.build_cards()
    g.build_invoices()
    subs, credit, inventory, schemes = g.subscriptions(), g.credit(), g.inventory(), g.schemes()
    cutoff, test_start, test_end = windows(g.as_of)
    # The generator keys parties on PAN internally; the database never does. A PAN is personal data for a
    # proprietor (DPDP), so party_id is an opaque surrogate and the PAN lives only inside the GSTINs.
    sid = {p["pid"]: f"P{i:06d}" for i, p in enumerate(g.parties, 1)}

    def remap(o):
        if isinstance(o, dict):
            return {k: remap(v) for k, v in o.items()}
        if isinstance(o, list):
            return [remap(v) for v in o]
        return sid.get(o, o) if isinstance(o, str) else o

    truth = {"provenance": "synthetic", "seed": seed, "as_of": as_of, "train_end": cutoff.isoformat(),
             "test_window": [test_start.isoformat(), test_end.isoformat()], **g.truth,
             "identity": {"src_party": {c["src"]: c["pid"] for cards in g.cards.values() for c in cards},
                          "duplicates": g.dups, "gstin_typos": g.typos}}
    digest = _seal(data_dir, remap(truth))
    _write_bc(data_dir / "bc", g.bc_documents())

    auth = [(sid[p["pid"]], b, t) for p in g.parties if p["kind"] == "partner" for b in p["brands"]
            for t in (["*"] if p["segment"] == "key" else sorted({s for _, s in p["regs"]}))]
    with con:
        con.executemany("INSERT INTO party VALUES (?,?,?,?,?,?,?,?,?,?)",
                        [(sid[p["pid"]], p["name"], p["const"], int(p["const"] == "P"), p["kind"], p["segment"], p["city"],
                          p["owner"], p["branch"], p["opted_in"]) for p in g.parties])
        con.executemany("INSERT INTO registration VALUES (?,?,?)",
                        [(gstin, sid[p["pid"]], state) for p in g.parties for gstin, state in p["regs"]])
        con.executemany("INSERT INTO site VALUES (?,?,?,?,?)", g.sites)
        con.executemany(f"INSERT INTO project VALUES ({','.join('?' * 16)})", [(r[0], sid[r[1]], *r[2:]) for r in g.projects])
        con.executemany("INSERT INTO installed_base (project_id, sku, qty, install_date, warranty_end) VALUES (?,?,?,?,?)",
                        g.installed)
        con.executemany("INSERT INTO subscription VALUES (?,?,?,?,?,?,?,?,?)",
                        [(r[0], sid[r[1]], r[2], r[3], r[4], sid.get(r[5]), *r[6:]) for r in subs])
        con.executemany("INSERT INTO credit VALUES (?,?,?,?,?)", [(sid[r[0]], *r[1:]) for r in credit])
        con.executemany("INSERT INTO inventory VALUES (?,?,?,?)", inventory)
        con.executemany("INSERT INTO oem_scheme (brand, category, rebate_pct, start_date, end_date) VALUES (?,?,?,?,?)",
                        schemes)
        con.executemany("INSERT INTO partner_authorisation VALUES (?,?,?)", auth)

    counts = {"parties": len(g.parties), "proprietors": sum(p["const"] == "P" for p in g.parties),
              "registrations": sum(len(p["regs"]) for p in g.parties), "sites": len(g.sites),
              "bc_customers": sum(len(v) for v in g.cards.values()), "planted_duplicates": len(g.dups),
              "gstin_typos": len(g.typos), "invoices": len(g.invoices), "invoice_lines": sum(len(v["lines"]) for v in g.invoices),
              "projects": len(g.projects), "installed_base": len(g.installed), "subscriptions": len(subs),
              "overdue_30": sum(r[3] > 30 for r in credit), "out_of_stock": sum(r[1] == 0 for r in inventory),
              "oem_schemes": len(schemes), "authorisations": len(auth)}
    return World(seed, as_of, scale, counts, digest, SELLERS,
                 {"sai": sid[SAI_PAN], "sai_typo_gstin": SAI_TYPO, "sai_gstin": SAI_GSTIN, "shree": sid[SHREE_PAN],
                  "andheri": ANDHERI})
