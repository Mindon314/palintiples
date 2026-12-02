# Roadmap

This is a living plan, not a commitment to build everything now.
Updated 2026-12-01: the project is active again — the filtered
atoms database to base 300 is built, and the strategy below
(Rick, 2026-12-01) now drives what comes next.

## The overall strategy (Rick, 2026-12-01)

We concentrate on **atoms** first, to reduce the overall
complexity and number of palintiples. Atoms provide a "skeleton"
or framework to comprehend the whole palintiple space.

But **molecules are important too** — they are the bulk of the
space, and we will have to deal with them, not just atoms. (That
is also why keeping the unfiltered `find_atoms` output around is
useful: it is the molecules, and we need them.)

Young graphs show how molecules are created once you know the
atoms — but they say nothing about how those atoms are found.
They show how to *assemble* molecules: inserting "9"s and 0's,
and stringing together atoms belonging to the same (b, k) pair.
But they do not analyse atoms OR those "9"s in detail. The "9"
is the simplest example of what Rick calls an **extender** (or
**connector**): a block of digits that can be inserted into a
palintiple to make a longer palintiple.

- "9" is a single-digit extender; there are longer extenders:
  2-digit, 3-digit, etc.
- Example: the molecule `(2, 28, 119, 95, 28, 119, 93)` is
  created from the atom `(2, 28, 119, 93)` by inserting
  `(95, 28, 119)` — a 3-digit extender.

Extenders form a natural extension of atom theory. Someday they
need to be classified, organised and listed, with the same
treatment atoms got: a precise definition, classification by
length, a list in the database, and the "assembly" rules for how
extenders combine with atoms (and each other?) to generate all
molecules.

## Phase 0 — Done: a place to stand (2026-11-28)

- [x] Repo skeleton: code, tests, DB schema, docs
- [x] `find_atoms` provisionally verified (see `STATUS.md`)
- [x] Atom/molecule definition written down in `README.md`

## Phase 1 — Data: make results queryable (done, 2026-12-01)

- [x] SQLite database per `db/schema.sql`: runs, atoms, palintiples.
  Filtered rebuild to base 300: 9,059 pairs, 71,498 true atoms,
  all stored, `db/atoms.db` 104 MB. The unfiltered build is kept
  locally at `db/build-unfiltered-200/` — the molecules live there.
- [x] A script to run a survey and store the results, resumable
  across runs (`scripts/build_atoms_db.js`, with a subsequence
  filter and a resume-from-base option).
- [x] Canned queries (`scripts/query_atoms.py`): counts by base/k,
  top pairs, lucky pairs, and the atoms themselves.

## Phase 2 — Statistics (done on true counts, 2026-12-01)

- [x] Length and count distributions by base and k
  (`db/build/pair_stats.jsonl`).
- [x] Which (base, k) have many atoms: lucky pairs on true counts
  are just 10 ≥ 1,000, largest (202,22) and (202,43) with 8,750
  each (`docs/LUCKY-MULTIPLIERS.md`).
- [ ] Re-run the graph predictor hunt (fwdBranch etc.) on true
  counts — it was trained on unfiltered counts and must be
  re-checked.
- [ ] Growth: how do atom counts / max lengths scale with base?

## Phase 3 — GUI

- [ ] A viewer on top of the database: browse atoms by base/k,
      search by digits, show a palintiple and its reductions.
- [ ] Cross-platform from the start: the GUI should run on macOS,
      Windows and Linux — a web UI over the local database is the
      simplest way to get that.

## Phase 4 — C translation (speed)

- [ ] Translate the core search (`find_atoms`) to C, keeping the
      Python version as the reference implementation.
- [ ] The test suite in `tests/` is the contract: the C version must
      return exactly the same atoms as the Python version on every
      test case, including base 122, k=36 (19 atoms).
- [ ] Only then use C for the very long / very large-base surveys.

## Phase 5 — Molecules and extenders (Rick's next theory)

- [ ] Define extenders precisely (what counts, for which (b, k),
      of which lengths).
- [ ] Classify them: single-digit, 2-digit, 3-digit, ...
- [ ] Organise and list them, presumably in the database
      alongside atoms.
- [ ] Work out the "assembly" rules: how extenders combine with
      atoms (and each other?) to generate all molecules.
- [ ] Decide how much of this belongs in the README's theory and
      how much is a separate document.
- [ ] Update the Palintiple Calculator to the filtered algorithm
      (it still runs unfiltered `find_atoms`).

## Decisions still open

- SQLite vs a server database (PostgreSQL) once the data gets large.
- GUI technology: web UI, or a native app per OS.
- Where the GitHub remote lives, and whether the repo is public
  or private.
