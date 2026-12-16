"""Verify the matched hitters and scheduled starts against the two source archives.

Run python3 -m audit.rebuild DIRECTORY with DuckDB and timezone data.
All source paths are local. File layout and attribution are in methods.md.

The information used here was obtained free of charge from and is copyrighted by
Retrosheet. Interested parties may contact Retrosheet at "www.retrosheet.org".
SmartStake (2026), MLB Player Props, CC BY 4.0, revision
7cedfd3fe29f2de4f675039410a48160739323fc. The output filters, matches and
aggregates the two sources.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import sys
import zipfile
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import NamedTuple
from zoneinfo import ZoneInfo

from .index import GAMES, STARTS, games_csv, starts_csv
from .score import COLUMNS, Hit, fields, groups, normalize, pairs, summarize

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "inputs.sha256"
SHIPPED = HERE / "hits.csv"

PRIMARY = 1
SENSITIVITIES = (5, 15)
PARTITIONS = 18
FIRST_DAY, LAST_DAY = "20260324", "20260624"

CREDIT = (
    "The information used here was obtained free of charge from and is copyrighted by\n"
    'Retrosheet. Interested parties may contact Retrosheet at "www.retrosheet.org".\n'
    "SmartStake (2026) MLB player props, CC BY 4.0, "
    "revision 7cedfd3fe29f2de4f675039410a48160739323fc."
)

# Retrosheet park codes grouped by IANA zone.
PARKS = {
    "New_York": "ATL03 BAL12 BOS07 CIN09 CLE08 DET05 MIA02 NYC20 NYC21 PHI13 PIT08 STP01 TOR02 WAS11",
    "Chicago": "ARL03 CHI11 CHI12 HOU03 KAN06 MIL06 MIN04 STL10",
    "Los_Angeles": "ANA01 LAS02 LOS03 SAC01 SAN02 SEA03 SFO03",
    "Denver": "DEN02",
    "Phoenix": "PHO01",
    "Mexico_City": "MEX02",
}

# Graded over 0.5 hit quotes at exactly `minutes` before listed start, one row per
# archive game, player and start across books. Grade aggregates skip rows that
# lack a result or win flag. A group with no graded row returns NULL grades, which
# lets the rebuild count the groups the study left out.
QUERY = """
    SELECT game_id, player, start_time,
           min(result) FILTER (WHERE result IS NOT NULL AND won IS NOT NULL),
           max(result) FILTER (WHERE result IS NOT NULL AND won IS NOT NULL),
           min(won) FILTER (WHERE result IS NOT NULL AND won IS NOT NULL),
           max(won) FILTER (WHERE result IS NOT NULL AND won IS NOT NULL)
    FROM props
    WHERE ts = start_time - ? * INTERVAL '1 minute'
      AND market = 'player hits' AND line = 0.5 AND side = 'over'
    GROUP BY game_id, player, start_time
    ORDER BY game_id, player, start_time
