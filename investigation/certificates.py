"""Exact checker for strict-arbitrage certificates. Python 3.9+, stdlib only, no LP."""

from fractions import Fraction
from typing import List, NamedTuple, Tuple


class Result(NamedTuple):
    ok: bool
    reason: str
    values: Tuple[
        Fraction, ...
    ]  # portfolio: profit per outcome; witness: slack per claim


def _num(v, where: str) -> Fraction:
    if type(v) not in (int, str, Fraction):  # rejects float and bool on purpose
        raise TypeError(
            f"{where}: need int, Fraction, or a string like '3/10' or '0.3', "
            f"got {type(v).__name__}"
        )
    try:
        return Fraction(v)
    except (ValueError, ZeroDivisionError):
        raise ValueError(f"{where}: cannot parse {v!r}") from None


def _vector(v, n: int, name: str) -> List[Fraction]:
    if isinstance(v, str):
        raise TypeError(f"{name} must be a sequence of numbers, not a string")
    out = [_num(e, f"{name}[{i}]") for i, e in enumerate(v)]
    if len(out) != n:
        raise ValueError(f"{name} has {len(out)} entries, expected {n}")
    return out


def _market(A, c) -> Tuple[List[tuple], List[Fraction]]:
    if isinstance(c, str):
        raise TypeError("c must be a sequence of numbers, not a string")
    costs = [_num(v, f"c[{j}]") for j, v in enumerate(c)]
    if not costs:
        raise ValueError("need at least one claim")
    for j, v in enumerate(costs):
        if v <= 0:
            raise ValueError(f"c[{j}] must be > 0")
    rows = [tuple(r) for r in A]
    if not rows:
        raise ValueError("need at least one outcome")
    for s, r in enumerate(rows):
        if len(r) != len(costs):
            raise ValueError(f"A[{s}] has {len(r)} entries, expected {len(costs)}")
        for j, a in enumerate(r):
            if type(a) is not int or a not in (0, 1):
                raise ValueError(f"A[{s}][{j}] must be the int 0 or 1")
    return rows, costs


def verify_portfolio(A, c, x) -> Result:
    """ok iff x >= 0 and payout > total cost in every outcome."""
    rows, costs = _market(A, c)
    x = _vector(x, len(costs), "x")
    if any(v < 0 for v in x):
        return Result(False, "negative quantity", ())
    cost = sum((cj * xj for cj, xj in zip(costs, x)), Fraction(0))
    profit = tuple(
        sum((xj for a, xj in zip(r, x) if a), Fraction(0)) - cost for r in rows
    )
    bad = [s for s, p in enumerate(profit) if p <= 0]
    if bad:
        return Result(False, f"payout does not exceed cost in outcome(s) {bad}", profit)
    return Result(True, "strict arbitrage", profit)


def verify_witness(A, c, y) -> Result:
    """ok iff y >= 0, y != 0, and sum_s y[s]*A[s][j] <= c[j]*sum(y) for every claim j."""
    rows, costs = _market(A, c)
    y = _vector(y, len(rows), "y")
    if any(v < 0 for v in y):
        return Result(False, "negative weight", ())
    total = sum(y, Fraction(0))
    if total == 0:
        return Result(False, "all weights are zero", ())
    slack = tuple(
        cj * total - sum((ys for r, ys in zip(rows, y) if r[j]), Fraction(0))
        for j, cj in enumerate(costs)
    )
    bad = [j for j, v in enumerate(slack) if v < 0]
    if bad:
        return Result(False, f"weighted payout exceeds cost for claim(s) {bad}", slack)
    return Result(True, "no strict arbitrage exists", slack)


def verify(A, c, kind: str, vector) -> Result:
    if kind == "portfolio":
        return verify_portfolio(A, c, vector)
    if kind == "witness":
        return verify_witness(A, c, vector)
    raise ValueError("kind must be 'portfolio' or 'witness'")


def montreal():
    """Check every payout cell, then prove that dropping any claim leaves a hole."""
    from .scores import MONTREAL, cells, pays
    from .tables import require

    prices = [Fraction(p) for p in ("0.230", "0.014", "0.390", "0.140")]
    shares = 72
    net = Fraction(995, 1000)
    costs = [(p + Fraction(1, 20) * p * (1 - p)) / net for p in prices]
    outcomes = [s for _, _, s in cells(MONTREAL) if s is not None]
    payouts = [[pays(t, *s) for t in MONTREAL] for s in outcomes]
    position = verify_portfolio(payouts, costs, [shares] * 4)
    require(position.ok, position.reason)
    for drop in range(len(prices)):
        # A unit mass at the only-winner outcome rules out all nonnegative sizes
        # of the three remaining claims, including any subset of those three.
        witness = [int(row[drop] == 1 and sum(row) == 1) for row in payouts]
        part = [[a for j, a in enumerate(row) if j != drop] for row in payouts]
        check = verify_witness(
            part, [p for i, p in enumerate(costs) if i != drop], witness
        )
        require(check.ok, check.reason)
    return net * min(position.values)


if __name__ == "__main__":
    print(f"Four claims, worst modeled gain ${float(montreal()):.7f}")
    print("No set of three of these claims covers all final scores.")
