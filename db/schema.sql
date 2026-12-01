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

-- One row per (base, mult) pair actually computed, whether or not its
-- atoms are all stored. Lucky pairs can have far more atoms than the
-- whole database before them (e.g. base 107, k=25: 35,516 atoms, more
-- than bases 2..106 combined), so atoms are capped per pair (see
-- scripts/build_atoms_db.js, STORE_CAP = 10000): beyond the cap, only
-- the first STORE_CAP atoms are stored in `atoms`, and this table
-- records the true count / longest / average length for the pair.
-- count_exact = 0 means the count is a lower bound: enumeration was
-- aborted at COUNT_ABORT (500,000 atoms) before finishing.
CREATE TABLE IF NOT EXISTS pair_stats (
    base        INTEGER NOT NULL,
    mult        INTEGER NOT NULL,
    atom_count  INTEGER NOT NULL,   -- exact if count_exact=1, else a lower bound
    count_exact INTEGER NOT NULL DEFAULT 1,
    longest     INTEGER NOT NULL,
    avg_length  REAL,
    stored      INTEGER NOT NULL,   -- how many atoms of this pair are in `atoms`
    truncated   INTEGER NOT NULL DEFAULT 0,  -- 1 if stored < atom_count
    PRIMARY KEY (base, mult)
);

CREATE INDEX IF NOT EXISTS idx_pair_stats_count ON pair_stats(atom_count DESC);
CREATE INDEX IF NOT EXISTS idx_pair_stats_longest ON pair_stats(longest DESC);
