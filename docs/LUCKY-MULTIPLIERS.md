# Lucky palintiple multipliers — investigation (bases 2–200)

## ADDENDUM (2026-12-01) — true-atom counts from the filtered rebuild to base 300

Everything below was trained on UNFILTERED `find_atoms` counts, and
its headline numbers are wrong on true atoms: the 48 "lucky" pairs
collapse, and the graph predictor below must be re-run on true
counts before it is trusted. The filtered rebuild
(`scripts/build_atoms_db.js`, subsequence filter, bases 2–300)
gives 9,059 pairs, **71,498 true atoms** (all stored, 0 truncated;
40 pairs are lower bounds from the 500,000 enumeration abort).
The rebuilt `db/atoms.db` is 104 MB (was 1.7 GB unfiltered).

True-atom "lucky" pairs (≥ 1,000 true atoms) — only **10**, none
below base 135:

    202 22 8750 · 202 43 8750 · 214 25 3748 · 276 118 3087 LB ·
    280 131 2834 · 273 100 1628 · 298 147 1565 LB · 281 58 1335 ·
    278 81 1169 · 135 74 1108 LB

Old headline pairs on true atoms: (107,25) 35,389 → **557**;
(74,23) 14,049 → **82**; (108,83) ≥500,000 → **36**; (122,36)
19 → **10**. Largest true-atom pair overall is (202,22) with
8,750 — and (202,43) has the *identical* count, longest (37)
and average length (26.9), which is itself a curiosity worth
checking (same atom count by coincidence, or a symmetry?).
Bases 201–300 contribute 54,690 of the 71,498 true atoms; bases
2–73 contribute just 1,224. Longest true atom: 1,395 digits,
(276,118). The "one lucky pair outweighs all earlier bases"
claim does NOT survive on true atoms.

TODO: re-run the graph-predictor hunt (fwdBranch etc.) against
these true counts, and check the (202,22)/(202,43) coincidence.

---

Ground truth: `palintiples-project/db/build/pair_stats.jsonl` (4,448 pairs with atoms,
bases 2–200; 12 pairs aborted at 500,000 atoms, so their counts are lower bounds).
Graph statistics computed for **all 19,701 (base, k) pairs** by rebuilding the state
graph only — no atom enumeration (91 s in Node). Graph data saved in
`~/workspace/lucky-graph-stats.jsonl` (same rows, one JSON object per pair).

## Definition

"Lucky" = atom_count ≥ 1,000. There are **48** such pairs (29 ≥ 10,000; 19 ≥ 50,000;
16 ≥ 100,000, of which 12 are 500,000 lower bounds). With the looser ≥ 100 threshold
there are 91 pairs. No pair below base 74 reaches 1,000 atoms; the first near-miss is
(58, 45) with 957.

## The 48 lucky pairs (base, k, atoms; LB = lower bound, aborted at 500,000)

74 23 14049 · 76 27 1544 · 92 49 1436 · 99 68 1460 · 101 82 1720 ·
107 25 35389 · 108 83 500000 LB · 115 34 500000 LB · 126 32 60265 ·
128 93 500000 LB · 134 103 4496 · 135 74 500000 LB · 136 93 103812 ·
143 61 18102 · 143 90 6890 · 147 116 500000 LB · 148 31 500000 LB ·
148 93 500000 LB · 153 32 1544 · 154 87 500000 LB · 159 35 36916 ·
159 86 63548 · 164 85 417127 · 168 73 2030 · 172 97 37174 · 173 54 6561 ·
174 68 6370 · 176 67 5743 · 176 70 2564 · 177 74 500000 LB · 178 79 14014 ·
178 121 1361 · 181 112 10607 · 182 97 2286 · 182 135 3148 · 183 17 1570 ·
183 52 1255 · 185 136 500000 LB · 186 143 76037 · 187 120 498550 ·
189 100 500000 LB · 189 118 5800 · 193 40 11615 · 195 137 24423 ·
196 117 13824 · 198 58 146573 · 198 125 500000 LB · 199 61 8505

