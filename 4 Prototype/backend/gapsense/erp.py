"""Business Central API v2.0 adapter: BC-shaped JSON -> source_account + transaction_line (SPEC 'ERP adapter').

One BC company per CNL division (identity_resolution.md §5: each division keeps its own customer numbers for
the same company, which is the duplication ids.resolve() removes). The folder holds companies.json and one
sub-folder per company id with customers.json, items.json and salesInvoices.json (lines expanded), each an
OData collection {"value": [...]}. Production: the same mapping over live BC OData pages.

India fields on customers follow the BC India localisation (gstRegistrationNo, panNo); closedAtDate on an
invoice is the customer ledger entry's closing date (the paid date), null while the invoice is open.
"""
import json
import math
import sqlite3
import uuid
from collections import Counter
from datetime import date
from functools import lru_cache
from pathlib import Path

DIVISIONS = {"market_entry": ("ME", "CNL Market Entry"), "brand": ("BR", "CNL Brand Business"),
             "enterprise": ("EN", "CNL Enterprise")}
_BY_COMPANY = {name: (division, code) for division, (code, name) in DIVISIONS.items()}
ENTITIES = ("customers", "items", "salesInvoices")
MAX_TOP = 1000


def src_id(code: str, customer_number: str) -> str:
    """Globally unique source-account key: division code + the BC customer number."""
    return f"{code}-{customer_number}"


def _company_id(comp) -> str | None:
    """The record's id if it is a canonical GUID, else None: company ids become folder names."""
    cid = comp.get("id") if isinstance(comp, dict) else None
    try:
        return cid if isinstance(cid, str) and str(uuid.UUID(cid)) == cid else None
    except ValueError:
        return None


def _read(path: Path) -> list:
    rows = json.loads(path.read_text(encoding="utf-8"))["value"]
    if not isinstance(rows, list):
        raise ValueError("value is not a list")
    return rows


# ---------------------------------------------------------------- validation (one record at a time)

def _text(rec, key, maxlen, optional=False):
    v = rec.get(key)
    if v is None and optional:
        return None
    if not isinstance(v, str) or not v.strip() or len(v) > maxlen:
        raise ValueError(f"bad {key}")
    return v.strip()


def _day(rec, key, optional=False):
    v = rec.get(key)
    if v is None and optional:
        return None
    if isinstance(v, str) and len(v) == 10:
        try:
            return date.fromisoformat(v)
        except ValueError:
            pass
    raise ValueError(f"bad {key}")


def _number(rec, key, positive=False):
    v = rec.get(key)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0 or (positive and v == 0):
        raise ValueError(f"bad {key}")
    return float(v)


def _customer(rec):
    return {"number": _text(rec, "number", 20), "name": _text(rec, "displayName", 100),
            "gstin": _text(rec, "gstRegistrationNo", 20, optional=True), "pan": _text(rec, "panNo", 20, optional=True),
            "pin": _text(rec, "postalCode", 10, optional=True)}


def _line(rec, costs):
    if rec.get("lineType") != "Item":
        raise ValueError("bad lineType")
    sku = _text(rec, "lineObjectNumber", 20)
    if sku not in costs:
        raise ValueError("unknown item")
    qty = _number(rec, "quantity", positive=True)
    if qty != int(qty):
        raise ValueError("bad quantity")
    value = _number(rec, "amountExcludingTax")
    return sku, int(qty), value, round(value - qty * costs[sku], 2)


def _invoice(rec, customers, costs):
    inv, due = _day(rec, "invoiceDate"), _day(rec, "dueDate")
    paid = _day(rec, "closedAtDate", optional=True)
    if due < inv or (paid and paid < inv):
        raise ValueError("dates out of order")
    number = _text(rec, "customerNumber", 20)
    if number not in customers:
        raise ValueError("unknown customer")
    lines = rec.get("salesInvoiceLines")
    if not isinstance(lines, list) or not lines:
        raise ValueError("no lines")
    try:  # a posted invoice is one document: any bad line rejects it whole
        parsed = [_line(ln if isinstance(ln, dict) else {}, costs) for ln in lines]
    except ValueError as e:
        raise ValueError(f"line {e}") from None
    return number, inv, (due - inv).days, paid, parsed


# ---------------------------------------------------------------- ingest

