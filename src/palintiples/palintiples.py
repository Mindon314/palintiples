import sys, os
import time
from datetime import datetime
from collections import Counter, deque


def find_atoms(base, mult, max_len=2000):
    if mult < 2 or mult >= base:
        return []

    mod = mult * mult - 1
    adj = {}
    rev_adj = {}

    for rp in range(mult):
        for r in range(mult):
            state = (rp, r)
            edges = []
            base_term = rp * base

            for r_next in range(mult):
                diff = r_next * base - r
                rp_next = (base_term + mult * diff) % mod

                if rp_next < mult:
                    num_a = mult * (base_term - rp_next) + diff
                    if num_a % mod == 0:
                        a = num_a // mod
                        b = mult * a - base_term + rp_next

                        min_a = 1 if state == (0, 0) else 0
                        if min_a <= a < base and 0 <= b < base:
                            next_state = (rp_next, r_next)
                            edges.append((next_state, a, b))
                            rev_adj.setdefault(next_state, []).append(state)

            if edges:
                adj[state] = edges

    if (0, 0) not in adj:
        return []

    odd_pivots = {}
    for rp in range(mult):
        for r in range(mult):
            if rp == r:
                continue
            num_c = rp * base - r
            if num_c >= 0 and num_c % (mult - 1) == 0:
                c = num_c // (mult - 1)
                if 0 <= c < base:
                    odd_pivots[(rp, r)] = c

    live_states = set()
    queue = deque()

    for r in range(mult):
        target = (r, r)
        live_states.add(target)
        queue.append(target)

    for pivot_state in odd_pivots:
        if pivot_state not in live_states:
            live_states.add(pivot_state)
            queue.append(pivot_state)

    while queue:
        curr = queue.popleft()
        for prev in rev_adj.get(curr, ()):
            if prev not in live_states:
                live_states.add(prev)
                queue.append(prev)

    if (0, 0) not in live_states:
        return []

    atoms = []
    left_digits = []
    right_digits = []
    visited = {(0, 0)}

    def dfs(state):
        # Record odd-length atom if valid, then continue exploring pure-deletion paths
        if state in odd_pivots and (len(left_digits) * 2 + 1) <= max_len:
            c = odd_pivots[state]
            atoms.append(
                tuple(left_digits + [c] + list(reversed(right_digits)))
            )

        if (len(left_digits) + 1) * 2 > max_len:
            return

        for next_state, a, b in adj.get(state, ()):
            if next_state not in live_states or next_state in visited:
                continue

            left_digits.append(a)
            right_digits.append(b)

            rp_next, r_next = next_state
            if rp_next == r_next:
                atoms.append(tuple(left_digits + list(reversed(right_digits))))
            else:
                visited.add(next_state)
                dfs(next_state)
                visited.remove(next_state)

            left_digits.pop()
            right_digits.pop()

    dfs((0, 0))
    return atoms


def find_all_atoms_for_base(base, max_len=2000):
    results = {}
    for mult in range(2, base):
        atoms = find_atoms(base, mult, max_len=max_len)
        if atoms:
            results[mult] = atoms
    return results


if __name__ == "__main__":
    if 1==1:
        g = 122
        print(f"\nbase = {g} at {datetime.now().strftime("%Y-%m-%d %X")}")
        all_atoms = find_all_atoms_for_base(g)
        for k, seqs in all_atoms.items():
            print(f"k = {k}: {len(seqs)} atom(s)")
            for s in seqs:
                print(f"  (len {len(s)}) {s}")
    else:
    # --- Quick Verification on (14, 3), (24, 17), and (63, 40) ---
        for g, k in [(10,4), (10,9), (5,2), (14, 3), (24, 17), (63, 40)]:
            found = find_atoms(g, k)
            print(f"Base {g}, k={k} -> {len(found)} atom(s):")
            for seq in found:
                print(f"  Len {len(seq)}: {seq}")

    '''
    print("Base 10:", find_all_atoms_for_base(10))
    print("Base 24:", find_all_atoms_for_base(24))
    '''
