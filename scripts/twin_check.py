#!/usr/bin/env python3
"""Systematic twin-pair check for palintiples, bases 2-300.

A "twin" pair is two (base, k) pairs whose forward-reachable state
graphs are isomorphic as directed graphs, with the isomorphism fixing
the start state (0,0) and preserving the diagonal (rp==r) and
odd-pivot node classes. Atoms are simple paths from (0,0) to a
diagonal or odd-pivot target, so isomorphic graphs have identical
unfiltered palintiple counts; the filtered (true-atom) counts were
checked directly against db/atoms.db, not inferred from the graphs.

Two findings (2026-12-02, docs/LUCKY-MULTIPLIERS.md):

1. Doubling twins: for same-base pairs with k2 = 2*k1 - 1, the map
   (rp, r) -> (2*rp mod k2, 2*r mod k2) is an isomorphism of the
   forward graphs for 142 pairs (of 378 size-matched candidates among
   1,864 same-base (k, 2k-1) pairs both with atoms). The big ones are
   (202,22)~(202,43) with 8,750 atoms each and (298,40)~(298,79)
   with 570 each. Doubling chains occur, e.g. base 240:
   k = 2, 3, 5, 9 (and 15, 29) all mutually isomorphic.
2. Candidate-group scan: grouping pairs by (true-atom count, length
   histogram, forward-graph signature) with count >= 5 gives 32
   groups covering 177 pairs; every group collapses to a single
   isomorphism class (backtracking-verified except 4 pairs with
   fwdLive 44-134, where only the invariants were compared).

Caveat: graph isomorphism alone does NOT force identical filtered
counts. Counterexample: (83,9) and (59,25) have genuinely isomorphic
forward graphs (verified edge-by-edge) and identical unfiltered
counts (50 each), but 10 vs 9 true atoms -- the subsequence filter
bites differently because the digit labels differ. So twin groups
are twins by measurement (identical filtered histograms from the DB)
plus structure, and why the filter bites identically inside a group
is still open.

Usage:
  python3 scripts/twin_check.py --validate     # (202,22)~(202,43)
  python3 scripts/twin_check.py --doubling     # list all doubling twins
  python3 scripts/twin_check.py --groups       # candidate-group scan
"""
import argparse, collections, json, signal, sqlite3, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FEATS = Path('/home/hatch/workspace/lucky-graph-stats-2-300.jsonl')


def build_fwd(b, k):
    """Forward-reachable subgraph: (adj, classes). Port of graph_stats.js."""
    mod = k * k - 1
    adj = {}
    rev = collections.defaultdict(list)
    for rp in range(k):
        for r in range(k):
            edges = []
            base_term = rp * b
            for r_next in range(k):
                diff = r_next * b - r
                rp_next = (base_term + k * diff) % mod
                if rp_next < k:
                    num_a = k * (base_term - rp_next) + diff
                    if num_a % mod == 0:
                        a = num_a // mod
                        bb = k * a - base_term + rp_next
                        min_a = 1 if (rp == 0 and r == 0) else 0
                        if min_a <= a < b and 0 <= bb < b:
                            edges.append((rp_next, r_next))
                            rev[(rp_next, r_next)].append((rp, r))
            if edges:
                adj[(rp, r)] = edges
    odd = set()
    for rp in range(k):
        for r in range(k):
            if rp == r:
                continue
            num_c = rp * b - r
            if num_c >= 0 and num_c % (k - 1) == 0:
                c = num_c // (k - 1)
                if 0 <= c < b:
                    odd.add((rp, r))
    live = set()
    queue = []
    for r in range(k):
        t = (r, r)
        live.add(t); queue.append(t)
    for p in odd:
        if p not in live:
            live.add(p); queue.append(p)
    while queue:
        cur = queue.pop(0)
        for prev in rev.get(cur, []):
            if prev not in live:
                live.add(prev); queue.append(prev)
    start = (0, 0)
    fwd = set()
    if start in live:
        fwd.add(start)
        q = [start]
        while q:
            cur = q.pop(0)
            for t in adj.get(cur, []):
                if t in live and t not in fwd:
                    fwd.add(t); q.append(t)
    fadj = {s: sorted(t for t in adj.get(s, []) if t in fwd) for s in fwd}
    classes = {}
    for s in fwd:
        labs = set()
        if s == start:
            labs.add('start')
        if s[0] == s[1]:
            labs.add('diag')
        if s in odd:
            labs.add('odd')
        classes[s] = labs
    return fadj, classes


