// build_atoms_db.js — build the interim atoms database, bases 2..MAX_BASE.
//
// Usage:  node scripts/build_atoms_db.js [maxBase] [outDir]
//   Defaults: maxBase = 200, outDir = db/build
//
// For each (base, mult) pair it runs the same state-graph DFS as
// src/palintiples/palintiples.js, but with two caps, because a single
// "lucky" pair can outweigh all the data before it (base 107, k=25:
// 35,516 atoms, more than bases 2..106 combined):
//   STORE_CAP  = 10000  — at most this many atoms per pair are stored.
//   COUNT_ABORT = 500000 — enumeration stops here; beyond it the
//     count is recorded as a lower bound (count_exact = 0).
// For every pair it records exact count / longest / average length
// whenever enumeration finishes, plus how many atoms were stored and
// whether the pair was truncated.
//
// Outputs (in outDir):
//   atoms.jsonl      — one JSON object per stored atom: {base, mult, digits}
//   pair_stats.jsonl — one JSON object per (base, mult) pair with atoms,
//                      plus pairs with zero atoms are omitted.
//   summary.json     — totals for the run.
// A companion Python step (scripts/load_atoms_db.py) loads these into
// the SQLite database defined by db/schema.sql.
const fs = require('fs');
const path = require('path');

const MAX_BASE = parseInt(process.argv[2] || '200', 10);
const OUT_DIR = process.argv[3] || path.join(__dirname, '..', 'db', 'build');
const STORE_CAP = 10000;
const COUNT_ABORT = 500000;

fs.mkdirSync(OUT_DIR, { recursive: true });
const atomsOut = fs.createWriteStream(path.join(OUT_DIR, 'atoms.jsonl'));
const statsOut = fs.createWriteStream(path.join(OUT_DIR, 'pair_stats.jsonl'));

