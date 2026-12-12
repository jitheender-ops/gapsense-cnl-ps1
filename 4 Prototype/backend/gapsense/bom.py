"""Partner BOM builder (deck slide 6, A3): site text -> sized, partner-safe surveillance BOM -> registration.

Sizing follows research_notes/.../bom_sizing_and_templates.md (Q1-Q3). Partner-facing lines carry the
partner price only: never gm_pct, discount floors, rebates or OEM-confidential fields.
"""
import re
import sqlite3
from datetime import date, timedelta
from math import ceil

from . import ids
from .catalog import BY_SKU, SKUS, TEMPLATES, UNRESTRICTED_BRANDS, partner_price

# sizing constants (note Q1-Q3; all planning assumptions)
MBPS_PER_MP_H265 = 0.75      # 2MP 1.5, 4MP 3, 8MP 6 Mbps at 15 fps; H.264 ~2x
GB_PER_MBPS_DAY = 10.8       # 1 Mbps for 24 h = 10.8 GB
STORAGE_OVERHEAD = 1.10      # formatting and filesystem overhead
NVR_GROWTH = 1.2             # channel headroom
NVR_BW_HEADROOM = 1.25       # incoming Mbps >= sum of bitrates x 1.25
POE_HEADROOM = 1.25          # midpoint of the 20-30% convention
CABLE_SLACK = 1.10
BOX_M = 305
UPS_PF, UPS_HEADROOM = 0.8, 1.25
INVERTER_EFF, BATTERY_DOD = 0.85, 0.8
NVR_BASE_W, DISK_W, MONITOR_W, AGG_SWITCH_W = 25, 7, 30, 15
AMC_PCT = 0.10               # comprehensive AMC, % of hardware a year (note Q4: 8-12%, assumption)
PARTNER_RECURRING_SHARE = 0.20  # partner's share of annuity lines (A7 annuity margin, assumption)
MAX_NVRS = 64                # beyond this a site is a central-storage (SAN) design, not NVRs
UPLINK_M = 30                # per inter-floor uplink, not in the box count (note Q3)

DEFAULTS = {"site_type": "office", "floors": 1, "retention_days": 30, "hours_per_day": 24, "resolution_mp": 4,
            "codec": "H.265", "is_government": False, "outdoor_cameras": 0, "avg_run_m": 40, "backup_min": 30}
LIMITS = {"cameras": (1, 2000), "floors": (1, 100), "retention_days": (1, 365), "hours_per_day": (1, 24),
          "avg_run_m": (1, 300), "backup_min": (5, 480)}
RESOLUTIONS = (2, 4, 5, 8)

# ---------------------------------------------------------------- parsing

_UNITS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
          "seventeen eighteen nineteen").split()
_TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
_NUMBER = {**{w: i for i, w in enumerate(_UNITS)}, **{w: 20 + 10 * i for i, w in enumerate(_TENS)}, "fourty": 40}
_SCALE = {"dozen": 12, "hundred": 100, "thousand": 1000}
_NUM_WORD = "|".join([*_NUMBER, *_SCALE])
_NUM_RUN = re.compile(rf"\b(?:{_NUM_WORD})(?:(?:\s+|-)(?:and\s+)?(?:{_NUM_WORD}))*\b")


def _words_to_digits(run: str) -> str:
    """'forty five' -> '45', 'one hundred and twenty' -> '120', 'two dozen' -> '24'; 'two three' -> '2 3'."""
    out, cur, total, last = [], 0, 0, None
    for w in re.split(r"[\s-]+", run):
        if w == "and":
            continue
        if w in _SCALE:
            if _SCALE[w] == 1000:
                total, cur = total + max(cur, 1) * 1000, 0
            else:
                cur = max(cur, 1) * _SCALE[w]
        else:
            n = _NUMBER[w]
            if last is not None and not (last in _TENS and n < 10) and last not in _SCALE:
                out.append(str(total + cur))           # two adjacent numbers, not one compound
                cur = total = 0
            cur += n
        last = w
    return " ".join([*out, str(total + cur)])


_SITE_TYPES = [("hospital", r"hospital|clinic"), ("school", r"school|college|university|campus"),
               ("warehouse", r"warehouse|godown|logistics"), ("factory", r"factory|plant|manufactur\w*"),
               ("retail", r"retail|shop|store|mall|showroom"), ("bank", r"bank"), ("hotel", r"hotel"),
               ("residential", r"residential|apartment|society"), ("office", r"office")]
