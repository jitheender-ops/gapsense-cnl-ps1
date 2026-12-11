"""SQLite schema: the one contract every engine reads and writes (deck appendix A1)."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "gapsense.db"

SCHEMA = """
PRAGMA foreign_keys = ON;

-- party = one legal entity that buys from CNL (partner/SI/reseller or enterprise), keyed on an opaque id; same PAN (from the GSTINs) = same entity
CREATE TABLE IF NOT EXISTS party (
  party_id     TEXT PRIMARY KEY,          -- opaque surrogate, e.g. P000001; never the PAN (personal data for proprietors). PAN = GSTIN chars 3-12
  legal_name   TEXT NOT NULL,
  constitution TEXT NOT NULL,             -- PAN 4th char: C company, F firm, P individual/proprietor ...
  is_proprietor INTEGER NOT NULL DEFAULT 0,  -- personal data under DPDP: name pseudonymised in views
  kind         TEXT NOT NULL,             -- 'partner' | 'enterprise'
  segment      TEXT NOT NULL,             -- 'long_tail' | 'mid' | 'key'
  city         TEXT NOT NULL,
  owner_user   TEXT NOT NULL,             -- accountable seller (users.user_id)
  branch       TEXT NOT NULL,
  opted_in     INTEGER NOT NULL DEFAULT 0 -- WhatsApp opt-in for partner messages
);

