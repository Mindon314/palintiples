-- Palintiples database schema (SQLite).
-- One row per atom / palintiple found, so results can be SQL-queried
-- instead of re-derived. Digits are stored as comma-separated
-- integers, e.g. '2,21,69,20,7,51,8,23,112,49,44,78'.

CREATE TABLE IF NOT EXISTS runs (
    id          INTEGER PRIMARY KEY,
    started_at  TEXT NOT NULL,
    base        INTEGER NOT NULL,
    mult        INTEGER,              -- NULL means "all k for this base"
    max_len     INTEGER NOT NULL DEFAULT 2000,
    code_version TEXT,                -- git commit of the code that ran
    notes       TEXT
);

CREATE TABLE IF NOT EXISTS atoms (
    id          INTEGER PRIMARY KEY,
    run_id      INTEGER NOT NULL REFERENCES runs(id),
    base        INTEGER NOT NULL,
    mult        INTEGER NOT NULL,
    digits      TEXT NOT NULL,        -- comma-separated, most-significant first
    length      INTEGER NOT NULL,
    UNIQUE (base, mult, digits)
);

CREATE TABLE IF NOT EXISTS palintiples (
    id          INTEGER PRIMARY KEY,
    run_id      INTEGER NOT NULL REFERENCES runs(id),
    base        INTEGER NOT NULL,
    mult        INTEGER NOT NULL,
    digits      TEXT NOT NULL,
    length      INTEGER NOT NULL,
    reduces_to  INTEGER REFERENCES atoms(id),  -- the atom it reduces to, if known
    UNIQUE (base, mult, digits)
);

CREATE INDEX IF NOT EXISTS idx_atoms_base_mult ON atoms(base, mult);
CREATE INDEX IF NOT EXISTS idx_atoms_length ON atoms(length);
CREATE INDEX IF NOT EXISTS idx_pals_base_mult ON palintiples(base, mult);