_GOVT = r"\b(govt|government|psu|municipal\w*|ministry|public sector|railways?|defen[cs]e|police|smart city|critical)\b"
_UNIT_DAYS = {"day": 1, "din": 1, "week": 7, "hafta": 7, "hafte": 7, "month": 30, "mahina": 30, "mahine": 30,
              "year": 365, "yr": 365, "saal": 365}
_UNIT = r"(day|din|week|hafta|hafte|month|mahina|mahine|year|yr|saal)s?"
_CAM = r"(?:(?:cam(?!p)[a-z]*|cctvs?)\b|कैमर[ाे]|కెమెరా)"     # camera, cams, typos (camras), CCTV, Hindi, Telugu


def _num(text, *patterns):
    """Integer from the first pattern that matches, else None."""
    for pattern in patterns:
        if m := re.search(pattern, text):
            return int(m.group(1))
    return None


def parse_site(text: str) -> dict:
    """'office, 3 floors, 40 cameras, 30-day recording, government site' -> validated site dict.

    Fields not mentioned take DEFAULTS and are listed in site['assumed']. Raises ValueError with a
    message a partner can act on.
    """
    if not text or not text.strip():
        raise ValueError("Describe the site, e.g. 'office, 3 floors, 40 cameras, 30-day recording'")
    t = text.lower()
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)                          # 1,200 -> 1200
    # Quantities have <= 4 digits and a PIN code 6. Longer runs are refused before the patterns run: two adjacent
    # \d+ groups in the camera pattern backtrack cubically, and 2,000 digits took ~15 s of CPU (ReDoS).
    if re.search(r"\d{7}", t):
        raise ValueError("Numbers in the description are too long; use the structured fields")
    t = _NUM_RUN.sub(lambda m: _words_to_digits(m.group(0)), t)
    # Indian scale words: '1 lakh cameras' is 100000 (then refused by the limit), not '1 camera'
    t = re.sub(r"(\d+(?:\.\d+)?)\s*(lakhs?|lacs?|crores?|cr)\b",
               lambda m: str(round(float(m.group(1)) * (10**7 if m.group(2).startswith("cr") else 10**5))), t)
    site = {"desc": text.strip()}

    outdoor, indoor = _num(t, r"(\d+)\s*outdoor"), _num(t, r"(\d+)\s*indoor")
    # Per-floor counts first: '15 cameras on each floor, 3 floors', '10 cameras per floor', '4 floors x 10 cameras'.
    per_floor = _num(t, r"(?<![\d.])(\d+)\s*" + _CAM + r"\s*(?:on\s+|in\s+)?(?:each|every|per|a)\s+(?:floor|storey|level)")
    floors_for_cams = _num(t, r"(\d+)\s*-?\s*(?:fl(?:oo|o|ou)rs?|stor(?:e)?ys?|stories|levels?)\b")
    if per_floor is None and (m := re.search(r"(\d+)\s*(?:floors?|storeys?|levels?)\s*(?:x|×|\*|with)\s*(\d+)\s*" + _CAM, t)):
        per_floor, floors_for_cams = int(m.group(2)), int(m.group(1))
    cams = _num(t, r"(?<![\d.])(\d+)\s*\+?\s*-?\s*(?:x\s*)?(?:nos?\.?\s*(?:of\s+)?)?(?:(?:\d+\s*mp|4k)\s+)?"
                   r"(?:(?!(?:fl(?:oo|o|ou)rs?|stor\w*|levels?|days?|weeks?|months?|years?|indoor|outdoor|hours?|min\w*|mp|k|p)\b)"
                   r"[a-z]+\s+){0,2}" + _CAM,
                r"\bcam(?:era)?s?\s*(?:count)?\s*[:=(-]?\s*(\d+)\b(?!\s*-?\s*(?:fl|stor|level|day|week|month|year|mp|h\b|hours?|min))")
    basements = _num(t, r"(\d+)\s*basements?") or (1 if re.search(r"\bbasement\b", t) else 0)
    if per_floor is not None:
        cams = per_floor * ((floors_for_cams or 1) + (basements if floors_for_cams else 0))   # each level, basement too
    elif cams is not None and (m := re.search(r"(\d+)\s*(?:buildings?|blocks?|wings?|towers?|branch(?:es)?|sites?|shops?|stores?)"
                                              r"\b[^.;]{0,30}?\b" + str(cams) + r"\s*" + _CAM + r"\s*(?:in\s+)?each\b", t)):
        cams *= int(m.group(1))                                   # '2 buildings with 40 cameras each'

    if cams is None and (outdoor or indoor):
        cams = (outdoor or 0) + (indoor or 0)
    if cams is None and re.search(r"\d\.\d+\s*(?:x\s*)?" + _CAM, t):
        raise ValueError("The camera count must be a whole number, e.g. '40 cameras'")
    if cams is None:
        raise ValueError("Say how many cameras, e.g. '40 cameras'")
    site["cameras"] = cams
    if outdoor is not None:
        site["outdoor_cameras"] = outdoor

    floors = _num(t, r"(\d+)\s*-?\s*(?:fl(?:oo|o|ou)rs?|stor(?:e)?y|stor(?:e)?ys|stories|levels?)\b")
    if floors is None and (g := _num(t, r"\bg\s*\+\s*(\d+)")) is not None:
        floors = g + 1
    if floors is None and re.search(r"single[- ]floor|ground floor only", t):
        floors = 1
    if floors is not None and basements:
        floors += basements                                              # 'basement + 4 floors' is 5 levels to cover
    if floors is not None:
        site["floors"] = floors

    m = (re.search(r"(?<![\d.])(\d+(?:\.\d+)?)\s*-?\s*" + _UNIT + r"\s*(?:of\s+)?(?:recording|retention|storage|archiv\w*|footage|backup)", t)
         or re.search(r"(?:recording|retention|storage|record|keep|footage)\D{0,20}?(\d+(?:\.\d+)?)\s*-?\s*" + _UNIT + r"\b", t)
         or re.search(r"(?<![\d.])(\d+(?:\.\d+)?)\s*-?\s*" + _UNIT + r"\b", t))    # a bare '90 days' on a site brief is the retention
    if m:
        site["retention_days"] = round(float(m.group(1)) * _UNIT_DAYS[m.group(2)])

    if re.search(r"24\s*[x/×]\s*7", t):
        site["hours_per_day"] = 24
    elif (h := _num(t, r"(\d+)\s*(?:h|hrs?|hours?)\s*(?:of\s+recording\s+)?(?:/|a|per)\s*day")) is not None:
        site["hours_per_day"] = h

    if (mp := _num(t, r"(\d+)\s*-?\s*mp\b")) is not None:
        site["resolution_mp"] = mp
    elif re.search(r"\b4k\b|\b2160p\b", t):
        site["resolution_mp"] = 8
    elif re.search(r"\b1080p\b|full ?hd", t):
        site["resolution_mp"] = 2
    if m := re.search(r"h\.?\s*26([45])", t):
        site["codec"] = f"H.26{m.group(1)}"

    site["is_government"] = bool(re.search(_GOVT, re.sub(r"\b(?:not|non|no)[\s-]*(?:a\s+)?(?:govt|government|psu)\b", "", t)))
    if site_type := next((name for name, pat in _SITE_TYPES if re.search(rf"\b(?:{pat})", t)), None):
        site["site_type"] = site_type

    run = _num(t, r"(\d+)\s*m(?:etres?|eters?)?\s+(?:average\s+|avg\.?\s+)?(?:cable\s+)?runs?\b",
               r"(?:average|avg\.?)\s+(?:cable\s+)?run\D{0,10}?(\d+)\s*m")
    if run is not None:
        site["avg_run_m"] = run
    backup = _num(t, r"(\d+)\s*-?\s*min(?:ute)?s?\s+(?:of\s+)?(?:ups\s+)?(?:backup|battery|runtime)",
                  r"(?:backup|runtime)\D{0,12}?(\d+)\s*min")
    if backup is None and (hrs := _num(t, r"(\d+)\s*-?\s*(?:h|hr|hour)s?\s+(?:of\s+)?(?:ups\s+)?(?:backup|runtime)")):
        backup = hrs * 60
    if backup is not None:
        site["backup_min"] = backup
    return normalise_site(site)


