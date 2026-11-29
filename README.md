# Palintiples

Investigate very long palintiples up to very large bases.

A **palintiple** is a number `n` in base `b` with `reverse(n) = k * n`,
where `reverse` reverses the digits of `n` in base `b`, and `2 <= k < b`.
The leading and last digits are non-zero.

## Atom vs molecule

- An **atom** is a palintiple that is minimal under digit removal: no
  removal of any digits (any subsequence, preserving order) gives
  another palintiple.
- A **molecule** is a palintiple from which one or more digits can be
  removed to get another palintiple.

Examples (base 10):

- `2178` is an atom: `8712 = 4 * 2178`.
- `21978` is **not** an atom: removing the middle `9` gives `2178`.
- `1089` is an atom: `9801 = 9 * 1089`.

A cautionary example, base 122, k=42:
`(2, 28, 119, 95, 28, 119, 93)` looks like an atom, but deleting the
inner three digits `(95, 28, 119)` gives `(2, 28, 119, 93)`, a
palintiple. So it is a molecule, not an atom. Do not "fix" `find_atoms`
to return it.

## Layout

- `src/palintiples/palintiples.py` — the key module: `find_atoms(base, mult)`,
  `find_all_atoms_for_base(base)`. Developed with Gemini, provisionally
  verified with Muse on 2026-11-28 (see `docs/STATUS.md`).
- `tests/test_find_atoms.py` — the verified cases. Run with
  `python3 -m pytest tests/` or `python3 tests/test_find_atoms.py`.
- `db/schema.sql` — SQLite schema for storing runs, atoms and
  palintiples, so results can be SQL-queried instead of re-derived.
- `docs/ROADMAP.md` — where this is going: database, GUI, statistics,
  C translation, cross-platform (macOS / Windows / Linux).
- `docs/STATUS.md` — what has been checked so far, and what is still open.

## Status

Provisionally: the current `find_atoms` is believed correct.
The 19-vs-2477 confusion for base 122, k=36 was resolved on
2026-11-28: the previous version counted 2,477 palintiples (molecules
included) as "atoms"; the current version returns the 19 atoms.
See `docs/STATUS.md`.

## Running it

```sh
python3 src/palintiples/palintiples.py
```

That runs the base-122 survey in `__main__`. No third-party
dependencies — Python 3 standard library only, for now.
