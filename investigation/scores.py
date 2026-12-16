"""Verify every possible two-team score for half-lines on margin and total.

Both scores must be nonnegative integers and a tie must be impossible.
The proof and the Vegas–Montreal example are in scores.md.
"""

from __future__ import annotations

import math
from itertools import product
from typing import NamedTuple, Sequence

INF = math.inf
Cell = tuple[
    float, float
]  # inclusive integer interval [lo, hi]; ends are ints or -INF / INF


class Ticket(NamedTuple):
    stat: str  # "margin" (home minus away) or "total"
    side: str  # ">" or "<"
    line: float  # half-integer: 1.5, -2.5, Fraction(7, 2), ...


def away_margin(side: str, line: float) -> Ticket:
    """Ticket on (away - home): above c  <=>  home margin below -c."""
    return Ticket("margin", {">": "<", "<": ">"}[side], -line)


def _floor_of_line(t: Ticket) -> int:
    """line = k + 1/2 -> k. Flags requests outside the model."""
    if t.stat not in ("margin", "total") or t.side not in (">", "<"):
        raise ValueError(f"unsupported ticket: {t}")
    k = math.floor(t.line)
    if t.line - k != 0.5:
        raise ValueError(f"line must be a half-integer (no pushes): {t}")
    return k


def pays(t: Ticket, home: int, away: int) -> int:
    _floor_of_line(t)
    x = home - away if t.stat == "margin" else home + away
    return int(x > t.line if t.side == ">" else x < t.line)


def _intervals(ks: list[int]) -> list[Cell]:
    """Lines k+1/2 cut Z into (-inf,k1], [k1+1,k2], ..., [kp+1,inf)."""
    cuts = sorted(set(ks))
    return list(zip([-INF] + [k + 1 for k in cuts], cuts + [INF]))


def witness(m_cell: Cell, t_cell: Cell) -> tuple[int, int] | None:
    """Find an integer score in two inclusive integer intervals, or return None."""
    (mlo, mhi), (tlo, thi) = m_cell, t_cell
    cands = {
        mlo,
        mlo + 1,
        mhi - 1,
        mhi,
        -2,
        -1,
        1,
        2,
    }  # contains the least absolute margin for each feasible parity
    ok = (c for c in cands if isinstance(c, int) and c != 0 and mlo <= c <= mhi)
    for m in sorted(ok, key=lambda c: (abs(c), -c)):
        t = max(tlo, abs(m))  # need total >= |margin| (scores >= 0)
        t += (t - m) % 2  # and total = margin (mod 2)
        if t <= thi:
            return (t + m) // 2, (t - m) // 2
    return None


def cells(tickets: Sequence[Ticket]) -> list[tuple[Cell, Cell, tuple[int, int] | None]]:
    """One score for each reachable cell. All scores in that cell have the same payoffs."""
    ks: dict[str, list[int]] = {"margin": [], "total": []}
    for t in tickets:
        k = _floor_of_line(t)
        ks[t.stat].append(k)
    return [
        (mc, tc, witness(mc, tc))
        for mc, tc in product(_intervals(ks["margin"]), _intervals(ks["total"]))
    ]


def payoff_floor(tickets: Sequence[Ticket]) -> tuple[int, tuple[int, int]]:
    """(minimum number of paying tickets over ALL valid scores, a score attaining it)."""
    tickets = list(tickets)
    return min(
        (sum(pays(t, *s) for t in tickets), s)
        for _, _, s in cells(tickets)
        if s is not None
    )


# Under a shared no-tie final-score convention, including overtime and shootout.
MONTREAL = (
    away_margin(">", 1.5),
    Ticket("margin", ">", 1.5),
    Ticket("total", "<", 7.5),
    Ticket("total", ">", 8.5),
)


if __name__ == "__main__":
    for margin, goals, score in cells(MONTREAL):
        winners = [i + 1 for i, t in enumerate(MONTREAL) if score and pays(t, *score)]
        print(f"{margin} × {goals}   {score}   {winners if score else 'unreachable'}")
    count, example = payoff_floor(MONTREAL)
    print(f"Minimum paying claims {count}, e.g. at {example}")
