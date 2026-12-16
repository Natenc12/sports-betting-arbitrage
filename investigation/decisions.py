"""One readable row per signal in the repeat NBA test, built from investigation/orders.

The rows come from nba.replay, which checks every signal before anything is rendered. It
confirms the timing of each order, that every recorded quote was seen and every recorded order
was sent, the fill outcome at arrival and the exact charges and net in results.csv.
"""

from __future__ import annotations

import sys
from pathlib import Path

from . import nba

HEADER = "| Signal | Game | Axis × shares | Path | Cover | Net ($) |\n| --- | --- | --- | --- | --- | ---: |"


def _miss(attempt):
    """Why an order did not fill at the venue."""
    if attempt.book != "valid":
        return f"quality ({attempt.book.replace('_', ' ')})"
    return " + ".join("size" if f == "depth" else f for f in attempt.failures)


def _net(value):
    text = format(value.normalize(), "f") if value else "0"
    return text.replace("-", "−") if value < 0 else ("+" + text if value else text)


def _row(s):
    if not s.opened:
        path, final = f"Opening missed: {_miss(s.attempts[0])}", "—"
    else:
        # Every look uses one of the eight tries. A look with no order had no eligible offer.
        tried = {a.slot: a for a in s.attempts}
        last = s.slot - 1 if s.covered else len(s.looks)
        steps = ", ".join(
            _miss(tried[k]) if k in tried else "no offer" for k in range(1, last + 1)
        )
        if s.covered:
            path = f"Retry after {steps}" if steps else "First try"
            kind = "substitute" if s.alternate else "original"
            final = f"Try {s.slot}, {kind} at {s.cover.limit}"
        else:
            path, final = f"Uncovered after {steps}", "Uncovered"
    _, away, home = s.game.split("-")[:3]
    return (
        f"| {s.key} | {s.day} {away.upper()} @ {home.upper()} | {s.axis} × {s.quantity} "
        f"| {path} | {final} | {_net(s.net.quantize(nba.PLACES))} |"
    )


def table(root: Path) -> str:
    signals = nba.replay(Path(root) / "investigation" / "orders")
    return "\n".join([HEADER] + [_row(s) for s in signals])


if __name__ == "__main__":
    print(
        table(
            Path(sys.argv[1])
            if len(sys.argv) > 1
            else Path(__file__).resolve().parents[1]
        )
    )
