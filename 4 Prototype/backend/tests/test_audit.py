import json
import sqlite3
from datetime import datetime

import pytest

from gapsense import audit, db


@pytest.fixture
def con(tmp_path):
    c = db.connect(tmp_path / "t.db")
    db.init(c)
    yield c
    c.close()


def test_empty_chain(con):
    assert audit.head_hash(con) == audit.GENESIS == "0" * 64
    assert audit.verify(con) == {"ok": True, "rows": 0, "first_bad_id": None}


def test_append_chains_and_verifies(con):
    h1 = audit.append(con, "s.rao", "rec.decision", "rec:1", {"decision": "accept"})
    h2 = audit.append(con, "fin", "credit.kill_switch", "party:AAACS1234F", {"on": True})
    rows = con.execute("SELECT * FROM audit_log ORDER BY id").fetchall()
    assert rows[0]["prev_hash"] == audit.GENESIS and rows[0]["hash"] == h1
    assert rows[1]["prev_hash"] == h1 and rows[1]["hash"] == h2
    assert audit.head_hash(con) == h2
    assert datetime.fromisoformat(rows[0]["ts"]).utcoffset().total_seconds() == 0  # UTC
    assert json.loads(rows[0]["detail"]) == {"decision": "accept"}
    assert audit.verify(con) == {"ok": True, "rows": 2, "first_bad_id": None}


def test_update_and_delete_blocked_by_trigger(con):
    audit.append(con, "head", "settings.update")
    with pytest.raises(sqlite3.DatabaseError, match="append-only"):
        con.execute("UPDATE audit_log SET actor = 'someone_else'")
    with pytest.raises(sqlite3.DatabaseError, match="append-only"):
        con.execute("DELETE FROM audit_log")
    con.rollback()
    assert audit.verify(con)["ok"]


def test_forged_row_with_wrong_hash_is_flagged(con):
    audit.append(con, "head", "engines.run")
    h = audit.head_hash(con)
    con.execute("INSERT INTO audit_log (ts, actor, action, object, detail, prev_hash, hash) VALUES (?,?,?,?,?,?,?)",
                ("2026-12-08T00:00:00+00:00", "fin", "credit.kill_switch", None, None, h, "f" * 64))
    con.commit()
    audit.append(con, "head", "engines.run")  # later honest rows chain onto the forgery
    assert audit.verify(con) == {"ok": False, "rows": 3, "first_bad_id": 2}


def test_edit_that_bypasses_trigger_is_detected(con):
    for i in range(3):
        audit.append(con, "fin", "steward.merge", f"steward:{i}")
    con.execute("DROP TRIGGER audit_no_update")  # attacker with DB access
    con.execute("UPDATE audit_log SET object = 'steward:99' WHERE id = 2")
    con.commit()
    assert audit.verify(con)["first_bad_id"] == 2


def test_append_joins_caller_transaction_and_rolls_back_with_it(con):
    con.execute("INSERT INTO users (user_id, name, role, pw_hash) VALUES ('x','X','seller','h')")
    audit.append(con, "system", "user.create", "x")
    con.rollback()
    assert con.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0] == 0
    assert audit.verify(con)["ok"]


def test_rejects_secrets_and_missing_fields(con):
    with pytest.raises(ValueError):
        audit.append(con, "s.rao", "auth.fail", detail={"password": "hunter2hunter2"})
    with pytest.raises(ValueError):
        audit.append(con, "", "auth.fail")
    assert audit.verify(con)["rows"] == 0
