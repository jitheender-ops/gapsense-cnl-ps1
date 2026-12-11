import json
import uuid

import pytest

from gapsense import catalog, db, erp, ids

ME, BR, ROGUE = str(uuid.UUID(int=1)), str(uuid.UUID(int=2)), str(uuid.UUID(int=3))
GSTIN = "27AAACA1234B1Z" + ids.gstin_check_char("27AAACA1234B1Z")
COST = round(catalog.BY_SKU["HON-C6U305"]["list_price"] * 0.72, 2)


def customer(number, name="Apex Networks Pvt Ltd", **kw):
    return {"id": str(uuid.uuid4()), "number": number, "displayName": name, "gstRegistrationNo": GSTIN, "panNo": None,
            "postalCode": "400001", **kw}


def line(sku="HON-C6U305", qty=2, amount=20_000.0):
    return {"lineType": "Item", "lineObjectNumber": sku, "quantity": qty, "amountExcludingTax": amount}


def invoice(number, cust="C1", lines=None, inv="2026-10-01", due="2026-10-31", paid=None):
    return {"number": number, "customerNumber": cust, "invoiceDate": inv, "dueDate": due, "closedAtDate": paid,
            "salesInvoiceLines": [line()] if lines is None else lines}


def write(folder, companies, files):
    folder.mkdir(exist_ok=True)
    (folder / "companies.json").write_text(json.dumps({"value": companies}))
    for cid, entities in files.items():
        (folder / cid).mkdir()
        for entity, body in entities.items():
            (folder / cid / f"{entity}.json").write_text(body if isinstance(body, str) else json.dumps({"value": body}))


def fresh():
    con = db.connect(":memory:")
    db.init(con)
    catalog.load_catalog(con)
    return con


@pytest.fixture
def bc(tmp_path):
    write(tmp_path / "bc", [{"id": ME, "name": "CNL Market Entry"}, {"id": BR, "name": "CNL Brand Business"},
                            {"id": ROGUE, "name": "Some Other Co"}, {"id": "../etc", "name": "CNL Enterprise"}, "junk"], {
        ME: {"customers": [customer("C1"), customer("C2", name=""), customer("C1"), "not a record",
                           customer("C3", name="x" * 101), customer("C4", gstRegistrationNo=12345)],
             "items": [{"number": "HON-C6U305", "unitCost": COST}, {"number": "NOPE-1", "unitCost": 1.0},
                       {"number": "HON-RJ6P100", "unitCost": "cheap"}],
             "salesInvoices": [invoice("I1", lines=[line(), line(qty=1, amount=11_800.0)], paid="2026-10-29"),
                               invoice("I2"),
                               invoice("I1"),                                    # duplicate number
                               invoice("I3", inv="2026-13-01"),                  # impossible date
                               invoice("I4", cust="C9"),                         # unknown customer
                               invoice("I5", lines=[line(), line(qty=0)]),       # one bad line rejects the document
                               invoice("I6", lines=[line(qty=1.5)]),
                               invoice("I7", lines=[line(sku="NOPE-1")]),
                               invoice("I8", lines=[line(amount=-5.0)]),
                               invoice("I9", lines=[]),
                               invoice("I10", due="2026-09-01"),                 # due before the invoice
                               {"number": "I11"}]},
        BR: {"customers": [customer("C1", name="M/s Apex Networks")], "items": [], "salesInvoices": "{not json"},
        ROGUE: {"customers": [customer("C1")], "items": [], "salesInvoices": []}})
    return tmp_path / "bc"


def test_malformed_records_are_counted_and_skipped(bc):
    con = fresh()
    r = erp.ingest_bc(con, bc)
    assert r["companies"] == {"accepted": 2, "rejected": 3}
    assert r["customers"] == {"accepted": 2, "rejected": 5}
    assert r["items"] == {"accepted": 1, "rejected": 2}
    assert r["salesInvoices"] == {"accepted": 2, "rejected": 10}
    assert r["lines"] == 3 and any("salesInvoices.json unreadable" in k for k in r["reasons"])
    rows = con.execute("SELECT * FROM transaction_line WHERE src_id = 'ME-C1' ORDER BY id").fetchall()
    first = rows[0]
    assert (first["division"], first["inv_date"], first["qty"], first["credit_days"], first["paid_date"], first["party_id"]) == \
        ("market_entry", "2026-10-01", 2, 30, "2026-10-29", None)
    assert first["gross_margin"] == pytest.approx(20_000 - 2 * COST)
    assert rows[-1]["paid_date"] is None
    assert {r[0] for r in con.execute("SELECT src_id FROM source_account")} == {"ME-C1", "BR-C1"}


def test_ingest_refuses_a_loaded_database(bc):
    con = fresh()
    erp.ingest_bc(con, bc)
    with pytest.raises(ValueError):
        erp.ingest_bc(con, bc)


def test_party_ids_propagate_after_resolution(bc):
    con = fresh()
    erp.ingest_bc(con, bc)
    assert erp.propagate_party_ids(con)["clean_lines"] == 0
    con.execute("INSERT INTO party VALUES ('AAACA1234B', 'Apex Networks Pvt Ltd', 'C', 0, 'partner', 'mid', 'Mumbai', "
                "'s.rao', 'Mumbai', 1)")
    con.execute("INSERT INTO registration VALUES (?, 'AAACA1234B', '27')", (GSTIN,))
    ids.resolve(con)
    out = erp.propagate_party_ids(con)
    assert out == {"lines": 3, "clean_lines": 3, "clean_revenue_share": 1.0}
    assert {r[0] for r in con.execute("SELECT DISTINCT party_id FROM transaction_line")} == {"AAACA1234B"}


def test_bc_view_pages_and_refuses_unknown_paths(bc):
    page = erp.bc_view(bc, "customers", ME, top=2)
    assert [c["number"] for c in page["value"]] == ["C1", "C2"]
    assert page["@odata.nextLink"] == f"/bc/v2.0/companies({ME})/customers?$top=2&$skip=2"
    last = erp.bc_view(bc, "customers", ME, top=2, skip=4)
    assert "@odata.nextLink" not in last and len(last["value"]) == 2
    assert len(erp.bc_view(bc, "companies")["value"]) == 5
    for entity, company in (("customers", "../etc"), ("customers", str(uuid.UUID(int=9))), ("vendors", ME)):
        with pytest.raises(LookupError):
            erp.bc_view(bc, entity, company)
    with pytest.raises(ValueError):
        erp.bc_view(bc, "customers", ME, top=0)