def invariants(fadj, classes):
    out_deg = collections.Counter(len(v) for v in fadj.values())
    in_deg = collections.Counter()
    for s, ts in fadj.items():
        for t in ts:
            in_deg[t] += 1
    in_deg = collections.Counter(in_deg.get(s, 0) for s in fadj)
    per_class_out = collections.defaultdict(collections.Counter)
    for s, ts in fadj.items():
        per_class_out[tuple(sorted(classes[s]))][len(ts)] += 1
    return {
        'n': len(fadj), 'edges': sum(len(v) for v in fadj.values()),
        'out_multiset': tuple(sorted(out_deg.items())),
        'in_multiset': tuple(sorted(in_deg.items())),
        'per_class_out': {k: tuple(sorted(v.items()))
                          for k, v in sorted(per_class_out.items())},
    }


def isomorphic(fadj1, cls1, fadj2, cls2):
    """Backtracking directed-graph isomorphism, start fixed, classes preserved."""
    if len(fadj1) != len(fadj2):
        return None
    if invariants(fadj1, cls1) != invariants(fadj2, cls2):
        return None
    indeg1 = collections.Counter()
    indeg2 = collections.Counter()
    for s, ts in fadj1.items():
        for t in ts:
            indeg1[t] += 1
    for s, ts in fadj2.items():
        for t in ts:
            indeg2[t] += 1
    start = (0, 0)
    nodes1 = sorted(fadj1, key=lambda s: (-len(fadj1[s]), s))
    cand = {s: [t for t in fadj2
                if cls2[t] == cls1[s]
                and len(fadj2[t]) == len(fadj1[s])
                and indeg2.get(t, 0) == indeg1.get(s, 0)] for s in nodes1}
    mapping = {start: start}
    used = {start}
    order = [start] + sorted((s for s in nodes1 if s != start),
                             key=lambda s: len(cand[s]))
    adj1_sets = {s: set(v) for s, v in fadj1.items()}
    adj2_sets = {s: set(v) for s, v in fadj2.items()}

    def consistent(s, t):
        for ms, mt in mapping.items():
            if (ms in adj1_sets[s]) != (mt in adj2_sets[t]):
                return False
            if (s in adj1_sets[ms]) != (t in adj2_sets[mt]):
                return False
        return True

    def search(i):
        if i == len(order):
            return dict(mapping)
        s = order[i]
        if s in mapping:
            return search(i + 1)
        for t in cand[s]:
            if t in used or not consistent(s, t):
                continue
            mapping[s] = t
            used.add(t)
            r = search(i + 1)
            if r is not None:
                return r
            del mapping[s]
            used.remove(t)
        return None

    return search(0)


def doubling_is_iso(b, k1, k2):
    """Is (rp,r) -> (2*rp mod k2, 2*r mod k2) a class-preserving isomorphism?"""
    a1, c1 = build_fwd(b, k1)
    a2, c2 = build_fwd(b, k2)
    if len(a1) != len(a2):
        return False
    m = {}
    for s in a1:
        t = ((2 * s[0]) % k2, (2 * s[1]) % k2)
        if t not in a2:
            return False
        m[s] = t
    if len(set(m.values())) != len(m):
        return False
    for s, t in m.items():
        if c1[s] != c2[t]:
            return False
    for s, ts in a1.items():
        if sorted(m[t] for t in ts) != sorted(a2[m[s]]):
            return False
    return True


def load_features():
    feats = {}
    for line in open(FEATS):
        d = json.loads(line)
        feats[(d['b'], d['k'])] = d
    return feats


