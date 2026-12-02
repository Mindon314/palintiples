# Parametric families mined from the atoms database (bases 2–200)

## Method
- Data: `db/atoms.db`, 389,015 stored atoms, bases 2..200.
- Control: grouped 4-digit atoms by digit pattern. The 1089 family
  (q, q-1, kq-1, kq), B = p*q, k = p-1, was rediscovered: 798/1556
  4-digit atoms match it exactly.
- Then grouped the 758 non-1089 4-digit atoms, and the 6- and 8-digit
  atoms, by digit templates (digits as functions of B, k, and small
  parameters). The recurring template was (1, 0, d, k).
- Verification of a candidate: (a) symbolic — sympy factorisation of
  reverse(n) − k·n; (b) numeric atom-ness — direct subsequence test
  (no proper subsequence of length ≥ 2 is a palintiple), which is
  Rick's definition, NOT just membership in find_atoms output
  (see the caveat below).

## CONFIRMED — Rick's 2-digit family (added 2026-12-01)

Integers p > 1, q > 2. Let

    B = p·q − 1,     k = q − 1.

Then the 2-digit tuple

    (p − 1,  p·k − 1)  =  (p − 1, p(q−1) − 1)

is an atom. Verified by Muse for p = 2..20, q = 3..20 (342/342 pass):
every one is a palintiple and in `find_atoms` output. Examples:
p=3,q=3 gives base 8, k=2, atom (2,5); p=5,q=4 gives base 19, k=3,
atom (4,14). ("pm−1" in Rick's note means p times the multiplier,
minus 1.) Atom-ness is automatic: a 2-digit palintiple has no
proper subsequence of length ≥ 2, and a 1-digit subsequence cannot
be a palintiple (its reverse is itself, and k ≥ 2), so there is
nothing for it to reduce to — no subsequence test is needed.
This is the simplest parametric family of all, and it accounts
for many of the 2-digit atoms in the database.

Let d ≥ 1 be an integer and (B, k) satisfy

    d · B · (B − k) = k² − 1,     2 ≤ k < B.

Then all three of the following are palintiples, and (verified)
atoms:

    length 4:  (1, 0, d, k)
    length 5:  (1, 1, d, k+d, k)
    length 6:  (1, 1, d+1, k+d, k+d, k)

Symbolic proof of the palintiple part (sympy): with
C = d·B·(B−k) − (k²−1),

    reverse − k·n = C            (length 4)
    reverse − k·n = (B+1)·C      (length 5)
    reverse − k·n = (B²+B+1)·C   (length 6)

so reverse = k·n iff C = 0. Atom-ness was verified by direct
subsequence test for every solution with d = 1..7, B < 3000, and
for the Fibonacci d = 1 sequence up to B = 121,393. A general
proof of atom-ness (no 2- or 3-digit subsequence is a palintiple)
is not yet written down — that is the remaining step for a paper.