def normalise_site(site: dict) -> dict:
    """Fill defaults, coerce types and validate. Accepts parse_site output or structured API fields."""
    if site.get("cameras") in (None, ""):
        raise ValueError("Say how many cameras, e.g. '40 cameras'")
    out = {"desc": str(site.get("desc") or ""), "template": "surveillance"}
    assumed = [k for k in DEFAULTS if site.get(k) in (None, "")]
    for k, default in DEFAULTS.items():
        v = site.get(k)
        out[k] = default if v in (None, "") else v
    out["cameras"] = site["cameras"]
    try:
        for k in ("cameras", "floors", "retention_days", "hours_per_day", "resolution_mp", "outdoor_cameras",
                  "avg_run_m", "backup_min"):
            out[k] = int(out[k])
    except (TypeError, ValueError):
        raise ValueError(f"{k} must be a whole number (got {out[k]!r})") from None
    for k, (lo, hi) in LIMITS.items():
        if not lo <= out[k] <= hi:
            raise ValueError(f"{k.replace('_', ' ')} must be between {lo} and {hi} (got {out[k]})")
    if out["resolution_mp"] not in RESOLUTIONS:
        raise ValueError(f"resolution must be one of {', '.join(f'{r}MP' for r in RESOLUTIONS)} "
                         f"(got {out['resolution_mp']}MP)")
    out["codec"] = str(out["codec"]).upper().replace("H26", "H.26")
    if out["codec"] not in ("H.264", "H.265"):
        raise ValueError(f"codec must be H.264 or H.265 (got {out['codec']})")
    if not 0 <= out["outdoor_cameras"] <= out["cameras"]:
        raise ValueError(f"outdoor cameras must be between 0 and the camera count {out['cameras']}")
    out["is_government"] = bool(out["is_government"])
    out["site_type"] = str(out["site_type"])
    out["assumed"] = ", ".join(filter(None, [site.get("assumed", ""), *assumed]))  # kept on re-normalising
    if not out["desc"]:
        out["desc"] = (f"{out['site_type']}, {out['floors']} floors, {out['cameras']} cameras, "
                       f"{out['retention_days']}-day recording" + (", government site" if out["is_government"] else ""))
    return out


