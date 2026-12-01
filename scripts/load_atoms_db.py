#!/usr/bin/env python3
"""Load db/build/{atoms,pair_stats}.jsonl into a SQLite database.

Usage: python3 scripts/load_atoms_db.py [build_dir] [db_path]
Defaults: db/build, db/atoms.db

The atoms table stores digits comma-separated, per db/schema.sql.
Note: the .db file is large (hundreds of MB for bases to 200, because
lucky pairs store many very long atoms) and is NOT pushed to GitHub;
the reproducible artefacts are the scripts, schema, pair_stats and
summary. See .gitignore.
"""
import json, sqlite3, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
build_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "db" / "build"
db_path = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "db" / "atoms.db"

t0 = time.time()
if db_path.exists():
    db_path.unlink()
con = sqlite3.connect(db_path)
con.executescript((ROOT / "db" / "schema.sql").read_text())
con.execute("PRAGMA journal_mode=OFF")
con.execute("PRAGMA synchronous=OFF")

run_id = con.execute(
    "INSERT INTO runs (started_at, base, mult, max_len, notes) "
    "VALUES (datetime('now'), 200, NULL, 2000, 'bases 2..200, STORE_CAP 10000 per (base,mult), COUNT_ABORT 500000')"
).lastrowid

with open(build_dir / "pair_stats.jsonl") as f:
    stats = [json.loads(line) for line in f]
con.executemany(
    "INSERT INTO pair_stats (base, mult, atom_count, count_exact, longest, avg_length, stored, truncated) "
    "VALUES (?,?,?,?,?,?,?,?)",
    [(s["base"], s["mult"], s["atom_count"], s["count_exact"], s["longest"],
      s["avg_length"], s["stored"], s["truncated"]) for s in stats],
)
print(f"pair_stats: {len(stats)} rows in {time.time()-t0:.1f}s", flush=True)

n = 0
batch = []
with open(build_dir / "atoms.jsonl") as f:
    for line in f:
        a = json.loads(line)
        batch.append((run_id, a["base"], a["mult"], ",".join(map(str, a["digits"])), len(a["digits"])))
        if len(batch) >= 5000:
            con.executemany(
                "INSERT INTO atoms (run_id, base, mult, digits, length) VALUES (?,?,?,?,?)", batch)
            n += len(batch)
            batch = []
            if n % 100000 == 0:
                print(f"atoms: {n} in {time.time()-t0:.1f}s", flush=True)
if batch:
    con.executemany("INSERT INTO atoms (run_id, base, mult, digits, length) VALUES (?,?,?,?,?)", batch)
    n += len(batch)
con.commit()
print(f"atoms: {n} rows in {time.time()-t0:.1f}s", flush=True)
con.execute("ANALYZE")
con.commit()
con.close()
print(f"done: {db_path} in {time.time()-t0:.1f}s")
