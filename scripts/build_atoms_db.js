// build_atoms_db.js — build the atoms database, bases 2..MAX_BASE,
// storing TRUE atoms only (subsequence-minimal palintiples).
//
// Usage:  node scripts/build_atoms_db.js [maxBase] [outDir]
//   Defaults: maxBase = 300, outDir = db/build
//
// History: the first build (bases to 200, 2026-12-01) stored
// `find_atoms` output verbatim. An audit then showed that output is
// NOT subsequence-minimal: e.g. base 11, k=7 returns (1,1,9,1,8),
// which contains the palintiple (1,1,8) as a subsequence, so it is a
// molecule, not an atom ("accidental molecule", Rick's term). Only
// 13,501 of 389,015 stored entries survived a subsequence filter.
// This version therefore filters every pair's atoms before storing.
//
// For each (base, mult) pair it runs the same state-graph DFS as
// src/palintiples/palintiples.js, with two caps:
//   STORE_CAP   = 10000  — at most this many TRUE atoms per pair stored.
//   COUNT_ABORT = 500000 — enumeration stops here; beyond it the
//     counts are lower bounds (count_exact = 0). The abort stays on
//     *enumerated* outputs, not true atoms, or lucky pairs would
//     enumerate far longer before hitting any cap.
// Filtering (shorter-stored-atom rule, validated against brute force
// on lengths <= 10, 1680/1680 agreement): sort the pair's enumerated
// atoms by length ascending; keep an atom iff no kept shorter atom
// is a subsequence of it. Enumerated atoms are written to a temp
// file on disk and externally sorted (a lucky pair can enumerate
// 500,000 very long atoms — far too much to buffer in memory, and
// /tmp is only 512 MB, so the temp directory lives under outDir).
//
// Outputs (in outDir):
//   atoms.jsonl      — one JSON object per stored TRUE atom: {base, mult, digits}
//   pair_stats.jsonl — one JSON object per (base, mult) pair with
//                      true atoms. atom_count is the TRUE count
//                      (exact if count_exact=1, else a lower bound);
//                      longest / avg_length are over true atoms.
//   summary.json     — totals for the run.
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const readline = require('readline');

const MAX_BASE = parseInt(process.argv[2] || '300', 10);
const OUT_DIR = process.argv[3] || path.join(__dirname, '..', 'db', 'build');
const START_BASE = parseInt(process.argv[4] || '2', 10); // resume: bases < START_BASE are already in the outputs
const STORE_CAP = 10000;
const COUNT_ABORT = 500000;
const TMP_DIR = path.join(OUT_DIR, 'tmp-pair');

fs.mkdirSync(OUT_DIR, { recursive: true });
fs.mkdirSync(TMP_DIR, { recursive: true });
// Append when resuming, overwrite for a fresh run.
const outFlags = START_BASE > 2 ? 'a' : 'w';
const atomsOut = fs.createWriteStream(path.join(OUT_DIR, 'atoms.jsonl'), { flags: outFlags });
const statsOut = fs.createWriteStream(path.join(OUT_DIR, 'pair_stats.jsonl'), { flags: outFlags });

function isSubseq(needle, haystack) {
  let j = 0;
  for (let i = 0; i < haystack.length && j < needle.length; i++) {
    if (haystack[i] === needle[j]) j++;
  }
  return j === needle.length;
}

// Enumerate one (base, mult) pair, writing every atom found to a
// temp file as "length<TAB>comma-digits". Resolves to
// { enumerated, aborted } when the stream is flushed.
function enumeratePair(base, mult, rawPath) {
  return new Promise((resolve) => {
    if (mult < 2 || mult >= base) { resolve({ enumerated: 0, aborted: false }); return; }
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
    if (!adj.has(key(0, 0))) { resolve({ enumerated: 0, aborted: false }); return; }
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
    if (!liveStates.has(key(0, 0))) { resolve({ enumerated: 0, aborted: false }); return; }

    // NOTE: writes are synchronous (fs.writeSync on an open fd).
    // The first version used a WriteStream and relied on its
    // internal buffer; for a lucky pair enumerating 500,000 atoms
    // averaging ~1,900 digits (base 189, k=100: 3.3 GB of raw
    // output) that buffer grew until Linux OOM-killed the build
    // at base 189 on 2026-12-01. Synchronous writes are slower
    // but cannot buffer unboundedly.
    const fd = fs.openSync(rawPath, 'w');
    let enumerated = 0, aborted = false;
    const leftDigits = [], rightDigits = [];
    const visited = new Set([key(0, 0)]);
    let depth = 0;

    function record(atom) {
      enumerated++;
      fs.writeSync(fd, atom.length + '\t' + atom.join(',') + '\n');
      if (enumerated >= COUNT_ABORT) aborted = true;
    }
    function dfs(state) {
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
          visited.add(nk); dfs(nextState); visited.delete(nk);
        }
        leftDigits.pop(); rightDigits.pop(); depth--;
        if (aborted) return;
      }
    }
    dfs([0, 0]);
    fs.closeSync(fd);
    resolve({ enumerated, aborted });
  });
}