# ---------------------------------------------------------------- sizing

def _fmt(x):
    return f"{x:,.1f}".rstrip("0").rstrip(".")


def quote(site: dict, authorised_brands: set | None = None, stock: dict | None = None,
          segment: str = "long_tail") -> dict:
    """Full partner-safe BOM response (SPEC BomResponse): lines, totals, recurring share, warnings.

    authorised_brands: brands the partner may sell (None = all); placeholders and services are exempt.
    stock: {sku: units on hand + inbound}; items with none are never offered (A3). None = ignore stock.
    """
    site = normalise_site(site)
    warnings = []

    def pick(category, fits=lambda s: True, cost=lambda s: s["list_price"]):
        """Cheapest (by `cost`) allowed SKU of `category` that fits; None if nothing qualifies."""
        cands = [s for s in SKUS if s["category"] == category and fits(s)
                 and (authorised_brands is None or s["brand"] in UNRESTRICTED_BRANDS or s["brand"] in authorised_brands)
                 and (stock is None or stock.get(s["sku"], 0) > 0)
                 and (category != "ip_camera" or s["stqc"])]  # non-certified CCTV may not be sold from 1 Apr 2026
        return min(cands, key=lambda s: (cost(s), s["sku"]), default=None)

    lines = []

    def add(slot, s, qty, why):
        if stock is not None and qty > stock.get(s["sku"], 0):
            warnings.append(f"{s['name']}: {qty} needed, {stock.get(s['sku'], 0)} in stock or inbound")
        unit = partner_price(s, segment)
        lines.append({"slot": slot, "category": s["category"], "sku": s["sku"], "brand": s["brand"], "name": s["name"],
                      "qty": qty, "unit_price": unit, "line_value": round(unit * qty, 2),
                      "recurring": bool(s["recurring"]), "why": why})

    def missing(slot, reason):
        warnings.append(f"{slot.replace('_', ' ')}: {reason}")

    cams, floors, mp = site["cameras"], site["floors"], site["resolution_mp"]
    mbps = mp * MBPS_PER_MP_H265 * (2 if site["codec"] == "H.264" else 1)

    # 1 cameras: domes indoor, bullets outdoor; STQC-certified only for every new sale (A3, A4)
    cam_w = cam_class_w = 0
    for form, qty in (("dome", cams - site["outdoor_cameras"]), ("bullet", site["outdoor_cameras"])):
        if not qty:
            continue
        c = pick("ip_camera", lambda s, f=form: s["spec"]["mp"] == mp and s["spec"]["form"] == f)
        if c is None:
            missing("ip_camera", f"no STQC-certified {mp}MP {form} "
                    "camera from an authorised brand in stock")
            continue
        cam_w += qty * c["spec"]["watts"]
        cam_class_w = max(cam_class_w, c["spec"]["poe_class_w"])
        add("ip_camera", c, qty, f"{qty} {'indoor' if form == 'dome' else 'outdoor'} {mp}MP {form}s"
            + " (STQC-certified)")
    cam_class_w = cam_class_w or 15.4

    # 3 storage need first: it constrains the recorder
    hours = site["hours_per_day"]
    tb = cams * mbps * GB_PER_MBPS_DAY * site["retention_days"] * hours / 24 * STORAGE_OVERHEAD / 1000

    # 2 NVR: channels >= cams x 1.2, incoming >= sum bitrate x 1.25, bays x max disk >= TB; split if needed
    need_ch, need_bw = ceil(cams * NVR_GROWTH), cams * mbps * NVR_BW_HEADROOM
    standalone = [s for s in SKUS if s["category"] == "nvr" and not s["spec"].get("poe")]
    # fewest recorders the largest model allows on channels, bandwidth and storage; then try that many and a few more
    n_min = max(1, *(ceil(need / max(f(s) for s in standalone)) for need, f in (
        (need_ch, lambda s: s["spec"]["channels"]), (need_bw, lambda s: s["spec"]["mbps"]),
        (tb, lambda s: s["spec"]["bays"] * s["spec"]["max_disk_tb"]))))
    if n_min > MAX_NVRS:
        raise ValueError(f"This site needs about {tb:,.0f} TB of recording, more than {MAX_NVRS} recorders can hold. "
                         "Reduce the recording days or resolution, or ask CNL to size it as a central storage project")
    nvr = None
    for n_nvr in range(n_min, n_min + 3):
        nvr = pick("nvr", lambda s, k=n_nvr: not s["spec"].get("poe") and s["spec"]["channels"] >= ceil(need_ch / k)
                   and s["spec"]["mbps"] >= need_bw / k and s["spec"]["bays"] * s["spec"]["max_disk_tb"] >= tb / k)
        if nvr:
            break
    disks = 0
    if nvr is None:
        n_nvr = 0
        missing("nvr", "no recorder in stock fits the channels, bandwidth and storage")
    else:
        add("nvr", nvr, n_nvr, f"{cams} cams × {NVR_GROWTH} = {need_ch} channels, {cams} × {_fmt(mbps)} Mbps × "
            f"{NVR_BW_HEADROOM} = {_fmt(need_bw)} Mbps → {n_nvr} × {nvr['spec']['channels']}-ch "
            f"({nvr['spec']['mbps']} Mbps, {nvr['spec']['bays']} bays)")
        bays, max_disk = n_nvr * nvr["spec"]["bays"], nvr["spec"]["max_disk_tb"]
        hdd = pick("storage_hdd", lambda s: s["spec"]["tb"] <= max_disk and ceil(tb / s["spec"]["tb"]) <= bays,
                   cost=lambda s: (ceil(tb / s["spec"]["tb"]) * s["list_price"], ceil(tb / s["spec"]["tb"])))
        if hdd is None:
            missing("storage_hdd", f"no surveillance disk in stock fits {_fmt(tb)} TB in {bays} bays")
        else:
            disks = ceil(tb / hdd["spec"]["tb"])
            add("storage_hdd", hdd, disks, f"{cams} cams × {_fmt(mbps)} Mbps × {GB_PER_MBPS_DAY} GB × "
                f"{site['retention_days']} days" + (f" × {hours}/24 h" if hours != 24 else "")
                + f" × {STORAGE_OVERHEAD} = {_fmt(tb)} TB → {disks} × {hdd['spec']['tb']} TB")

    # 4 PoE switches: one set per floor sized on the busiest floor; aggregation switch if > 1 floor
    lit_floors, per_floor = min(floors, cams), ceil(cams / floors)
    budget = per_floor * cam_class_w * POE_HEADROOM

    def n_switch(s):
        return max(ceil(per_floor / s["spec"]["ports"]), ceil(budget / s["spec"]["budget_w"]))
    sw = pick("poe_switch", cost=lambda s: (n_switch(s), n_switch(s) * s["list_price"]))  # fewest boxes, then price
    switches = 0
    if sw is None:
        missing("poe_switch", "no PoE switch in stock")
    else:
        switches = n_switch(sw) * lit_floors
        add("poe_switch", sw, switches, f"{cams} cams / {floors} floor{'s' * (floors > 1)} = {per_floor} per floor × "
            f"{cam_class_w} W × {POE_HEADROOM} = {_fmt(budget)} W → {n_switch(sw)} × {sw['spec']['ports']}-port "
            f"({sw['spec']['budget_w']} W) per floor")
    agg = 0
    if lit_floors > 1:
        a = pick("network_switch", lambda s: s["sku"] == "GEN-SW-AGG8")
        if a is None:
            missing("poe_switch", "aggregation switch not available")
        else:
            agg = ceil(lit_floors / 8)
            add("poe_switch", a, agg, f"{lit_floors} floor switches uplink to {agg} aggregation switch at the NVR")

    # 5 display: one viewing monitor per NVR
    mon = pick("display", lambda s: 24 <= s["spec"]["inch"] <= 32)
    monitors = 0
    if mon is None:
        missing("display", "no 24-32\" monitor from an authorised brand in stock")
    elif n_nvr:
        monitors = n_nvr
        add("display", mon, monitors, f"1 viewing monitor per NVR × {n_nvr}")

    # 7 cabling: Cat6 runs (+10% slack) in 305 m boxes, RJ45 2 per run +10%, rack per floor, conduit
    metres = cams * site["avg_run_m"] * CABLE_SLACK
    cable = pick("cabling", lambda s: s["spec"].get("grade") == "cat6" and "box_m" in s["spec"])
    if cable is None:
        missing("cabling", "no Cat6 cable from an authorised brand in stock")
    else:
        add("cabling", cable, ceil(metres / BOX_M), f"{cams} runs × {site['avg_run_m']} m × {CABLE_SLACK} = "
            f"{_fmt(metres)} m → {ceil(metres / BOX_M)} × {BOX_M} m boxes")
        rj = pick("cabling", lambda s: s["spec"].get("grade") == "cat6" and "pack" in s["spec"])
        if rj:
            plugs = ceil(cams * 2 * CABLE_SLACK)
            add("cabling", rj, ceil(plugs / rj["spec"]["pack"]), f"{cams} runs × 2 ends × {CABLE_SLACK} = {plugs} connectors")
    rack = pick("rack", lambda s: s["sku"] == "GEN-RACK-9U")
    if rack:
        add("cabling", rack, lit_floors, f"1 wall-mount rack per floor for the switch and patching × {lit_floors}")
    conduit = pick("cabling", lambda s: s["sku"] == "GEN-CND25-100")
    if conduit:
        add("cabling", conduit, ceil(metres / 100), f"conduit ≈ cable length {_fmt(metres)} m")
    if lit_floors > 1:
        warnings.append(f"Inter-floor uplinks ({lit_floors - 1} × ~{UPLINK_M} m) are not in the box count: "
                        "quote as fibre or an extra box")
    if site["avg_run_m"] > 90:
        warnings.append(f"Average run {site['avg_run_m']} m exceeds the 90 m permanent link: add an IDF switch or fibre")

    # 6 UPS: load W -> VA = W / 0.8 x 1.25; battery Wh = W x minutes/60 / (0.85 x 0.8)
    load_w = (cam_w + switches * (sw["spec"]["watts"] if sw else 0) + agg * AGG_SWITCH_W
              + n_nvr * NVR_BASE_W + disks * DISK_W + monitors * MONITOR_W)
    va = load_w / UPS_PF * UPS_HEADROOM
    wh = load_w * site["backup_min"] / 60 / (INVERTER_EFF * BATTERY_DOD)
    pack = BY_SKU["GEN-UPS-BAT504"]

    def ups_plan(s):
        n = ceil(va / s["spec"]["va"])
        packs = max(0, ceil((wh - n * s["spec"]["battery_wh"]) / pack["spec"]["battery_pack_wh"]))
        return n, packs
    ups = pick("ups", lambda s: s["spec"].get("online"),
               cost=lambda s: ups_plan(s)[0] * s["list_price"] + ups_plan(s)[1] * pack["list_price"])
    if ups is None:
        missing("ups", "no online UPS in stock")
    else:
        n_ups, packs = ups_plan(ups)
        add("ups", ups, n_ups, f"{_fmt(load_w)} W / {UPS_PF} × {UPS_HEADROOM} = {_fmt(va)} VA; "
            f"{site['backup_min']} min = {_fmt(wh)} Wh → {n_ups} × {ups['spec']['va'] // 1000} kVA")
        if packs:
            add("ups", pack, packs, f"{_fmt(wh)} Wh needed − {n_ups * ups['spec']['battery_wh']} Wh internal "
                f"→ {packs} × {pack['spec']['battery_pack_wh']} Wh packs")

    # 8 AMC: % of hardware a year, after the 1-year warranty; 9 monitoring per camera-year
    hardware = sum(line["line_value"] for line in lines)
    amc = pick("amc", lambda s: s["sku"] == "AMC-CCTV-COMP-12")
    if amc and hardware:
        blocks = ceil(hardware / 100_000)
        add("amc", amc, blocks, f"₹{_fmt(hardware / 100_000)} lakh hardware → {blocks} × ₹1 lakh blocks at "
            f"{AMC_PCT:.0%} a year (assumption), after the 1-year warranty")
    mon_sub = pick("monitoring", lambda s: s["term_months"] == 12)
    if mon_sub:
        add("monitoring", mon_sub, cams, f"{cams} cameras × 12 months (Zicom, proposed acquisition)")

    if site["is_government"]:
        warnings.append("Government site: recorder certification under the CCTV Essential Requirements is "
                        "unconfirmed, validate with CNL")
    if site["assumed"]:
        warnings.append(f"Assumed defaults: {site['assumed']}")
    recurring = sum(line["line_value"] for line in lines if line["recurring"])
    return {"site": site, "lines": lines, "hardware_total": round(hardware, 2), "recurring_total": round(recurring, 2),
            "partner_recurring_share": round(recurring * PARTNER_RECURRING_SHARE, 2), "warnings": warnings}


