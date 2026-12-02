// graph_stats.js — graph-only features per (base, k) pair.
//
// Rebuilds the find_atoms state graph (same transitions as
// src/palintiples/palintiples.js) and records summary features,
// WITHOUT enumerating any atoms. Used by the lucky-multiplier hunt
// (docs/LUCKY-MULTIPLIERS.md): the features are joined with true
// atom counts from db/build/pair_stats.jsonl afterwards.
//
// Usage:
//   node scripts/graph_stats.js <startBase> <endBase> [outFile]
// Writes one JSON object per (base, k) pair, bases startBase..endBase,
// k = 2..base-1, in the same field order as the original
// ~/workspace/lucky-graph-stats.jsonl (bases 2-200).
//
// Fields:
//   V          k^2 (number of states (rp, r))
//   nLive      states reverse-reachable from diagonal targets / odd pivots
//   liveEdges  edges with both endpoints live
//   avgOut     liveEdges / nLive
//   nOdd       odd-pivot states
//   branch     live states with out-degree >= 2
//   maxOut     max out-degree over live states
//   fwdLive    states forward-reachable from (0,0) within live states
//   fwdDiag    forward-reachable diagonal (r, r) states
//   sccMax     largest SCC (live-induced subgraph)
//   sccNontriv states in SCCs with a cycle (size >= 2, or a self-loop)
//   nScc       number of SCCs among live states
//   fwdEdges   edges with both endpoints forward-reachable
//   fwdBranch  forward-reachable states with out-degree >= 2
//   fwdAvgOut  fwdEdges / fwdLive
//   fwdMaxOut  max out-degree over forward-reachable states
//   fwdDead    forward-reachable states with out-degree 0