def ingest_bc(con: sqlite3.Connection, folder) -> dict:
    """Load every company's customers and posted invoices. Malformed records are counted and skipped, never
    raised; party_id stays NULL until ids.resolve() + propagate_party_ids(). Expects an empty source_account."""
    if con.execute("SELECT 1 FROM source_account LIMIT 1").fetchone():
        raise ValueError("ingest_bc loads into an empty source_account table (build a fresh database)")
    folder = Path(folder)
    products = {r[0] for r in con.execute("SELECT sku FROM product")}
    counts = {e: Counter() for e in ("companies", *ENTITIES)}
    reasons, accounts, lines = Counter(), [], []

    def reject(entity, why):
        counts[entity]["rejected"] += 1
        reasons[f"{entity}: {why}"] += 1

    try:
        companies = _read(folder / "companies.json")
    except (OSError, ValueError, KeyError, TypeError) as e:
        reasons[f"companies.json unreadable: {type(e).__name__}"] += 1
        companies = []
    for comp in companies:
        cid = _company_id(comp)
        if not cid or comp.get("name") not in _BY_COMPANY:
            reject("companies", "unknown company or bad id")
            continue
        division, code = _BY_COMPANY[comp["name"]]
        counts["companies"]["accepted"] += 1
        files = {}
        for entity in ENTITIES:
            try:
                files[entity] = _read(folder / cid / f"{entity}.json")
            except (OSError, ValueError, KeyError, TypeError) as e:
                reasons[f"{comp['name']}/{entity}.json unreadable: {type(e).__name__}"] += 1
                files[entity] = []

        costs = {}
        for rec in files["items"]:
            try:
                sku = _text(rec, "number", 20)
                cost = _number(rec, "unitCost")
                if sku not in products or sku in costs:
                    raise ValueError("unknown or duplicate item")
                costs[sku] = cost
                counts["items"]["accepted"] += 1
            except (ValueError, AttributeError) as e:
                reject("items", e)

        customers = set()
        for rec in files["customers"]:
            try:
                c = _customer(rec)
                if c["number"] in customers:
                    raise ValueError("duplicate number")
            except (ValueError, AttributeError) as e:
                reject("customers", e)
                continue
            customers.add(c["number"])
            counts["customers"]["accepted"] += 1
            accounts.append((src_id(code, c["number"]), division, c["name"], c["gstin"], c["pan"], c["pin"]))

        seen = set()
        for rec in files["salesInvoices"]:
            try:
                if _text(rec, "number", 20) in seen:
                    raise ValueError("duplicate number")
                number, inv, credit_days, paid, parsed = _invoice(rec, customers, costs)
            except (ValueError, AttributeError) as e:
                reject("salesInvoices", e)
                continue
            seen.add(rec["number"])
            counts["salesInvoices"]["accepted"] += 1
            sid, day, paid_s = src_id(code, number), inv.isoformat(), paid.isoformat() if paid else None
            lines += [(sid, division, sku, day, qty, value, gm, credit_days, paid_s) for sku, qty, value, gm in parsed]

    with con:
        con.executemany("INSERT INTO source_account (src_id, division, raw_name, raw_gstin, raw_pan, pin) "
                        "VALUES (?,?,?,?,?,?)", accounts)
        con.executemany("INSERT INTO transaction_line (src_id, division, sku, inv_date, qty, value, gross_margin, "
                        "credit_days, paid_date) VALUES (?,?,?,?,?,?,?,?,?)", lines)
    return {**{e: {"accepted": c["accepted"], "rejected": c["rejected"]} for e, c in counts.items()},
            "lines": len(lines), "reasons": dict(sorted(reasons.items()))}


def propagate_party_ids(con: sqlite3.Connection) -> dict:
    """Copy each source account's resolved party onto its lines (re-run after steward decisions)."""
    with con:
        con.execute("UPDATE transaction_line SET party_id = "
                    "(SELECT party_id FROM source_account s WHERE s.src_id = transaction_line.src_id)")
    n, clean, value, clean_value = con.execute(
        "SELECT COUNT(*), COUNT(party_id), COALESCE(SUM(value), 0), "
        "COALESCE(SUM(CASE WHEN party_id IS NOT NULL THEN value END), 0) FROM transaction_line").fetchone()
    return {"lines": n, "clean_lines": clean, "clean_revenue_share": round(clean_value / value, 4) if value else 0.0}


# ---------------------------------------------------------------- read-only mock of the BC API

@lru_cache(maxsize=8)
def _cached(path: str, _mtime_ns: int) -> list:
    return _read(Path(path))


def bc_view(folder, entity: str, company_id: str | None = None, top: int = 100, skip: int = 0) -> dict:
    """One OData page of /companies or /companies({id})/{entity}. LookupError: unknown company or entity
    (404); ValueError: bad paging (400). Only GUIDs listed in companies.json are ever turned into paths."""
    if not 1 <= top <= MAX_TOP or skip < 0:
        raise ValueError(f"$top must be 1-{MAX_TOP} and $skip >= 0")
    root = Path(folder)
    companies = _cached(str(root / "companies.json"), (root / "companies.json").stat().st_mtime_ns)
    if entity == "companies":
        rows, context = companies, "companies"
    elif entity in ENTITIES and company_id in {_company_id(c) for c in companies} - {None}:
        path = root / company_id / f"{entity}.json"
        rows, context = _cached(str(path), path.stat().st_mtime_ns), f"companies({company_id})/{entity}"
    else:
        raise LookupError(f"unknown entity or company: {entity}")
    page = {"@odata.context": f"/bc/v2.0/$metadata#{context}", "value": rows[skip:skip + top]}
    if skip + top < len(rows):
        page["@odata.nextLink"] = f"/bc/v2.0/{context}?$top={top}&$skip={skip + top}"
    return page