// One (base, mult) pair: DFS over the state graph, storing the first
// STORE_CAP atoms found and counting (up to COUNT_ABORT) the rest.
function enumeratePair(base, mult) {
  if (mult < 2 || mult >= base) return null;
  const mod = mult * mult - 1;
  const adj = new Map();
  const revAdj = new Map();
  const key = (rp, r) => rp + ',' + r;
  for (let rp = 0; rp < mult; rp++) {
    for (let r = 0; r < mult; r++) {
      const edges = [];
      const baseTerm = rp * base;
      for (let rNext = 0; rNext < mult; rNext++) {
        const diff = rNext * base - r;
        const rpNext = ((baseTerm + mult * diff) % mod + mod) % mod;
        if (rpNext < mult) {
          const numA = mult * (baseTerm - rpNext) + diff;
          if (numA % mod === 0) {
            const a = numA / mod;
            const b = mult * a - baseTerm + rpNext;
            const minA = (rp === 0 && r === 0) ? 1 : 0;
            if (minA <= a && a < base && 0 <= b && b < base) {
              edges.push([[rpNext, rNext], a, b]);
              const nk = key(rpNext, rNext);
              if (!revAdj.has(nk)) revAdj.set(nk, []);
              revAdj.get(nk).push([rp, r]);
            }
          }
        }
      }
      if (edges.length) adj.set(key(rp, r), edges);
    }
  }
  if (!adj.has(key(0, 0))) return null;
  const oddPivots = new Map();
  for (let rp = 0; rp < mult; rp++) {
    for (let r = 0; r < mult; r++) {
      if (rp === r) continue;
      const numC = rp * base - r;
      if (numC >= 0 && numC % (mult - 1) === 0) {
        const c = numC / (mult - 1);
        if (0 <= c && c < base) oddPivots.set(key(rp, r), c);
      }
    }
  }
  const liveStates = new Set();
  const queue = [];
  for (let r = 0; r < mult; r++) { const t = key(r, r); liveStates.add(t); queue.push(t); }
  for (const p of oddPivots.keys()) if (!liveStates.has(p)) { liveStates.add(p); queue.push(p); }
  while (queue.length) {
    const curr = queue.shift();
    for (const prev of revAdj.get(curr) || []) {
      const pk = key(prev[0], prev[1]);
      if (!liveStates.has(pk)) { liveStates.add(pk); queue.push(pk); }
    }
  }
  if (!liveStates.has(key(0, 0))) return null;

  let count = 0, totalLen = 0, longest = 0, stored = 0, aborted = false;
  const leftDigits = [], rightDigits = [];
  const visited = new Set([key(0, 0)]);
  let depth = 0;

  function record(atom) {
    count++; totalLen += atom.length;
    if (atom.length > longest) longest = atom.length;
    if (stored < STORE_CAP) {
      atomsOut.write(JSON.stringify({ base, mult, digits: atom }) + '\n');
      stored++;
    }
    if (count >= COUNT_ABORT) aborted = true;
  }

  // Traversal with digit bookkeeping (left/right digit stacks):
  leftDigits.length = 0; rightDigits.length = 0; depth = 0;
  visited.clear(); visited.add(key(0, 0));
  function dfs2(state) {
    const sk = key(state[0], state[1]);
    if (oddPivots.has(sk) && (depth * 2 + 1) <= 2000) {
      record([...leftDigits, oddPivots.get(sk), ...rightDigits.slice().reverse()]);
      if (aborted) return;
    }
    if ((depth + 1) * 2 > 2000) return;
    for (const [nextState, a, b] of adj.get(sk) || []) {
      const nk = key(nextState[0], nextState[1]);
      if (!liveStates.has(nk) || visited.has(nk)) continue;
      leftDigits.push(a); rightDigits.push(b); depth++;
      const [rpNext, rNext] = nextState;
      if (rpNext === rNext) {
        record([...leftDigits, ...rightDigits.slice().reverse()]);
      } else {
        visited.add(nk); dfs2(nextState); visited.delete(nk);
      }
      leftDigits.pop(); rightDigits.pop(); depth--;
      if (aborted) return;
    }
  }
  dfs2([0, 0]);
  if (count === 0) return null;
  return {
    base, mult,
    atom_count: count,
    count_exact: aborted ? 0 : 1,
    longest,
    avg_length: count ? totalLen / count : null,
    stored,
    truncated: stored < count ? 1 : 0,
  };
}

let totalStored = 0, totalCount = 0, totalPairs = 0, truncatedPairs = 0;
let largestPair = null;
const t0 = Date.now();
for (let base = 2; base <= MAX_BASE; base++) {
  const bt = Date.now();
  let baseCount = 0, baseStored = 0;
  for (let mult = 2; mult < base; mult++) {
    const stat = enumeratePair(base, mult);
    if (!stat) continue;
    totalPairs++;
    totalCount += stat.atom_count;
    totalStored += stat.stored;
    baseCount += stat.atom_count;
    baseStored += stat.stored;
    if (stat.truncated) truncatedPairs++;
    if (!largestPair || stat.atom_count > largestPair.atom_count) largestPair = stat;
    statsOut.write(JSON.stringify(stat) + '\n');
  }
  console.log(`base ${base}: ${baseCount} atoms (${baseStored} stored) in ${((Date.now() - bt) / 1000).toFixed(1)}s`);
}
atomsOut.end();
statsOut.end();
const summary = {
  max_base: MAX_BASE,
  store_cap_per_pair: STORE_CAP,
  count_abort: COUNT_ABORT,
  pairs_with_atoms: totalPairs,
  total_atoms_counted: totalCount,
  total_atoms_stored: totalStored,
  truncated_pairs: truncatedPairs,
  largest_pair: largestPair,
  seconds: (Date.now() - t0) / 1000,
};
fs.writeFileSync(path.join(OUT_DIR, 'summary.json'), JSON.stringify(summary, null, 2));
console.log(JSON.stringify(summary, null, 2));
