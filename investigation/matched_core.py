"""Hindsight decomposition of a two-leg purchase packet. Offline historical study only.

Each leg is a list of accepted purchases (size, spend_including_fee) in integer
millionths of shares / dollars. One share of each leg together pays >= $1, so
holding (l, r) shares is worth at least min(l, r). Every "profit" below is that
worst-case lower bound minus spend, in millionths of a dollar.

  (a) floor    = m - (C_L + C_R),  m = min(S_L, S_R)       keep everything bought
  (b) balanced = m - m*C_L/S_L - m*C_R/S_R                 pro-rata trim of each leg to m
  (c) optimum  = max  q - sum_i x_i c_i - sum_j y_j d_j
                 s.t. sum_i x_i s_i = sum_j y_j t_j = q,  0 <= x_i, y_j <= 1
      (q <= m is implied; unequal takes never help because cost >= 0.)

Certificate for (c). Take any split price lam: dollars of each paired unit
credited to the left leg, 1 - lam to the right. For every feasible (x, y, q):

    q - sum x_i c_i - sum y_j d_j
       = sum x_i (lam s_i - c_i) + sum y_j ((1 - lam) t_j - d_j)     [q = lam q + (1 - lam) q]
      <= sum (lam s_i - c_i)^+  +  sum ((1 - lam) t_j - d_j)^+       [0 <= x, y <= 1]
       = rent_left(lam) + rent_right(lam).

Each rent is computed from one leg alone. A cheapest-first merge gives a feasible
value V <= optimum. The rents give B >= optimum. The code raises unless V == B,
so each call proves its own answer without trusting the greedy.

A lam with V == B always exists by LP duality (feasible, bounded). The bound is
convex piecewise linear in lam, non-increasing on lam <= 0 and non-decreasing on
lam >= 1, so a minimiser lies among {0, 1} and the kinks in [0, 1]. Minimisers
form an interval; `split` is its midpoint, so swapping legs maps split to
1 - split. The split is generally NOT unique.

effective_size is the smallest q attaining the optimum (zero-edge pairs are left out).
"""

from fractions import Fraction
from itertools import product
from math import gcd
from operator import index
import random

__all__ = ["decomposition", "certificate", "selftest"]

_KEYS = (
    "units",
    "paid",
    "excess_units",
    "floor",
    "balanced",
    "optimum",
    "effective_size",
    "split",
)


def _require(ok, msg):
    if not ok:
        raise AssertionError(msg)


def _int(value, what):
    if isinstance(value, bool):
        raise TypeError(f"{what} must be an integer, not bool")
    try:
        return index(
            value
        )  # accepts int and numpy integers; rejects float, Fraction, str
    except TypeError:
        raise TypeError(
            f"{what} must be an integer number of millionths, "
            f"got {type(value).__name__}"
        ) from None


def _leg(leg, name):
    rows = [tuple(row) for row in leg]
    if not rows:
        raise ValueError(f"{name} leg is empty")
    out = []
    for row in rows:
        if len(row) != 2:
            raise ValueError(
                f"{name}: each purchase must be (size, spend_including_fee)"
            )
        size, cost = _int(row[0], f"{name} size"), _int(row[1], f"{name} spend")
        if size <= 0:
            raise ValueError(f"{name}: size must be positive")
        if cost < 0:
            raise ValueError(f"{name}: spend must be non-negative")
        out.append((size, cost))
    return out


def _price(order):
    return Fraction(order[1], order[0])


def _greedy(L, R):
    """Primal: pair cheapest remaining units while the pair costs strictly less than 1."""
    L, R = sorted(L, key=_price), sorted(R, key=_price)
    i = j = q = 0
    a, b = L[0][0], R[0][0]
    gain = Fraction(0)
    while i < len(L) and j < len(R):
        edge = 1 - _price(L[i]) - _price(R[j])
        if edge <= 0:
            break
        step = min(a, b)
        q += step
        gain += step * edge
        a -= step
        b -= step
        if a == 0:
            i += 1
            a = L[i][0] if i < len(L) else 0
        if b == 0:
            j += 1
            b = R[j][0] if j < len(R) else 0
    return gain, q


def _rents(L, R, lam):
    zero = Fraction(0)
    left = sum((max(lam * s - c, zero) for s, c in L), zero)
    right = sum((max((1 - lam) * t - d, zero) for t, d in R), zero)
    return left, right


