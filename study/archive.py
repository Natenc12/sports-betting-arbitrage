"""Reconstruct the universe and selected game files from the pinned public Parquet shards."""

from __future__ import annotations

import csv
import gzip
import hashlib
import io
import itertools
import re
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path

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

HERE = Path(__file__).resolve().parent
REVISION = "2f2bbc6e315e93a32bf417fc2e53be7bc84e14d8"


def sha256(path: Path, *, compressed=False) -> str:
    digest = hashlib.sha256()
    opener = gzip.open if compressed else open
    with opener(path, "rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def inventory():
    with (HERE / "source.csv").open(encoding="utf-8") as source:
        manifest = list(csv.DictReader(source))
    if len(set(row["path"] for row in manifest)) != 37 or len(manifest) != 37:
        raise ValueError("Source inventory must contain 37 different files")
    for row in manifest:
        if (
            not re.fullmatch(r"game_date=2026-\d{2}-\d{2}/part-000\.parquet", row["path"])
            or not re.fullmatch("[0-9a-f]{64}", row["sha256"])
            or int(row["bytes"]) <= 0
        ):
            raise ValueError("Invalid source manifest")
    return manifest


def shards(folder: Path) -> list[Path]:
    """Verify every file before accepting any result. Allow hive or flat file names."""
    files = []
    for row in inventory():
        name = row["path"]
        path = folder / name
        if not path.is_file():
            path = folder / ("mlb-mainlines-" + name.split("=")[1].replace("/", "-"))
        if not path.is_file():
            raise FileNotFoundError(f"Missing {name} under {folder}. See docs/replication.md")
        if path.stat().st_size != int(row["bytes"]) or sha256(path) != row["sha256"]:
            raise ValueError(f"Size or SHA-256 mismatch for {name}")
        files.append(path.absolute())
    return files


@dataclass(frozen=True)
class Fixture:
    game: str
    start_ms: int
    latest_ms: int
    home: str
    away: str
    raw_rows: int
    date: str

    @property
    def stable(self):
        return self.start_ms == self.latest_ms


def fixtures(db, paths):
    raw = db.execute(
        """
        SELECT game_id, min(epoch_ms(start_time)), max(epoch_ms(start_time)),
               min(lower(home_team)), min(lower(away_team)), count(*), min(filename),
               count(DISTINCT (lower(home_team), lower(away_team))), count(DISTINCT filename)
          FROM read_parquet(?, filename=true, hive_partitioning=false)
         GROUP BY game_id ORDER BY game_id
    """,
        [[str(p) for p in paths]],
    ).fetchall()
    dates = {str(p): shard_date(p) for p in paths}
    ids = Counter((start, home, away) for _, start, _, home, away, *_ in raw)
    games = {}
    for game, start, end, home, away, count, file, teams, nfiles in raw:
        if (
            None in (game, start, home, away)
            or home == away
            or teams != 1
            or nfiles != 1
            or ids[start, home, away] != 1
        ):
            raise ValueError(f"Ambiguous identity outside supported sample: {game}")
        games[game] = Fixture(game, start, end, home, away, count, dates[file])
    return games


def shard_date(path):
    if path.name == "part-000.parquet":
        return path.parent.name.removeprefix("game_date=")
    return path.name.removeprefix("mlb-mainlines-")[:10]


def lines(db, path: Path, games: dict[str, Fixture]):
    """Project before grouping. Withdrawals are updates, even when odds are absent."""
    rows = db.execute(
        """
        SELECT game_id,
               CASE market WHEN 'run line' THEN 0 WHEN 'total runs' THEN 1 ELSE 2 END AS axis,
               CAST(2 * coalesce(line, 0) * if(side='away', -1, 1) AS INTEGER) AS threshold,
               epoch_ms(ts) AS ms, book, CAST(side IN ('away','under') AS INT) AS side_id,
               CASE WHEN is_deleted OR is_suspended OR odds IS NULL OR NOT isfinite(odds)
                      OR odds <= 1.02 THEN 0.0 ELSE odds END AS decimal_price,
               max_bet_size
          FROM read_parquet(?, hive_partitioning=false)
         WHERE contract_id IS NULL AND book IN (SELECT unnest(?))
           AND ((market='run line' AND side IN ('home','away') AND abs(line%1)=0.5)
             OR (market='moneyline' AND side IN ('home','away') AND line IS NULL)
             OR (market='total runs' AND side IN ('over','under') AND abs(line%1)=0.5))
         ORDER BY ALL
    """,
        [str(path), list(BOOKS)],
    )
    keys = {b: 2 * i for i, b in enumerate(BOOKS)}
    chunks = iter(lambda: rows.fetchmany(50000), [])
    stream = itertools.chain.from_iterable(chunks)
    for (game, market, points), group in itertools.groupby(stream, key=lambda row: row[:3]):
        start = games[game].start_ms
        events = [
            Event(t, keys[b] + side, odds, size)
            for _, _, _, t, b, side, odds, size in group
            if t < start
        ]
        if events:
            yield Contract(game, start, market, points), events


def count_messages(events, stats):
    """Count all raw projected rows and unambiguous adjacent price reports separately."""
    last = [None] * (2 * len(BOOKS))
    for i, event in enumerate(events):
        k, price, size = event.key, event.decimal, event.size
        counts = stats[BOOKS[k // 2]]
        counts["messages"] += 1
        if price:
            counts["priced"] += 1
            if size is None:
                counts["missing"] += 1
            elif size == 0:
                counts["zero"] += 1
            elif size > 0:
                counts["positive"] += 1
            else:
                raise ValueError("Invalid posted size")
        before = i > 0 and events[i - 1][:2] == event[:2]
        after = i + 1 < len(events) and events[i + 1][:2] == event[:2]
        if before or after or not price:
            last[k] = None
            counts["ambiguous_rows"] += int(before or after)
        else:
            if last[k] is not None:
                counts["adjacent"] += 1
                counts["same"] += int(last[k] == price)
            last[k] = price


def identical_prices(events):
    """Allow identical simultaneous prices only for the exploratory comparison."""
    for _, group in itertools.groupby(events, key=lambda event: (event.ms, event.key)):
        first = next(group)
        if first.decimal and all(e.decimal == first.decimal for e in group):
            yield first
        else:
            yield Event(first.ms, first.key, 0.0, None)


def scan(db, paths, games):
    stats = {b: Counter() for b in BOOKS}
    selected, revised, combined = {}, {}, {}
    scanned = Counter()
    for pos, path in enumerate(paths, 1):
        for line, events in lines(db, path, games):
            if games[line.game].stable:
                count_messages(events, stats)
                scanned[line.game] += len(events)
                if len({e.key // 2 for e in events}) >= 2:
                    keep_first(selected, discover(line, events, comparisons=True))
                    keep_first(combined, discover(line, identical_prices(events)))
            else:
                keep_first(revised, discover(line, events))
        print(
            f"Shard {pos:02d}/{len(paths)}   {len(scanned)} stable games with messages", flush=True
        )
    return selected, revised, stats, scanned, combined


def csv_out(path, data):
    with path.open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(data[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)


def entry_row(rule, entry):
    line = entry.contract
    return dict(
        age_s=rule.age,
        backup=int(rule.backup),
        omit=rule.omit,
        game=line.game,
        ms=entry.ms,
        market=MARKETS[line.market],
        line=line.twice_line / 2,
        first_side=entry.first % 2,
        first=BOOKS[entry.first // 2],
        second=BOOKS[entry.second // 2],
        spare=BOOKS[entry.spare // 2] if entry.spare is not None else "",
        first_ms=entry.first_ms,
        second_ms=entry.second_ms,
        p=entry.p,
        q=entry.q,
        backup_cost=entry.r,
    )


def sample_ids(games, scanned, primary):
    """All primary games plus the first screened non-alert ID on each of their dates."""
    ids = set(primary)
    for date in {games[key].date for key in primary}:
        controls = [key for key in scanned if key not in primary and games[key].date == date]
        if controls:
            ids.add(min(controls))
    return ids


def evidence(db, paths, root: Path):
    labels = db.execute(
        "SELECT DISTINCT book FROM read_parquet(?, hive_partitioning=false)",
        [[str(p) for p in paths]],
    ).fetchall()
    available = {name for (name,) in labels if name is not None}
    if not set(BOOKS) <= available:
        raise ValueError(f"Required book labels missing: {set(BOOKS) - available}")
    print(f"Retail panel uses {len(BOOKS)} of {len(available)} source labels.")
    games = fixtures(db, paths)
    selected, revised, stats, scanned, combined = scan(db, paths, games)
    root.mkdir(parents=True, exist_ok=False)
    points = [
        dict(**asdict(g), screened_rows=scanned[g.game] if g.stable else None)
        for g in games.values()
    ]
    csv_out(root / "games.csv", points)
    fields = (
        "messages",
        "priced",
        "missing",
        "zero",
        "positive",
        "ambiguous_rows",
        "adjacent",
        "same",
    )
    csv_out(root / "books.csv", [dict(book=b, **{k: stats[b][k] for k in fields}) for b in BOOKS])
    csv_out(
        root / "entries.csv",
        [
            entry_row(rule, selected[rule, game])
            for rule, game in sorted(selected)
            if not rule.since_change
        ],
    )
    primary = {game for rule, game in selected if rule == PRIMARY}
    all_games = [
        entry_row(rule, entry)
        for (rule, _), entry in sorted({**selected, **revised}.items())
        if rule == PRIMARY
    ]
    csv_out(root / "earliest.csv", all_games)
    csv_out(
        root / "combined.csv",
        [entry_row(rule, entry) for (rule, _), entry in sorted(combined.items())],
    )

    ids = sample_ids(games, scanned, primary)
    variants = defaultdict(list)
    for (rule, _), entry in selected.items():
        if rule.age == 60 and not rule.omit:
            variants[entry.contract].append((rule, entry))
    days = {games[key].date for key in ids | {line.game for line in variants}}
    followup = []
    with (
        (root / "events.csv.gz").open("wb") as binary,
        gzip.GzipFile(filename="", fileobj=binary, mode="wb", mtime=0) as compressed,
        io.TextIOWrapper(compressed, encoding="utf-8", newline="") as out,
    ):
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["game", "market", "line", "ms", "book", "side", "odds", "size"])
        for path in paths:
            if shard_date(path) not in days:
                continue
            for line, events in lines(db, path, games):
                for rule, entry in variants.get(line, []):
                    (point,) = trace(entry, events, (5000,), since_change=rule.since_change)
                    kind = (
                        "since_change"
                        if rule.since_change
                        else "primary"
                        if rule.backup
                        else "pair"
                    )
                    followup.append(
                        dict(
                            rule=kind,
                            **entry_row(rule, entry),
                            **{
                                k: point[k]
                                for k in (
                                    "held",
                                    "uninterrupted",
                                    "current",
                                    "refreshed",
                                    "cover",
                                    "cover_updated",
                                    "net",
                                    "exposed",
                                )
                            },
                        )
                    )
                if line.game in ids:
                    writer.writerows(
                        (
                            line.game,
                            MARKETS[line.market],
                            line.twice_line / 2,
                            t,
                            BOOKS[key // 2],
                            key % 2,
                            odds or None,
                            size,
                        )
                        for t, key, odds, size in events
                    )
    if len(followup) != sum(len(group) for group in variants.values()):
        raise ValueError("Alternative replay omitted one or more alerts")
    csv_out(root / "five_seconds.csv", sorted(followup, key=lambda r: (r["rule"], r["game"])))
    print(f"{len(primary)} primary alerts. Wrote {len(ids)} complete screened game histories.")