CREATE TABLE IF NOT EXISTS registration (  -- GSTIN per state
  gstin      TEXT PRIMARY KEY,
  party_id   TEXT NOT NULL REFERENCES party(party_id),
  state_code TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS site (
  site_id  TEXT PRIMARY KEY,
  gstin    TEXT NOT NULL REFERENCES registration(gstin),
  name     TEXT NOT NULL,
  pin      TEXT NOT NULL,
  city     TEXT NOT NULL
);

-- every raw ERP/CRM customer record per division, before resolution
CREATE TABLE IF NOT EXISTS source_account (
  src_id       TEXT PRIMARY KEY,
  division     TEXT NOT NULL,             -- 'market_entry' | 'brand' | 'enterprise'
  raw_name     TEXT NOT NULL,
  raw_gstin    TEXT,                      -- may be missing or mistyped
  raw_pan      TEXT,
  pin          TEXT,
  party_id     TEXT REFERENCES party(party_id),  -- filled by resolution
  match_method TEXT,                      -- 'gstin' | 'pan' | 'fuzzy' | 'steward' | NULL
  match_score  REAL
);

CREATE TABLE IF NOT EXISTS steward_queue (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  src_id       TEXT NOT NULL REFERENCES source_account(src_id),
  candidate_party_id TEXT NOT NULL REFERENCES party(party_id),
  score        REAL NOT NULL,
  status       TEXT NOT NULL DEFAULT 'open',  -- 'open' | 'merged' | 'rejected'
  decided_by   TEXT,
  decided_at   TEXT
);

CREATE TABLE IF NOT EXISTS product (
  sku            TEXT PRIMARY KEY,
  name           TEXT NOT NULL,
  brand          TEXT NOT NULL,
  category       TEXT NOT NULL,           -- e.g. 'ip_camera', 'nvr', 'cabling', 'amc'
  component      TEXT,                    -- template slot this category fills, NULL if none
  recurring      INTEGER NOT NULL DEFAULT 0,
  term_months    INTEGER,                 -- for recurring items
  list_price     REAL NOT NULL,           -- INR per unit
  gm_pct         REAL NOT NULL,           -- expected gross margin %, OEM-confidential
  discount_floor_pct REAL NOT NULL,       -- minimum margin % a recommendation may need
  stqc           INTEGER NOT NULL DEFAULT 0,
  oem_confidential INTEGER NOT NULL DEFAULT 1  -- margin/rebate never shown to partners
);

CREATE TABLE IF NOT EXISTS transaction_line (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  src_id      TEXT NOT NULL REFERENCES source_account(src_id),
  party_id    TEXT REFERENCES party(party_id),
  site_id     TEXT REFERENCES site(site_id),
  project_id  TEXT REFERENCES project(project_id),
  division    TEXT NOT NULL,
  sku         TEXT NOT NULL REFERENCES product(sku),
  inv_date    TEXT NOT NULL,              -- ISO date
  qty         INTEGER NOT NULL,
  value       REAL NOT NULL,              -- INR, ex-GST
  gross_margin REAL NOT NULL,             -- INR
  credit_days INTEGER NOT NULL,
  paid_date   TEXT
);

-- registered projects from the Partner BOM builder
CREATE TABLE IF NOT EXISTS project (
  project_id   TEXT PRIMARY KEY,
  partner_id   TEXT NOT NULL REFERENCES party(party_id),
  end_customer TEXT NOT NULL,
  end_customer_id TEXT,                   -- end customer's GSTIN/PAN evidence
  site_desc    TEXT NOT NULL,
  site_type    TEXT NOT NULL,             -- 'office' | 'retail' | 'warehouse' | 'school' | 'hospital' ...
  template     TEXT NOT NULL,             -- 'surveillance' | 'server_room' | 'workstation'
  cameras      INTEGER,
  floors       INTEGER,
  retention_days INTEGER,
  is_government INTEGER NOT NULL DEFAULT 0,
  install_date TEXT,
  registered_at TEXT NOT NULL,
  expires_at   TEXT NOT NULL,             -- 90-day protection, extended by activity
  status       TEXT NOT NULL,             -- 'registered' | 'pending_verification' | 'won' | 'expired'
  est_value    REAL NOT NULL
);

-- a registration for an end customer that another partner already holds: kept, never protected, and never
-- shown to the registering partner (its status looks the same as any other, so it is no probe for rivals' deals)
CREATE TABLE IF NOT EXISTS project_clash (
  project_id        TEXT PRIMARY KEY REFERENCES project(project_id),
  holder_project_id TEXT NOT NULL REFERENCES project(project_id)
);

CREATE TABLE IF NOT EXISTS installed_base (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  project_id  TEXT NOT NULL REFERENCES project(project_id),
  sku         TEXT NOT NULL REFERENCES product(sku),
  qty         INTEGER NOT NULL,
  install_date TEXT NOT NULL,
  warranty_end TEXT
);

CREATE TABLE IF NOT EXISTS subscription (
  sub_id       TEXT PRIMARY KEY,
  party_id     TEXT NOT NULL REFERENCES party(party_id),   -- who CNL bills
  project_id   TEXT REFERENCES project(project_id),
  sku          TEXT NOT NULL REFERENCES product(sku),
  kind         TEXT NOT NULL,             -- 'amc' | 'licence' | 'monitoring' | 'filter'
  reseller_id  TEXT REFERENCES party(party_id),            -- reseller of record
  start_date   TEXT NOT NULL,
  expiry_date  TEXT NOT NULL,
  value        REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS credit (
  party_id     TEXT PRIMARY KEY REFERENCES party(party_id),
  limit_amt    REAL NOT NULL,
  utilised     REAL NOT NULL,
  overdue_days INTEGER NOT NULL DEFAULT 0,  -- days past due date of oldest unpaid invoice
  kill_switch  INTEGER NOT NULL DEFAULT 0   -- finance-only: suppress all recommendations
);

CREATE TABLE IF NOT EXISTS inventory (
  sku        TEXT PRIMARY KEY REFERENCES product(sku),
  on_hand    INTEGER NOT NULL,
  inbound    INTEGER NOT NULL DEFAULT 0,
  ageing_days INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS oem_scheme (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  brand      TEXT NOT NULL,
  category   TEXT,                       -- NULL = all categories of the brand
  rebate_pct REAL NOT NULL,              -- back-end income as % of value
  start_date TEXT NOT NULL,
  end_date   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS partner_authorisation (
  party_id  TEXT NOT NULL REFERENCES party(party_id),
  brand     TEXT NOT NULL,
  territory TEXT NOT NULL,               -- state code, or '*' for all
  PRIMARY KEY (party_id, brand, territory)
);

CREATE TABLE IF NOT EXISTS recommendation_log (
  rec_id       TEXT PRIMARY KEY,
  party_id     TEXT NOT NULL REFERENCES party(party_id),
  project_id   TEXT REFERENCES project(project_id),
  engine       TEXT NOT NULL,            -- 'cross_sell' | 'solution_gap' | 'renewal'
  category     TEXT NOT NULL,
  sku          TEXT REFERENCES product(sku),
  qty          INTEGER NOT NULL DEFAULT 1,
  est_value    REAL NOT NULL,
  est_gp       REAL NOT NULL,            -- incl. OEM scheme income
  probability  REAL NOT NULL,
  credit_days  INTEGER NOT NULL,
  priority     REAL NOT NULL,            -- INR of net profit per day of cash tied up
  facts_json   TEXT NOT NULL,            -- structured facts the reason text is built from
  reason_text  TEXT NOT NULL,
  exploration  INTEGER NOT NULL DEFAULT 0,  -- 1 = labelled 10% exploration slot
  owner_user   TEXT NOT NULL,
  solution_lead TEXT,
  state        TEXT NOT NULL,            -- 'created' | 'accepted' | 'contacted' | 'won' | 'rejected' | 'reassigned' | 'stale'
  created_at   TEXT NOT NULL,
  due_at       TEXT NOT NULL,
  decided_at   TEXT,
  decision_reason TEXT,
  linked_order TEXT,
  arm          TEXT NOT NULL DEFAULT 'treatment'   -- 'treatment' | 'holdout' (randomised test)
);

CREATE TABLE IF NOT EXISTS users (
  user_id   TEXT PRIMARY KEY,
  name      TEXT NOT NULL,
  role      TEXT NOT NULL,               -- 'seller' | 'solution_lead' | 'sales_head' | 'finance' | 'partner'
  pw_hash   TEXT NOT NULL,
  party_id  TEXT REFERENCES party(party_id),  -- set only for role 'partner'
  branch    TEXT
);

CREATE TABLE IF NOT EXISTS audit_log (    -- append-only, hash-chained
  id        INTEGER PRIMARY KEY AUTOINCREMENT,
  ts        TEXT NOT NULL,
  actor     TEXT NOT NULL,
  action    TEXT NOT NULL,
  object    TEXT,
  detail    TEXT,
  prev_hash TEXT NOT NULL,
  hash      TEXT NOT NULL
);
CREATE TRIGGER IF NOT EXISTS audit_no_update BEFORE UPDATE ON audit_log
  BEGIN SELECT RAISE(ABORT, 'audit_log is append-only'); END;
CREATE TRIGGER IF NOT EXISTS audit_no_delete BEFORE DELETE ON audit_log
  BEGIN SELECT RAISE(ABORT, 'audit_log is append-only'); END;

CREATE INDEX IF NOT EXISTS ix_tl_party ON transaction_line(party_id);
CREATE INDEX IF NOT EXISTS ix_src_party ON source_account(party_id);
CREATE INDEX IF NOT EXISTS ix_rec_owner ON recommendation_log(owner_user, state);
CREATE INDEX IF NOT EXISTS ix_proj_partner ON project(partner_id);
-- lookups by project, party, GSTIN and source id (coverage, account 360, renewals, steward merges, dashboard arms)
CREATE INDEX IF NOT EXISTS ix_tl_project ON transaction_line(project_id);
CREATE INDEX IF NOT EXISTS ix_tl_src ON transaction_line(src_id);
CREATE INDEX IF NOT EXISTS ix_tl_party_date ON transaction_line(party_id, inv_date);
CREATE INDEX IF NOT EXISTS ix_ib_project ON installed_base(project_id);
CREATE INDEX IF NOT EXISTS ix_sub_project ON subscription(project_id);
CREATE INDEX IF NOT EXISTS ix_sub_party ON subscription(party_id);
CREATE INDEX IF NOT EXISTS ix_sub_reseller ON subscription(reseller_id);
CREATE INDEX IF NOT EXISTS ix_reg_party ON registration(party_id);
CREATE INDEX IF NOT EXISTS ix_site_gstin ON site(gstin);
CREATE INDEX IF NOT EXISTS ix_rec_party ON recommendation_log(party_id);
"""


def connect(path=DB_PATH) -> sqlite3.Connection:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def init(con: sqlite3.Connection) -> None:
    con.executescript(SCHEMA)
    con.commit()
