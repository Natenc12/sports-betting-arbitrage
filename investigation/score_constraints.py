"""Exact finite-state test for any fractional basket of threshold purchases.

An outcome is (margin,total). If a probability law on feasible cells explains
every upper price, a portfolio's expected payout under that law cannot exceed
its cost. The converse follows by LP duality. Neither statement estimates
real-world probabilities. See scores.md for the cut construction.
"""

from itertools import groupby
import numpy as np

EPS = 1e-9


def score_cells(margins, totals):
    """All bins possible on completed integer scores, with either winner, no ties."""
    m, t = [np.asarray(v, dtype=float) for v in (margins, totals)]
    assert np.all(np.diff(m) > 0) and np.all(np.diff(t) > 0)
    assert np.all((m == 0) | (m % 1 == 0.5)) and np.all(t % 1 == 0.5) and np.all(t > 0)
    # Beyond the most extreme cut, the two smallest absolute values of each
    # tail already include both parities. Larger |margin| can only restrict totals.
    end_m = int(max(abs(m), default=0)) + 2
    end_t = int(max(max(t, default=0), end_m)) + 2
    x = np.r_[-end_m:0, 1 : end_m + 1]
    y = np.arange(1, end_t + 1)
    feasible = (np.abs(x[:, None]) <= y) & ((x[:, None] - y) % 2 == 0)
    a, b = np.nonzero(feasible)
    cells = np.zeros((len(m) + 1, len(t) + 1), dtype=bool)
    cells[np.searchsorted(m, x[a]), np.searchsorted(t, y[b])] = True
    if not (cells.any(axis=0).all() and cells.any(axis=1).all()):
        raise ValueError("remove unreachable single-axis bins or equivalent cuts first")
    return cells


def runs(indices):
    """Consecutive zero-based cells [a,b) use CDF boundaries a,b."""
    out = []
    for _, group in groupby(enumerate(indices), lambda p: p[1] - p[0]):
        row = [x for _, x in group]
        out.append((row[0], row[-1] + 1))
    return tuple(out)


def obstructions(edges):
    """Return maximal pairs of cell subsets that cannot occur together."""
    m, n = edges.shape
    rows = [sum(1 << int(j) for j in np.flatnonzero(row)) for row in edges]
    unions = {0}
    for row in set(rows):
        unions |= {w | row for w in unions}
    for w in sorted(unions - {0, (1 << n) - 1}):
        a = runs(i for i, row in enumerate(rows) if row & ~w == 0)
        b = runs(i for i in range(n) if not (w >> i) & 1)
        assert a and b
        yield a, b


def envelope(lower, upper):
    """Shape [internal cuts, periods]. Boundary values are fixed at zero and one."""
    n, k = lower.shape
    assert upper.shape == (n, k)
    lo = np.empty((n + 2, k))
    hi = np.empty_like(lo)
    lo[0] = hi[0] = 0.0
    lo[-1] = hi[-1] = 1.0
    np.maximum.accumulate(lower, axis=0, out=lo[1:-1])
    np.minimum.accumulate(upper[::-1], axis=0, out=hi[-2:0:-1])
    return lo, hi


def required(subset, lo, hi):
    """Minimum total probability forced into the specified disjoint runs."""
    need = np.zeros(lo.shape[1])
    for a, b in subset:
        need += np.maximum(0.0, lo[b] - hi[a])
    return need


def check(cuts, lx, ux, ly, uy):
    """Return best one-axis contradiction, joint contradiction and cut number.

    Joint contradictions are interpreted only where both marginals are feasible.
    All input arrays have one column per frozen price vector.
    """
    x = envelope(lx, ux)
    y = envelope(ly, uy)
    pair = np.maximum((x[0] - x[1]).max(axis=0), (y[0] - y[1]).max(axis=0))
    peak = np.full_like(pair, -1.0)
    arg = np.full(len(pair), -1, dtype=int)
    for k, (a, b) in enumerate(cuts):
        value = required(a, *x) + required(b, *y) - 1
        take = value > peak
        peak[take] = value[take]
        arg[take] = k
    return pair, peak, arg


def legs(subset, lower, upper):
    """Reconstruct tickets (side,cut) excluding each positive forced run."""
    lo = np.r_[0.0, lower, 1.0]
    hi = np.r_[0.0, upper, 1.0]
    count = 0
    tickets = []
    last = 0
    for a, b in subset:
        # Choose inner endpoints within each run. An outer endpoint would
        # buy cover that fails outside the specified set.
        i = a + int(np.argmin(hi[a : b + 1]))
        j = a + int(np.argmax(lo[a : b + 1]))
        if lo[j] - hi[i] <= EPS:
            continue
        assert last <= i < j
        last = j
        count += 1
        if i:
            tickets.append((1, i - 1))
        if j < len(lo) - 1:
            tickets.append((0, j - 1))
    return count, tickets


def witness(edges, chosen, bounds):
    """Verify the price and payout of an LP contradiction on every feasible cell."""
    nx, ny = edges.shape
    proceeds = np.zeros((nx, ny), dtype=int)
    cost = 0.0
    bills = []
    covers = 0
    for axis, (group, size) in enumerate(zip(chosen, (nx, ny), strict=True)):
        lo, hi = bounds[2 * axis : 2 * axis + 2]
        n, orders = legs(group, lo, hi)
        covers += n
        for side, i in orders:
            win = np.arange(size) <= i if side == 1 else np.arange(size) > i
            proceeds += win[:, None] if not axis else win[None, :]
            cost += hi[i] if side == 1 else 1 - lo[i]
            bills.append((axis, side, i))
    assert covers > 1 and len(set(bills)) == len(bills)
    assert np.min(proceeds[edges]) == covers - 1 and cost < covers - 1 - EPS
    return bills, covers - 1, cost
