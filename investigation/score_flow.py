"""Independent feasibility oracle for a joint mass matrix under CDF band constraints.
P >= 0, sum(P) == 1, P[i][j] == 0 where edges[i][j] is False, and for each internal cut k
lx[k] <= sum(P[:k+1, :]) <= ux[k] and ly[k] <= sum(P[:, :k+1]) <= uy[k].
Method: circulation with lower bounds reduced to one float max flow (stdlib only)."""

from collections import deque

EPS = 1e-12  # residual capacity below this counts as saturated
TOL = 1e-9  # tolerance on the max-flow saturation check


def _max_flow(n_nodes, arcs, s, t):
    """Edmonds-Karp over float capacities; arcs is a list of (u, v, cap)."""
    adj, head, cap = [[] for _ in range(n_nodes)], [], []
    for u, v, c in arcs:  # arc e and its reverse e ^ 1 are stored adjacently
        adj[u].append(len(head))
        head.append(v)
        cap.append(c)
        adj[v].append(len(head))
        head.append(u)
        cap.append(0.0)
    total = 0.0
    while True:
        pred = [-1] * n_nodes  # arc used to reach each node on the BFS tree
        pred[s] = -2
        queue = deque([s])
        while queue and pred[t] == -1:
            u = queue.popleft()
            for e in adj[u]:
                if cap[e] > EPS and pred[head[e]] == -1:
                    pred[head[e]] = e
                    queue.append(head[e])
        if pred[t] == -1:
            return total
        path, v = [], t
        while v != s:
            path.append(pred[v])
            v = head[pred[v] ^ 1]
        push = min(cap[e] for e in path)  # the bottleneck arc drops to exactly 0.0
        for e in path:
            cap[e] -= push
            cap[e ^ 1] += push
        total += push


def oracle(edges, lx, ux, ly, uy):
    n = len(edges)
    m = len(edges[0]) if n else 0
    if n == 0 or m == 0:
        return False  # nowhere to put the unit of mass
    if any(len(r) != m for r in edges) or not (
        len(lx) == len(ux) == n - 1 and len(ly) == len(uy) == m - 1
    ):
        raise ValueError("shape mismatch between edges and bound vectors")
    # Nodes: row i -> i, column j -> n + j. Arcs are (tail, head, lower, upper).
    bounded = [(n + m - 1, n - 1, 1.0, 1.0)]  # return arc: total mass is exactly 1
    bounded += [(i + 1, i, lx[i], ux[i]) for i in range(n - 1)]  # carries F_X(i)
    bounded += [
        (n + j, n + j + 1, ly[j], uy[j]) for j in range(m - 1)
    ]  # carries F_Y(j)
    bounded += [(i, n + j, 0.0, 1.0) for i in range(n) for j in range(m) if edges[i][j]]
    src, snk = n + m, n + m + 1
    excess, arcs = [0.0] * (n + m), []
    for u, v, lo, hi in bounded:
        # The graph is acyclic apart from the return arc, so every arc flow lies in [0, 1]:
        # clamping is lossless. NaN or bounds crossed by more than TOL are infeasible.
        lo, hi = max(lo, 0.0), min(hi, 1.0)
        if not lo <= hi + TOL:
            return False
        arcs.append((u, v, max(hi - lo, 0.0)))
        excess[v] += lo
        excess[u] -= lo
    need = 0.0
    for v, x in enumerate(excess):
        if x > 0:
            arcs.append((src, v, x))
            need += x
        elif x < 0:
            arcs.append((v, snk, -x))
    return _max_flow(n + m + 2, arcs, src, snk) >= need - TOL


def tests():
    T, F = True, False

    def full(n, m):
        return [[T] * m for _ in range(n)]

    diag = [[T, F], [F, T]]
    # single-bin axes
    assert oracle([[T]], [], [], [], [])
    assert not oracle([[F]], [], [], [], [])
    assert oracle([[T, T, T]], [], [], [0.2, 0.5], [0.3, 0.6])
    assert not oracle(
        [[T, F, T]], [], [], [0.2, 0.5], [0.3, 0.6]
    )  # column 1 needs >= 0.2
    assert oracle([[T], [T], [T]], [0.2, 0.5], [0.3, 0.6], [], [])
    # forced impossible across cells: diagonal support ties F_X(0) to F_Y(0)
    assert not oracle(diag, [0.3], [0.3], [0.7], [0.7])
    assert oracle(
        full(2, 2), [0.3], [0.3], [0.7], [0.7]
    )  # same marginals, full support
    # impossible within one marginal: CDF would have to decrease, crossed or out of range
    assert not oracle(full(3, 2), [0.6, 0.0], [1.0, 0.5], [0.0], [1.0])
    assert not oracle(full(2, 2), [0.6], [0.4], [0.0], [1.0])
    assert not oracle(full(2, 2), [1.5], [2.0], [0.0], [1.0])
    assert oracle(full(2, 2), [-3.0], [7.0], [-1.0], [2.0])  # loose real-valued bounds
    # sparse band: P = [[.2, .3, 0], [0, .1, .2], [0, 0, .2]] is the only allocation
    band = [[T, T, F], [F, T, T], [F, F, T]]
    assert oracle(band, [0.5, 0.8], [0.5, 0.8], [0.2, 0.6], [0.2, 0.6])
    assert not oracle(
        band, [0.5, 0.8], [0.5, 0.8], [0.6, 0.8], [0.6, 0.8]
    )  # col 0 capped at 0.5
    # feasible fraction: P = [[1/3, 0], [1/3, 1/3]]
    third = 1.0 / 3.0
    assert oracle([[T, F], [T, T]], [third], [third], [2 * third], [2 * third])
    # tiny infeasibility: diagonal forces F_Y(0) == 1/3, lower bound is 1e-6 above it
    assert oracle(diag, [third], [third], [third], [1.0])
    assert not oracle(diag, [third], [third], [third + 1e-6], [1.0])


if __name__ == "__main__":
    tests()
