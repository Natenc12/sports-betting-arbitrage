"""Trace the selected basketball month using aggregate daily payouts and costs."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from .tables import close, read, require, total

BPS = Decimal(10_000)


@dataclass(frozen=True)
class Month:
    games: int
    payout: Decimal
    outlay: Decimal
    fee: Decimal

    def net(self, reserve_bps):
        """Fixed games and stakes. One basis point reserves 0.01% of total payout."""
        return self.payout * (1 - Decimal(reserve_bps) / BPS) - self.outlay - self.fee

    @property
    def break_even(self):
        return self.net(0) * BPS / self.payout


def selected(fee=Decimal("30")):
    days = read("month")
    require(fee.is_finite() and fee >= 0, "Fee must be finite and nonnegative")
    return Month(
        int(total(days, "nba") + total(days, "ncaab")),
        total(days, "payout"),
        total(days, "first") + total(days, "second"),
        fee,
    )


def check():
    # Earliest maximizer, excluding days with no paid choice. Windows overlap.
    rows = read("subscriptions", screen="dollar", model="floor")
    paid = [r for r in rows if r["net"]]
    chosen = min(paid, key=lambda r: (-Decimal(r["net"]), r["begin"]))
    month = selected()
    require(
        (chosen["begin"], chosen["end"], chosen["requests"])
        == ("2026-11-13", "2026-12-13", "nba=ml ncaab=ml"),
        "Different monthly selection",
    )
    require(
        int(chosen["games"]) == month.games and Decimal(chosen["fee"]) == month.fee,
        "Wrong month totals",
    )
    close(month.net(50), chosen["net"], "Selected month")
    close(
        month.net(50),
        total(read("month"), "half_cent") - month.fee,
        "Half-cent reserve",
    )
    close(
        month.net(100),
        total(read("month"), "one_cent") - month.fee,
        "Full-cent reserve",
    )
    for daily in read("month") + read("competitions"):
        x = Month(
            0,
            Decimal(daily["payout"]),
            Decimal(daily["outlay"])
            if "outlay" in daily
            else Decimal(daily["first"]) + Decimal(daily["second"]),
            Decimal(0),
        )
        for bps, name in ((50, "half_cent"), (100, "one_cent")):
            close(x.net(bps), daily[name], f"Daily or sport results at {bps} bp")
    for r in read("subscriptions"):
        if int(r["possible"]) == 0:
            require(
                r["net"] == "" and not r["requests"],
                "No candidate cannot earn a return",
            )
        else:
            close(Decimal(r["stressed"]) - Decimal(r["fee"]), r["net"], "Paid window")
    return month


def amount(value):
    try:
        n = Decimal(value)
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError("Enter a number") from exc
    if not n.is_finite() or not 0 <= n <= BPS:
        raise argparse.ArgumentTypeError("Choose a finite amount from 0 to 10000")
    return n


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fee",
        type=amount,
        default=Decimal("30"),
        help="Hypothetical monthly bill in dollars",
    )
    parser.add_argument(
        "--bps",
        type=amount,
        default=Decimal("50"),
        help="Cost per payout dollar in basis points",
    )
    params = parser.parse_args()
    month = selected(params.fee)
    print(
        f"Fixed hindsight selection, {month.games} games and {2 * month.games} simulated tickets"
    )
    print(
        f"Payout ${month.payout:,.2f}   outlay ${month.outlay:,.2f}   fee ${month.fee:,.2f}"
    )
    print(f"Net at {params.bps} bp   ${month.net(params.bps):,.2f}")
    print(f"Break-even reserve   {month.break_even:.3f} bp")
