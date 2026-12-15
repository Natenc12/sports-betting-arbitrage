"""Replay the 22 included MLB game histories, with no external dependencies."""

from __future__ import annotations

import argparse
import csv
import gzip
import itertools
from collections import Counter
from pathlib import Path

from study.archive import Fixture, csv_out, entry_row, sample_ids
from study.diagnostics import (
    aggregate,
    at_alert,
    influence,
    intervals,
    match,
    next_messages,
)
from study.engine import (
    BOOKS,
    MARKETS,
    PRIMARY,
    Contract,
    Event,
    discover,
    keep_first,
    trace,
)

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "evidence"


def read(name, folder=DATA):
    with (folder / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def sample(games, folder=DATA):
    with gzip.open(folder / "events.csv.gz", "rt", encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        header = next(reader)
        if header != ["game", "market", "line", "ms", "book", "side", "odds", "size"]:
            raise ValueError("Unrecognized event schema")
        seen = set()
        for (game, market, line), group in itertools.groupby(reader, lambda row: tuple(row[:3])):
            line2 = 2 * float(line)
            if not line2.is_integer() or (market != "ml" and int(line2) % 2 == 0):
                raise ValueError("Expected a 0 winner line or a half run")
            key = Contract(game, games[game].start_ms, MARKETS.index(market), int(line2))
            if key in seen or not games[game].stable or (market == "ml" and line2):
                raise ValueError(f"Unexpected contract {key}")
            seen.add(key)
            events = []
            for _, _, _, t, book, side, odds, size in group:
                ms = int(t)
                if side not in ("0", "1") or ms >= key.start or (events and ms < events[-1].ms):
                    raise ValueError("Invalid side or out-of-order pregame data")
                events.append(
                    Event(
                        ms,
                        2 * BOOKS.index(book) + int(side),
                        float(odds or 0),
                        float(size) if size else None,
                    )
                )
            yield key, events


def compute(folder=DATA):
    fixtures, counts = {}, {}
    for r in read("games.csv", folder):
        game = r["game"]
        fixtures[game] = Fixture(
            game,
            int(r["start_ms"]),
            int(r["latest_ms"]),
            r["home"],
            r["away"],
            int(r["raw_rows"]),
            r["date"],
        )
        if r["screened_rows"] and int(r["screened_rows"]):
            counts[game] = int(r["screened_rows"])
    expected = [
        r
        for r in read("entries.csv", folder)
        if (r["age_s"], r["backup"], r["omit"]) == ("60", "1", "")
    ]
    ids = sample_ids(fixtures, counts, {r["game"] for r in expected})
    selected, tapes = {}, {}
    observed = Counter()
    for contract, events in sample(fixtures, folder):
        observed[contract.game] += len(events)
        found = discover(contract, events)
        if found:
            keep_first(selected, found)
            tapes[contract] = events
    if dict(observed) != {key: counts[key] for key in ids}:
        raise ValueError("Incomplete game histories")
    entries = [selected[k] for k in sorted(selected)]
    actual = [dict((k, str(v)) for k, v in entry_row(PRIMARY, e).items()) for e in entries]
    if actual != expected:
        raise ValueError("Simulated entries differ from the full archive scan")

    rows, matches, following, intervals_by_game = [], [], [], []
    snapshots = []
    for entry in entries:
        events = tapes[entry.contract]
        rows.extend(trace(entry, events))
        matches.append(match(entry, events))
        following.extend(next_messages(entry, events))
        intervals_by_game.extend(intervals(entry, events))
        snapshots.extend(at_alert(entry, events))
    tables = {
        "paths.csv": rows,
        "at_alert.csv": snapshots,
        "checkpoints.csv": aggregate(rows),
        "matches.csv": matches,
        "next.csv": following,
        "intervals.csv": intervals_by_game,
        "influence.csv": [influence(entries, rows)],
    }
    return fixtures, entries, tables, observed, tapes


def formatted(rows):
    def cell(x):
        if x is None:
            return ""
        if isinstance(x, float):
            return f"{x:.10f}"
        return str(x)

    return [{k: cell(v) for k, v in row.items()} for row in rows]


def check(tables, folder=DATA):
    for name, rows in tables.items():
        expected, calculated = read(name, folder), formatted(rows)
        if expected != calculated:
            first = next(
                i
                for i, pair in enumerate(itertools.zip_longest(expected, calculated), 1)
                if pair[0] != pair[1]
            )
            raise ValueError(f"Recalculation differs in {name}, data row {first}")


def show_case(entry, events, ms):
    r = trace(entry, events, delays=(ms,))[0]
    print(f"Game {entry.contract.game} at {entry.ms} UTC epoch ms, checkpoint +{ms} ms")
    print(
        f"Assumed first purchase at {BOOKS[entry.first // 2]} costs ${r['first_stake']:.2f} "
        f"for a ${entry.payout:.2f} payout."
    )
    print(
        f"Named second side {BOOKS[entry.second // 2]} at entry cost ${entry.q * entry.payout:.2f}."
    )
    print(f"Both limits held at checkpoint: {r['held']}. Uninterrupted: {r['uninterrupted']}.")
    print(
        f"Both boards current at limits: {r['current']}. Both sides reported again there: {r['refreshed']}."
    )
    if r["cover"] is None:
        print(f"No qualifying second price. First stake exposed: ${r['exposed']:.2f}.")
    else:
        print(
            f"Best cover {r['cover']} costs ${r['second_stake']:.2f} with age {r['cover_age_ms']} ms."
        )
        print(f"Conditional margin after allowance: {r['net']:+.2f} USD. Acceptance is unknown.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out", type=Path, help="Write tables to a new folder instead of comparing them"
    )
    parser.add_argument(
        "--game", type=str.lower, help="Inspect one alert by game ID, e.g. m~6476d5be"
    )
    parser.add_argument("--ms", type=int, help="Delay from alert in milliseconds, 0 to 300000")
    args = parser.parse_args()
    if args.ms is not None and (not args.game or not 0 <= args.ms <= 300000):
        parser.error("Supply --game and choose --ms from 0 through 300000")
    if args.out and args.out.exists():
        parser.error("Use a new output directory")

    _, entries, tables, observed, tapes = compute()
    if args.out:
        args.out.mkdir(parents=True)
        for name, rows in tables.items():
            csv_out(args.out / name, formatted(rows))
    else:
        check(tables)
    print(
        f"Replayed {sum(observed.values()):,} messages in {len(observed)} selected games. "
        f"Found {len(entries)} first alerts."
    )
    if args.game:
        cases = {e.contract.game: e for e in entries}
        if args.game not in cases:
            parser.error("Choose a primary game from " + ", ".join(sorted(cases)))
        e = cases[args.game]
        show_case(e, tapes[e.contract], 5000 if args.ms is None else args.ms)
        return
    print("     ms   held   intact  current  both sent  refreshed  covers  margin*  exposed")
    for r in tables["checkpoints.csv"]:
        margin = f"{r['priced']:+.2f}" if r["priced"] is not None else "n/a"
        both = sum(
            p["first_age_ms"] < p["delay_ms"] and p["second_age_ms"] < p["delay_ms"]
            for p in tables["paths.csv"]
            if p["delay_ms"] == r["delay_ms"]
        )
        print(
            f"{r['delay_ms']:7} {r['held']:6} {r['uninterrupted']:8} {r['current']:8}"
            f" {both:10} {r['refreshed']:10} {r['known']:7} {margin:>8} {r['exposed']:8.2f}"
        )
    print("Current = both original limits hold on valid boards within the age limit.")
    print("Both sent = any later record on each side. Refreshed = both sent and current.")
    print("* USD on priced covers only, assuming both purchases and a half-cent reserve.")
    print("Missing covers leave first stakes exposed. No purchase or acceptance is observed.")
    if not args.out:
        print(f"Matched all primary entries and {len(tables)} replay tables.")


if __name__ == "__main__":
    main()
