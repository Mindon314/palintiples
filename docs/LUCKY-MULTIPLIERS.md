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

## RE-RUN (2026-12-02) — graph hunt on TRUE counts, bases 2–300

Done. The generator script was lost in a VM restart, so it was
rewritten from the method in this doc as
`scripts/graph_stats.js` (same transitions as
`src/palintiples/palintiples.js`, same live/forward/SCC features).
Validated first: it reproduces the original
`~/workspace/lucky-graph-stats.jsonl` **exactly on all 19,701
rows** (bases 2–200), then extended to bases 201–300 (24,850
more pairs, ~15 min wall-clock in 4 parallel chunks). Full
feature set: `~/workspace/lucky-graph-stats-2-300.jsonl`
(44,551 pairs). Scoring script: `scripts/analyze_lucky.py`.

### The old rule survives on recall, collapses on precision

Lucky = ≥ 1,000 **true** atoms (10 pairs). The old two-regime
rule, **fwdBranch ≥ 30 OR fwdAvgOut ≥ 3**:

- flagged 534 pairs (1.20% of all pairs), **TP 10, FP 524,
  FN 0 → precision 0.019, recall 1.000**. It still catches
  every true lucky pair — including the two dense-small ones,
  (202,22) and (202,43) (fwdBranch 22, fwdAvgOut 4.05), which
  only the OR's second arm catches, exactly as in the old
  hunt. But precision fell from 0.227 (unfiltered) to 0.019:
  there are simply far fewer lucky pairs to find, and the
  rule flags 524 others.
- **fwdBranch ≥ 30 alone: recall 0.800** — it misses exactly
  the two (202,·) pairs, the same failure mode as the old
  hunt's dense trio.
- At the looser ≥ 100 threshold (51 pairs): old rule recall
  0.941, precision 0.090; it misses (186,65) [229 atoms,
  fwdBranch 26], (192,29) [104, fwdBranch 25] and (277,183)
  [300, fwdBranch 11 — a genuine miss, not near-threshold].
- Correlation of fwdBranch with log₁₀(true count) over the
  9,059 pairs with atoms: **r = 0.430** (was 0.747 on
  unfiltered counts). Branching predicts *molecule* counts
  far better than true-atom counts.

### No better graph-only rule was found

Grid search over single-feature thresholds and fwdBranch OR
fwdAvgOut combinations (lucky ≥ 1,000):

- Best by F1: fwdBranch ≥ 73 (flagged 101, precision 0.050,
  recall 0.500, F1 0.090) — buys precision by giving up half
  the lucky pairs.
- Best precision at recall 1.000: fwdBranch ≥ 22 (flagged
  415, precision 0.024) — only a marginal improvement over
  the old rule's 534 flagged.
- Best OR rule by F1: fwdBranch ≥ 60 OR fwdAvgOut ≥ 4.0
  (flagged 252, precision 0.032, recall 0.800).
- Honest summary: nothing does dramatically better than the
  old rule. The old rule remains the best *screen* (enumerate
  1.2% of pairs, catch all 10 lucky ones), but on true counts
  it is a screen for "has a branching forward graph", not for
  "has ≥ 1,000 atoms": of the 534 flagged pairs, 357 have
  just 1–9 true atoms, 111 have 10–49, 18 have 50–99, 38
  have 100–999, and 10 have ≥ 1,000. (Notably, **zero**
  flagged pairs have no atoms at all — the rule never fires
  on an atomless pair.)

### Arithmetic patterns: unchanged on the 10 true lucky pairs

All 10 pass the old exclusion set with **0 exceptions**: k ∤ b,
k ∤ b−1, (k−1) ∤ b, (k+1) ∤ b, gcd(b,k) ∈ {1,2}, k² > b.
gcd(b, k²−1) > 1 holds for 8 of 10 — (202,22) and (281,58)
are the exceptions, the same ~80% rate as the old hunt.
Baseline: 61.5% of all 9,059 true-atom pairs pass the whole
exclusion set, so these patterns remain necessary-but-weak.

### (202,22) / (202,43): a SYMMETRY, not a coincidence

