#!/usr/bin/env python3
"""Mine the atoms database for parametric families.

This is the mining hunt that found the (1,0,d,k) master family
(see docs/PARAMETRIC-FAMILIES.md). It works only on data already
computed — it enumerates no new atoms.

Usage:
  python3 scripts/mine_parametric_families.py [db_path]
  Default db_path: db/atoms.db (rebuild it first if absent:
    node scripts/build_atoms_db.js 200 db/build
    python3 scripts/load_atoms_db.py db/build db/atoms.db)

What it does:
  1. Control: group 4-digit atoms by digit pattern. It should
     rediscover Rick's 1089 family (q, q-1, k*q-1, k*q), B = p*q,
     k = p-1 — 798 of 1,556 4-digit atoms match it exactly.
  2. Group the remaining 4-digit atoms and the 6-/8-digit atoms
     by digit templates, and report the recurring shapes.
  3. Test the master family: for every (B, k) with
     d*B*(B-k) = k^2-1 for some integer d >= 1, check that
     (1,0,d,k), (1,1,d,k+d,k) and (1,1,d+1,k+d,k+d,k) are
     palintiples AND atoms under the subsequence definition
     (no proper subsequence is a palintiple) — verified with
     an independent subsequence test, NOT just find_atoms
     membership (find_atoms is not subsequence-minimal for
     odd lengths; see docs/PARAMETRIC-FAMILIES.md, Caveat).
  4. Subsequence-audit the stored atoms by length, and report
     how many fail subsequence-minimality (i.e. are molecules
     stored as atoms).

The hunt is deliberately simple: a parametric family leaves
the signature of the *same digit template recurring across
many (base, mult) pairs*, with digits that are linear functions
of the base and multiplier. Grouping by template finds it.
"""
import sqlite3
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def is_pal(t, b, k):
    n = sum(d * b ** (len(t) - 1 - i) for i, d in enumerate(t))
    rev = sum(d * b ** i for i, d in enumerate(t))
    return rev == k * n


def is_atom(t, b, k):
    """Subsequence-minimal: no proper subsequence (length >= 2,
    first/last digits non-zero) is a palintiple."""
    L = len(t)
    for r in range(2, L):
        for idx in combinations(range(L), r):
            sub = tuple(t[i] for i in idx)
            if sub[0] == 0 or sub[-1] == 0:
                continue
            if is_pal(sub, b, k):
                return False
    return True


def main():
    db_path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "db" / "atoms.db"
    if not db_path.exists():
        sys.exit(f"database not found: {db_path}\nRebuild it first (see module docstring).")
    con = sqlite3.connect(db_path)
    atoms = [(b, k, tuple(map(int, d.split(","))))
             for b, k, d in con.execute("SELECT base, mult, digits FROM atoms")]

    print(f"stored atoms: {len(atoms)}")
    by_len = defaultdict(list)
    for a in atoms:
        by_len[len(a[2])].append(a)

    # 1. Control: 4-digit atoms vs Rick's 1089 family.
    four = by_len[4]
    match1089 = 0
    for b, k, t in four:
        # B = p*q, k = p-1  =>  p = k+1, q = B/(k+1) must be an integer
        if b % (k + 1) == 0:
            q = b // (k + 1)
            if t == (q, q - 1, k * q - 1, k * q):
                match1089 += 1
    print(f"\n4-digit atoms: {len(four)}, matching Rick's 1089 family: {match1089}")

    # 2. Recurring templates, lengths 6 and 8: replace each digit by
    #    its value relative to (B, k) where it matches a simple form,
    #    and count identical templates.
    def template(t, b, k):
        # A digit is rendered as ('B-a', a) if it equals B-a for small a,
        # ('k+a', a) if it equals k+a, ('d', ...) is left as a number.
        out = []
        for d in t:
            if d == 1:
                out.append("1")
            elif d == k:
                out.append("k")
            elif d == b - 1:
                out.append("B-1")
            elif d == b - 2:
                out.append("B-2")
            elif d == k + 1:
                out.append("k+1")
            elif d == k + 2:
                out.append("k+2")
            else:
                out.append(str(d))
        return tuple(out)

    for L in (6, 8):
        cnt = Counter(template(t, b, k) for b, k, t in by_len[L])
        print(f"\nlength {L}: {len(by_len[L])} atoms, top templates:")
        for tpl, n in cnt.most_common(5):
            print(f"  {n:>4}x  {tpl}")

    # 3. Master family: d*B*(B-k) = k^2-1.
    print("\nMaster family d*B*(B-k) = k^2-1, B < 300:")
    sols, fails = 0, 0
    examples = []
    for B in range(3, 300):
        for k in range(2, B):
            den = B * (B - k)
            if (k * k - 1) % den == 0:
                d = (k * k - 1) // den
                sols += 1
                if len(examples) < 8:
                    examples.append((B, k, d))
                for t in [(1, 0, d, k), (1, 1, d, k + d, k),
                          (1, 1, d + 1, k + d, k + d, k)]:
                    if not (is_pal(t, B, k) and is_atom(t, B, k)):
                        fails += 1
                        print(f"  FAIL B={B} k={k} d={d} {t}")
    print(f"  solutions: {sols}, pal/atom failures: {fails}")
    print(f"  first solutions (B,k,d): {examples}")
    print("  Fibonacci d=1:", [(B, k) for B in (3, 8, 21, 55, 144)
                               for k in (2, 5, 13, 34, 89)
                               if B * (B - k) == k * k - 1][:5])

    # 4. Subsequence audit of stored atoms, by length.
    print("\nSubsequence audit (stored atoms failing atom-ness):")
    for L in sorted(by_len):
        if L > 10:
            continue
        bad = sum(1 for b, k, t in by_len[L] if not is_atom(t, b, k))
        print(f"  length {L:>2}: {len(by_len[L]):>5} atoms, {bad:>4} fail "
              f"({100 * bad / max(1, len(by_len[L])):.1f}%)")


if __name__ == "__main__":
    main()
