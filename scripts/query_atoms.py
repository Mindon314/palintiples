#!/usr/bin/env python3
"""Query the atoms database — works with or without the big SQLite file.

The full SQLite database (db/atoms.db, 104 MB for the filtered
bases-to-300 build) is NOT in the GitHub repo: it is rebuilt from
the scripts instead (see README in this file's docstring below). But most
questions do not need it: pair statistics for every (base, mult) pair
live in the small db/build/pair_stats.jsonl (478 KB, in the repo).

Usage:
  python3 scripts/query_atoms.py stats --base 107
      # count / longest / avg length for every k of base 107
  python3 scripts/query_atoms.py stats --top 20
      # the 20 largest (base, mult) pairs by atom count
  python3 scripts/query_atoms.py stats --lucky 1000
      # all pairs with >= 1000 atoms ("lucky" pairs)
  python3 scripts/query_atoms.py atoms --base 10 --mult 4
      # the actual atoms — needs db/atoms.db (see below)

Rebuilding the full database (about 2 hours for the filtered
bases-to-300 build; most of that is enumerating the lucky pairs):
  node scripts/build_atoms_db.js 300 db/build
  python3 scripts/load_atoms_db.py db/build db/atoms.db
Then the `atoms` command above works, and you can also query the
database directly with sqlite3, e.g.:
  sqlite3 db/atoms.db "SELECT base, mult, atom_count, longest
                        FROM pair_stats ORDER BY atom_count DESC LIMIT 10;"
  sqlite3 db/atoms.db "SELECT digits FROM atoms
                        WHERE base=122 AND mult=36;"

CAVEAT (2026-12-01, superseded by the filtered rebuild): the
original `pair_stats` (bases to 200, unfiltered `find_atoms`
output) overcounted true atoms — see README §7.3. The database
has since been REBUILT with a subsequence filter to base 300
(`scripts/build_atoms_db.js`, filtered version): 9,059 pairs,
71,498 TRUE atoms stored, all stored, 0 truncated, 40 pairs with
lower-bound counts (enumeration aborted at 500,000). The rebuilt
`db/atoms.db` is only 104 MB. Counts in the current pair_stats
ARE true-atom counts. (The unfiltered build is kept locally at
db/build-unfiltered-200/ for comparison.)
"""
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATS = ROOT / "db" / "build" / "pair_stats.jsonl"
DB = ROOT / "db" / "atoms.db"


def load_stats():
    if not STATS.exists():
        sys.exit(f"pair_stats not found: {STATS} (clone the repo and look in db/build/)")
    return [json.loads(line) for line in open(STATS)]


def cmd_stats(args):
    stats = load_stats()
    if args.base is not None:
        rows = [s for s in stats if s["base"] == args.base]
        rows.sort(key=lambda s: s["mult"])
        print(f"base {args.base}: {len(rows)} pairs with atoms, "
              f"{sum(s['atom_count'] for s in rows)} atoms counted")
        for s in rows:
            print(f"  k={s['mult']:>3} count={s['atom_count']:>7} "
                  f"longest={s['longest']:>4} avg={s['avg_length']:.1f} "
                  f"stored={s['stored']}" + (" TRUNCATED" if s["truncated"] else ""))
    elif args.lucky is not None:
        rows = sorted([s for s in stats if s["atom_count"] >= args.lucky],
                      key=lambda s: -s["atom_count"])
        print(f"{len(rows)} pairs with >= {args.lucky} atoms")
        for s in rows:
            print(f"  base={s['base']:>3} k={s['mult']:>3} count={s['atom_count']:>7} "
                  f"longest={s['longest']:>4}" + (" (lower bound)" if not s["count_exact"] else ""))
    else:
        rows = sorted(stats, key=lambda s: -s["atom_count"])[: args.top]
        for s in rows:
            print(f"  base={s['base']:>3} k={s['mult']:>3} count={s['atom_count']:>7} "
                  f"longest={s['longest']:>4} avg={s['avg_length']:.1f}")


def cmd_atoms(args):
    import sqlite3
    if not DB.exists():
        sys.exit(f"full database not found: {DB}\nRebuild it with:\n"
                 "  node scripts/build_atoms_db.js 200 db/build\n"
                 "  python3 scripts/load_atoms_db.py db/build db/atoms.db")
    con = sqlite3.connect(DB)
    q = "SELECT digits FROM atoms WHERE base=? AND mult=? ORDER BY length, digits"
    rows = con.execute(q, (args.base, args.mult)).fetchall()
    print(f"base {args.base}, k={args.mult}: {len(rows)} atoms stored")
    for (d,) in rows[: args.limit]:
        print(f"  ({d})")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("stats", help="pair statistics (no big DB needed)")
    s.add_argument("--base", type=int)
    s.add_argument("--top", type=int, default=10)
    s.add_argument("--lucky", type=int)
    s.set_defaults(fn=cmd_stats)
    a = sub.add_parser("atoms", help="actual atoms (needs db/atoms.db)")
    a.add_argument("--base", type=int, required=True)
    a.add_argument("--mult", type=int, required=True)
    a.add_argument("--limit", type=int, default=20)
    a.set_defaults(fn=cmd_atoms)
    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