function graphFeatures(base, mult) {
  const mod = mult * mult - 1;
  const adj = new Map(); // "rp,r" -> [[rpNext, rNext], ...] (digits dropped)
  const revAdj = new Map();
  const key = (rp, r) => rp + ',' + r;

  for (let rp = 0; rp < mult; rp++) {
    for (let r = 0; r < mult; r++) {
      const edges = [];
      const baseTerm = rp * base;
      for (let rNext = 0; rNext < mult; rNext++) {
        const diff = rNext * base - r;
        const rpNext = (((baseTerm + mult * diff) % mod) + mod) % mod;
        if (rpNext < mult) {
          const numA = mult * (baseTerm - rpNext) + diff;
          if (numA % mod === 0) {
            const a = numA / mod;
            const b = mult * a - baseTerm + rpNext;
            const minA = (rp === 0 && r === 0) ? 1 : 0;
            if (minA <= a && a < base && 0 <= b && b < base) {
              edges.push([rpNext, rNext]);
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

  // Odd pivots: states (rp, r), rp != r, with (mult-1)*c = rp*base - r.
  const oddPivots = new Set();
  for (let rp = 0; rp < mult; rp++) {
    for (let r = 0; r < mult; r++) {
      if (rp === r) continue;
      const numC = rp * base - r;
      if (numC >= 0 && numC % (mult - 1) === 0) {
        const c = numC / (mult - 1);
        if (0 <= c && c < base) oddPivots.add(key(rp, r));
      }
    }
  }

  // Live states: reverse reachability from diagonal targets and odd pivots.
  const live = new Set();
  const queue = [];
  for (let r = 0; r < mult; r++) {
    const t = key(r, r);
    live.add(t); queue.push(t);
  }
  for (const p of oddPivots) {
    if (!live.has(p)) { live.add(p); queue.push(p); }
  }
  while (queue.length) {
    const curr = queue.shift();
    for (const prev of revAdj.get(curr) || []) {
      const pk = key(prev[0], prev[1]);
      if (!live.has(pk)) { live.add(pk); queue.push(pk); }
    }
  }

  // Out-degree within the live-induced subgraph.
  const outDeg = new Map(); // live state -> out-degree (targets live only)
  let liveEdges = 0;
  for (const s of live) {
    let d = 0;
    for (const [rpN, rN] of adj.get(s) || []) {
      if (live.has(key(rpN, rN))) d++;
    }
    outDeg.set(s, d);
    liveEdges += d;
  }

  let branch = 0, maxOut = 0;
  for (const d of outDeg.values()) {
    if (d >= 2) branch++;
    if (d > maxOut) maxOut = d;
  }

  // Forward reachability from (0,0) within live states.
  const fwd = new Set();
  const start = key(0, 0);
  if (live.has(start)) {
    fwd.add(start);
    const q = [start];
    while (q.length) {
      const curr = q.shift();
      for (const [rpN, rN] of adj.get(curr) || []) {
        const nk = key(rpN, rN);
        if (live.has(nk) && !fwd.has(nk)) { fwd.add(nk); q.push(nk); }
      }
    }
  }
  let fwdDiag = 0, fwdEdges = 0, fwdBranch = 0, fwdMaxOut = 0, fwdDead = 0;
  for (const s of fwd) {
    const [rp, r] = s.split(',').map(Number);
    if (rp === r) fwdDiag++;
    const d = outDeg.get(s) || 0;
    fwdEdges += d;
    if (d >= 2) fwdBranch++;
    if (d > fwdMaxOut) fwdMaxOut = d;
    if (d === 0) fwdDead++;
  }

  // SCCs (Tarjan, iterative) on the live-induced subgraph.
  const index = new Map();
  const low = new Map();
  const onStack = new Set();
  const stack = [];
  let idx = 0, sccMax = 0, sccNontriv = 0, nScc = 0;
  const selfLoop = new Set();
  for (const s of live) {
    for (const [rpN, rN] of adj.get(s) || []) {
      if (key(rpN, rN) === s) selfLoop.add(s);
    }
  }
  for (const root of live) {
    if (index.has(root)) continue;
    const work = [[root, 0]];
    while (work.length) {
      const frame = work[work.length - 1];
      const v = frame[0];
      if (frame[1] === 0) {
        index.set(v, idx); low.set(v, idx); idx++;
        stack.push(v); onStack.add(v);
      }
      const succs = (adj.get(v) || []).map(([a, b]) => key(a, b)).filter((t) => live.has(t));
      if (frame[1] < succs.length) {
        const w = succs[frame[1]++];
        if (!index.has(w)) {
          work.push([w, 0]);
        } else if (onStack.has(w)) {
          low.set(v, Math.min(low.get(v), index.get(w)));
        }
      } else {
        work.pop();
        if (work.length) {
          const p = work[work.length - 1][0];
          low.set(p, Math.min(low.get(p), low.get(v)));
        }
        if (low.get(v) === index.get(v)) {
          const comp = [];
          let w;
          do {
            w = stack.pop(); onStack.delete(w); comp.push(w);
          } while (w !== v);
          nScc++;
          if (comp.length > sccMax) sccMax = comp.length;
          if (comp.length >= 2 || selfLoop.has(comp[0])) sccNontriv += comp.length;
        }
      }
    }
  }

  const nLive = live.size;
  return {
    b: base, k: mult, V: mult * mult, nLive, liveEdges,
    avgOut: nLive ? liveEdges / nLive : 0,
    nOdd: oddPivots.size, branch, maxOut,
    fwdLive: fwd.size, fwdDiag, sccMax, sccNontriv, nScc,
    fwdEdges, fwdBranch,
    fwdAvgOut: fwd.size ? fwdEdges / fwd.size : 0,
    fwdMaxOut, fwdDead,
  };
}

if (typeof require !== 'undefined' && require.main === module) {
  const fs = require('fs');
  const startBase = parseInt(process.argv[2], 10);
  const endBase = parseInt(process.argv[3], 10);
  const outFile = process.argv[4];
  if (!startBase || !endBase || endBase < startBase) {
    console.error('usage: node graph_stats.js <startBase> <endBase> [outFile]');
    process.exit(1);
  }
  const out = outFile ? fs.createWriteStream(outFile) : process.stdout;
  const t0 = Date.now();
  for (let b = startBase; b <= endBase; b++) {
    for (let k = 2; k < b; k++) {
      out.write(JSON.stringify(graphFeatures(b, k)) + '\n');
    }
    if (b % 10 === 0) {
      console.error(`base ${b} done, ${((Date.now() - t0) / 1000).toFixed(1)}s elapsed`);
    }
  }
  if (outFile) out.end(() => console.error(`done in ${((Date.now() - t0) / 1000).toFixed(1)}s`));
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = { graphFeatures };
}
