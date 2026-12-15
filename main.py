# SPDX-License-Identifier: MIT
"""Minimum vertex cover, exact, for batches of graphs with N <= 40.

Answer per graph is N - alpha(G), where alpha is the size of a maximum
independent set.  alpha is found by branch and bound over vertex bitmasks:

* a vertex of degree <= 1 in the remaining graph is taken into the
  independent set (always safe: swap its only neighbour out if needed);
* otherwise the remaining vertices are partitioned greedily into cliques
  (a clique cover).  An independent set meets each clique at most once,
  so the number of cliques is an upper bound.  Vertices are ordered by
  clique; branching walks that order backwards, trying "take this vertex"
  and then excluding it for the remaining branches, pruning whenever
  current size + clique bound cannot beat the incumbent.  This is the
  Tomita-style expand loop, run on the independent-set side so the leaf
  reduction and the closed-neighbourhood removal apply directly;
* connected components are solved separately and summed;
* when degrees vary enough and the graph is not dense, vertices are
  relabelled by ascending degree first, which makes the greedy clique
  cover and the branching order much stronger on sparse/medium graphs.

Reads the single batch file in $MAKEFUN_INPUT_DIR (default /input) and
writes one integer per graph to the matching .out file in
$MAKEFUN_OUTPUT_DIR (default /output).  Standard library only.
"""

import os

BIT = tuple(1 << i for i in range(40))
BL = int.bit_length
BC = int.bit_count


def alpha(adj, n):
    """Size of a maximum independent set of the graph given by adj masks."""
    cadj = [adj[v] | BIT[v] for v in range(n)]
    best = [0]

    def rec(alive, cur):
        while alive:
            if cur + BC(alive) <= best[0]:
                return
            # Greedy clique cover of `alive`, with the degree<=1 reduction
            # checked on the fly: order holds v + (clique_index << 6).
            order = []
            oa = order.append
            rest = alive
            color = 0
            leaf = -1
            while rest and leaf < 0:
                color += 1
                cand = rest
                c6 = color << 6
                while cand:
                    lsb = cand & -cand
                    v = BL(lsb) - 1
                    if BC(adj[v] & alive) <= 1:
                        leaf = v
                        break
                    oa(v + c6)
                    rest ^= lsb
                    cand &= adj[v]
            if leaf >= 0:
                cur += 1
                alive &= ~cadj[leaf]
                continue
            if cur + color <= best[0]:
                return
            avail = alive
            for x in reversed(order):
                if cur + (x >> 6) <= best[0]:
                    return
                v = x & 63
                rec(avail & ~cadj[v], cur + 1)
                avail &= ~BIT[v]
            return
        if cur > best[0]:
            best[0] = cur

    # Split into connected components; alpha adds over components.
    alive = (1 << n) - 1
    total = 0
    while alive:
        lsb = alive & -alive
        comp = lsb
        frontier = lsb
        while frontier:
            nb = 0
            f = frontier
            while f:
                b = f & -f
                nb |= adj[BL(b) - 1]
                f ^= b
            frontier = nb & alive & ~comp
            comp |= frontier
        alive ^= comp
        best[0] = 0
        rec(comp, 0)
        total += best[0]
    return total


def solve_one(n, us, vs):
    adj = [0] * n
    for u, v in zip(us, vs):
        adj[u] |= BIT[v]
        adj[v] |= BIT[u]
    if n > 1:
        degs = list(map(BC, adj))
        # Relabel by ascending degree when that ordering can help: sparse
        # or medium density and a real spread of degrees.  Dense graphs
        # and regular graphs keep their numbering (relabeling them was
        # measured slower).
        if sum(degs) < 0.35 * (n - 1) * n and max(degs) - min(degs) > 2:
            order = sorted(range(n), key=degs.__getitem__)
            pos = [0] * n
            for i, v in enumerate(order):
                pos[v] = i
            relabelled = [0] * n
            for u, v in zip(us, vs):
                pu = pos[u]
                pv = pos[v]
                relabelled[pu] |= BIT[pv]
                relabelled[pv] |= BIT[pu]
            adj = relabelled
    return n - alpha(adj, n)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(x for x in os.listdir(in_dir) if x.endswith(".in"))
    if not names:
        names = sorted(os.listdir(in_dir))
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()

    # Token values below 100 cover T, N and every endpoint; only an edge
    # count M can reach three or four digits, and those few tokens are
    # converted individually afterwards.
    table = {str(i).encode(): i for i in range(100)}
    tokens = data.split()
    nums = list(map(table.get, tokens))
    start = 0
    while True:
        try:
            i = nums.index(None, start)
        except ValueError:
            break
        nums[i] = int(tokens[i])
        start = i + 1

    answers = []
    p = 1
    for _ in range(nums[0]):
        n = nums[p]
        m = nums[p + 1]
        p += 2
        us = nums[p:p + 2 * m:2]
        vs = nums[p + 1:p + 2 * m:2]
        p += 2 * m
        answers.append(str(solve_one(n, us, vs)))

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    out_path = os.path.join(out_dir, out_name)
    try:
        fh = open(out_path, "wb")
    except FileNotFoundError:
        os.makedirs(out_dir, exist_ok=True)
        fh = open(out_path, "wb")
    with fh:
        fh.write(("\n".join(answers) + "\n").encode())


if __name__ == "__main__":
    main()
