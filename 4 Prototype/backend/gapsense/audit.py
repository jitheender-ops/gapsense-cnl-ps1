"""Append-only, SHA-256 hash-chained audit log (threat T9).

Each row's hash covers the canonical JSON of (ts, actor, action, object, detail, prev_hash),
so editing or forging any row breaks verification from that row on. db.py's triggers block
UPDATE/DELETE at the app level; the chain catches edits made around them.
ponytail: a root user can rewrite the whole chain; export head_hash() off-box daily (anchor)
to detect that. Move to WORM storage for production.
"""
import hashlib
import json
import sqlite3
import threading
from datetime import datetime, timezone

GENESIS = "0" * 64
# Callers pass ids and reason codes. These keys never belong in an audit detail.
_FORBIDDEN_KEYS = {"password", "pw", "pw_hash", "session", "session_id", "token", "csrf_token", "secret", "api_key"}
_lock = threading.Lock()  # ponytail: one process; the chain's read-head-then-insert must be serialised


def _canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _row_hash(ts, actor, action, obj, detail, prev_hash) -> str:
    payload = {"ts": ts, "actor": actor, "action": action, "object": obj, "detail": detail, "prev_hash": prev_hash}
    return hashlib.sha256(_canonical(payload).encode("utf-8")).hexdigest()


def head_hash(con: sqlite3.Connection) -> str:
    row = con.execute("SELECT hash FROM audit_log ORDER BY id DESC LIMIT 1").fetchone()
    return row[0] if row else GENESIS


def append(con: sqlite3.Connection, actor: str, action: str, object: str | None = None, detail=None) -> str:
    """Write one chained row; returns its hash.

    detail is any JSON value (stored as canonical JSON). If the caller already has a write
    transaction open, the row joins it (and rolls back with it); otherwise it commits itself.
    """
    if not actor or not action:
        raise ValueError("actor and action are required")
    if isinstance(detail, dict) and _FORBIDDEN_KEYS & {k.lower() for k in detail}:
        raise ValueError("audit detail must not carry secrets")
    detail_json = None if detail is None else _canonical(detail)
    ts = datetime.now(timezone.utc).isoformat(timespec="microseconds")
    with _lock:
        own_tx = not con.in_transaction
        if own_tx:
            con.execute("BEGIN IMMEDIATE")
        try:
            prev = head_hash(con)
            h = _row_hash(ts, actor, action, object, detail_json, prev)
            con.execute(
                "INSERT INTO audit_log (ts, actor, action, object, detail, prev_hash, hash) VALUES (?,?,?,?,?,?,?)",
                (ts, actor, action, object, detail_json, prev, h),
            )
            if own_tx:
                con.commit()
        except BaseException:
            if own_tx:
                con.rollback()
            raise
    return h


def verify(con: sqlite3.Connection) -> dict:
    """Recompute the chain. first_bad_id is the first row whose link or hash does not match."""
    prev, rows, first_bad = GENESIS, 0, None
    for r in con.execute("SELECT id, ts, actor, action, object, detail, prev_hash, hash FROM audit_log ORDER BY id"):
        rows += 1
        rid, ts, actor, action, obj, detail, prev_hash, h = r
        if first_bad is None and (prev_hash != prev or h != _row_hash(ts, actor, action, obj, detail, prev_hash)):
            first_bad = rid
        prev = h
    return {"ok": first_bad is None, "rows": rows, "first_bad_id": first_bad}
