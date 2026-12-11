"""Guardrails, cash-adjusted priority, epsilon-greedy exploration and reason text (deck slide 8, A3).

priority = p * (GP_incl_scheme - value * days/365 * cost_of_funds) / max(days, min_days)   [INR per day]
annualised_roc = p * (GP - funding) / (value * max(days, min_days) / 365)                   [note (b)]
Reason text is a template filled only from facts. An optional LLM rephrase (English only) is accepted
only when number_check() matches every number in it to a fact; otherwise the template is sent.
"""
from __future__ import annotations

import os
import re
from collections import defaultdict
from datetime import date

from gapsense import catalog, engines

SETTINGS = {
    "cost_of_funds": 0.09,          # management cites 8-9% on vendor financing (deck slide 8)
    "min_days": 7,                  # floor on cash days: prepaid/CSP lines must not divide by ~0
    "exploration": 0.10,            # epsilon
    "explore_top": 20,              # epsilon draws among the top-M guardrail-passing candidates (max IPS weight M/eps)
    "weights": {"cross_sell": 1.0, "solution_gap": 1.0, "renewal": 1.0},
    "ageing_boost": 1.2,            # A3: boost ageing stock that fits a template
    "ageing_days": 120,
    "overdue_suppress_days": 30,    # A3: >30 days past due -> collect first
    "overdue_warn_days": 15,
    "value_weight": None,           # w in rel * v^w for Engine 1; None = the validated default
    "cross_sell_k": 3,              # cross-sell cards per account (the backtest scores 10)
    "rephrase_top": 20,             # LLM rephrase only for the highest-priority cards
}
LLM_MODEL = "claude-haiku-5-5"
REVIEW_STATUS = {"en": "source", "hi": "pending native-speaker review", "te": "pending native-speaker review"}

