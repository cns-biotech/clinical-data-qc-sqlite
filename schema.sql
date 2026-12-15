-- TCGA SKCM clinical data in a trial style schema.
-- Table names follow CDISC SDTM domains: DM demographics, DS disposition.

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS qc_findings;
DROP TABLE IF EXISTS tme;
DROP TABLE IF EXISTS ds;
DROP TABLE IF EXISTS tu;
DROP TABLE IF EXISTS sm;
DROP TABLE IF EXISTS dm;

CREATE TABLE dm (
    usubjid   TEXT PRIMARY KEY,
    age       INTEGER,
    sex       TEXT,
    race      TEXT
);

CREATE TABLE sm (
    smid        TEXT PRIMARY KEY,
    usubjid     TEXT NOT NULL REFERENCES dm(usubjid),
    sample_type TEXT,
    tissue_site TEXT
);

CREATE TABLE tu (
    usubjid        TEXT PRIMARY KEY REFERENCES dm(usubjid),
    stage           TEXT,
    breslow_depth   REAL,
    ulceration      TEXT
);

CREATE TABLE ds (
    usubjid              TEXT PRIMARY KEY REFERENCES dm(usubjid),
    vital_status         TEXT,
    days_to_death        INTEGER,
    days_to_last_followup INTEGER,
    os_event             INTEGER,
    os_days              INTEGER
);

CREATE TABLE tme (
    smid     TEXT PRIMARY KEY REFERENCES sm(smid),
    immune   REAL,
    stromal  REAL,
    cluster  INTEGER,
    grp      TEXT
);

CREATE TABLE qc_findings (
    check_id  TEXT NOT NULL,
    severity  TEXT NOT NULL,
    table_name TEXT NOT NULL,
    key_value TEXT,
    detail    TEXT
);

CREATE INDEX idx_sm_usubjid ON sm(usubjid);
CREATE INDEX idx_qc_check   ON qc_findings(check_id);
