#!/usr/bin/env python3
"""Re-evaluate the lucky-multiplier graph hunt on TRUE atom counts.

Joins graph features (scripts/graph_stats.js output, one JSON object
per (base, k) pair) with true atom counts from db/build/pair_stats.jsonl
and scores graph-only rules for predicting "lucky" pairs.

Usage:
  python3 scripts/analyze_lucky.py <graph-features.jsonl>...
      # feature files: ~/workspace/lucky-graph-stats.jsonl (bases 2-200)
      # plus the bases 201-300 chunks, e.g. /tmp/graph-201-225.jsonl ...
  python3 scripts/analyze_lucky.py --search
      # also grid-search single-feature and two-feature threshold rules

Prints, for thresholds 1000 and 100 true atoms: the old rule's
recall/precision, fwdBranch>=30 alone, the correlation of fwdBranch
with log10(count), and (with --search) the best rules found.
"""
import json, math, sys, argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def load_features(paths):
    feats = {}
    for p in paths:
        for line in open(p):
            d = json.loads(line)
            feats[(d['b'], d['k'])] = d
    return feats

def load_counts():
    counts = {}
    for line in open(ROOT / 'db' / 'build' / 'pair_stats.jsonl'):
        d = json.loads(line)
        counts[(d['base'], d['mult'])] = d['atom_count']
    return counts

def score(flagged, lucky):
    tp = len(lucky & flagged); fp = len(flagged - lucky); fn = len(lucky - flagged)
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return tp, fp, fn, prec, rec, f1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('features', nargs='+')
    ap.add_argument('--search', action='store_true')
    args = ap.parse_args()
    feats = load_features(args.features)
    counts = load_counts()
    pairs = sorted(set(feats) | set(counts))
    print(f"graph features: {len(feats)} pairs; true-count pairs: {len(counts)}")
    # correlation of fwdBranch with log10(true count) over pairs with atoms
    xs, ys = [], []
    for bk in pairs:
        c = counts.get(bk, 0)
        if c > 0 and bk in feats:
            xs.append(feats[bk]['fwdBranch']); ys.append(math.log10(c))
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    vx = sum((x - mx) ** 2 for x in xs); vy = sum((y - my) ** 2 for y in ys)
    print(f"corr(fwdBranch, log10 true count) over {n} pairs with atoms: "
          f"{cov / math.sqrt(vx * vy):.3f}")

    for thr in (1000, 100):
        lucky = {bk for bk, c in counts.items() if c >= thr}
        print(f"\n--- lucky = >= {thr} true atoms: {len(lucky)} pairs ---")
        rules = {
            'old: fwdBranch>=30 OR fwdAvgOut>=3':
                lambda f: f['fwdBranch'] >= 30 or f['fwdAvgOut'] >= 3,
            'fwdBranch>=30':
                lambda f: f['fwdBranch'] >= 30,
            'fwdBranch>=10':
                lambda f: f['fwdBranch'] >= 10,
            'fwdAvgOut>=3':
                lambda f: f['fwdAvgOut'] >= 3,
        }
        for name, rule in rules.items():
            flagged = {bk for bk, f in feats.items() if rule(f)}
            tp, fp, fn, prec, rec, f1 = score(flagged, lucky)
            print(f"  {name}: flagged={len(flagged)} TP={tp} FP={fp} FN={fn} "
                  f"precision={prec:.3f} recall={rec:.3f} F1={f1:.3f}")
            if fn:
                print(f"    missed: {sorted(lucky - flagged)}")

    if args.search:
        print("\n--- grid search (threshold rules, lucky >= 1000) ---")
        lucky = {bk for bk, c in counts.items() if c >= 1000}
        feat_names = ['fwdBranch', 'fwdAvgOut', 'fwdLive', 'fwdEdges',
                      'fwdMaxOut', 'branch', 'nLive', 'liveEdges', 'sccMax']
        # single-feature thresholds
        best = []
        for name in feat_names:
            vals = sorted({f[name] for f in feats.values()})
            for t in vals:
                flagged = {bk for bk, f in feats.items() if f[name] >= t}
                tp, fp, fn, prec, rec, f1 = score(flagged, lucky)
                best.append((f1, prec, rec, f"{name}>={t}", len(flagged)))
        best.sort(reverse=True)
        print("  best single-feature rules by F1:")
        for f1, prec, rec, rule, nf in best[:5]:
            print(f"    {rule}: flagged={nf} precision={prec:.3f} recall={rec:.3f} F1={f1:.3f}")
        # best precision among rules with recall 1.0
        rec1 = [b for b in best if b[2] == 1.0]
        rec1.sort(key=lambda b: -b[1])
        print("  best precision at recall 1.000:")
        for f1, prec, rec, rule, nf in rec1[:5]:
            print(f"    {rule}: flagged={nf} precision={prec:.3f} F1={f1:.3f}")
        # two-feature OR rules: branch threshold x avgOut threshold
        best_or = []
        for bt in (10, 20, 30, 40, 50, 60, 80, 100):
            for at in (1.5, 2.0, 2.5, 3.0, 3.5, 4.0):
                flagged = {bk for bk, f in feats.items()
                           if f['fwdBranch'] >= bt or f['fwdAvgOut'] >= at}
                tp, fp, fn, prec, rec, f1 = score(flagged, lucky)
                best_or.append((f1, prec, rec,
                                f"fwdBranch>={bt} OR fwdAvgOut>={at}", len(flagged)))
        best_or.sort(reverse=True)
        print("  best fwdBranch OR fwdAvgOut rules by F1:")
        for f1, prec, rec, rule, nf in best_or[:5]:
            print(f"    {rule}: flagged={nf} precision={prec:.3f} recall={rec:.3f} F1={f1:.3f}")

if __name__ == '__main__':
    main()
