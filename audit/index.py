"""Evidence table for repeated MLB game IDs and the raw start-time guardrail.

``games_csv`` builds ``audit/games.csv`` with one row for each pair of games
that share an archive game ID on consecutive local dates. ``starts_csv`` writes
the ``audit/starts.sql`` extract as ``audit/starts.csv``. ``guardrail`` joins
that extract to ``audit/hits.csv``. A game ID is flagged for review when its
latest listed start is more than six hours after its earliest. The threshold is
an exploratory screen. It repairs nothing and does not identify a cause.

Run ``python3 -m audit.index`` to check games.csv and print the guardrail counts.
Add ``--write`` to regenerate games.csv. Python 3.9+ standard library, offline.

The information used here was obtained free of charge from and is copyrighted by
Retrosheet. Interested parties may contact Retrosheet at "www.retrosheet.org".
SmartStake (2026) MLB player props, CC BY 4.0.
"""

from __future__ import annotations

import argparse
import csv
import io
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterable, NamedTuple

from .score import DEFAULT, Hit, Pair, pairs, read

GAMES = Path(__file__).with_name("games.csv")
STARTS = Path(__file__).with_name("starts.csv")
WINDOW = timedelta(hours=6)
STAMP = "%Y-%m-%dT%H:%M:%SZ"
GAME_COLUMNS = ("game_id", "first_game", "second_game", "teams", "players",
                "different_hits", "different_hit_status")
START_COLUMNS = ("game_id", "earliest_utc", "latest_utc", "starts", "review")


class Start(NamedTuple):
    """One archive game ID with its earliest and latest listed UTC start."""

    game_id: str
    earliest_utc: datetime
    latest_utc: datetime
    starts: int
    review: bool


class Guardrail(NamedTuple):
    ids: int
    several_starts: int
    flagged_ids: int
    hitter_games: int
    flagged_hitter_games: int
    disagreements: int
    flagged_disagreements: int
    game_pairs: int
    flagged_game_pairs: int
    unflagged_game_pairs: tuple


def _csv(header: Iterable[str], rows: Iterable[Iterable[object]]) -> bytes:
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return out.getvalue().encode("utf-8")


def _same_id(paired: Iterable[Pair]) -> dict[tuple[str, str], list[Pair]]:
    groups = defaultdict(list)
    for first, second in paired:
        if first.game_id == second.game_id:
            groups[first.box_id, second.box_id].append((first, second))
    return groups


def games_csv(paired: Iterable[Pair]) -> bytes:
    """One line per same-ID pair of games, ordered by first date, first box, second box."""
    rows = []
    for (first_box, second_box), group in _same_id(paired).items():
        ids = {first.game_id for first, _ in group}
        clubs = {club for first, _ in group for club in (first.team, first.opponent)}
        if len(ids) != 1 or len(clubs) != 2:
            raise ValueError(f"{first_box} and {second_box} do not form one game pair")
        key = (group[0][0].local_date, first_box, second_box)
        rows.append((key, (ids.pop(), first_box, second_box, "-".join(sorted(clubs)),
                           len(set(group)),
                           sum(a.box_hits != b.box_hits for a, b in group),
                           sum((a.box_hits > 0) != (b.box_hits > 0) for a, b in group))))
    return _csv(GAME_COLUMNS, [row for _, row in sorted(rows, key=lambda item: item[0])])


def _check(record: tuple) -> None:
    game_id, earliest, latest, starts, review = record
    if not isinstance(game_id, str) or not game_id or game_id != game_id.strip():
        raise ValueError(f"bad game ID {game_id!r}")
    for moment in (earliest, latest):
        if not isinstance(moment, datetime) or moment.tzinfo is not None or moment.microsecond:
            raise ValueError(f"{game_id} needs naive UTC datetimes in whole seconds")
    if type(starts) is not int or starts < 1 or latest < earliest or (starts == 1) != (latest == earliest):
        raise ValueError(f"{game_id} start count {starts!r} contradicts its time range")
    if type(review) is not bool or review != (latest - earliest > WINDOW):
        raise ValueError(f"{game_id} review flag {review!r} contradicts the six-hour rule")