def size_bom(site: dict, authorised_brands: set | None = None, stock: dict | None = None,
             segment: str = "long_tail") -> list[dict]:
    """BOM lines only; see quote() for totals and warnings."""
    return quote(site, authorised_brands, stock, segment)["lines"]


# ---------------------------------------------------------------- registration (A3)

MAX_OPEN_REGISTRATIONS = 10
PROTECTION_DAYS = 90
VERIFY_ABOVE = 1_000_000  # ₹10 lakh: Solution Lead verifies
OPEN = ("registered", "pending_verification")


class RegistrationError(ValueError):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status  # 400 invalid input, 409 conflicts with existing registrations


def register_project(con: sqlite3.Connection, partner_id: str, site: dict, bom: list[dict], end_customer: str,
                     end_customer_id: str, install_date, today) -> dict:
    """Register a designed project: 90-day protection, cap per partner, verification above ₹10 lakh,
    first come first served per end customer (matched on PAN, so any GSTIN of the same company counts)."""
    today = date.fromisoformat(str(today))
    site = normalise_site(site)
    if not (end_customer or "").strip():
        raise RegistrationError("End-customer name is required")
    cid = ids._clean(end_customer_id)
    if ids.valid_gstin(cid):
        pan = ids.pan_from_gstin(cid)
    elif ids.valid_pan(cid):
        pan = cid
    elif len(cid) == 15 and ids.GSTIN_RE.match(cid) and cid[:2] in ids.STATES:
        raise RegistrationError(f"GSTIN check character is wrong: {cid} should end in {ids.gstin_check_char(cid[:14])}. "
                                "Check for a typo.")
    else:
        raise RegistrationError("End-customer ID must be a valid GSTIN or PAN (15 or 10 characters)")
    try:
        install = date.fromisoformat(str(install_date))
    except ValueError:
        raise RegistrationError("Install date is required (YYYY-MM-DD)") from None
    if install < today:
        raise RegistrationError("Install date is in the past: registration protects upcoming installs")
    if not bom:
        raise RegistrationError("Design the BOM before registering")

    with con:
        con.execute(f"UPDATE project SET status = 'expired' WHERE status IN {OPEN} AND expires_at < ?",
                    (today.isoformat(),))
        # protected rows only: registered, or high-value awaiting verification (a queued clash protects nothing)
        clash = con.execute("SELECT project_id FROM project WHERE partner_id != ? AND (status = 'registered' OR "
                            "(status = 'pending_verification' AND est_value > ?)) AND "
                            "project_id NOT IN (SELECT project_id FROM project_clash) AND "
                            "(end_customer_id = ? OR (length(end_customer_id) = 15 AND substr(end_customer_id, 3, 10) = ?))",
                            (partner_id, VERIFY_ABOVE, pan, pan)).fetchone()
        # A clash is recorded, not refused or flagged in the status: a 409 or a different status would let any
        # partner probe whether a rival holds a deal (threat model). The holder keeps its protection; this row is
        # never protected, and the Solution Lead sees it in project_clash.
        # the same site for the same customer twice (a double submit) would only burn the partner's cap;
        # another site of the same customer is a new project
        dup = con.execute(f"SELECT project_id FROM project WHERE partner_id = ? AND status IN {OPEN} AND "
                          "lower(trim(site_desc)) = lower(trim(?)) AND (end_customer_id = ? OR "
                          "(length(end_customer_id) = 15 AND substr(end_customer_id, 3, 10) = ?))",
                          (partner_id, site["desc"], pan, pan)).fetchone()
        if dup:
            raise RegistrationError(f"This site is already registered for this end customer as {dup[0]}", 409)
        n_open = con.execute(f"SELECT COUNT(*) FROM project WHERE partner_id = ? AND status IN {OPEN}",
                             (partner_id,)).fetchone()[0]
        if n_open >= MAX_OPEN_REGISTRATIONS:
            raise RegistrationError(f"Limit of {MAX_OPEN_REGISTRATIONS} open registrations reached", 409)
        est_value = round(sum(line["line_value"] for line in bom), 2)
        n = con.execute("SELECT COUNT(*) FROM project WHERE project_id LIKE 'REG-%'").fetchone()[0]
        row = {"project_id": f"REG-{n + 1:06d}", "partner_id": partner_id, "end_customer": end_customer.strip(),
               "end_customer_id": cid, "site_desc": site["desc"], "site_type": site["site_type"],
               "template": site["template"], "cameras": site["cameras"], "floors": site["floors"],
               "retention_days": site["retention_days"], "is_government": int(site["is_government"]),
               "install_date": install.isoformat(), "registered_at": today.isoformat(),
               "expires_at": (today + timedelta(days=PROTECTION_DAYS)).isoformat(),
               "status": "pending_verification" if est_value > VERIFY_ABOVE else "registered", "est_value": est_value}
        con.execute(f"INSERT INTO project ({','.join(row)}) VALUES ({','.join('?' * len(row))})", tuple(row.values()))
        if clash:
            con.execute("INSERT INTO project_clash VALUES (?, ?)", (row["project_id"], clash[0]))
    return row


def solution_coverage(con: sqlite3.Connection, project_id: str) -> dict:
    """Slots of the project's template filled by its installed base, invoices or subscriptions."""
    p = con.execute("SELECT template FROM project WHERE project_id = ?", (project_id,)).fetchone()
    if p is None:
        raise ValueError(f"Unknown project {project_id}")
    owned_cats = {r[0] for r in con.execute(
        "SELECT p.category FROM product p WHERE p.sku IN ("
        " SELECT sku FROM installed_base WHERE project_id = :pid"
        " UNION SELECT sku FROM transaction_line WHERE project_id = :pid"
        " UNION SELECT sku FROM subscription WHERE project_id = :pid)", {"pid": project_id})}
    slots = TEMPLATES[p[0]]
    owned = [s for s, spec in slots.items() if spec["category"] in owned_cats]
    missing = [s for s in slots if s not in owned]
    return {"template": p[0], "owned": owned, "missing": missing, "x_of_n": f"{len(owned)} of {len(slots)}"}