def load_counts():
    con = sqlite3.connect(ROOT / 'db' / 'atoms.db')
    hist = collections.defaultdict(collections.Counter)
    for b, k, L in con.execute("SELECT base, mult, length FROM atoms"):
        hist[(b, k)][L] += 1
    return hist, {bk: sum(c.values()) for bk, c in hist.items()}


def candidate_groups(min_count=5):
    feats = load_features()
    hist, counts = load_counts()
    g = collections.defaultdict(list)
    for bk, c in hist.items():
        f = feats[bk]
        key = (counts[bk], tuple(sorted(c.items())),
               f['fwdLive'], f['fwdEdges'], f['fwdBranch'],
               round(f['fwdAvgOut'], 9), f['fwdMaxOut'], f['fwdDiag'])
        g[key].append(bk)
    return {k: sorted(v) for k, v in g.items()
            if len(v) > 1 and k[0] >= min_count}


class _Timeout(Exception):
    pass


def _alarm(signum, frame):
    raise _Timeout()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--validate', action='store_true')
    ap.add_argument('--doubling', action='store_true')
    ap.add_argument('--groups', action='store_true')
    ap.add_argument('--min-count', type=int, default=5)
    args = ap.parse_args()

    if args.validate:
        a1, c1 = build_fwd(202, 22)
        a2, c2 = build_fwd(202, 43)
        print('fwd sizes:', len(a1), len(a2))
        print('invariants equal:', invariants(a1, c1) == invariants(a2, c2))
        print('backtracking isomorphic:', isomorphic(a1, c1, a2, c2) is not None)
        print('doubling map is isomorphism:',
              doubling_is_iso(202, 22, 43))
        return

    if args.doubling:
        feats = load_features()
        con = sqlite3.connect(ROOT / 'db' / 'atoms.db')
        pairs = set((b, k) for b, k in
                    con.execute("SELECT DISTINCT base, mult FROM atoms"))
        _, counts = load_counts()
        tested = twins = 0
        for (b, k1) in sorted(pairs):
            k2 = 2 * k1 - 1
            if (b, k2) in pairs and k2 < b:
                if feats[(b, k1)]['fwdLive'] != feats[(b, k2)]['fwdLive']:
                    continue
                tested += 1
                if doubling_is_iso(b, k1, k2):
                    twins += 1
                    print(f"  twin: base {b} k {k1}~{k2} "
                          f"count {counts[(b, k1)]}")
        print(f"doubling: {tested} size-matched pairs tested, "
              f"{twins} verified")
        return

    if args.groups:
        signal.signal(signal.SIGALRM, _alarm)
        groups = candidate_groups(args.min_count)
        print(f"candidate groups (count>={args.min_count}): {len(groups)}")
        cache = {}

        def graph(bk):
            if bk not in cache:
                cache[bk] = build_fwd(*bk)
            return cache[bk]

        for key, pairs in sorted(groups.items(), key=lambda kv: (-kv[0][0], kv[1])):
            classes = []
            for bk in pairs:
                placed = False
                for rep, members in classes:
                    a1, cl1 = graph(rep)
                    a2, cl2 = graph(bk)
                    if len(a1) > 40:
                        # Too big for backtracking: invariants only.
                        if invariants(a1, cl1) == invariants(a2, cl2):
                            members.append(bk)
                            placed = True
                        print(f"  {rep}~{bk}: invariants-only "
                              f"(fwdLive {len(a1)})", flush=True)
                        break
                    signal.alarm(60)
                    try:
                        m = isomorphic(a1, cl1, a2, cl2)
                    except _Timeout:
                        m = 'TIMEOUT'
                    finally:
                        signal.alarm(0)
                    if m is not None and m != 'TIMEOUT':
                        members.append(bk)
                        placed = True
                        break
                if not placed:
                    classes.append((bk, [bk]))
            print(f"count {key[0]} fwdLive {key[2]} pairs {pairs} -> "
                  f"{len(classes)} class(es): {[m for _, m in classes]}",
                  flush=True)
        return


if __name__ == '__main__':
    main()