# Identical placeholders in every language, so the number check holds by construction.
TEMPLATES = {
    "en": {
        "cross_sell": "Offer {brand} {category} ({qty} units). {peer_pct}% of the {peer_n} accounts that buy {because} also buy {category}; this account never has.",
        "cross_sell_norule": "Offer {brand} {category} ({qty} units). Accounts with a similar purchase history buy {category}; this account never has.",
        "gap": "Add {lines} for {site}. {cameras}-camera site has {owned_n} of {slots_n} components; no {missing}.",
        "gap_site": "Add {lines} for {site}. The site has {owned_n} of {slots_n} components; no {missing}.",
        "renewal": "Renew {qty} × {product}: expires {expiry} ({days_left} days). Reseller of record first.",
        "renewal_grace": "Renew {qty} × {product}: expired {expiry} ({days_over} days ago), inside the grace window. Reseller of record first.",
        "renewal_desk": "Renew {qty} × {product}: expired {expiry} ({days_over} days ago); grace window over, CNL desk to act.",
        "warranty_amc": "Offer AMC on {devices} devices at {site}: warranty ends {warranty_end} ({days_left} days).",
        "warranty_amc_ended": "Offer AMC on {devices} devices at {site}: warranty ended {warranty_end} ({days_over} days ago).",
        "stqc_expand": "Quote STQC-certified cameras ({qty}) for {site}: the site grows from {installed_cameras} to {site_cameras} cameras. Installed cameras stay in service.",
        "stqc_retender": "Quote STQC-certified cameras ({qty}) for {site}: the end customer is re-tendering. Installed cameras stay in service.",
        "stqc_government": "Quote STQC-certified cameras ({qty}) for {site}: government site, new purchases must be certified. Installed cameras stay in service.",
        "held": "Held ({code}): not shown until resolved.",
        "held_collect_first": "Held: collect first, {overdue_days} days overdue.",
        "held_over_limit": "Held: over credit limit by ₹{over_by}.",
        "tail": " Est. profit ₹{est_gp} on ₹{est_value}, {credit_days}-day terms, {likely_pct}% likely: ₹{priority}/day.",
        "explore": " [exploration slot]",
    },
    "hi": {
        "cross_sell": "{brand} {category} ऑफ़र करें ({qty} यूनिट)। {because} खरीदने वाले {peer_n} खातों में से {peer_pct}% {category} भी खरीदते हैं; इस खाते ने कभी नहीं खरीदा।",
        "cross_sell_norule": "{brand} {category} ऑफ़र करें ({qty} यूनिट)। मिलती-जुलती खरीद वाले खाते {category} खरीदते हैं; इस खाते ने कभी नहीं खरीदा।",
        "gap": "{site} के लिए {lines} जोड़ें। {cameras}-कैमरा साइट के पास {slots_n} में से {owned_n} घटक हैं; {missing} नहीं है।",
        "gap_site": "{site} के लिए {lines} जोड़ें। साइट के पास {slots_n} में से {owned_n} घटक हैं; {missing} नहीं है।",
        "renewal": "{qty} × {product} का नवीनीकरण करें: {expiry} को समाप्त ({days_left} दिन)। पहले रीसेलर ऑफ़ रिकॉर्ड।",
        "renewal_grace": "{qty} × {product} का नवीनीकरण करें: {expiry} को समाप्त हुआ ({days_over} दिन पहले), ग्रेस अवधि के भीतर। पहले रीसेलर ऑफ़ रिकॉर्ड।",
        "renewal_desk": "{qty} × {product} का नवीनीकरण करें: {expiry} को समाप्त हुआ ({days_over} दिन पहले); ग्रेस अवधि समाप्त, CNL डेस्क कार्रवाई करे।",
        "warranty_amc": "{site} पर {devices} उपकरणों के लिए AMC ऑफ़र करें: वारंटी {warranty_end} को समाप्त ({days_left} दिन)।",
        "warranty_amc_ended": "{site} पर {devices} उपकरणों के लिए AMC ऑफ़र करें: वारंटी {warranty_end} को समाप्त हो चुकी है ({days_over} दिन पहले)।",
        "stqc_expand": "{site} के लिए STQC-प्रमाणित कैमरों ({qty}) का कोटेशन दें: साइट {installed_cameras} से {site_cameras} कैमरों तक बढ़ रही है। लगे हुए कैमरे चालू रहेंगे।",
        "stqc_retender": "{site} के लिए STQC-प्रमाणित कैमरों ({qty}) का कोटेशन दें: अंतिम ग्राहक फिर से टेंडर कर रहा है। लगे हुए कैमरे चालू रहेंगे।",
        "stqc_government": "{site} के लिए STQC-प्रमाणित कैमरों ({qty}) का कोटेशन दें: सरकारी साइट, नई खरीद प्रमाणित होनी चाहिए। लगे हुए कैमरे चालू रहेंगे।",
        "held": "रोका गया ({code}): हल होने तक नहीं दिखाया जाएगा।",
        "held_collect_first": "रोका गया: पहले वसूली करें, {overdue_days} दिन बकाया।",
        "held_over_limit": "रोका गया: क्रेडिट सीमा से ₹{over_by} अधिक।",
        "tail": " अनुमानित लाभ ₹{est_gp} (₹{est_value} पर), {credit_days}-दिन की शर्तें, {likely_pct}% संभावना: ₹{priority}/दिन।",
        "explore": " [अन्वेषण स्लॉट]",
    },
    "te": {
        "cross_sell": "{brand} {category} ఆఫర్ చేయండి ({qty} యూనిట్లు). {because} కొనే {peer_n} ఖాతాలలో {peer_pct}% {category} కూడా కొంటాయి; ఈ ఖాతా ఎప్పుడూ కొనలేదు.",
        "cross_sell_norule": "{brand} {category} ఆఫర్ చేయండి ({qty} యూనిట్లు). ఇలాంటి కొనుగోలు చరిత్ర ఉన్న ఖాతాలు {category} కొంటాయి; ఈ ఖాతా ఎప్పుడూ కొనలేదు.",
        "gap": "{site} కోసం {lines} జోడించండి. {cameras}-కెమెరాల సైట్‌లో {slots_n} లో {owned_n} భాగాలు ఉన్నాయి; {missing} లేవు.",
        "gap_site": "{site} కోసం {lines} జోడించండి. సైట్‌లో {slots_n} లో {owned_n} భాగాలు ఉన్నాయి; {missing} లేవు.",
        "renewal": "{qty} × {product} పునరుద్ధరించండి: {expiry} న గడువు ముగుస్తుంది ({days_left} రోజులు). ముందుగా రీసెల్లర్ ఆఫ్ రికార్డ్.",
        "renewal_grace": "{qty} × {product} పునరుద్ధరించండి: {expiry} న గడువు ముగిసింది ({days_over} రోజుల క్రితం), గ్రేస్ వ్యవధిలో ఉంది. ముందుగా రీసెల్లర్ ఆఫ్ రికార్డ్.",
        "renewal_desk": "{qty} × {product} పునరుద్ధరించండి: {expiry} న గడువు ముగిసింది ({days_over} రోజుల క్రితం); గ్రేస్ వ్యవధి ముగిసింది, CNL డెస్క్ చర్య తీసుకోవాలి.",
        "warranty_amc": "{site} లో {devices} పరికరాలకు AMC ఆఫర్ చేయండి: వారంటీ {warranty_end} న ముగుస్తుంది ({days_left} రోజులు).",
        "warranty_amc_ended": "{site} లో {devices} పరికరాలకు AMC ఆఫర్ చేయండి: వారంటీ {warranty_end} న ముగిసింది ({days_over} రోజుల క్రితం).",
        "stqc_expand": "{site} కోసం STQC-ధృవీకరించిన కెమెరాల ({qty}) కొటేషన్ ఇవ్వండి: సైట్ {installed_cameras} నుండి {site_cameras} కెమెరాలకు పెరుగుతోంది. అమర్చిన కెమెరాలు పనిచేస్తూనే ఉంటాయి.",
        "stqc_retender": "{site} కోసం STQC-ధృవీకరించిన కెమెరాల ({qty}) కొటేషన్ ఇవ్వండి: తుది కస్టమర్ మళ్లీ టెండర్ వేస్తున్నారు. అమర్చిన కెమెరాలు పనిచేస్తూనే ఉంటాయి.",
        "stqc_government": "{site} కోసం STQC-ధృవీకరించిన కెమెరాల ({qty}) కొటేషన్ ఇవ్వండి: ప్రభుత్వ సైట్, కొత్త కొనుగోళ్లు ధృవీకరించినవై ఉండాలి. అమర్చిన కెమెరాలు పనిచేస్తూనే ఉంటాయి.",
        "held": "నిలిపివేయబడింది ({code}): పరిష్కారం అయ్యే వరకు చూపబడదు.",
        "held_collect_first": "నిలిపివేయబడింది: ముందుగా వసూలు చేయండి, {overdue_days} రోజుల బకాయి.",
        "held_over_limit": "నిలిపివేయబడింది: క్రెడిట్ పరిమితి కంటే ₹{over_by} ఎక్కువ.",
        "tail": " అంచనా లాభం ₹{est_gp} (₹{est_value} పై), {credit_days}-రోజుల గడువు, {likely_pct}% అవకాశం: ₹{priority}/రోజు.",
        "explore": " [అన్వేషణ స్లాట్]",
    },
}
MONEY_FACTS = {"est_value", "est_gp", "priority", "over_by"}
PARTNER_TEXT_FACTS = ("site",)      # entered by partners in the BOM builder: untrusted


