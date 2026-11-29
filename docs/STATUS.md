# Status — 2026-11-28

## What was checked

`find_atoms` in `src/palintiples/palintiples.py` is the code as given
by Rick, developed with Gemini. No changes have been made to it in
this repo — the two fixes Muse proposed during the session were both
wrong under Rick's atom definition and were reverted.

Verified cases (all pass):

- Base 10, k=4 → `[(2, 1, 7, 8)]` (2178)
- Base 10, k=9 → `[(1, 0, 8, 9)]` (1089)
- Base 5, k=2 → `[(1, 3)]`
- Base 14, k=3 → 3 atoms
- Base 24, k=17 → 5 atoms (longest length 25)
- Base 63, k=40 → 1 atom
- Base 122, k=36 → 19 atoms; base 122 total → 267 atoms

Brute-force check (independent integer enumeration, lengths ≤ 6,
bases 3–9; lengths ≤ 7, bases 3–7): the program's atoms match the
brute-force atoms exactly, where "atom" means no subsequence
deletion gives another palintiple.

## The 19-vs-2477 confusion (resolved)

- The previous version reported `k = 36: 2477 atom(s)` for base 122.
- The current version reports 19 atoms for (122, 36).
- The 2,477 were palintiples, molecules included. The 12 examples
  Rick pasted from the old output all reduce to the same 12-digit
  atom `(2, 21, 69, 20, 7, 51, 8, 23, 112, 49, 44, 78)` by deleting
  the middle block of digits. Gemini was right to eliminate them.
- Separately, Muse counted all simple-path palintiples for
  (122, 36) as 3,646 — the previous version's 2,477 differs from
  that, so its enumeration differed somewhere (length cap or
  state handling). That discrepancy does not affect the atom count.

## The (122, 42) molecule (resolved)

`(2, 28, 119, 95, 28, 119, 93)` is a molecule, not an atom:
deleting `(95, 28, 119)` gives `(2, 28, 119, 93)`, a palintiple
for k=42. Do not add it.

## Still open

- No independent brute-force check exists for large bases / long
  lengths (e.g. base 122, k=36, lengths up to 68). The program is
  assumed correct provisionally, on the evidence above.
- The graph construction (`adj`, `live_states`, `odd_pivots`) has
  not been independently re-derived — only its output has been
  checked against brute force on small cases.