### Sub-families (all are the same condition, different d / solutions)
- 1089 family: k = B−1, then d = B−2. (q = 1 case of Rick's family.)
- "Family A" (found first in the data, B = m²−1): B = m²−1,
  k = m²−m−1, d = m−2, m ≥ 3. E.g. (8,5,1), (15,11,2), (24,19,3),
  (35,29,4), (48,41,5), (63,55,6), (80,71,7), (99,89,8), ...
  For each such (B,k) the database also holds the length-5 and
  length-6 atoms above — a 3-atom tower, plus lengths 8, 9 which
  are molecules (see caveat).
- Fibonacci family (d = 1): (B,k) = (3,2), (8,5), (21,13), (55,34),
  (144,89), (377,233), (987,610), (2584,1597), (6765,4181),
  (17711,10946), (46368,28657), (121393,75025), ... — Pell sequence,
  B_{next} = 3·B − B_{prev}, same for k. Condition is B(B−k) = k²−1.
- Per fixed d the solutions form a Pell-type recurrence, hence
  infinitely many (B,k) per d. Examples: d=2: (4,3),(15,11),(56,41),
  (209,153),(780,571); d=3: (5,4),(24,19),(115,91),(551,436);
  d=4: (6,5),(35,29),(204,169),(1189,985); d=5: (7,6),(48,41),
  (329,281). In the database, 215 of 4448 (B,k) pairs satisfy the
  condition for some integer d.

## LINEARITY — scalar multiples and sums (Rick, 2026-12-01)

Atoms form a "linear space", in a way. The palintiple equation
is linear in the digits: if two digit-tuples of the same length
in the same (B, k) satisfy reverse(n) = k·n, then so does any
digit-wise combination of them — *provided no digit overflows*
(i.e. every resulting digit stays < B, and the first and last
stay non-zero). So an atom can be multiplied by a constant, and
two atoms added together, to give another palintiple — except
that the digits will usually overflow and ruin it.

Examples (verified against `find_atoms`):

- Base 11, k=3: `find_atoms` gives exactly [(1,4), (2,8)].
  Here (2,8) is the root: it is the p=3,q=4 case of Rick's
  2-digit family. (1,4) is a *consequence* of (2,8) by
  linearity — not by multiplication, but by *division*: (2,8)/2.
  (The ray runs both ways: a family atom generates its
  multiples upward until overflow, and its divisors downward.)
  Tripling (2,8) would give (6,24), which overflows base 11,
  so the ray stops there.
- Base 19, k=4: `find_atoms` gives exactly [(1,5), (2,10),
  (3,15)]. (3,15) is the p=4,q=5 case of Rick's 2-digit family;
  since it has the common factor 3, linearity immediately gives
  the other two, by division.

For 2-digit atoms this is airtight: a 2-digit palintiple is
automatically an atom, so every non-overflowing scalar multiple
of a 2-digit atom is an atom too. And it is *common* for
2-digit atoms, not rare: in the filtered database (bases to
300), 1,018 of the 2,507 two-digit atoms (41%) are scalar
multiples of a smaller 2-digit atom in the same pair, across
463 pairs — e.g. (17,5): (2,14) = 2×(1,7); (29,5): (4,24) =
4×(1,6). So when a 2-digit family produces one atom with a
common factor, the whole "ray" of multiples comes free, up to
the overflow limit — which is why the 2-digit family so often
shows up as a little cluster rather than a single atom.

In fact the 2-digit case is completely solved (2026-12-01):
for a 2-digit atom (a,b) the palintiple equation is
b(B−k) = a(kB−1), so the ratio b/a is *fixed* by (B,k) —
b/a = (kB−1)/(B−k). Every pair's 2-digit atoms lie on
exactly one ray, with primitive direction (B−k, kB−1)
reduced (verified: 0 exceptions in all 1,489 pairs with
2-digit atoms). The 2-digit family is one way a ray gets a
named member; a ray with no family atom in it (e.g. (13,5):
just (1,8)) is still fully explained by that ratio equation
— whether to call those atoms "tame" is a definitional
question, but there is nothing accidental about them.

For longer atoms the same digit-wise scaling preserves the
palintiple equation, but atom-ness is NOT automatic: a scaled
atom could contain a shorter palintiple subsequence that does
not scale back down to integers, so each scaled longer atom
needs its own subsequence check. That is presumably why this
was never noticed before — with longer atoms the overflow
almost always kills it first.

## TAME vs ROGUE — how much do the known families explain? (2026-12-01)

Rick's proposal: classify every atom as belonging to a "tame"
family (works for an obvious algebraic reason) or "rogue" (rare,
unique, works just by random accident). If the scheme worked
well, the rogues would be the most interesting atoms of all.

Baseline measurement on the filtered database (71,498 true
atoms, bases to 300), counting each atom once against the
families known so far. A ray counts as tame only if it hangs
off a family atom — the family atom is the root, and its
multiples *and* divisors are its consequences (see LINEARITY
above: (2,8) is the root in base 11, (1,4) its division
consequence; a multiple of a rogue atom is still rogue):

- family atoms (master, 1089, 2-digit): 2,404 (3.4%)
- ray consequences of a family atom: 756 (1.1%)
- **tame (union): 3,160 atoms (4.4%)**
- **rogue (in none of them): 68,338 atoms (95.6%)**

So with the families known today, the overwhelming majority
are rogue — including nearly all the long atoms (31,197 rogues
have length ≥ 38) and most short ones too: e.g. (11,7,(1,1,8))
belongs to no family and generates no ray. The tame families
cluster at short lengths (master ≤ 6, 1089 = 4, 2-digit = 2).

Two readings, still open: either most atoms really are rogue,
and the tame families are the exception (1089 very unusual);
or there are more tame families still to find, and the rogue
share will shrink as they are found. The long atoms in the
lucky pairs are the test case — if a tame explanation exists
for them, it has not been found yet.

## SHADOW, not a new family — lengths 8 and 9 in the same tower
At the same (B,k), the database also lists length-8 and length-9
atoms, e.g. (21,13): (1,1,1,15,14,1,14,13) and
(1,1,1,14,14,1,1,14,13). Both contain the length-5 atom
(1,1,1,14,13) as a subsequence (delete a contiguous triple), so
under Rick's subsequence definition they are molecules, not atoms.

## CAVEAT — find_atoms output is NOT subsequence-minimal in general
Direct subsequence testing of the stored atoms:

    length 4: 1556 atoms,   0 fail (0.0%)
    length 5: 1073 atoms, 524 fail (48.8%)
    length 6:  669 atoms,   0 fail (0.0%)
    length 7:  498 atoms, 102 fail (20.5%)
    length 8:  597 atoms, 216 fail (36.2%)
    length 9:  983 atoms, 729 fail (74.2%)
    length 10: 389 atoms, 109 fail (28.0%)

E.g. find_atoms(11,7) returns both (1,1,8) and (1,1,9,1,8), although
the latter contains the former as a subsequence. This is exactly
the unproved claim (3) in README §7.3 (continuing past an odd
pivot): the pivot digit can reappear elsewhere in the longer
number, so the longer palintiple contains the recorded odd atom.
Even lengths do NOT pass cleanly: lengths 8 and 10 fail at 36.2%
and 28.0% in the same data. Only lengths 2, 3, 4 and 6 pass cleanly
in the range checked. Consequence: the database's atom counts
overcount true (subsequence) atoms at most lengths, and any family
claim must be verified with the independent subsequence test, as
done above — membership in find_atoms output alone is not enough.
(2026-12-01 update: the database has since been rebuilt with a
subsequence filter to base 300 — see `scripts/build_atoms_db.js`
and the addendum at the top of `docs/LUCKY-MULTIPLIERS.md` — so
the counts in the rebuilt `pair_stats.jsonl` ARE true-atom counts.)

## No other recurring template found
- The 652 non-family 6-digit atoms show no recurring digit
  template; they look like generic graph paths.
- The 8-digit outliers (32,17) and (69,47) are lucky-pair
  explosions with dozens of long atoms, not parametric families.
- The 17 (1,1,x,y,y,k) 6-digit atoms are all members of the
  (1,0,d,k) family (x = d+1, y = k+d); the 17 (1,1,...) 8-digit
  atoms are likewise all in that family (as molecules, see above).