# ---------------------------------------------------------------- guardrails

GST_RATE = 0.18   # credit.utilised is the GST-inclusive open receivable; card values are net of GST
HELD_TEXT = {"collect_first": "held_collect_first", "over_limit": "held_over_limit"}

def apply_guardrails(con, cands, as_of: str, shelf=None):
    """A3 safety checks (scheme income is part of GP, not a check). Returns (kept, suppressed); every suppressed candidate
    carries c['suppressed'] = reason code, also appended to guardrail_flags."""
    shelf = shelf or engines.load_shelf(con, as_of)
    credit = {r["party_id"]: r for r in con.execute("SELECT * FROM credit")}
    gov = {r[0] for r in con.execute("SELECT project_id FROM project WHERE is_government = 1")}
    usual = defaultdict(set)                       # brands a party already buys in a category
    for pid, cat, brand in shelf["prefs_cat"]:
        usual[(pid, cat)].add(brand)
    kept, held = [], []
    for c in cands:
        p = shelf["products"][c["sku"]]
        c["guardrail_flags"] = []
        # ledger margin: billed value - qty x unit cost (the partner discount comes out of margin), plus OEM scheme income
        c["est_gp"] = (c["est_value"] - c["qty"] * engines.unit_cost(shelf, c["sku"])
                       + c["est_value"] * engines.rebate_pct(shelf, p["brand"], p["category"]) / 100)
        code = _check(c, p, shelf, credit.get(c["party_id"]), c["project_id"] in gov, usual)
        (held if code else kept).append(_hold(c, code) if code else c)
    remaining = {pid: r["limit_amt"] - r["utilised"] for pid, r in credit.items()}
    on_project = {(c["party_id"], c["category"]) for c in kept if c["project_id"]}   # cross-sell lines merge folds away
    capped = []
    # the unused limit is a fixed budget of working capital: it goes first to the cards that return most per rupee
    # of it (annualised return on capital, greedy knapsack), so one large long-shot deal cannot use up the limit
    # ahead of likely, high-margin ones. ponytail: greedy, not an exact knapsack; fine at a handful of cards per party
    for c in sorted(kept, key=lambda c: -priority(c["probability"], c["est_gp"], c["est_value"], c["credit_days"])[2]):
        room = remaining.get(c["party_id"])
        if c["engine"] == "cross_sell" and (c["party_id"], c["category"]) in on_project:
            room = None                                    # folded into the project card: uses no limit of its own
        gross = c["est_value"] * (1 + GST_RATE)            # compare like with like: the limit is on gross receivables
        if room is not None and gross > room:
            qty = int(room // (gross / c["qty"]))
            if qty < 1:
                held.append(_hold(c, "exposure_cap"))
                continue
            ratio = qty / c["qty"]
            c["facts"]["capped_from_qty"] = c["qty"]
            c["qty"], c["est_value"], c["est_gp"] = qty, c["est_value"] * ratio, c["est_gp"] * ratio
            c["guardrail_flags"].append("exposure_capped")
        if room is not None:
            remaining[c["party_id"]] = room - c["est_value"] * (1 + GST_RATE)
        capped.append(c)
    return capped, held


def spec(sku) -> str:
    """The model code after the brand prefix: MTX-CAM-D4 and SPR-CAM-D4 are the same 4 MP dome."""
    return sku.split("-", 1)[1]


def _equivalent(shelf, p, other, party_id, brands) -> bool:
    """A usual brand's SKU the partner could sell instead: same spec, in stock, authorised, certified if a camera."""
    o = shelf["products"][other]
    return (o["brand"] in brands and spec(other) == spec(p["sku"]) and engines.in_stock(shelf, other)
            and engines.authorised(shelf, party_id, o["brand"]) and (o["component"] != engines.CAMERA_SLOT or o["stqc"]))


def _hold(c, code):
    c["suppressed"] = code
    c["guardrail_flags"].append(code)
    return c


def _check(c, p, shelf, cr, government, usual):
    flags, facts, s = c["guardrail_flags"], c["facts"], SETTINGS
    if cr is not None:
        if cr["kill_switch"]:
            return "kill_switch"
        facts["overdue_days"] = cr["overdue_days"]
        if cr["overdue_days"] > s["overdue_suppress_days"]:
            return "collect_first"
        if cr["utilised"] > cr["limit_amt"]:
            facts["over_by"] = cr["utilised"] - cr["limit_amt"]
            return "over_limit"
        if cr["overdue_days"] > s["overdue_warn_days"]:
            flags.append("overdue_warning")
    if p["gm_pct"] < p["discount_floor_pct"]:
        return "discount_floor"
    if not engines.in_stock(shelf, p["sku"]):
        return "out_of_stock"
    on_hand, _, ageing = shelf["stock"].get(p["sku"], (0, 0, 0))
    if not p["recurring"] and on_hand < c["qty"]:
        flags.append("awaiting_inbound")
    if ageing > s["ageing_days"] and p["component"]:
        flags.append("ageing_stock")
    if not engines.authorised(shelf, c["party_id"], p["brand"]):
        return "not_authorised"
    if p["component"] == engines.CAMERA_SLOT and not p["stqc"]:  # no new non-certified CCTV sale (from 1 Apr 2026)
        return "stqc_required"
    if p["brand"] in catalog.UNRESTRICTED_BRANDS:
        return None
    brands = usual[(c["party_id"], p["category"])]
    if brands and p["brand"] not in brands and any(_equivalent(shelf, p, o, c["party_id"], brands)
                                                   for o in shelf["by_category"][p["category"]]):
        return "competing_brand"
    return None


# ---------------------------------------------------------------- score and explore

def priority(probability, gp, value, days, settings=None):
    """Returns (INR per day of cash tied up, funding cost INR, annualised return on capital).

    Expected profit = probability x (gross profit - funding cost): CNL's cash is tied up only if the deal happens,
    so a likely loss can never come from an unlikely deal. At probability 1 this is the deck's worked example."""
    s = settings or SETTINGS
    funding = value * days / 365 * s["cost_of_funds"]
    d = max(days, s["min_days"])
    capital = value * d / 365
    expected = probability * (gp - funding)
    roc = expected / capital if capital else 0.0
    return expected / d, funding, roc


def score(cands):
    """Adds funding_cost, priority, annualised_roc and copies the card's numbers into facts; sorts desc."""
    for c in cands:
        pr, funding, roc = priority(c["probability"], c["est_gp"], c["est_value"], c["credit_days"])
        pr *= SETTINGS["weights"].get(c["engine"], 1.0)
        if "ageing_stock" in c["guardrail_flags"]:
            pr *= SETTINGS["ageing_boost"]
        c.update(funding_cost=funding, priority=pr, annualised_roc=roc)
        c["facts"].update(est_gp=round(c["est_gp"]), est_value=round(c["est_value"]), qty=c["qty"],
                          credit_days=c["credit_days"], priority=round(pr),
                          likely_pct=max(1, round(c["probability"] * 100)))
    cands.sort(key=lambda c: -c["priority"])
    return cands


def explore(cands, rng):
    """Epsilon-greedy choice of each account's lead card among its top-M candidates. Every candidate in
    the top-M logs its propensity of being the lead (1-eps+eps/M for the greedy one, eps/M otherwise),
    so later IPS/doubly-robust uplift estimates are possible. rng: random.Random (seed 42 in run_all)."""
    eps, m = SETTINGS["exploration"], SETTINGS["explore_top"]
    by_party = defaultdict(list)
    for c in cands:
        c["exploration"] = False
        by_party[c["party_id"]].append(c)
    for pid in sorted(by_party):
        top = sorted(by_party[pid], key=lambda c: -c["priority"])[:m]
        draw = rng.random() < eps
        lead = rng.randrange(len(top)) if draw else 0
        for i, c in enumerate(top):
            c["facts"].update(propensity=round((1 - eps) * (i == 0) + eps / len(top), 4), lead=i == lead,
                              policy="eps_greedy")
        top[lead]["exploration"] = draw and lead > 0
    return cands


# ---------------------------------------------------------------- reason text and number check

def inr(x) -> str:
    """Indian digit grouping: 4800000 -> '48,00,000'."""
    n = int(round(x))
    s = str(abs(n))
    head, tail = s[:-3], s[-3:]
    if head:
        tail = ",".join(re.findall(r"\d{1,2}(?=(?:\d{2})*$)", head)) + "," + tail
    return ("-" if n < 0 else "") + tail


def _fmt(facts) -> dict:
    return {k: inr(v) if k in MONEY_FACTS else str(round(v)) if isinstance(v, float) else str(v)
            for k, v in facts.items()}


def refresh_days(facts: dict, today: str) -> bool:
    """Day counts in the reason were computed on the day the card was made; recount them against today
    (the demo clock moves). Crossing the end date switches to the 'ago' wording. True if anything changed."""
    end = facts.get("expiry") or facts.get("warranty_end")
    if not end or "days_left" not in facts:
        return False
    left = (date.fromisoformat(end[:10]) - date.fromisoformat(str(today)[:10])).days
    if left == facts["days_left"]:
        return False
    facts["days_left"], facts["days_over"] = left, max(0, -left)
    if left < 0:   # renewal_desk stays as routed; only the not-yet-expired wordings flip
        facts["why"] = {"renewal": "renewal_grace", "warranty_amc": "warranty_amc_ended"}.get(facts["why"], facts["why"])
    return True


def reason(c, lang="en", rephrase=False) -> str:
    """Template text from facts only. rephrase=True tries the LLM (English only) under the number check."""
    t = TEMPLATES[lang]
    if c.get("suppressed"):
        key = HELD_TEXT.get(c["suppressed"], "held")
        return t[key].format_map(_fmt({**c["facts"], "code": c["suppressed"]}))
    template = t[c["facts"]["why"]] + t["tail"]
    text = template.format_map(_fmt(c["facts"]))
    if rephrase and lang == "en":
        text = _rephrase(template, c["facts"]) or text
    return text + (t["explore"] if c.get("exploration") else "")


_SYSTEM = ("You rewrite one sales-recommendation card for a seller at an Indian IT distributor so it reads naturally, "
           "in at most two short sentences. Keep every number, amount and date exactly as written. Add no numbers, "
           "names, links, claims or advice. Keep each placeholder such as {site} exactly once and unchanged. "
           "Reply with the card text only.")
_URL_RE = re.compile(r"https?:|www\.|\w@\w", re.IGNORECASE)
LLM_TIMEOUT_S = 10


def _rephrase(template, facts):
    """LLM rewrite of the draft; None means use the template.

    Partner-entered text (PARTNER_TEXT_FACTS) never reaches the model: the draft carries it as a
    placeholder (no prompt-injection path, no end-customer names to the provider). The output is
    number-checked with the placeholders blanked and against trusted facts only, so a number typed
    by a partner cannot be laundered into the card as if it were computed."""
    holes = {k: "{" + k + "}" for k in PARTNER_TEXT_FACTS if k in facts}
    draft = template.format_map({**_fmt(facts), **holes})
    out = _llm(draft)
    if not out or len(out) > 2 * len(draft) or any(out.count(h) != 1 for h in holes.values()):
        return None
    bare = out
    for h in holes.values():
        bare = bare.replace(h, " ")
    trusted = {k: v for k, v in facts.items() if k not in holes}
    if "{" in bare or "}" in bare or _URL_RE.search(bare) or not number_check(bare, trusted):
        return None
    for k, h in holes.items():
        out = out.replace(h, str(facts[k]))
    return out


def _llm(draft):
    """One rephrase call: no tools, bounded time, any failure -> None (template)."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return None
    try:
        import anthropic
        resp = anthropic.Anthropic(timeout=LLM_TIMEOUT_S, max_retries=0).messages.create(
            model=LLM_MODEL, max_tokens=1024, output_config={"effort": "low"}, system=_SYSTEM,
            messages=[{"role": "user", "content": f"<draft>{draft}</draft>"}])
        if resp.stop_reason != "end_turn":
            return None
        return "".join(b.text for b in resp.content if b.type == "text").strip()
    except Exception:  # noqa: BLE001 - SDK missing or changed, network, timeout, refusal shape: the template is always safe
        return None


_MONTHS = {m: i + 1 for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"))}
_DATE_RES = (
    (re.compile(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b"), lambda g: (g[0], g[1], g[2])),
    (re.compile(r"\b(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})\b"), lambda g: (g[2], g[1], g[0])),
    (re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]{3})[a-z]*\.?,?\s+(\d{4})\b"), lambda g: (g[2], _MONTHS.get(g[1].lower()), g[0])),
    (re.compile(r"\b([A-Za-z]{3})[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})\b"), lambda g: (g[2], _MONTHS.get(g[0].lower()), g[1])),
)
# Any run of digits and commas, with an optional decimal part or a bare one (".5"): no lookbehind, so a
# number glued to a comma or full stop ("units,99999") is still read rather than skipped.
_NUM_RE = re.compile(r"(?=\.?\d)(\d[\d,]*)?(?:\.(\d+))?(?:\s*(lakhs?|lacs?|crores?|cr|thousand|million|mn|k|l)\b)?",
                     re.IGNORECASE)
_MULT = {"lakh": 1e5, "lakhs": 1e5, "lac": 1e5, "lacs": 1e5, "l": 1e5, "crore": 1e7, "crores": 1e7, "cr": 1e7,
         "thousand": 1e3, "k": 1e3, "million": 1e6, "mn": 1e6}
_WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen "
                                     "fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}
_WORDS.update(thirty=30, forty=40, fifty=50, sixty=60, seventy=70, eighty=80, ninety=90, hundred=100, dozen=12,
              thousand=1e3, lakh=1e5, lakhs=1e5, lac=1e5, lacs=1e5, crore=1e7, crores=1e7, million=1e6, billion=1e9)
_WORD_RE = re.compile(r"\b(" + "|".join(_WORDS) + r")\b", re.IGNORECASE)


def _dates(text):
    """Returns (dates found, text with them blanked out)."""
    found = set()
    for rx, parts in _DATE_RES:
        def take(m):
            y, mo, d = parts(m.groups())
            try:
                found.add(date(int(y), int(mo), int(d)))
            except (TypeError, ValueError):
                found.add(None)                      # date-shaped but invalid: can never match a fact
            return " "
        text = rx.sub(take, text)
    return found, text


def _numbers(text):
    """(value as written, decimals, multiplier) for every number token, Indian formats included.
    Spelled numbers are read from what is left once digit tokens are blanked ("a lakh" counts, "4.8 lakh" once)."""
    out = []

    def take(m):
        out.append((float((m[1] or "0").replace(",", "") + ("." + m[2] if m[2] else "")), len(m[2] or ""),
                    _MULT[m[3].lower()] if m[3] else 1.0))
        return " "
    rest = _NUM_RE.sub(take, text)
    return out + [(float(_WORDS[w.lower()]), 0, 1.0) for w in _WORD_RE.findall(rest)]


def number_check(text: str, facts: dict) -> bool:
    """True only if every number and date in text matches a fact (exactly, or by rounding to the
    precision shown: '₹4.8 lakh' matches 4,82,130). Numbers inside string facts (product names,
    partner text) count as facts too."""
    allowed, allowed_dates = set(), set()
    for v in facts.values():
        if isinstance(v, bool):
            continue
        if isinstance(v, (int, float)):
            allowed |= {float(v), abs(float(v))}
        elif isinstance(v, str):
            ds, rest = _dates(v)
            allowed_dates |= ds - {None}
            allowed |= {val * mult for val, _, mult in _numbers(rest)}
    found_dates, rest = _dates(text)
    if not found_dates <= allowed_dates:
        return False
    # Rounding to the precision shown, and with a lakh/crore unit also within 5%: '₹1 crore' must not pass for ₹51 lakh.
    return all(any(abs(f / mult - val) <= 0.5 * 10 ** -dec + 1e-9 and (mult == 1 or abs(val * mult - f) <= 0.05 * abs(f))
                   for f in allowed) for val, dec, mult in _numbers(rest))