"""


class Group(NamedTuple):
    """Consecutive-day pair counts and scores for one comparison group."""
    pairs: int
    players: int
    game_pairs: int
    second_dates: int
    same_utc: int
    repeat_archive: int
    yes_archive: int
    repeat_box: int
    yes_box: int


# Counts the study reported for each timing. Byte comparison covers the primary
# table as well, and these figures make any drift readable.
EXPECTED = {
    1: (10407, 465,
        Group(441, 204, 55, 24, 441, 333, 287, 243, 283),
        Group(2865, 388, 327, 53, 0, 1542, 1728, 1544, 1734)),
    5: (10668, 476,
        Group(465, 213, 59, 26, 465, 354, 298, 257, 297),
        Group(3107, 402, 375, 54, 0, 1658, 1876, 1662, 1878)),
    15: (10948, 473,
         Group(498, 218, 64, 26, 498, 378, 318, 271, 321),
         Group(3179, 395, 391, 53, 0, 1700, 1907, 1708, 1913)),
}


class RebuildError(Exception):
    """Inputs or rebuilt rows break a rule of the study."""


class Box(NamedTuple):
    """One Retrosheet starting hitter in one eligible game."""
    gid: str
    pid: str
    team: str
    clubs: tuple
    day: date
    start: datetime
    hits: int


class Run(NamedTuple):
    """Rebuilt rows for one timing plus the counts behind them."""
    minutes: int
    hits: list
    quote_groups: int
    ungraded: int
    ungraded_matches: int


def verify(directory):
    """Return the Retrosheet zip and Parquet paths once every pinned digest matches."""
    directory = Path(directory)
    if not directory.is_dir():
        raise RebuildError("The input directory does not exist.")
    found = []
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        expected, name = line.split()
        path = directory / name
        if not path.is_file() and name.startswith("mon="):
            path = directory / ("mlb-player-props-" + name[4:].replace("/", "-"))
        if not path.is_file():
            raise RebuildError(f"Input {name} is missing from the directory.")
        with path.open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != expected:
            raise RebuildError(f"Input {name} differs from the pinned version.")
        found.append(path)
    if not found or found[0].name != "retrosheet2026.zip" or len(found) != PARTITIONS + 1:
        raise RebuildError("The manifest should list retrosheet2026.zip first and then "
                           f"{PARTITIONS} Parquet partitions.")
    return found[0], found[1:]


def box_starts(zip_path, *, adjacent=None):
    """Index eligible Retrosheet starters by normalized name and naive UTC start.

    Selection rules
    - Regular-season games with local dates from 2026-03-24 through 2026-06-24.
    - Local start times become UTC through the park's IANA zone.
    - A club pair must have exactly one game that local date, which drops doubleheaders.
    - Game number 0 only. Suspended games drop out.
    - The player ID must carry one normalized name and that name one player ID.
    - Only value rows count, and the player must appear once that local date.
    - The row must be the first batter in its lineup slot with a plate appearance.
    Hit counts ride along for output and play no part in eligibility.
    If requested, also index unique batting rows before the starter and plate
    appearance filters. This is used only for the adjacent-date comparison.
    """
    zones = {}
    for zone, parks in PARKS.items():
        tz = ZoneInfo("America/" + zone)
        for park in parks.split():
            zones[park] = tz

    with zipfile.ZipFile(zip_path) as archive:
        def rows(table):
            with archive.open(f"2026{table}.csv") as raw:
                yield from csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig"))

        names_of, ids_of = defaultdict(set), defaultdict(set)
        for row in rows("allplayers"):
            name = normalize(row["first"] + " " + row["last"])
            ids_of[name].add(row["id"])
            names_of[row["id"]].add(name)

        games, per_day = {}, defaultdict(set)
        for row in rows("gameinfo"):
            if row["gametype"] != "regular" or not FIRST_DAY <= row["date"] <= LAST_DAY:
                continue
            gid, site = row["gid"], row["site"]
            if site not in zones:
                raise RebuildError(f"Park {site} in game {gid} has no time zone in PARKS.")
            try:
                local = datetime.strptime(row["date"] + row["starttime"], "%Y%m%d%I:%M%p")
            except ValueError:
                raise RebuildError(f"Game {gid} has an unreadable start time "
                                   f"{row['starttime']!r}.") from None
            start = local.replace(tzinfo=zones[site]).astimezone(timezone.utc)
            clubs = tuple(sorted((row["hometeam"], row["visteam"])))
            per_day[local.date(), clubs].add(gid)
            if row["number"] == "0" and not row["suspend"]:
                games[gid] = (local.date(), clubs, start)

        played = defaultdict(list)
        for row in rows("batting"):
            gid, pid = row["gid"], row["id"]
            if gid not in games or len(names_of.get(pid, ())) != 1:
                continue
            (name,) = names_of[pid]
            day, clubs, start = games[gid]
            if len(ids_of[name]) == 1 and len(per_day[day, clubs]) == 1 \
                    and row["stattype"] == "value":
                played[name, day].append((gid, pid, row["team"], clubs, day, start,
                                          row["b_seq"], row["b_pa"], row["b_h"]))

    lookup = {}
    for (name, _), appearances in played.items():
        if len(appearances) != 1:
            continue
        gid, pid, team, clubs, day, start, seq, pa, hits = appearances[0]
        if adjacent is not None:
            adjacent[pid, day] = int(hits), int(pa or "0")
        if seq != "1" or int(pa or "0") < 1:
            continue
        key = (name, start.replace(tzinfo=None))
        if key in lookup:
            raise RebuildError(f"Two Retrosheet starters share the name and start of {pid}.")
        lookup[key] = Box(gid, pid, team, clubs, day, start, int(hits))
    return lookup


def select(rows, lookup):
    """Match graded quote groups to Retrosheet starters and return sorted Hit rows.

    Each row is (game_id, player, start_time, min result, max result, min won,
    max won) for one archive game, player and start.
    - Every book must give the same hit count and win flag, and the win flag must
      equal a hit count of at least one. Any exception stops the run.
    - The normalized name and exact UTC start must match an indexed starter.
    - One archive game and start may match one Retrosheet game, and that game
      one archive game.
    - Each Retrosheet player-game may match one archive row.
    - Starters from both clubs must match within the archive game.
    Beyond requiring a grade to exist, selection reads identifiers, names and
    start times only. Hit counts and win flags enter a row after it is chosen.
    """
    teams, boxes_for, archives_for = defaultdict(set), defaultdict(set), defaultdict(set)
    found = defaultdict(list)
    for game, player, start, low, high, won, won_max in rows:
        if start.tzinfo is not None:
            raise RebuildError("Archive start_time carries a time zone. "
                               "The rebuild expects naive UTC timestamps.")
        if low != high or won != won_max or won != (low >= 1):
            raise RebuildError(f"Archive grades disagree for {player} in {game} "
                               f"at {start:%Y-%m-%d %H:%M} UTC.")
        box = lookup.get((normalize(player), start))
        if box is None:
            continue
        teams[game, box.gid].add(box.team)
        boxes_for[game, start].add(box.gid)
        archives_for[box.gid].add(game)
        found[box.gid, box.pid].append((game, player, start, low, won, box))

    chosen = {}
    for (gid, pid), options in found.items():
        if len(options) != 1 or len(archives_for[gid]) != 1:
            continue
        game, player, start, low, won, box = options[0]
        if len(teams[game, gid]) != 2 or len(boxes_for[game, start]) != 1:
            continue
        case = (pid, box.team, box.clubs, box.day)
        if case in chosen:
            raise RebuildError(f"Player {pid} has two candidate rows on {box.day}.")
        chosen[case] = _hit(game, player, low, won, box)
    return sorted(chosen.values(), key=lambda row: row.order)


def _hit(game, player, low, won, box):
    if box.team not in box.clubs or box.clubs[0] == box.clubs[1]:
        raise RebuildError(f"Club {box.team} is missing from the clubs of {box.gid}.")
    if low < 0 or not float(low).is_integer():
        raise RebuildError(f"Archive hit count {low!r} for {player} in {game} "
                           "is a fraction or negative.")
    opponent = box.clubs[1] if box.team == box.clubs[0] else box.clubs[0]
    return Hit(local_date=box.day, start_utc=box.start, game_id=game, box_id=box.gid,
               team=box.team, opponent=opponent, player_id=box.pid, player=player,
               archive_hits=int(low), archive_won=int(bool(won)), box_hits=box.hits)


def to_csv(hits):
    """Canonical extract also used to compare an independent build byte for byte."""
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(COLUMNS)
    writer.writerows(fields(h) for h in sorted(hits, key=lambda row: row.order))
    return buffer.getvalue().encode("utf-8")


def nearby_csv(hits, flagged, adjacent):
    """Compare exact hit totals on the adjacent local dates, after fixing the sample.

    The archive and box must disagree on hit vs no hit today. Look the player
    up by Retrosheet ID regardless of team. Missing neighbors never count as a
    zero. Keep a comparison where both dates are observed and a separate check
    requiring a plate appearance (PA) on the date being compared.
    """
    delta = timedelta(days=1)
    buckets = defaultdict(list)
    for row in hits:
        if row.archive_won == (row.box_hits > 0):
            continue
        key = (int(row.game_id in flagged), int(row.start_utc.date() > row.local_date))
        prev = adjacent.get((row.player_id, row.local_date - delta))
        after = adjacent.get((row.player_id, row.local_date + delta))
        buckets[key].append((row.box_id, row.archive_hits, prev, after))

    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(("review", "utc_day_later", "disagreements", "games",
                     "prev_available", "prev_equal", "next_available", "next_equal",
                     "both_available", "both_prev_equal", "both_next_equal",
                     "prev_with_pa", "prev_with_pa_equal", "next_with_pa", "next_with_pa_equal"))

    def counts(neighbors):
        totals = [(grade, day[0]) for grade, day in neighbors if day is not None]
        return len(totals), sum(grade == number for grade, number in totals)

    for key, cases in sorted(buckets.items()):
        previous = [(grade, p) for _, grade, p, _ in cases]
        following = [(grade, n) for _, grade, _, n in cases]
        both = [(grade, p[0], n[0]) for _, grade, p, n in cases if p and n]
        writer.writerow((*key, len(cases), len({gid for gid, *_ in cases}),
                         *counts(previous), *counts(following),
                         len(both), sum(g == p for g, p, _ in both), sum(g == n for g, _, n in both),
                         *counts((g, p) for g, p in previous if p and p[1] > 0),
                         *counts((g, n) for g, n in following if n and n[1] > 0)))
    return buffer.getvalue().encode("utf-8")


def verify_table(path, data):
    expected = path.read_bytes()
    if expected != data:
        lines = zip(expected.split(b"\n"), data.split(b"\n"))
        first = next((i for i, (a, b) in enumerate(lines, 1) if a != b), None)
        where = f"line {first}" if first else "end of file"
        raise RebuildError(f"Rebuilt {path.name} differs at {where}.")
    print(f"  {path.name} matches the rebuilt table byte for byte")


def _duckdb():
    try:
        import duckdb
    except ImportError:
        raise RebuildError("The raw rebuild needs DuckDB, pinned in requirements.txt.") from None
    return duckdb


def check_overlap(hits, ungraded, lookup):
    """Exclude any retained player-game also reached by an ungraded group."""
    other = {(lookup[k].gid, lookup[k].pid) for k in ungraded if k in lookup}
    kept = [h for h in hits if (h.box_id, h.player_id) not in other]
    same = describe(groups(pairs(kept))["Same ID"])
    disagreements = sum(h.archive_won != (h.box_hits > 0) for h in kept)
    if (len(kept), disagreements, same) != (10400, 465, EXPECTED[PRIMARY][2]):
        raise RebuildError("The sensitivity to overlapping ungraded entries changed.")
    return f"Excluding {len(hits) - len(kept)} overlaps leaves {len(kept):,} rows, " \
           f"{disagreements} disagreements and the same repeated-ID results"


def rebuild(directory, minutes=(PRIMARY,) + SENSITIVITIES, log=None):
    """Yield one Run per timing after verifying inputs once and indexing Retrosheet once."""
    minutes = tuple(minutes)
    if not minutes or any(isinstance(n, bool) or not isinstance(n, int) or n < 1
                          for n in minutes):
        raise ValueError("Use positive whole minutes before scheduled start.")
    say = log or (lambda message: None)
    say("Checking pinned SHA-256 digests")
    zip_path, parts = verify(directory)
    say(f"All {PARTITIONS + 1} inputs match. Indexing Retrosheet starters")
    adjacent = {}
    lookup = box_starts(zip_path, adjacent=adjacent)
    say(f"Indexed {len(lookup):,} eligible starter-games")
    duckdb = _duckdb()
    files = [str(p) for p in parts]
    with duckdb.connect(config={"memory_limit": "1500MB", "threads": 3}) as db:
        db.read_parquet(files).create_view("props")
        starts = db.execute((HERE / "starts.sql").read_text(encoding="utf-8")).fetchall()
        verify_table(STARTS, starts_csv(starts))
        for n in minutes:
            say(f"Reading quotes {n} min before scheduled start")
            rows = db.execute(QUERY, [n]).fetchall()
            graded = [r for r in rows if r[3] is not None]
            ungraded = [(normalize(r[1]), r[2]) for r in rows if r[3] is None]
            total = len(rows)
            del rows
            hits = select(graded, lookup)
            if n == PRIMARY:
                say(check_overlap(hits, ungraded, lookup))
                flagged = {r[0] for r in starts if r[-1]}
                verify_table(HERE / "nearby.csv", nearby_csv(hits, flagged, adjacent))
            yield Run(n, hits, total, len(ungraded), sum(k in lookup for k in ungraded))


def extract(directory, minutes=PRIMARY):
    """Return the sorted list of score.Hit rows for one timing, rebuilt from raw inputs."""
    (run,) = list(rebuild(directory, (minutes,)))
    return run.hits


def describe(group):
    """Count cases and correct calls for a list of (yesterday, today) Hit pairs."""
    s = summarize(group)
    return Group(
        pairs=s.n,
        players=len({today.player_id for _, today in group}),
        game_pairs=len({(last.box_id, today.box_id) for last, today in group}),
        second_dates=len({today.local_date for _, today in group}),
        same_utc=sum(last.start_utc.date() == today.start_utc.date() for last, today in group),
        repeat_archive=s.repeat_archive, yes_archive=s.yes_archive,
        repeat_box=s.repeat_box, yes_box=s.yes_box,
    )


def check_run(run):
    """Recompute all published counts before comparing with the reference values."""
    hits = run.hits
    diffs = sum(h.archive_won != (h.box_hits > 0) for h in hits)
    paired = pairs(hits)
    samples = groups(paired)
    same = describe(samples["Same ID"])
    different = describe(samples["Different IDs"])
    print(f"  Quote groups {run.quote_groups:,}, ungraded {run.ungraded:,}, "
          f"ungraded matching a starter and start {run.ungraded_matches:,}")
    print(f"  {len(hits):,} hitter-games, {diffs:,} differences on hit vs no hit")
    print("  Correct calls     Pairs   Archive (repeat/yes)   Box (repeat/yes)")
    for label, sample in samples.items():
        s = summarize(sample)
        print(f"  {label:<15} {s.n:>5,}        {s.repeat_archive:>5,} / {s.yes_archive:<5,}"
              f"        {s.repeat_box:>5,} / {s.yes_box:<5,}")
    if (len(hits), diffs, same, different) != EXPECTED[run.minutes]:
        raise RebuildError(f"Counts changed at {run.minutes} minutes: {same}, {different}")
    if run.minutes == PRIMARY:
        verify_table(SHIPPED, to_csv(hits))
        verify_table(GAMES, games_csv(paired))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("directory", type=Path, help="Retrosheet ZIP and SmartStake partitions")
    args = parser.parse_args()
    print(CREDIT)
    try:
        for run in rebuild(args.directory, log=print):
            check_run(run)
    except (RebuildError, ValueError, OSError) as exc:
        sys.exit(f"Rebuild stopped. {exc}")
    print("All three timings matched the published counts.")


if __name__ == "__main__":
    main()
