// palintiples.js — JavaScript port of palintiples.py (find_atoms).
//
// This is the exact algorithm from src/palintiples/palintiples.py,
// the Python original, ported line-for-line: same state graph, same
// odd-pivot handling, same DFS. It is also the code that runs the
// Palintiple Calculator browser app, so the app and the repo agree.
//
// A palintiple is n in base b with reverse(n) = k*n, 2 <= k < b,
// leading and last digits non-zero. An atom is a palintiple with no
// proper subsequence (remove any digits, preserving order) that is
// also a palintiple. E.g. 2178 is an atom, 21978 is NOT.
//
// Verified test cases (see tests/test_find_atoms.py and the README):
//   findAtoms(10, 4)  -> [[2,1,7,8]]            (2178)
//   findAtoms(10, 9)  -> [[1,0,8,9]]            (1089)
//   findAtoms(5, 2)   -> [[1,3]]
//   findAtoms(122, 36) -> 19 atoms
//   findAllAtomsForBase(122) -> 267 atoms total
//
// Usage in Node:
//   const { findAtoms, findAllAtomsForBase } = require('./palintiples.js');
// Usage in a browser: include this file with a <script> tag; the two
// functions are attached to window.Palintiples as well as exported
// for Node / CommonJS.

function findAtoms(base, mult, maxLen = 2000) {
  if (mult < 2 || mult >= base) {
    return [];
  }

  const mod = mult * mult - 1;
  const adj = new Map(); // "rp,r" -> [[nextState, a, b], ...]
  const revAdj = new Map(); // "rp,r" -> [prevState, ...]
  const key = (rp, r) => rp + ',' + r;

  for (let rp = 0; rp < mult; rp++) {
    for (let r = 0; r < mult; r++) {
      const state = [rp, r];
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
              const nextState = [rpNext, rNext];
              edges.push([nextState, a, b]);
              const nk = key(rpNext, rNext);
              if (!revAdj.has(nk)) revAdj.set(nk, []);
              revAdj.get(nk).push(state);
            }
          }
        }
      }

      if (edges.length) {
        adj.set(key(rp, r), edges);
      }
    }
  }

  if (!adj.has(key(0, 0))) {
    return [];
  }

  // Odd pivots: states (rp, r), rp != r, with a middle digit c
  // satisfying (mult - 1) * c = rp * base - r.
  const oddPivots = new Map(); // "rp,r" -> c
  for (let rp = 0; rp < mult; rp++) {
    for (let r = 0; r < mult; r++) {
      if (rp === r) continue;
      const numC = rp * base - r;
      if (numC >= 0 && numC % (mult - 1) === 0) {
        const c = numC / (mult - 1);
        if (0 <= c && c < base) {
          oddPivots.set(key(rp, r), c);
        }
      }
    }
  }

  // Live states: reverse reachability from diagonal targets
  // (r, r) and from odd-pivot states.
  const liveStates = new Set();
  const queue = [];
  for (let r = 0; r < mult; r++) {
    const target = key(r, r);
    liveStates.add(target);
    queue.push(target);
  }
  for (const pivotState of oddPivots.keys()) {
    if (!liveStates.has(pivotState)) {
      liveStates.add(pivotState);
      queue.push(pivotState);
    }
  }
  while (queue.length) {
    const curr = queue.shift();
    for (const prev of revAdj.get(curr) || []) {
      const pk = key(prev[0], prev[1]);
      if (!liveStates.has(pk)) {
        liveStates.add(pk);
        queue.push(pk);
      }
    }
  }

  if (!liveStates.has(key(0, 0))) {
    return [];
  }

  const atoms = [];
  const leftDigits = [];
  const rightDigits = [];
  const visited = new Set([key(0, 0)]);

  function dfs(state) {
    const sk = key(state[0], state[1]);
    // Record odd-length atom if valid, then continue exploring.
    if (oddPivots.has(sk) && (leftDigits.length * 2 + 1) <= maxLen) {
      const c = oddPivots.get(sk);
      atoms.push([...leftDigits, c, ...rightDigits.slice().reverse()]);
    }

    if ((leftDigits.length + 1) * 2 > maxLen) {
      return;
    }

    for (const [nextState, a, b] of adj.get(sk) || []) {
      const nk = key(nextState[0], nextState[1]);
      if (!liveStates.has(nk) || visited.has(nk)) {
        continue;
      }

      leftDigits.push(a);
      rightDigits.push(b);

      const [rpNext, rNext] = nextState;
      if (rpNext === rNext) {
        atoms.push([...leftDigits, ...rightDigits.slice().reverse()]);
      } else {
        visited.add(nk);
        dfs(nextState);
        visited.delete(nk);
      }

      leftDigits.pop();
      rightDigits.pop();
    }
  }

  dfs([0, 0]);
  return atoms;
}

function findAllAtomsForBase(base, maxLen = 2000) {
  const results = {};
  for (let mult = 2; mult < base; mult++) {
    const atoms = findAtoms(base, mult, maxLen);
    if (atoms.length) {
      results[mult] = atoms;
    }
  }
  return results;
}

// Self-test when run directly with Node:
//   node palintiples.js
if (typeof require !== 'undefined' && require.main === module) {
  const cases = [
    [10, 4, 1], [10, 9, 1], [5, 2, 1], [122, 36, 19],
  ];
  let ok = true;
  for (const [b, k, expected] of cases) {
    const got = findAtoms(b, k).length;
    console.log(`base ${b}, k=${k} -> ${got} atom(s) (expected ${expected})`);
    if (got !== expected) ok = false;
  }
  const total122 = Object.values(findAllAtomsForBase(122))
    .reduce((s, a) => s + a.length, 0);
  console.log(`base 122, all k -> ${total122} atoms total (expected 267)`);
  if (total122 !== 267) ok = false;
  console.log(ok ? 'All self-tests passed.' : 'SELF-TEST FAILURE.');
  process.exit(ok ? 0 : 1);
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = { findAtoms, findAllAtomsForBase };
}
if (typeof window !== 'undefined') {
  window.Palintiples = { findAtoms, findAllAtomsForBase };
}