def _best_split(L, R):
    """Dual: minimise the rent bound over {0, 1} and kinks in [0, 1]; midpoint of the argmin."""
    cands = {Fraction(0), Fraction(1)}
    cands.update(p for p in map(_price, L) if p < 1)
    cands.update(1 - p for p in map(_price, R) if p < 1)
    bound = {lam: sum(_rents(L, R, lam)) for lam in cands}
    low = min(bound.values())
    arg = [lam for lam, value in bound.items() if value == low]
    return (min(arg) + max(arg)) / 2


def certificate(left, right, split=None):
    """Upper bound on (c) at `split` (default: a minimising split) with per-leg rents."""
    L, R = _leg(left, "left"), _leg(right, "right")
    if split is None:
        lam = _best_split(L, R)
    elif isinstance(split, Fraction) or (
        isinstance(split, int) and not isinstance(split, bool)
    ):
        lam = Fraction(split)
    else:
        raise TypeError("split must be int or Fraction")
    rent_left, rent_right = _rents(L, R, lam)
    return {
        "split": lam,
        "rent_left": rent_left,
        "rent_right": rent_right,
        "bound": rent_left + rent_right,
    }


def decomposition(left, right):
    L, R = _leg(left, "left"), _leg(right, "right")
    sl, sr = sum(s for s, _ in L), sum(s for s, _ in R)
    cl, cr = sum(c for _, c in L), sum(c for _, c in R)
    units, paid = min(sl, sr), cl + cr
    floor = units - paid
    balanced = units - Fraction(units * cl, sl) - Fraction(units * cr, sr)
    optimum, size = _greedy(L, R)
    lam = _best_split(L, R)
    rent_left, rent_right = _rents(L, R, lam)
    _require(
        rent_left + rent_right == optimum, "duality gap: certificate != primal value"
    )
    _require(
        floor <= balanced <= optimum and 0 <= size <= units and 0 <= lam <= 1,
        "ordering floor <= balanced <= optimum violated",
    )
    return {
        "units": units,
        "paid": paid,
        "excess_units": abs(sl - sr),
        "floor": floor,
        "balanced": balanced,
        "optimum": optimum,
        "effective_size": size,
        "split": lam,
    }


# ---------------------------------------------------------------- self-test


def _brute(L, R):
    """Independent exact reference: exhaustive grid, no sorting, no duality.

    Every order is taken in multiples of g = gcd(all sizes). The LP has a single
    coupling equality, so some optimal vertex has at most one fractional order,
    and its take is a difference of subset sums of sizes, i.e. a multiple of g.
    The grid therefore contains an exact optimum. Given q, cost separates by leg,
    so each leg is enumerated fully and the legs are joined on q.
    """
    g = gcd(*(s for s, _ in L + R))

    def table(leg):
        best = {}
        for take in product(*(range(0, s + 1, g) for s, _ in leg)):
            q = sum(take)
            cost = sum(
                (Fraction(a * c, s) for a, (s, c) in zip(take, leg)), Fraction(0)
            )
            if q not in best or cost < best[q]:
                best[q] = cost
        return best

    bl, br = table(L), table(R)
    profit = {q: q - bl[q] - br[q] for q in bl.keys() & br.keys()}
    value = max(profit.values())
    return value, min(q for q, p in profit.items() if p == value)


