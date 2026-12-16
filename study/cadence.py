"""Five-second reporting baseline for the 12 primary MLB alerts.

Each alert fixes one contract and two selected book and side streams. Earlier
five-second windows on the same streams show how often those prices received new
reports in ordinary pregame trading. Eligibility uses only records at or before
the start of a window. Outcomes use only records inside it. The comparison is
descriptive and paired by game. It has no significance test.

Run from the project root with ``python3 -m study.cadence``. No file is written and
no data are downloaded.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from itertools import groupby
from math import fsum, isfinite
from statistics import median

import replay
from study.engine import BOOKS, EPS, Board

WINDOW_MS = 5000  # each window covers (t, t + 5000], the primary horizon
GAP_MS = 60000  # the last window starts at least a minute before the alert
LOOKBACK_MS = 7200000  # the first window starts at most two hours before it
AGE_S = 60  # the primary age rule for both sides of a board

# Published counts the baseline relies on. A mismatch stops the command.
EXPECTED = {
    "messages": 810060,
    "games": 22,
    "alerts": 12,
    "controls": 2,
    "alert_prices": 2,
    "alert_good": 12,
    "alert_confirmed": 0,
}
ORIGINAL = ("matches.csv", "paths.csv", "next.csv")
FIELDS = ("first_new", "second_new", "both_new", "pair_good", "confirmed")
COMPARISONS = (
    ("Prices with a new report", ("first_new", "second_new")),
    ("Pairs with two new reports", ("both_new",)),
    ("Pairs still good", ("pair_good",)),
    ("Independently confirmed pairs", ("confirmed",)),
)


@dataclass
class Window:
    """One five-second window on a pair of frozen selections."""

    anchor: int
    first_cost: float
    second_cost: float
    first_fresh: bool  # the first selection reported exactly at the anchor
    second_fresh: bool
    first_new: bool = False
    second_new: bool = False
    first_good: bool = False
    second_good: bool = False
    closed: bool = False

    @property
    def pattern(self) -> tuple[bool, bool]:
        return self.first_fresh, self.second_fresh

    @property
    def both_new(self) -> bool:
        return self.first_new and self.second_new

    @property
    def pair_good(self) -> bool:
        return self.first_good and self.second_good

    @property
    def confirmed(self) -> bool:
        return self.both_new and self.pair_good


def scan(events, first, second, lo, hi, *, pattern=None, length=WINDOW_MS, age=AGE_S):
    """Return windows (t, t + length] at eligible clocks t from lo through hi.

    A clock is any recorded time on the contract. It is eligible when both selected
    books have boards that pass the age and consistency checks at t. With a pattern,
    the selected sides must also have reported exactly at t in the same combination.
    After a window opens, the next one starts at the first eligible clock at or after
    its end, so no record falls in two windows.

    A new report is a usable record on a selected side inside the window. A price is
    still good when, at t + length, it costs no more than at t and its board passes
    the same checks. Records after a window's end never affect that window.
    """
    if first // 2 == second // 2:
        raise ValueError("The two selections must come from different books")
    board = Board()
    windows, active = [], []
    allowed = lo

    def close(window, at):
        valid = board.books(at, age)
        window.first_good = (
            first // 2 in valid and board.cost[first] <= window.first_cost + EPS
        )
        window.second_good = (
            second // 2 in valid and board.cost[second] <= window.second_cost + EPS
        )
        window.closed = True

    for ms, batch in groupby(events, key=lambda e: e.ms):
        while active and active[0].anchor + length < ms:
            window = active.pop(0)
            close(window, window.anchor + length)
        if ms > hi and not active:
            break
        board.apply(ms, batch)
        for window in active:
            if board.stamp[first] == ms and isfinite(board.cost[first]):
                window.first_new = True
            if board.stamp[second] == ms and isfinite(board.cost[second]):
                window.second_new = True
        while active and active[0].anchor + length == ms:
            close(active.pop(0), ms)
        if lo <= ms <= hi and ms >= allowed:
            valid = board.books(ms, age)
            fresh = (board.stamp[first] == ms, board.stamp[second] == ms)
            if first // 2 not in valid or second // 2 not in valid:
                continue
            if pattern is not None and fresh != tuple(pattern):
                continue
            window = Window(ms, board.cost[first], board.cost[second], *fresh)
            windows.append(window)
            active.append(window)
            allowed = ms + length
    for window in active:
        close(window, window.anchor + length)
    return windows


def alert_window(entry, events) -> Window:
    """Measure the alert itself with exactly the rule used for earlier windows."""
    found = scan(events, entry.first, entry.second, entry.ms, entry.ms)
    if len(found) != 1:
        raise ValueError(f"Alert {entry.contract.game} is not an eligible clock")
    (window,) = found
    if (
        abs(window.first_cost - entry.p) > EPS
        or abs(window.second_cost - entry.q) > EPS
    ):
        raise ValueError(f"Alert {entry.contract.game} prices differ from the entry")
    return window


def windows_before(events, first, second, alert_ms, *, pattern=None) -> list[Window]:
    """Earlier windows that start between two hours and one minute before the alert."""
    return scan(
        events,
        first,
        second,
        alert_ms - LOOKBACK_MS,
        alert_ms - GAP_MS,
        pattern=pattern,
    )


def game_row(game, alert_ms, alert, windows) -> dict:
    n = len(windows)
    row = {
        "game": game,
        "windows": n,
        "earliest_s": (alert_ms - windows[0].anchor) / 1000 if n else None,
    }
    for field in FIELDS:
        count = sum(getattr(w, field) for w in windows)
        row[field + "_count"] = count
        row[field] = count / n if n else None
        row["alert_" + field] = int(getattr(alert, field))
    return row


def compare(rows) -> dict:
    """Paired totals by game. Games without a window stay visible and are left out."""
    used = [r for r in rows if r["windows"]]
    missing = [r["game"] for r in rows if not r["windows"]]
    total = sum(r["windows"] for r in used)
    outcomes = []
    for label, fields in COMPARISONS:
        k = len(fields)
        per_game = [fsum(r[f] for f in fields) / k for r in used]
        observed = sum(r["alert_" + f] for r in used for f in fields)
        expected = fsum(r[f] for r in used for f in fields)
        outcomes.append(
            {
                "outcome": label,
                "units": k * len(used),
                "observed": observed,
                "expected": expected,
                "difference": observed - expected,
                "mean": fsum(per_game) / len(per_game) if per_game else None,
                "median": median(per_game) if per_game else None,
                "low": min(per_game, default=None),
                "high": max(per_game, default=None),
                "pooled": (
                    sum(r[f + "_count"] for r in used for f in fields) / (k * total)
                    if total
                    else None
                ),
            }
        )
    return {
        "games": len(rows),
        "used": len(used),
        "missing": missing,
        "windows": total,
        "outcomes": outcomes,
    }


def analyse(entries, tapes):
    """Alert outcomes and both baselines for every primary entry, in entry order."""
    alerts, windows, rows = {}, {}, {"broad": [], "pattern": []}
    for entry in entries:
        game, events = entry.contract.game, tapes[entry.contract]
        alert = alert_window(entry, events)
        alerts[game] = alert
        for name, pattern in (("broad", None), ("pattern", alert.pattern)):
            found = windows_before(
                events, entry.first, entry.second, entry.ms, pattern=pattern
            )
            windows[name, game] = found
            rows[name].append(game_row(game, entry.ms, alert, found))
    return alerts, windows, rows


def verify(entries, tables, observed, alerts) -> dict:
    """Tie the alert outcomes to the original tables and the published counts."""
    replay.check({name: tables[name] for name in ORIGINAL})
    paths = {r["game"]: r for r in tables["paths.csv"] if r["delay_ms"] == WINDOW_MS}
    matches = {r["game"]: r for r in tables["matches.csv"]}
    for game, alert in alerts.items():
        path = paths[game]
        if (alert.pair_good, alert.confirmed) != (path["current"], path["refreshed"]):
            raise ValueError(f"Five-second state for {game} differs from paths.csv")
        if alert.first_new + alert.second_new != matches[game]["alert_new"]:
            raise ValueError(f"New reports for {game} differ from matches.csv")
    counts = {
        "messages": sum(observed.values()),
        "games": len(observed),
        "alerts": len(entries),
        "controls": sum(r["control_ms"] is not None for r in matches.values()),
        "alert_prices": sum(a.first_new + a.second_new for a in alerts.values()),
        "alert_good": sum(a.pair_good for a in alerts.values()),
        "alert_confirmed": sum(a.confirmed for a in alerts.values()),
    }
    if counts != EXPECTED:
        raise ValueError(f"Counts differ from the published study: {counts}")
    return counts


def _rate(x):
    return "n/a" if x is None else f"{x:.4f}"


def _signed(x):
    return "n/a" if x is None else f"{x:+.3f}"


def summary_lines(title, result) -> list[str]:
    missing = ", ".join(result["missing"]) or "none"
    lines = [
        f"### {title}",
        "",
        (
            f"Games with a baseline: {result['used']} of {result['games']}. "
            f"Windows: {result['windows']:,}. Games without an eligible window: {missing}."
        ),
        "",
        (
            "| Outcome | Alerts observed | Baseline expected | Observed minus expected "
            "| Rate per unit, game mean | Game median | Game range | Pooled windows |"
        ),
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for o in result["outcomes"]:
        span = "n/a" if o["low"] is None else f"{o['low']:.4f} to {o['high']:.4f}"
        lines.append(
            f"| {o['outcome']} | {o['observed']} of {o['units']} | {o['expected']:.3f} "
            f"| {o['difference']:+.3f} | {_rate(o['mean'])} | {_rate(o['median'])} "
            f"| {span} | {_rate(o['pooled'])} |"
        )
    return lines


def game_lines(rows) -> list[str]:
    lines = [
        (
            "| Game | Windows | Earliest s before alert | First new | Second new | Both new "
            "| Still good | Confirmed | Alert new | Alert good | Alert confirmed "
            "| New minus expected | Confirmed minus expected |"
        ),
        "| --- |" + " ---: |" * 12,
    ]
    for r in rows:
        n = r["windows"]
        earliest = "n/a" if r["earliest_s"] is None else f"{r['earliest_s']:.1f}"
        new = r["alert_first_new"] + r["alert_second_new"]
        new_diff = new - r["first_new"] - r["second_new"] if n else None
        confirmed_diff = r["alert_confirmed"] - r["confirmed"] if n else None
        lines.append(
            f"| {r['game']} | {n} | {earliest} | {_rate(r['first_new'])} "
            f"| {_rate(r['second_new'])} | {_rate(r['both_new'])} | {_rate(r['pair_good'])} "
            f"| {_rate(r['confirmed'])} | {new} | {r['alert_pair_good']} "
            f"| {r['alert_confirmed']} | {_signed(new_diff)} | {_signed(confirmed_diff)} |"
        )
    return lines


def window_lines(entry, windows) -> list[str]:
    lines = [
        (
            f"Game {entry.contract.game}. First {BOOKS[entry.first // 2]} side {entry.first % 2}, "
            f"second {BOOKS[entry.second // 2]} side {entry.second % 2}."
        ),
        "",
        (
            "| Start s before alert | Reported at start | First new | Second new "
            "| Still good | Confirmed |"
        ),
        "| ---: | --- | --- | --- | --- | --- |",
    ]
    for w in windows:
        fresh = "/".join("yes" if x else "no" for x in w.pattern)
        lines.append(
            f"| {(entry.ms - w.anchor) / 1000:.3f} | {fresh} | {w.first_new} | {w.second_new} "
            f"| {w.pair_good} | {w.confirmed} |"
        )
    return lines


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--game",
        type=str.lower,
        help="Also list every broad baseline window for one game ID",
    )
    args = parser.parse_args(argv)

    _, entries, tables, observed, tapes = replay.compute()
    if args.game and args.game not in {e.contract.game for e in entries}:
        parser.error(
            "Choose a primary game from " + ", ".join(e.contract.game for e in entries)
        )
    alerts, windows, rows = analyse(entries, tapes)
    counts = verify(entries, tables, observed, alerts)

    out = [
        (
            f"Verified {counts['messages']:,} messages in {counts['games']} games, "
            f"{counts['alerts']} primary alerts and {counts['controls']} strict matched controls."
        ),
        (
            f"At the alerts after five seconds, {counts['alert_prices']} of {2 * counts['alerts']} "
            f"prices had a new report, {counts['alert_good']} of {counts['alerts']} pairs were still "
            f"good and {counts['alert_confirmed']} were independently confirmed."
        ),
        (
            f"Windows last {WINDOW_MS:,} ms and start {GAP_MS // 1000} s to "
            f"{LOOKBACK_MS // 3600000} h before each alert. Expected counts add each game's own rates."
        ),
        "",
    ]
    titles = {
        "broad": "Every eligible earlier clock",
        "pattern": "Earlier clocks with the alert's reporting pattern",
    }
    for name, title in titles.items():
        out += summary_lines(title, compare(rows[name])) + [""]
        out += game_lines(rows[name]) + [""]
    if args.game:
        entry = next(e for e in entries if e.contract.game == args.game)
        out += window_lines(entry, windows["broad", args.game]) + [""]
    out.append("Descriptive only. Windows within a game are not independent draws.")
    print("\n".join(out))


if __name__ == "__main__":
    main()