def starts_csv(records: Iterable[tuple]) -> bytes:
    """Serialize starts.sql output rows in the starts.csv format, sorted by game_id."""
    records = sorted(records, key=lambda record: record[0])
    for before, after in zip(records, records[1:]):
        if before[0] == after[0]:
            raise ValueError(f"duplicate game ID {after[0]}")
    for record in records:
        _check(record)
    return _csv(START_COLUMNS, [(game_id, f"{first:{STAMP}}", f"{last:{STAMP}}", starts, int(review))
                                for game_id, first, last, starts, review in records])


def read_starts(path: str | Path = STARTS) -> list[Start]:
    """Parse starts.csv, recheck every review flag and require the canonical bytes."""
    data = Path(path).read_bytes()
    reader = csv.reader(data.decode("utf-8").splitlines())
    if tuple(next(reader, ())) != START_COLUMNS:
        raise ValueError(f"starts.csv header must be {','.join(START_COLUMNS)}")
    records = []
    for fields in reader:
        try:
            game_id, earliest, latest, starts, review = fields
            if review not in ("0", "1"):
                raise ValueError("review must be 0 or 1")
            records.append(Start(game_id, datetime.strptime(earliest, STAMP),
                                 datetime.strptime(latest, STAMP), int(starts), review == "1"))
        except ValueError as error:
            raise ValueError(f"starts.csv line {reader.line_num} {error}") from None
    if starts_csv(records) != data:
        raise ValueError("starts.csv is not in the canonical sorted LF format")
    return records


def guardrail(starts: Iterable[Start], rows: Iterable[Hit], paired: Iterable[Pair]) -> Guardrail:
    """Join review flags to matched hitter-games and to same-ID game pairs."""
    starts, rows, groups = list(starts), list(rows), _same_id(paired)
    flags = {start.game_id: start.review for start in starts}
    needed = {row.game_id for row in rows} | {g[0][0].game_id for g in groups.values()}
    missing = sorted(needed - flags.keys())
    if missing:
        raise ValueError(f"starts.csv lacks {len(missing)} archive game IDs such as {missing[0]}")
    disagree = [row for row in rows if (row.box_hits > 0) != (row.archive_won == 1)]
    unflagged = tuple(sorted(key for key, g in groups.items() if not flags[g[0][0].game_id]))
    return Guardrail(len(starts), sum(start.starts > 1 for start in starts), sum(flags.values()),
                     len(rows), sum(flags[row.game_id] for row in rows),
                     len(disagree), sum(flags[row.game_id] for row in disagree),
                     len(groups), len(groups) - len(unflagged), unflagged)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check audit/games.csv and summarize the start-time guardrail.")
    parser.add_argument("--write", action="store_true", help="regenerate audit/games.csv from audit/hits.csv")
    args = parser.parse_args(argv)
    try:
        rows = read(DEFAULT)
        paired = pairs(rows)
        table, status = games_csv(paired), 0
        if args.write:
            GAMES.write_bytes(table)
            print("Wrote audit/games.csv from audit/hits.csv.")
        elif GAMES.is_file() and GAMES.read_bytes() == table:
            print("audit/games.csv matches audit/hits.csv.")
        else:
            print("audit/games.csv is missing or stale. Run python3 -m audit.index --write.")
            status = 1
        g = guardrail(read_starts(), rows, paired)
    except ValueError as error:
        print(f"Input error. {error}", file=sys.stderr)
        return 2
    print("Start-time guardrail flags a game ID whose listed starts span more than 6 hours.")
    print(f"  archive game IDs {g.ids}, with several listed starts {g.several_starts}, flagged {g.flagged_ids}")
    print(f"  matched hitter-games flagged {g.flagged_hitter_games} of {g.hitter_games}")
    print(f"  hit/no-hit disagreements flagged {g.flagged_disagreements} of {g.disagreements},"
          f" missed {g.disagreements - g.flagged_disagreements}")
    for label, misses, total in (
        ("Flagged", g.flagged_disagreements, g.flagged_hitter_games),
        ("Unflagged", g.disagreements - g.flagged_disagreements, g.hitter_games - g.flagged_hitter_games),
    ):
        rate = f"{misses / total:.1%}" if total else "no cases"
        print(f"  {label} disagreement rate {misses:,} of {total:,} ({rate})")
    print(f"  same-ID game pairs flagged {g.flagged_game_pairs} of {g.game_pairs}")
    for first_box, second_box in g.unflagged_game_pairs:
        print(f"  not flagged {first_box} and {second_box}")
    return status


if __name__ == "__main__":
    sys.exit(main())