def _random_leg(rng, g):
    rows = []
    for _ in range(rng.randint(1, 3)):
        s = g * rng.randint(1, 4)
        rows.append((s, rng.randint(0, rng.choice((s // 2, s, 3 * s // 2)))))
    return rows


def _raises(exc, fn, *args):
    try:
        fn(*args)
    except exc:
        return True
    return False


class _Idx:  # stand-in for a numpy integer scalar: only __index__
    def __init__(self, v):
        self.v = v

    def __index__(self):
        return self.v


def selftest():
    # Worked example: left prices .30/.60, right prices .20/.45/.90.
    left = [(2_000_000, 600_000), (3_000_000, 1_800_000)]
    right = [(1_000_000, 200_000), (2_000_000, 900_000), (1_000_000, 900_000)]
    d = decomposition(left, right)
    _require(tuple(d) == _KEYS, "keys")
    _require(all(type(v) in (int, Fraction) for v in d.values()), "types")
    _require(
        d
        == {
            "units": 4_000_000,
            "paid": 4_400_000,
            "excess_units": 1_000_000,
            "floor": -400_000,
            "balanced": 80_000,
            "optimum": 750_000,
            "effective_size": 2_000_000,
            "split": Fraction(11, 20),
        },
        "worked example",
    )
    c = certificate(left, right)
    _require(
        (c["split"], c["rent_left"], c["rent_right"])
        == (Fraction(11, 20), 500_000, 250_000),
        "worked rents",
    )
    _require(_brute(left, right) == (750_000, 2_000_000), "worked brute")

    # No edge anywhere: optimum 0, split is the midpoint of [1/3, 2/3].
    d0 = decomposition([(3, 2)], [(3, 2)])
    _require(
        (d0["floor"], d0["balanced"], d0["optimum"], d0["effective_size"], d0["split"])
        == (-1, -1, 0, 0, Fraction(1, 2)),
        "no-edge example",
    )
    # Long leg has slack capacity, so it earns zero rent and the split is its price.
    d1, c1 = decomposition([(4, 1)], [(2, 1)]), certificate([(4, 1)], [(2, 1)])
    _require(
        (d1["floor"], d1["balanced"], d1["optimum"], d1["split"])
        == (0, Fraction(1, 2), Fraction(1, 2), Fraction(1, 4)),
        "slack-leg example",
    )
    _require(
        (c1["rent_left"], c1["rent_right"]) == (0, Fraction(1, 2)), "slack-leg rents"
    )
    # A leg priced above $1 keeps the split inside [0, 1].
    d2 = decomposition([(1, 3)], [(1, 0)])
    _require(
        (d2["floor"], d2["balanced"], d2["optimum"], d2["split"]) == (-2, -2, 0, 1),
        "overpriced example",
    )

    # Randomised small packets against the brute-force grid.
    rng = random.Random(20260)
    strict = interior = 0
    for _ in range(300):
        g = rng.choice((1, 2, 7, 1000))
        L, R = _random_leg(rng, g), _random_leg(rng, g)
        r = decomposition(L, R)
        ref, ref_q = _brute(L, R)
        _require(
            r["optimum"] == ref and r["effective_size"] == ref_q,
            f"brute mismatch {L} {R}",
        )
        _require(
            r["floor"] <= r["balanced"] <= r["optimum"] and r["optimum"] >= 0,
            "ordering",
        )
        cert = certificate(L, R)
        _require(
            cert["split"] == r["split"]
            and cert["bound"] == ref
            and 0 <= r["split"] <= 1,
            "certificate",
        )
        lam = Fraction(rng.randint(-4, 12), 8)  # weak duality at an arbitrary split
        _require(certificate(L, R, lam)["bound"] >= ref, "weak duality")
        mirror = decomposition(R[::-1], L[::-1])  # leg swap and order permutation
        _require(mirror == {**r, "split": 1 - r["split"]}, "mirror symmetry")
        scaled = decomposition(
            [(3 * s, 3 * c) for s, c in L], [(3 * s, 3 * c) for s, c in R]
        )
        _require(
            scaled["optimum"] == 3 * ref
            and scaled["effective_size"] == 3 * ref_q
            and scaled["split"] == r["split"],
            "scale invariance",
        )
        strict += r["optimum"] > max(r["balanced"], 0)
        interior += 0 < r["effective_size"] < r["units"]
    _require(strict >= 10 and interior >= 10, "random cases were not nontrivial enough")

    # Input contract.
    ok = [(1, 1)]
    for bad, exc in (
        ([(1.0, 1)], TypeError),
        ([(1, 0.5)], TypeError),
        ([(True, 1)], TypeError),
        ([(Fraction(1), 1)], TypeError),
        ([("1", 1)], TypeError),
        ([(0, 1)], ValueError),
        ([(-1, 1)], ValueError),
        ([(1, -1)], ValueError),
        ([(1, 2, 3)], ValueError),
        ([], ValueError),
    ):
        _require(_raises(exc, decomposition, bad, ok), f"left {bad!r} accepted")
        _require(_raises(exc, decomposition, ok, bad), f"right {bad!r} accepted")
    _require(_raises(TypeError, certificate, ok, ok, 0.5), "float split accepted")
    _require(
        decomposition([(_Idx(s), _Idx(c)) for s, c in left], right) == d,
        "__index__ inputs",
    )
    try:  # optional: the module itself never needs numpy
        import numpy as np
    except ImportError:
        np = None
    if np is not None:
        dn = decomposition(
            np.array(left, dtype=np.int64),
            [(np.int32(s), np.int64(c)) for s, c in right],
        )
        _require(
            dn == d and all(type(v) in (int, Fraction) for v in dn.values()),
            "numpy ints",
        )
        _require(
            _raises(TypeError, decomposition, np.array(left, dtype=float), right),
            "numpy float array accepted",
        )
        _require(
            _raises(TypeError, decomposition, [(np.float64(1), 1)], right),
            "numpy float accepted",
        )
    return True


if __name__ == "__main__":
    selftest()
    print("Exact optimum equals the independent bound on all test cases.")
