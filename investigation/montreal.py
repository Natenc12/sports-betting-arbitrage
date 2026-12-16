"""Vegas at Montreal as one reproducible example. Run python3 -m investigation.montreal.

Standard library only for the first two parts.

1. Rebuild the 72-share position from the four quoted prices with exact
   fractions. Stakes, modeled fees, reserve and the minimum payout over every
   final score must equal the published hockey.csv row at 5 ms of extra travel.
2. Rebuild the one-second venue hold and its single repair from the recovered
   book observations in OBSERVED, then compare every figure with hockey.csv.
   The observations are a small transformed extract of exchange recordings
   credited in sources.md. The recordings are not included. Fills are simulated
   and do not show that a real order would have filled.

The network-flow check also runs on the standard library. With NumPy installed,
the threshold solver and its certificate check the same four prices too. A
synthetic control raises the nine-or-more price from 14 to 35 cents.

Assumptions throughout are the ones in scores.md. The game cannot end tied and
every claim settles on the same official final score, including overtime and
any shootout.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations
from typing import NamedTuple

from .certificates import montreal as exact_minimum
from .score_flow import oracle
from .scores import MONTREAL, cells, payoff_floor
from .tables import read, require

LABELS = ("Vegas by 2+", "Montreal by 2+", "7 or fewer goals", "9 or more goals")
PRICES = tuple(Fraction(p) for p in ("0.230", "0.014", "0.390", "0.140"))
CONTROL = PRICES[:3] + (Fraction("0.350"),)  # synthetic, never quoted
SHARES = 72  # fewest equal shares for at least $1 on the 1.4-cent claim
FEE = Fraction(1, 20)  # modeled fee per share is 5% of p(1 - p)
RESERVE = Fraction(1, 200)  # half a cent per dollar of planned minimum payout
MARGIN_CUTS = (-1.5, 1.5)  # home (Montreal) minus away (Vegas)
TOTAL_CUTS = (7.5, 8.5)
# Certificate legs from score_constraints.witness as (axis, side, cut).
# Axis 0 is margin and axis 1 is total. Side 1 pays at or below the cut.
BILLS = {(0, 1, 0): 0, (0, 0, 1): 1, (1, 1, 0): 2, (1, 0, 1): 3}

# The recorder showed the four opening prices together for one price-state
# interval of this length. The full price history is omitted. The interval says
# nothing about how long all four purchases were possible at the venue.
INTERVAL_MS = 22
# Recovered book observations, one entry per claim in LABELS order, as
# "status ask shares". The ask is the best offer and shares are whole shares at
# that ask. Times are ms after the opening limits were sent. 5, 1005 and 2015
# are venue arrivals. 1010 is the recorder view when the repair is decided.
# Status compares the book with the original limit at 1005 ms and with no limit
# elsewhere. It is "price" above the limit and "depth" below SHARES shares.
# All four books passed the quote quality checks at every time.
OBSERVED: dict[int, tuple[str, ...]] = {
    0: ("pass 0.230 85", "pass 0.014 375", "pass 0.390 100", "pass 0.140 75"),
    5: ("pass 0.230 85", "pass 0.014 375", "pass 0.390 100", "pass 0.140 75"),
    1005: ("price 0.31 187", "pass 0.014 375", "price 0.66 85", "depth 0.13 50"),
    1010: ("pass 0.31 187", "pass 0.014 375", "pass 0.66 85", "depth 0.13 50"),
    2015: ("pass 0.24 84", "pass 0.014 375", "pass 0.66 85", "pass 0.13 125"),
}
NO_HOLD_MS, HELD_MS, REPAIR_MS, REPAIR_FILL_MS = 5, 1005, 1010, 2015


class Leg(NamedTuple):
    label: str
    price: Fraction
    stake: Fraction
    fee: Fraction
    cost: Fraction


class Plan(NamedTuple):
    legs: tuple[Leg, ...]
    spend: Fraction
    payout: Fraction  # minimum over every legal final score
    reserve: Fraction
    net: Fraction


class Hold(NamedTuple):
    filled: tuple[str, ...]
    spend: Fraction
    net: Fraction
    repair_filled: int  # claims held after the repair, including `filled`
    repair_net: Fraction
    repaired: tuple[str, ...] = ()  # claims added by the repair
    repair_spend: Fraction = Fraction(0)  # all spending, at submitted limits


class Quote(NamedTuple):
    status: str
    ask: Fraction
    size: int  # whole shares offered at the ask


class Solved(NamedTuple):
    flow_fits: bool  # a legal score distribution explains every price
    gap: float | None  # threshold solver excess, None without NumPy
    tickets: tuple[str, ...]  # certificate legs, empty when nothing qualifies
    net: float | None  # certificate profit at SHARES after reserve


def fee(price):
    return FEE * price * (1 - price)


def cost(price, shares=SHARES):
    """Spending on one order, charged at its submitted limit plus the modeled fee."""
    return shares * (price + fee(price))


def worst(kept, shares=SHARES):
    """Minimum payout of the kept claims over every legal final score."""
    return shares * payoff_floor([MONTREAL[i] for i in kept])[0]


def quotes(ms, observed=OBSERVED):
    """The recorded status, ask and whole shares for each claim at `ms`."""
    return tuple(
        Quote(s, Fraction(a), int(n)) for s, a, n in map(str.split, observed[ms])
    )


def fills(quote, limit, shares=SHARES):
    """A full order fills when the ask is at or below its limit and depth covers it."""
    return quote.ask <= limit and quote.size >= shares


def status(quote, limit=None):
    if limit is not None and quote.ask > limit:
        return "price"
    return "pass" if quote.size >= SHARES else "depth"


def check_books(prices=PRICES, observed=OBSERVED):
    """Opening asks must equal the limits and every recorded status must recompute."""
    require(len(prices) == len(LABELS), "Need all four opening limits")
    for ms in (0, NO_HOLD_MS, HELD_MS, REPAIR_MS, REPAIR_FILL_MS):
        require(
            len(observed.get(ms, ())) == len(LABELS),
            f"Incomplete observations at {ms} ms",
        )
    opening = quotes(0, observed)
    require(tuple(q.ask for q in opening) == tuple(prices), "Opening asks differ")
    for ms in observed:
        limits = prices if ms == HELD_MS else (None,) * len(prices)
        for quote, limit in zip(quotes(ms, observed), limits):
            require(quote.status == status(quote, limit), f"Status at {ms} ms differs")


def plan(prices=PRICES, shares=SHARES):
    """Exact cost and worst-case result of buying `shares` of every claim."""
    legs = tuple(
        Leg(label, p, shares * p, shares * fee(p), cost(p, shares))
        for label, p in zip(LABELS, prices)
    )
    spend = sum(leg.cost for leg in legs)
    payout = worst(range(len(MONTREAL)), shares)
    reserve = RESERVE * payout
    return Plan(legs, spend, payout, reserve, payout - spend - reserve)


def published(delay, lag=5):
    """The equal-size Vegas at Montreal row in hockey.csv, as exact fractions."""
    found = read(
        "hockey", match="Vegas at Montreal", mode="equal", delay=delay, lag=lag
    )
    require(len(found) == 1, f"Expected one row at delay {delay} and lag {lag}")
    return {k: Fraction(v) for k, v in found[0].items() if k not in ("match", "mode")}


def verify(prices=PRICES, shares=SHARES):
    """Match the plan to the 5 ms row with no venue hold and to the exact proof."""
    check_books(prices)
    arrived = quotes(NO_HOLD_MS)
    require(
        all(fills(q, p, shares) for q, p in zip(arrived, prices)),
        f"Not every claim fills at {NO_HOLD_MS} ms",
    )
    result = plan(prices, shares)
    row = published(0)
    require(row["min_n"] == row["max_n"] == shares, "Share count differs")
    require(row["filled"] == row["tickets"] == 4, "Published row is not fully filled")
    for name, value in (
        ("spend", result.spend),
        ("payout", result.payout),
        ("floor", result.net),
        ("ideal", result.net),
    ):
        require(
            row[name] == value, f"{name} differs. Got {value}, published {row[name]}"
        )
    require(result.net == exact_minimum(), "Exact certificate disagrees")
    return result


def reconstruct(prices=PRICES, shares=SHARES, observed=OBSERVED):
    """Replay the held orders and the single repair from the recorded books.

    Every opening order asks for all `shares` at its original limit and is
    tested at 1005 ms. At 1010 ms each missing claim gets one repair at the
    current ask, only if the recorder shows at least `shares` at a price
    between 0 and 1 worth at least $1 before fees. A later offer cannot revive
    a skipped claim. Repairs are tested at 2015 ms and charged at the submitted
    limit even when the ask has fallen. The reserve is always the one planned
    for the full position if at least one opening succeeds.
    """
    check_books(prices, observed)
    held_book, seen, later = (
        quotes(ms, observed) for ms in (HELD_MS, REPAIR_MS, REPAIR_FILL_MS)
    )
    held = [i for i, q in enumerate(held_book) if fills(q, prices[i], shares)]
    if not held:
        return Hold((), Fraction(0), Fraction(0), 0, Fraction(0))
    repairs = {
        i: q.ask
        for i, q in enumerate(seen)
        if i not in held and 0 < q.ask < 1 and q.size >= shares and shares * q.ask >= 1
    }
    repaired = [i for i, limit in repairs.items() if fills(later[i], limit, shares)]
    spend = sum(cost(prices[i], shares) for i in held)
    repair_spend = spend + sum(cost(repairs[i], shares) for i in repaired)
    reserve = plan(prices, shares).reserve
    return Hold(
        tuple(LABELS[i] for i in held),
        spend,
        worst(held, shares) - spend - reserve,
        len(held) + len(repaired),
        worst(sorted(held + repaired), shares) - repair_spend - reserve,
        tuple(LABELS[i] for i in repaired),
        repair_spend,
    )


def hold(prices=PRICES, shares=SHARES, observed=OBSERVED, row=None):
    """Rebuild the one-second hold and its repair, then compare with hockey.csv."""
    result = reconstruct(prices, shares, observed)
    row = published(1000) if row is None else row
    full = plan(prices, shares)
    costs = [leg.cost for leg in full.legs]
    match = [
        kept
        for kept in combinations(range(len(costs)), int(row["filled"]))
        if sum(costs[i] for i in kept) == row["spend"]
    ]
    require(len(match) == 1, "Held spend does not identify one set of claims")
    require(
        tuple(LABELS[i] for i in match[0]) == result.filled,
        "Held claims differ from the ledger",
    )
    for name, value in (
        ("filled", len(result.filled)),
        ("spend", result.spend),
        ("payout", result.net + result.spend + (full.reserve if result.filled else 0)),
        ("floor", result.net),
        ("repair_filled", result.repair_filled),
        ("repair_floor", result.repair_net),
    ):
        require(
            row[name] == value,
            f"Held {name} differs. Got {value}, published {row[name]}",
        )
    return result


def support():
    """Reachable (margin, total) cells from the integer search in scores.py."""
    found = [score is not None for _, _, score in cells(MONTREAL)]
    require(len(found) == 9, "Expected a three by three grid")
    return [found[0:3], found[3:6], found[6:9]]


def bounds(prices):
    """Lower [0, 1 - c2] and upper [c1, 1] on each cumulative axis."""
    v, m, under, over = (float((p + fee(p)) / (1 - RESERVE)) for p in prices)
    return [0.0, 1 - m], [v, 1.0], [0.0, 1 - over], [under, 1.0]


def solve(prices=PRICES, shares=SHARES):
    """Network flow always. Threshold solver and certificate when NumPy exists."""
    lx, ux, ly, uy = bounds(prices)
    fits = oracle(support(), lx, ux, ly, uy)
    try:
        import numpy as np
    except ImportError:
        return Solved(fits, None, (), None)
    from .score_constraints import EPS, check, obstructions, score_cells, witness

    edges = score_cells(MARGIN_CUTS, TOTAL_CUTS)
    require(edges.tolist() == support(), "The two score-cell constructions disagree")
    arrays = [np.array(v) for v in (lx, ux, ly, uy)]
    cuts = list(obstructions(edges))
    pair, peak, arg = check(cuts, *(a[:, None] for a in arrays))
    gap = float(max(pair[0], peak[0]))
    require((gap <= EPS) == fits, "Threshold solver and network flow disagree")
    if peak[0] <= EPS:
        return Solved(fits, gap, (), None)
    bills, payment, cost = witness(edges, cuts[int(arg[0])], arrays)
    keys = [tuple(int(x) for x in bill) for bill in bills]
    require(all(k in BILLS for k in keys), "Certificate bought an unexpected claim")
    require(abs(payment - cost - float(peak[0])) < 1e-9, "Certificate value differs")
    tickets = tuple(LABELS[i] for i in sorted(BILLS[k] for k in keys))
    return Solved(fits, gap, tickets, float(shares * (1 - RESERVE)) * (payment - cost))


def _row(label, *values):
    return f"{label:<20}" + "".join(f"{v:>13}" for v in values)


def main():
    result = verify()
    print(f"Vegas at Montreal, {SHARES} shares of each claim, exact arithmetic")
    print(_row("Claim", "Price", "Stake", "Modeled fee", "Cost"))
    for leg in result.legs:
        print(_row(leg.label, *(f"{float(x):.7f}" for x in leg[1:])))
    stake = sum(leg.stake for leg in result.legs)
    fees = sum(leg.fee for leg in result.legs)
    print(_row("Total", "", *(f"{float(x):.7f}" for x in (stake, fees, result.spend))))
    print(f"Minimum payout over every legal final score  {float(result.payout):.7f}")
    print(f"Reserve, half a cent per dollar              {float(result.reserve):.7f}")
    print(f"Exact minimum net                            {float(result.net):+.7f}")
    print("Matches hockey.csv at 5 ms extra travel with no venue hold.\n")

    held = hold()
    print(
        "One-second venue hold, 5 ms travel, simulated from recovered book observations."
    )
    print(f"The recorder showed the opening prices together for {INTERVAL_MS} ms.")
    print(f"{'ms':>6}" + "".join(f"{label:>18}" for label in LABELS))
    for ms, books in OBSERVED.items():
        print(f"{ms:>6}" + "".join(f"{book:>18}" for book in books))
    print(
        f"At {HELD_MS} ms filled {len(held.filled)} of 4 ({', '.join(held.filled)}). "
        f"Spend {float(held.spend):.7f}, minimum net {float(held.net):+.7f}"
    )
    print(
        f"One repair decided at {REPAIR_MS} ms filled at {REPAIR_FILL_MS} ms for "
        f"{', '.join(held.repaired) or 'no claim'}. Now {held.repair_filled} of 4."
    )
    print(
        f"Spend at submitted limits {float(held.repair_spend):.7f}, "
        f"minimum net {float(held.repair_net):+.7f}"
    )
    print("Every figure is computed from the observations and matches hockey.csv.\n")

    actual, control = solve(PRICES), solve(CONTROL)
    print("Same prices through the solvers. Control sets 9 or more goals at 0.350.")
    print(_row("", "Actual", "Control"))
    fit = ("fits" if s.flow_fits else "no fit" for s in (actual, control))
    print(_row("Network flow", *fit))
    if actual.gap is None:
        print("NumPy is not installed. Threshold solver and certificate skipped.")
        return
    print(_row("Threshold gap", *(f"{s.gap:.7f}" for s in (actual, control))))
    print(_row("Certificate legs", *(str(len(s.tickets)) for s in (actual, control))))
    net = ("none" if s.net is None else f"{s.net:+.7f}" for s in (actual, control))
    print(_row("Certificate net", *net))


if __name__ == "__main__":
    main()