// Filter one pair's raw file (already externally sorted by length)
// and write the kept true atoms to atomsOut. Resolves to the pair's
// true-atom statistics.
async function filterPair(base, mult, rawPath, sortedPath) {
  execFileSync('sort', ['-t', '\t', '-k1,1n', '-S', '32M', '-T', TMP_DIR, rawPath, '-o', sortedPath]);
  let count = 0, totalLen = 0, longest = 0, stored = 0;
  const kept = []; // true atoms found so far, for subsequence checks
  const rl = readline.createInterface({ input: fs.createReadStream(sortedPath), crlfDelay: Infinity });
  for await (const line of rl) {
    const tab = line.indexOf('\t');
    if (tab < 0) continue;
    const digits = line.slice(tab + 1).split(',').map(Number);
    let isMolecule = false;
    for (const s of kept) {
      if (s.length < digits.length && isSubseq(s, digits)) { isMolecule = true; break; }
    }
    if (isMolecule) continue;
    kept.push(digits);
    count++; totalLen += digits.length;
    if (digits.length > longest) longest = digits.length;
    if (stored < STORE_CAP) {
      atomsOut.write(JSON.stringify({ base, mult, digits }) + '\n');
      stored++;
    }
  }
  return { count, totalLen, longest, stored };
}

async function main() {
  let totalTrue = 0, totalStored = 0, totalPairs = 0, truncatedPairs = 0;
  let largestPair = null;
  if (START_BASE > 2) {
    // Resuming: carry the totals already in pair_stats.jsonl.
    try {
      const prev = fs.readFileSync(path.join(OUT_DIR, 'pair_stats.jsonl'), 'utf8');
      for (const line of prev.split('\n')) {
        if (!line.trim()) continue;
        const row = JSON.parse(line);
        totalPairs++; totalTrue += row.atom_count; totalStored += row.stored;
        if (row.truncated) truncatedPairs++;
        if (!largestPair || row.atom_count > largestPair.atom_count) largestPair = row;
      }
    } catch (e) { /* no prior stats; totals start at zero */ }
  }
  const t0 = Date.now();
  for (let base = START_BASE; base <= MAX_BASE; base++) {
    const bt = Date.now();
    let baseTrue = 0, baseStored = 0;
    for (let mult = 2; mult < base; mult++) {
      const rawPath = path.join(TMP_DIR, `raw-${base}-${mult}.txt`);
      const sortedPath = path.join(TMP_DIR, `sorted-${base}-${mult}.txt`);
      const { enumerated, aborted } = await enumeratePair(base, mult, rawPath);
      if (enumerated === 0) { try { fs.unlinkSync(rawPath); } catch (e) {} continue; }
      const stat = await filterPair(base, mult, rawPath, sortedPath);
      try { fs.unlinkSync(rawPath); } catch (e) {}
      try { fs.unlinkSync(sortedPath); } catch (e) {}
      if (stat.count === 0) continue;
      totalPairs++;
      totalTrue += stat.count;
      totalStored += stat.stored;
      baseTrue += stat.count;
      baseStored += stat.stored;
      const truncated = stat.stored < stat.count ? 1 : 0;
      if (truncated) truncatedPairs++;
      const row = {
        base, mult,
        atom_count: stat.count,
        count_exact: aborted ? 0 : 1,
        longest: stat.longest,
        avg_length: stat.count ? stat.totalLen / stat.count : null,
        stored: stat.stored,
        truncated,
      };
      if (!largestPair || stat.count > largestPair.atom_count) largestPair = row;
      statsOut.write(JSON.stringify(row) + '\n');
    }
    console.log(`base ${base}: ${baseTrue} true atoms (${baseStored} stored) in ${((Date.now() - bt) / 1000).toFixed(1)}s`);
  }
  atomsOut.end();
  statsOut.end();
  const summary = {
    max_base: MAX_BASE,
    store_cap_per_pair: STORE_CAP,
    count_abort: COUNT_ABORT,
    filtered: true,
    pairs_with_atoms: totalPairs,
    total_true_atoms_counted: totalTrue,
    total_true_atoms_stored: totalStored,
    truncated_pairs: truncatedPairs,
    largest_pair: largestPair,
    seconds: (Date.now() - t0) / 1000,
  };
  fs.writeFileSync(path.join(OUT_DIR, 'summary.json'), JSON.stringify(summary, null, 2));
  console.log(JSON.stringify(summary, null, 2));
}

main();