Settled. The two pairs have **identical length histograms**
(every length 3–37, same count at each length), zero atom
overlap, and their forward-reachable state graphs are
**isomorphic as directed graphs** (verified by backtracking
search, preserving diagonal and odd-pivot classes): both have
fwdLive 22, fwdEdges 89, fwdBranch 22, fwdAvgOut 4.05,
fwdMaxOut 5, and the same out-degree multiset
[2,2,2,2,4×9,5×9]. Atoms are simple paths in the forward
graph, so isomorphic graphs give identical atom counts by
length. The isomorphism is on the bare graph (the digit
labels differ — e.g. (2,19,46) vs (1,19,47)). Note the
k=43 forward states are all even-coordinate pairs, and
43 = 2·22 − 1. The deeper algebraic reason for the
isomorphism is still open — worth a look, since it may be a
family of such twin pairs, not a one-off.

### TWIN-PAIR CHECK (2026-12-02) — it IS a family, and twins are everywhere

Done, with `scripts/twin_check.py` (reproduces the features file
exactly on 16/16 sampled pairs; the isomorphism test was validated
on the (202,22)/(202,43) pair and spot-verified edge-by-edge on
three other pairs).

**The doubling map is the algebraic reason.** For same-base pairs
with k2 = 2·k1 − 1, the map (rp, r) ↦ (2·rp mod k2, 2·r mod k2) is
a class-preserving isomorphism of the forward graphs for **142
pairs** (of 378 size-matched candidates among 1,864 same-base
(k, 2k−1) pairs both with atoms). The big ones are (202,22)~(202,43)
(8,750 atoms each) and (298,40)~(298,79) (570 each); a third at
count ≥ 10 is (290,52)~(290,103) (10 each). The rest are small
(121 with 1 atom, 16 with 2, 2 with 3) — same mechanism, tiny
graphs. Doubling chains occur: base 240 has k = 2, 3, 5, 9 (and
15, 29) all mutually isomorphic, so k ↦ 2k−1 can be iterated.
Full list: `docs/doubling-twins.json`. A general proof that the
doubling map is an isomorphism whenever the forward graphs have
the same size is still open — 236 of the 378 size-matched pairs
fail it, so size equality is not sufficient.

**Systematic check: every candidate group is one isomorphism
class.** Grouping all 9,059 pairs by (true-atom count, length
histogram, forward-graph signature) with count ≥ 5 gives 32
groups covering 177 pairs, and every group collapses to a
single isomorphism class (backtracking, start fixed, diagonal
and odd-pivot classes preserved). Headline groups: a 4-way class
(259,16), (271,25), (298,40), (298,79) — 570 atoms each, across
three bases and four multipliers; (76,27)~(153,32), 68 atoms;
(82,16)~(283,16), 26 atoms — same k, different bases, and
different b mod (k²−1) (82 vs 28), so the cross-base residue
trick does NOT explain that one; (137,14)~(158,14), 14 atoms.
The largest group is 28 pairs sharing one 9-state graph with
10 atoms each. Full list: `docs/twin-groups.txt`. Four pairs
were compared on invariants only (fwdLive 44–134, too big for
the backtracker): (268,18)~(276,18), (194,52)~(209,52),
(120,17)~(168,17), (233,32)~(281,32).

**Honest caveat: isomorphism does not force identical filtered
counts.** (83,9) and (59,25) have genuinely isomorphic forward
graphs (verified edge-by-edge) and identical unfiltered counts
(50 each, longest 13), but 10 vs 9 true atoms — the subsequence
filter bites differently because the digit labels differ. So
the twin groups are twins by measurement (identical filtered
histograms read from the database) plus structure, and why the
filter bites identically inside a group is a new open question.
The 32 groups above were screened on filtered counts, so the
caveat does not touch them — but no twin claim should rest on
the graph alone.

### What this means (revised)

- The graph screen still solves the *enumeration* problem in
  the weak sense: enumerate the flagged 1.2% of pairs and you
  catch all 10 lucky pairs. But the payoff is far smaller
  than on unfiltered counts, because true lucky pairs are
  rare (10 in 9,059) and the screen's precision is 0.019.
- The graph-build problem is unchanged and still the
  bottleneck (O(k³) per pair, Σ ≈ b⁴ per base). The next
  step remains computing fwdBranch without iterating all
  (rp, r, rNext) triples.
- Open: a general proof of the doubling isomorphism, and why the
  subsequence filter bites identically inside a twin group (see the
  (83,9)/(59,25) counterexample in the twin-pair check above).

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
