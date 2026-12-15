# Minimum Vertex Cover: Fast Exact Graph Kernel

Exact minimum vertex cover sizes for batches of graphs with up to 40
vertices, in one Python 3.13 standard-library file (`main.py`).

The answer per graph is `N - alpha(G)`. The maximum independent set is
found by bitmask branch and bound: degree-≤1 reduction, a greedy clique
cover as the upper bound, and a Tomita-style expand loop branching on
vertices in reverse clique order. Connected components are solved
separately; sparse/medium graphs with a spread of degrees are first
relabelled by ascending degree, which strengthens the clique cover and
the branching order where it matters.

Input is the single file in `$MAKEFUN_INPUT_DIR` (default `/input`);
output is the matching `.out` file in `$MAKEFUN_OUTPUT_DIR` (default
`/output`), one integer per graph. See `TEST_RESULTS.md` for exactness
checks and benchmark numbers, and `CANDIDATES.md` for the variants that
were measured against this one.
