"""Verified cases for find_atoms.

These are the cases checked against brute force / by hand on
2026-11-28. If a change to the code breaks one of these, the change
is wrong — or the definition in README.md has changed, and the test
needs updating deliberately, not silently.

Run:  python3 -m pytest tests/   (or python3 tests/test_find_atoms.py)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from palintiples.palintiples import find_atoms, find_all_atoms_for_base


def test_base10_k4():
    assert find_atoms(10, 4) == [(2, 1, 7, 8)]  # 2178


def test_base10_k9():
    assert find_atoms(10, 9) == [(1, 0, 8, 9)]  # 1089


def test_base5_k2():
    assert find_atoms(5, 2) == [(1, 3)]


def test_base14_k3():
    assert find_atoms(14, 3) == [
        (1, 10, 7, 3, 5),
        (1, 10, 7, 3, 6, 10, 7, 3, 5),
        (1, 10, 8, 12, 3, 5),
    ]


def test_base24_k17_count():
    assert len(find_atoms(24, 17)) == 5


def test_base63_k40_count():
    assert len(find_atoms(63, 40)) == 1


def test_base122_k36_count():
    # The 19-vs-2477 case: 2477 was molecules included.
    assert len(find_atoms(122, 36)) == 19


def test_base122_total_count():
    assert sum(len(v) for v in find_all_atoms_for_base(122).values()) == 267


def test_molecules_are_not_atoms():
    # 21978 reduces to 2178; (1, 4, 3) in base 5 reduces to (1, 3);
    # (2, 28, 119, 95, 28, 119, 93) in base 122 reduces to (2, 28, 119, 93).
    assert (2, 1, 9, 7, 8) not in find_atoms(10, 4)
    assert (1, 4, 3) not in find_atoms(5, 2)
    assert (2, 28, 119, 95, 28, 119, 93) not in find_atoms(122, 42)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"pass: {name}")
    print("all tests passed")
