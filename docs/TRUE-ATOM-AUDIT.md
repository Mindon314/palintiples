# True-atom audit of the atoms database (bases 2–200)

Prepared 2026-12-01 by Muse (research run, not yet discussed with Rick).
Source data: `db/atoms.db` (389,015 stored atoms, built 2026-12-01),
`db/build/pair_stats.jsonl`, `scripts/mine_parametric_families.py`.

## What was checked

`find_atoms` output is NOT subsequence-minimal. A stored "atom" is a true
atom only if no proper subsequence (length >= 2, first/last digits
non-zero) is itself a palintiple for the same (base, k). The audit used
two independent checks:

1. **Brute force** (`is_atom` from the mining script: enumerate every
   subsequence and test `reverse = k*n` directly), lengths <= 10.
2. **Shorter-stored-atom filter**: sort a pair's stored atoms by length
   ascending; keep an atom iff no kept shorter atom is a subsequence of
   it (greedy subsequence test, linear in the atom length).

## Result 1 — the brute-force audit, reproduced

| length | stored | fail | % fail |
|---:|---:|---:|---:|
| 2 | 1376 | 0 | 0.0 |
| 3 | 524 | 0 | 0.0 |
| 4 | 1556 | 0 | 0.0 |
| 5 | 1073 | 524 | 48.8 |
| 6 | 669 | 0 | 0.0 |
| 7 | 498 | 102 | 20.5 |
| 8 | 597 | 216 | 36.2 |
| 9 | 983 | 729 | 74.2 |
| 10 | 389 | 109 | 28.0 |

Total lengths <= 10: 7,665 atoms, 1,680 fail. **Correction to an earlier
claim: even lengths do NOT pass 100%.** Lengths 8 and 10 fail at 36.2%
and 28.0%; only lengths 2, 3, 4 and 6 pass cleanly in this range.
The "even lengths are clean" statement in the 2026-12-01 chat and the
matching line in MEMORY.md are wrong and should be corrected.

## Result 2 — the filter agrees with brute force, 1680/1680

For every one of the 1,680 failing atoms of length <= 10, the failing
atom contains a shorter *stored* atom as a subsequence — and in all
1,680 cases the brute-force witness itself is a stored atom. So the
shorter-stored-atom filter is exactly equivalent to the brute-force
subsequence test on every case where brute force is feasible. The
mechanism is visible in the data: longer "atoms" are built by inserting
digit blocks into the middle of a shorter atom (same outer digits).
Examples verified by hand: a 37-digit atom at (107, 25) contains
(1, 24, 75, 82, 30) using its first 4 digits + last digit; a 54-digit
atom at (122, 36) contains no shorter stored atom and survives.

## Result 3 — applied to the whole stored database

Filtering all 389,015 stored atoms by the shorter-stored-atom rule
(~56 s in Python): **13,501 survive, 375,514 (96.5%) are molecules.**

- Non-truncated pairs (4,419 of 4,448): find_atoms total 99,015 ->
  **true atoms exactly 12,528**. (Stored = all atoms for these pairs,
  so this number is exact, not a sample.)
- Truncated pairs (29): find_atoms total >= 7,582,025 (12 of them are
  lower bounds) -> only **973 true atoms among their stored samples**.
- (122, 36): 19 -> **10 true atoms**.
- (107, 25): 35,389 exact -> **178 true among the 10,000 stored**;
  true total unknown (25,389 unstored atoms not checked).
- (74, 23): 14,049 exact -> **42 true among the 10,000 stored**.
- (108, 83): >= 500,000 -> **1 true among the 10,000 stored**
  (shortest stored atom, 35 digits); (198, 125): also 1 of 10,000.

Consequences for claims built on find_atoms counts:

- "One lucky (base, k) outweighs all previous bases combined" does
  NOT survive the true-atom definition. True stored atoms: bases
  2–73 total 1,224; base 74 total 76; base 107 total 241.
- The largest true-atom pair is now **(173, 54): 953 true atoms**
  (from 6,561 find_atoms outputs), then (182, 135): 714, then
  (199, 61): 330. The lucky-multiplier hunt (`docs/LUCKY-MULTIPLIERS.md`)
  and its graph rule were trained on find_atoms counts, so its
  "lucky" list and predictor need re-running on true counts.
- The master parametric family survives: its atoms were verified with
  the independent subsequence test, and (8, 5), (21, 13), (3, 2)
  family members all survive this filter.

## What "accidental molecule" means, at this scale

Rick called (1, 1, 9, 1, 8) — which contains (1, 1, 8) — a subtle
little "accident", not a giant hole in the atom model, and he is right
about the *model*: the atom definition is unchanged and the family
results stand. But the *counts* are a different matter: the accident
is systematic, not rare. Nearly every long find_atoms output is a
molecule built by inserting blocks into a shorter atom. The fix is
mechanical, not conceptual.

## Proposed fix (for Rick to approve)

Rebuild with the filter built into the build script, per (base, k):

1. Enumerate as now (same DFS, same STORE_CAP / COUNT_ABORT on
   *enumerated* outputs — the abort must stay on enumerated outputs,
   because counting only true atoms would make lucky pairs enumerate
   far longer before hitting any cap).
2. Buffer that pair's atoms, sort by length ascending, apply the
   shorter-stored-atom filter, store up to 10,000 *true* atoms.
3. Record pair_stats from the filtered set: true count (exact if
   enumeration finished, else a lower bound), longest true atom,
   average true length, stored true count, truncated flag.
4. Re-run the lucky-multiplier hunt and the record statistics on the
   true counts, and update README §7.3 and docs/LUCKY-MULTIPLIERS.md.

Open questions for the rebuild, not yet decided:

- For truncated pairs the true total stays unknown (only a lower
  bound from the stored sample); the filtered rebuild does not fix
  that, it only stops overstating it.
- Buffering a pair's atoms before filtering costs memory for the
  largest pairs (up to 500,000 enumerated outputs); the build script
  will need to stream them to a temp file per pair or cap the buffer.
- Base 300 extension (Rick asked for this "when you get the chance"):
  do it as part of the filtered rebuild, not before — extending the
  unfiltered DB would just add more molecules. Enumeration to base
  300 is roughly 7–8x the ~5 min base-200 build (base^4 scaling),
  so roughly 30–45 minutes.

## Scripts used (temporary, in /tmp, not in the repo)

- `/tmp/audit_filter.py` — brute-force audit + filter agreement check.
- `/tmp/filter_full.py` — full-database filter, 389,015 -> 13,501.
- `/tmp/kept_pairs.py`, `/tmp/kept_exact.py` — per-pair and exact totals.
- `/tmp/verify_long.py` — hand verification of long-atom witnesses.