The 91 pairs with ≥ 100 atoms are listed with their graph statistics in the
analysis output (see the full table in the parent agent's report / lucky-graph-stats.jsonl).

## Best graph predictor: number of branching states

Let fwdBranch = number of forward-reachable states (from (0,0)) with out-degree ≥ 2.
Atoms are simple paths, so each branching state multiplies the path count.

- Correlation of fwdBranch with log10(atom_count) among pairs with atoms: **r = 0.747**
  (regression: log10(count) ≈ 0.24 + 0.036 · fwdBranch). Within the lucky 48 alone, r = 0.575.
- **fwdBranch ≥ 30** (lucky = ≥ 1,000): predicted 91 pairs, TP 45, FP 46, FN 3 →
  **precision 0.495, recall 0.938**. For lucky = ≥ 100: precision 0.769, recall 0.769.
- **fwdBranch ≥ 10**: recall 1.000 for ≥ 100 atoms (all 91 caught, 326 predicted).
- Two-regime rule **fwdBranch ≥ 30 OR fwdAvgOut ≥ 3**: predicted 211 pairs (1.07% of
  all pairs), TP 48, FP 163, FN 0 → **precision 0.227, recall 1.000** for ≥ 1,000.
  The OR catches a second regime: 3 lucky pairs with tiny but very dense graphs —
  (107, 25), (183, 17), (199, 61): fwdLive only 15–21 states, fwdAvgOut 3.1–3.9.
  The other 45 lucky pairs are the big-graph regime: fwdLive 36–4,150, fwdAvgOut
  1.04–1.3, fwdBranch 30–469.

The 3 false negatives of fwdBranch ≥ 30 are exactly those dense-small-graph pairs.
The top false positives are near-misses just under 1,000 atoms (961, 957, 923, 865…),
so the predictor is really predicting "hundreds of atoms", and 1,000 is an arbitrary cut.

## What FAILED as a predictor

- **Average out-degree**: essentially useless. Correlation with log10(count) is 0.04
  over all live states and 0.09 over forward-reachable states. Ordinary pairs with
  atoms have median forward avgOut 1.29 and max 12.9; lucky pairs range 1.04–3.94.
  The earlier impression (lucky ~1.3–1.5 vs ordinary ~1.0) came from a few
  cherry-picked pairs and from averaging over all live states, which dilutes the
  forward-reachable branching with unreachable dead ends.
- **Largest SCC**: 45/48 lucky pairs have their whole forward-reachable graph in one
  strongly connected component (vs 27% of atom pairs generally) — striking, but
  sccMax ≥ 100 alone predicts 7,040 pairs (precision 0.006). It does not discriminate.
- **fwdLive alone**: ≥ 100 gives precision 0.212, recall 0.833 — worse than fwdBranch.

## Arithmetic patterns in the lucky pairs

All of these are *necessary-but-weak*: they hold for all (or nearly all) lucky pairs
but also for most ordinary pairs, so precision is ~0.004–0.007. None is a predictor
on its own.

- **Exclusions (0 exceptions in 48 lucky pairs)**: b mod k is never 0 or 1 (i.e. k ∤ b
  and k ∤ b−1); (k−1) ∤ b and (k+1) ∤ b. By contrast 25% of all atom pairs violate
  at least one of these. Also b mod k is never small: min 5, median b%k/k = 0.53
  (vs 0.39 for atom pairs, 0.02 at the 10th percentile).
- **gcd(b, k) ∈ {1, 2}** for all 48 lucky pairs (91.7% are 1); gcd(b, k) > 2 never occurs.
- **k² > b** for all 48 lucky pairs (k > √b). Weak, since most pairs satisfy it anyway.
- **gcd(b, k²−1) > 1** in 83% of lucky pairs vs 51% of all pairs — but 8 lucky pairs
  are exceptions, so it is not necessary.
- **Primality**: no signal. b prime in 12.5% of lucky pairs (26% of atom pairs);
  b−1 prime 21%, b+1 prime 23%, k prime 27% — all near baseline.
- **k/b ratio**: lucky pairs span 0.09–0.81, median ~0.53; no narrow band.
- **Recurring k**: k=93 is lucky at b=128, 136, 148; k=74 at 135, 177; k=68 at 99, 174;
  k=32 at 126, 153; k=61 at 143, 199; k=97 at 172, 182. No k is lucky at many bases,
  and no base has more than 2 lucky k's. No k-only pattern emerges.

Combined arithmetic screen (k² > b AND gcd(b,k) ≤ 2 AND b%k ≥ 5): recall 1.000,
precision 0.004 (12,023 of 19,701 pairs pass). It excludes ~40% of pairs and nothing more.

## What this means for base 100,000

- The graph-only screen **does** solve the enumeration problem: the two-regime rule
  flags 1% of pairs and catches every lucky pair, so a database build could enumerate
  atoms only for flagged pairs and record count-only statistics for the rest — without
  ever enumerating millions of atoms. The explosion is in the DFS, not in the graph.
- It does **not** solve the graph-build problem: building the graph is O(k³) per pair,
  Σ ≈ b⁴ per base, which is what makes base 100,000 infeasible (~1,000 years in C
  on one core, per earlier estimates). The next step would be computing fwdBranch
  (or edge counts) *without* iterating all (rp, r, rNext) triples — e.g. counting, for
  each state, how many rNext satisfy the digit congruence, by modular arithmetic
  in O(k²) or O(k). Whether that counting has a closed form is the open question.
- Caveats: counts for 12 pairs are lower bounds (500,000 abort); the 1,000-atom
  threshold is arbitrary; all patterns are fitted on bases ≤ 200 and may not
  extrapolate; the arithmetic "exclusions" are empirical (0/48) with no proof.
