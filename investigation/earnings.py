"""Rebuild the original NBA order results from their two fee periods.

The original sample divides into two periods that share no game or date.
`earlier` had no recorded fee and `charged` did. Every additive column of an
original `dense` row in basketball.csv must equal the sum of the matching
period rows in periods.csv. The `other` period overlaps both and is never
added. Excluding the best game or day, and the timing variants, do not add
across periods, so they are left out.

The reserve identity applies only when every opened position was covered.
A row with an open position fails, because its minimum payout is unknown.
"""

from __future__ import annotations

from decimal import Decimal

from .tables import read, require, total, unique

PERIODS = ("earlier", "charged")
COUNTS = ("n", "known", "games", "days", "opened", "covered", "open", "alt")
MONEY = ("paid", "floor", "stress", "stress10", "improved")
RESERVES = (("stress", Decimal("0.005")), ("stress10", Decimal("0.01")))


def payout(row, context):
    """Minimum payout of a fully covered set of pairs, in dollars."""
    require(
        int(row["open"]) == 0 and int(row["opened"]) == int(row["covered"]),
        f"{context} has an open position, so its payout is unknown",
    )
    value = Decimal(row["paid"]) + Decimal(row["floor"])
    require(value == value.to_integral_value(), f"{context} pays a fractional contract")
    require(value >= int(row["covered"]), f"{context} pays less than one per pair")
    return value


def balanced(row, context):
    """Require consistent counts and a reserve of the stated share of payout."""
    n, known, opened = (int(row[k]) for k in ("n", "known", "opened"))
    require(0 <= opened <= known <= n, f"{context} counts out of order")
    minimum = payout(row, context)
    for column, rate in RESERVES:
        require(
            Decimal(row["floor"]) - rate * minimum == Decimal(row[column]),
            f"{context} {column} is {row[column]}, not floor less {rate} of {minimum}",
        )


def check():
    """Reconcile every original dense row with both periods. Return the count."""
    require(len(set(PERIODS)) == len(PERIODS), "A period is counted twice")
    whole = unique(
        read("basketball", sample="original", series="dense"), "order", "lag"
    )
    rows = read("periods", series="dense", size="min", rule="all", retain="False")
    parts = {
        period: unique([r for r in rows if r["period"] == period], "opening", "lag")
        for period in PERIODS
    }
    for period, found in parts.items():
        require(set(found) == set(whole), f"The {period} period does not match")
    for key, row in sorted(whole.items()):
        context = "Original {} at {} ms".format(*key)
        pieces = [parts[period][key] for period in PERIODS]
        for column in COUNTS + MONEY:
            expected = total(pieces, column)
            require(
                Decimal(row[column]) == expected,
                f"{context} {column} is {row[column]}, periods total {expected}",
            )
        for period, piece in zip(PERIODS, pieces):
            balanced(piece, f"{context}, {period} period")
        balanced(row, context)
    return len(whole)


def original(order="cheap", lag=5):
    """Net after the half-cent reserve, once every comparable row reconciles."""
    check()
    (row,) = read("basketball", sample="original", series="dense", order=order, lag=lag)
    return Decimal(row["stress"])
