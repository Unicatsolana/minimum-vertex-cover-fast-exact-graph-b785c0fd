# Test results — Minimum Vertex Cover entry

Machine: this shared VM, Python 3.12.3 (grader runs Python 3.13; absolute
numbers here are slower and noisier than the house M4 timings in RULES,
so variant ratios from same-session runs are the reliable signal).
Times are CPU `process_time`, median of 3–5 reps per batch.

## Exactness

- 4,000 random graphs, N=1–22 (173 of them N=22), densities
  0 / 0.05 / 0.1 / 0.2 / 0.35 / 0.5 / 0.7 / 0.9 / 1.0, with duplicated and
  reversed-duplicate edges shuffled in: entry answer equals a brute-force
  exhaustive include/exclude enumeration on every graph. The brute force
  itself was sanity-checked against subset enumeration on 200 graphs
  with N≤12.
- Kit examples end-to-end (`python3 -P -s main.py`, input/output dirs via
  `MAKEFUN_INPUT_DIR`/`MAKEFUN_OUTPUT_DIR`): `ex1-brief`, `ex2-edges`,
  `p1-practice` all byte-equivalent answers to the reference outputs.
- Structured cases: empty graph N=40 → 0, single edge ×3 among 38
  isolates → 1, C5 → 3, C40 → 20, K40 → 39, star N=40 → 1.
- Every synthetic benchmark batch below was cross-checked against the
  plain MIS branch (variant A); all variants reported agreed on all
  graphs they ran.

## Benchmark batches

Practice test from the kit (38 random regular N=40, degree 3–13), the
kit edge-cases example, and synthetic batches mimicking the hidden-test
composition in RULES, two seeds: regular38 (degree 3–13), medium64
(p 0.20–0.44 + regular 6–14), dense64 (p 0.41–0.95), sparse64 (regular
4–6 + mean degree 3–8), planted64 (planted cover 18–30), bip-tree64
(bipartite + trees), sym64 (circulant, 4–6 jumps), traps64 (union of odd
cycles / complete multipartite / regular 5–9 / wheel), plus a special
batch (Petersen, Kneser K(7,2) and K(8,2), Paley 17/29/37, 5-cube,
crowns, 13×3 and 20+20 multipartite, wheels, Mycielski M4/M5,
complements of matching/cycle/tree, generalized Petersen, Möbius
ladder, circulants and their complements).

## Variant totals, seed-1 batches (588 graphs, solver only)

| variant | total CPU |
|---|---|
| A. MIS branch, degree≤1 + max-degree branch (house-reference style) | 464 ms |
| B. A + greedy incumbent + clique-cover bound | 425 ms |
| B + degree-2 branch {v} vs {both neighbours} | 366 ms |
| C. vertex-cover branch + matching bound | 695 ms |
| D. A + memoization | 522 ms |
| D. A + component split at every node | 1,208 ms |
| F. max-clique on complement, coloring bound (list-based) | 1,883 ms (traps batch alone 1,402 ms) |
| H. expand loop: clique-cover ordering, branch in reverse clique order, leaf reduction | 247–263 ms |
| H + component split at root | 237 ms |
| **Final: H + root split + degree-ascending relabel (sparse/medium, degree spread > 2) + merged leaf scan** | **197–203 ms** |

Per batch, final entry vs A (seed 1, solver; final includes adjacency
build from the edge list, A starts from prebuilt masks): practice
39 vs 111–127 ms, regular38 23–24 vs 47–48, medium64 21–22 vs 64–65,
dense64 5–10 vs 20, sparse64 28–30 vs 55–69, planted64 15–16 vs 39–47,
bip-tree64 5 vs 5–9, sym64 43–76 vs 96–114 (noisiest batch), traps64
10–14 vs 26–28, edges 2 vs 1. Seed-2 batches show the same ordering
(final total 159 ms vs H-without-relabel 185 ms on the same batches).

End-to-end `main()` (parse + build + solve + write) on the seed-1 batch
texts in one loaded session: practice 65 ms, medium64 25 ms, dense64
20 ms, sparse64 32 ms, sym64 47 ms, traps64 14 ms, bip-tree64 6 ms —
all far under the 1.9 s per-test cap; the practice figure in that
session was inflated by machine load (solver alone measured 39 ms and
parse+build 2.2 ms in quieter runs).

## Two improvement rounds

Round 1 (from A/B/C/D numbers): clique-cover bound beats matching bound
and no bound; degree-2 branching helps B (425 → 366 ms) but later hurts
the expand loop; memoization and per-node component split both lose to
their own overhead; root-only component split wins on traps/planted;
degree-ascending relabeling wins on sparse/medium/planted/regular with
degree spread, loses on dense and on regular graphs, so it is gated by
density < 0.35·(N−1) and degree range > 2. Greedy incumbents (static or
dynamic min-degree) do not pay for themselves once the expand loop's
first dive sets the incumbent, so none is computed.

Round 2 (profiling H: node count already ~35/graph average, cost is the
two O(alive) Python loops per node): merged the degree≤1 scan into the
clique-cover loop (abort and reduce when a leaf is found), encoded
vertex+clique-index in one int list, bound `int.bit_length`/
`int.bit_count` locally, and sped up parsing (token table for values
< 100 with individual conversion of the few edge-count tokens:
practice parse 1.36 → 1.17 ms, synthetic dense parse 7.93 → 6.79 ms;
adjacency build via zipped endpoint slices; relabel rebuild from the
edge list instead of bit loops, 4.95 → 1.98 ms on the sparse batch).

Rejected after measuring: bipartite detection + König matching (check
cost on every graph outweighs the bipartite batch), complement/join
split gated by density, universal-vertex removal, clique-cover seed by
max degree (698 ms total), sampling candidates during clique extension,
sorting branches within clique classes, batch leaf processing,
degree-2 branching inside the expand loop (237 → 311 ms with split).

## Distance to the house reference

RULES: on an M4, reference MIS branch ≤ 0.05 s CPU on the heaviest
hidden test, clique-cover B&B ≤ 0.04 s, max-clique+coloring ≤ 0.04 s;
practice is middling-to-heavy, heaviest test 1.1–1.8× practice. On this
VM the final entry's solver is ~2.8× faster than our implementation of
the reference-style variant A on practice (39 vs 111 ms) and ~2.3×
faster across the seed-1 batches. If variant A's speed here vs the
house reference on the M4 is mostly machine difference, the final entry
lands around 0.015–0.02 s on the heaviest hidden test on M4-class
hardware, roughly 2× under the house clique-cover B&B figure. That is
an estimate from ratios, not a measurement on grader hardware; the
1.9 s cap is not a risk either way.
