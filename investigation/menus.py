"""Re-optimize paid coverage and test a hypothetical 500-credit allowance on the same windows."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal

from .tables import close, read, require, unique

RANGES = (
    ("summer", "2026-05-25", "2026-08-24"),
    ("ten", "2026-08-24", "2026-11-02"),
    ("six", "2026-11-02", "2026-12-14"),
)
TIERS = ((20000, 30), (100000, 59), (5000000, 119), (15000000, 249))
RESERVES = (("floor", "half_cent"), ("double", "one_cent"))


def windows(start, stop):
    """Monthly anniversaries, clamping to month end. The right endpoint is excluded."""
    from calendar import monthrange

    day = date.fromisoformat(start)
    while True:
        y, m = day.year + int(day.month == 12), day.month % 12 + 1
        end = date(y, m, min(day.day, monthrange(y, m)[1]))
        if end > date.fromisoformat(stop):
            break
        yield day.isoformat(), end.isoformat()
        day += timedelta(days=1)


@dataclass(frozen=True)
class Choice:
    requests: str
    credits: int
    games: int
    unknown: int
    fee: int
    half_cent: Decimal
    one_cent: Decimal

    def net(self, column):
        return getattr(self, column) - self.fee


def menus(panel):
    """A candidate drops out if the same game already qualified in another requested market."""
    labels = sorted({(r["league"], r["market"]) for r in panel})
    for mask in range(1, 1 << len(labels)):
        chosen = {tag for i, tag in enumerate(labels) if mask & (1 << i)}
        kept = [
            r
            for r in panel
            if (r["league"], r["market"]) in chosen
            and not any(
                (r["league"], market) in chosen for market in r["skip_if"].split()
            )
        ]
        yield (
            " ".join(f"{lg}={m}" for lg, m in sorted(chosen)),
            Counter(lg for lg, _ in chosen),
            kept,
        )


def choices(catalog, charges, start, stop):
    for name, weights, rows in catalog:
        credits = sum(charges[lg] * k for lg, k in weights.items())
        if credits <= 0:
            continue
        fee = next(price for limit, price in TIERS if credits <= limit)
        active = [r for r in rows if start <= r["day"] < stop]
        yield Choice(
            name,
            credits,
            sum(int(r["decisions"]) for r in active),
            sum(int(r["unknown"]) for r in active),
            fee,
            sum((Decimal(r["half_cent"]) for r in active), Decimal(0)),
            sum((Decimal(r["one_cent"]) for r in active), Decimal(0)),
        )


def verify():
    """Check each original optimum, then retain all low-usage menus with a decision."""
    expected = unique(
        [r for r in read("subscriptions") if r["model"] in ("floor", "double")],
        "period",
        "screen",
        "begin",
        "model",
    )
    free = []
    for period, first, last in RANGES:
        usage = read("usage", period=period)
        for screen in ("dollar", "zero"):
            catalog = list(menus(read("candidates", period=period, screen=screen)))
            for begin, end in windows(first, last):
                charges = Counter()
                for day in usage:
                    if begin <= day["day"] < end:
                        charges[day["league"]] += int(day["charged"])
                options = list(choices(catalog, charges, begin, end))
                for model, column in RESERVES:
                    row = expected.pop((period, screen, begin, model))
                    where = f"{screen}, {begin}, {model}"
                    require(
                        end == row["end"] and len(options) == int(row["possible"]),
                        where,
                    )
                    require(
                        sum(c.net(column) > Decimal("1e-9") for c in options)
                        == int(row["profitable"]),
                        where,
                    )
                    if not options:
                        require(row["net"] == "", "Unpriced window must remain empty")
                        continue
                    best = min(
                        options, key=lambda c: (-round(c.net(column), 8), c.credits)
                    )
                    for key in ("credits", "fee", "games", "unknown", "requests"):
                        require(
                            str(getattr(best, key)) == row[key],
                            f"{where} {key} changed",
                        )
                    close(best.net(column), row["net"], where)
                for c in options:
                    if c.credits <= 500 and c.games:
                        free.append((screen, begin, end, c))
    require(not expected, "Extra windows in stored results")
    return free


if __name__ == "__main__":
    cases = verify()
    print(
        "Matched 456 window, rule and cost combinations, including unavailable results."
    )
    print(
        "Hypothetical low-usage menus with at least one decision. End dates are exclusive."
    )
    for rule, begin, end, choice in cases:
        print(
            rule,
            begin,
            end,
            choice.requests,
            choice.credits,
            choice.games,
            choice.half_cent,
            choice.one_cent,
        )
