"""Reconstruct the consecutive-day comparison. Only the grading source varies."""

from __future__ import annotations

import csv
import re
import unicodedata
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable, NamedTuple

DEFAULT = Path(__file__).with_name("hits.csv")
STAMP = "%Y-%m-%dT%H:%MZ"
DAY = timedelta(days=1)


class Hit(NamedTuple):
    """One hitter-game. The fields are the columns in the matched extract."""

    local_date: date
    start_utc: datetime
    game_id: str
    box_id: str
    team: str
    opponent: str
    player_id: str
    player: str
    archive_hits: int
    archive_won: int
    box_hits: int

    @property
    def matchup(self):
        return self.player_id, self.team, self.opponent

    @property
    def order(self):
        return self.local_date, self.box_id, self.player_id


COLUMNS = Hit._fields
Pair = tuple[Hit, Hit]


class Score(NamedTuple):
    n: int
    repeat_archive: int
    yes_archive: int
    repeat_box: int
    yes_box: int


def pairs(rows: Iterable[Hit]) -> list[Pair]:
    """Match by player, club, opponent and local date, independently of archive IDs."""
    rows = list(rows)
    validate(rows)
    by_day = {(row.matchup, row.local_date): row for row in rows}
    found = []
    for today in sorted(rows, key=lambda row: row.order):
        yesterday = by_day.get((today.matchup, today.local_date - DAY))
        if yesterday is not None:
            found.append((yesterday, today))
    return found


def summarize(paired: Iterable[Pair]) -> Score:
    """Count correct predictions. Both graders see exactly the same forecasts."""
    n = repeat_archive = yes_archive = repeat_box = yes_box = 0
    for yesterday, today in paired:
        if yesterday.matchup != today.matchup or yesterday.local_date + DAY != today.local_date:
            raise ValueError(f"Invalid pair for {today.player_id} on {today.local_date}")
        repeat = yesterday.box_hits > 0
        archive = today.archive_won == 1
        box = today.box_hits > 0
        n += 1
        repeat_archive += repeat == archive
        yes_archive += archive
        repeat_box += repeat == box
        yes_box += box
    return Score(n, repeat_archive, yes_archive, repeat_box, yes_box)


def groups(paired: list[Pair]):
    same, different = [], []
    for first, second in paired:
        group = same if first.game_id == second.game_id else different
        group.append((first, second))
    return {"Same ID": same, "Different IDs": different, "All": paired}


def normalize(name: str) -> str:
    folded = unicodedata.normalize("NFKD", name.lower()).encode("ascii", "ignore")
    return re.sub("[^a-z0-9]", "", folded.decode())


def fields(h: Hit):
    return (h.local_date.isoformat(), h.start_utc.strftime(STAMP), *h[2:8],
            str(h.archive_hits), str(h.archive_won), str(h.box_hits))


def read(path: Path = DEFAULT) -> list[Hit]:
    """Read the UTF-8 extract in canonical date, box and player order."""
    rows = []
    with Path(path).open(encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle, strict=True)
        if tuple(next(reader, ())) != COLUMNS:
            raise ValueError(f"Expected header {','.join(COLUMNS)}")
        for values in reader:
            try:
                local = date.fromisoformat(values[0])
                start = datetime.strptime(values[1], STAMP).replace(tzinfo=timezone.utc)
                row = Hit(local, start, *values[2:8], *map(int, values[8:]))
                if fields(row) != tuple(values):
                    raise ValueError("Noncanonical field format")
                if rows and rows[-1].order > row.order:
                    raise ValueError("Rows are out of order")
            except (TypeError, ValueError, IndexError) as error:
                raise ValueError(f"{Path(path).name} line {reader.line_num}: {error}") from None
            rows.append(row)
    if not rows:
        raise ValueError("No matched rows")
    validate(rows)
    return rows


def validate(rows: Iterable[Hit]) -> None:
    """An archive ID may recur. At a particular start it must resolve to one box."""
    seen, names, fixtures, listings = set(), {}, {}, {}
    for row in rows:
        day, start = row.local_date, row.start_utc
        player_day = (row.player_id, day)
        if player_day in seen:
            raise ValueError(f"Duplicate player-day {player_day}")
        seen.add(player_day)
        if any(not isinstance(v, str) or not v or v != v.strip() for v in row[2:8]):
            raise ValueError(f"Missing or padded text for {player_day}")
        if any(type(v) is not int or v < 0 for v in row[8:]):
            raise ValueError(f"Invalid counts for {player_day}")
        if row.archive_won != (row.archive_hits > 0):
            raise ValueError(f"Inconsistent archive grade for {player_day}")
        if type(day) is not date or not isinstance(start, datetime) or (
            start.utcoffset() != timedelta(0) or start.second or start.microsecond
            or abs(start.date() - day) > DAY
        ):
            raise ValueError(f"Invalid UTC start for {player_day}")
        clubs = frozenset((row.team, row.opponent))
        box = row.box_id
        if (len(clubs) != 2 or box[:3] not in clubs or box[3:11] != day.strftime("%Y%m%d")
                or not re.fullmatch(r"[A-Z0-9]{3}[0-9]{9}", box)):
            raise ValueError(f"Invalid game or local date for {box}")
        name = normalize(row.player)
        if not name or names.setdefault((day, name), row.player_id) != row.player_id:
            raise ValueError(f"Ambiguous name {name!r} on {day}")
        fixture = row.game_id, start, clubs
        if fixtures.setdefault(box, fixture) != fixture:
            raise ValueError(f"Multiple fixtures for {box}")
        if listings.setdefault((row.game_id, start), box) != box:
            raise ValueError(f"Multiple games for {row.game_id} at {start}")
