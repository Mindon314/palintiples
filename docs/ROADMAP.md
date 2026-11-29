# Roadmap

This is a living plan, not a commitment to build everything now.
The project is on hold while Rick evaluates harnesses (Muse, Claude
Code, …) and other projects (e.g. buying new computers). This repo
exists so the work can be picked up later without re-deriving it
from a chat transcript.

## Phase 0 — Done: a place to stand (2026-11-28)

- [x] Repo skeleton: code, tests, DB schema, docs
- [x] `find_atoms` provisionally verified (see `STATUS.md`)
- [x] Atom/molecule definition written down in `README.md`

## Phase 1 — Data: make results queryable

- [ ] SQLite database per `db/schema.sql`: runs, atoms, palintiples,
      and the reduction (which atom a molecule reduces to).
- [ ] A script to run a survey (e.g. all bases up to N, or one
      base/k) and store the results, resumable across runs.
- [ ] A few canned SQL queries: counts by base/k, length
      distributions, longest atoms, atoms by k.

## Phase 2 — Statistics

- [ ] Length and count distributions by base and k.
- [ ] Which (base, k) have many atoms, which have none, and why.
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

## Decisions still open

- SQLite vs a server database (PostgreSQL) once the data gets large.
- GUI technology: web UI, or a native app per OS.
- Where the GitHub remote lives, and whether the repo is public
  or private.
