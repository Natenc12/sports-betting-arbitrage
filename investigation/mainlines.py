"""Rebuild three sports from public SmartStake files. No network or order interface."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from study.engine import BOOKS, MARKETS, PRIMARY, Contract, Event, discover, trace

from .archive import MANIFEST, audit
from .demo import QUOTE, build, output
from .tables import close, read, require, unique

SPORTS = ("mlb", "cfb", "nfl")
FIELDS = ("gid", "kind", "cut", "stream", "ms", "kick", "cost")
GAMES = """
    WITH s AS (
        SELECT {game} AS game, min({kick}) AS start_ms, max({kick}) AS latest_start,
               min(lower({home})) AS host, min(lower({away})) AS guest,
               count(distinct (lower({home}),lower({away}))) AS teams,
               count(*) AS records, count(distinct filename) AS nfiles, min(filename) AS source
          FROM read_parquet(?, filename=true, hive_partitioning=false)
         GROUP BY 1
    )
    SELECT *, count(*) OVER (PARTITION BY start_ms, host, guest) > 1 AS duplicate
      FROM s ORDER BY game
"""

BASEBALL = """
    SELECT game_id AS game, epoch_ms(ts) AS ms, book, odds AS price,
           CASE market WHEN 'run line' THEN 0 WHEN 'total runs' THEN 1 ELSE 2 END AS kind,
           if(side='away', -line, line) AS threshold, side IN ('away','under') AS second,
           is_suspended OR is_deleted AS closed, max_bet_size AS depth
      FROM read_parquet(?, hive_partitioning=false)
     WHERE contract_id IS NULL AND (
             (market='moneyline' AND line IS NULL AND side IN ('home','away'))
          OR (market='run line' AND side IN ('home','away') AND line-floor(line)=.5)
          OR (market='total runs' AND side IN ('under','over') AND line-floor(line)=.5))
"""

FOOTBALL = """
    SELECT matchKey AS game, ts AS ms, book, eff AS price, if(market='Spread',0,1) AS kind,
           line AS threshold, side='B' AS second, del AS closed, mx AS depth
      FROM read_parquet(?, hive_partitioning=false)
     WHERE (contract IS NULL OR contract='') AND side IN ('A','B')
       AND market IN ('Spread','Total Points') AND line-floor(line)=.5
"""

PROJECT = """
    WITH prices AS ({projection})
    SELECT gid, kind, (2*coalesce(threshold,0))::INTEGER AS cut,
           ((list_position(?,book)-1)*2 + second::INTEGER)::INTEGER AS stream,
           ms, start_ms AS kick,
           CASE WHEN closed OR price IS NULL OR NOT isfinite(price) OR price<=1.02
             THEN 0.0 ELSE 1./price END AS cost, coalesce(depth,-1) AS amount
      FROM prices JOIN ids USING (game)
     WHERE book IN (SELECT unnest(?)) AND ms < start_ms
     ORDER BY gid, kind, cut, ms, stream
"""


def schedule(db, sport, paths):
    """Screen identities once, using complete-file metadata. Prices use an as-of clock."""
    fields = (
        dict(
            game="game_id",
            kick="epoch_ms(start_time)",
            home="home_team",
            away="away_team",
        )
        if sport == "mlb"
        else dict(game="matchKey", kick="start_ms", home="home", away="away")
    )
    table = db.execute(GAMES.format(**fields), [list(map(str, paths))])
    names = [col[0] for col in table.description]
    expect = unique(read("fixtures", sport=sport), "game")
    groups = defaultdict(list)
    for i, values in enumerate(table.fetchall()):
        r = dict(zip(names, values))
        r["ok"] = (
            r["teams"] == r["nfiles"] == 1
            and not r["duplicate"]
            and r["start_ms"] == r["latest_start"]
            and r["host"] != r["guest"]
            and all(r[f] is not None for f in ("host", "guest", "game", "start_ms"))
        )
        original = expect.pop((r["game"],))
        for field, val in original.items():
            if field != "sport":
                require(
                    str(r[field]) == val,
                    f"{sport} schedule differs for {r['game']} {field}",
                )
        if r["ok"]:
            groups[Path(r["source"])].append((i, r["game"], r["start_ms"]))
    require(not expect, "Schedule is incomplete")
    return groups


def board_rows(db, sport, path, games, sizes):
    """Pack the normalized inputs consumed by screen.cpp, including invalidations."""
    import numpy as np

    db.execute("DELETE FROM ids")
    db.executemany("INSERT INTO ids VALUES (?,?,?)", games)
    sql = PROJECT.format(projection=BASEBALL if sport == "mlb" else FOOTBALL)
    columns = db.execute(sql, [str(path), list(BOOKS), list(BOOKS)]).fetchnumpy()
    require(
        all(not np.ma.is_masked(a) for a in columns.values()), "Unexpected null in tape"
    )
    dtype = np.dtype(list(zip(FIELDS, ("<i4",) * 4 + ("<i8", "<i8", "<f8"))))
    require(dtype.itemsize == QUOTE.size, "Unexpected record size")
    tape = np.empty(len(columns["ms"]), dtype=dtype)
    for name in FIELDS:
        tape[name] = columns[name]
    amount = columns["amount"]
    usable = tape["cost"] > 0
    book = tape["stream"] // 2
    for name, mask in (
        ("rows", slice(None)),
        ("priced", usable),
        ("missing", usable & (amount < 0)),
        ("zero", usable & (amount == 0)),
        ("positive", usable & (amount > 0)),
    ):
        for b, n in enumerate(np.bincount(book[mask], minlength=len(BOOKS))):
            sizes[BOOKS[b], name] += int(n)
    return tape


def first_choices(text):
    """Compare contracts only after each contract's own first qualifying timestamp."""
    result = {}
    for line in text.splitlines():
        gid, kind, cut, age, screen, ts, left, right, side, spare = map(
            int, line.split()
        )
        key = (gid, age, screen)
        choice = (ts, kind, cut, left, right, side, spare)
        if key not in result or choice < result[key]:
            result[key] = choice
    return result


def follow(tape, gid, contract, signal, paths):
    """An independent Python book checks the C++ alert and every later checkpoint."""
    lo, hi = tape["gid"].searchsorted([gid, gid + 1])
    part = tape[lo:hi]
    selected = part[
        (part["kind"] == contract.market) & (part["cut"] == contract.twice_line)
    ]
    events = [
        Event(int(t), int(k), 1 / float(c) if c > 0 else 0.0, None)
        for t, k, c in zip(selected["ms"], selected["stream"], selected["cost"])
    ]
    entry = discover(contract, events)[PRIMARY]
    t, _, _, left, right, side, spare = signal
    first, second = (2 * left, 2 * right + 1) if not side else (2 * right + 1, 2 * left)
    require(
        (entry.ms, entry.first, entry.second, entry.spare)
        == (t, first, second, 2 * spare + 1 - side),
        f"Independent alert differs for {contract.game}",
    )
    for row in trace(entry, events):
        ms = row["delay_ms"]
        key = (contract.game, str(ms))
        wanted = paths.pop(key)
        for field, value in dict(
            held=row["held"],
            uninterrupted=row["uninterrupted"],
            both_fresh=row["current"],
            fresh_pair=row["refreshed"],
            both_report=max(row["first_age_ms"], row["second_age_ms"]) < ms,
            known=row["cover"] is not None,
            updated=row["cover_updated"],
        ).items():
            require(wanted[field] == str(value), f"{key} {field} differs")
        for field, value in dict(
            first_stake=row["first_stake"],
            cover=row["second_stake"],
            net=row["net"],
            lost=row["exposed"],
            floor=row["net"] if row["net"] is not None else -row["first_stake"],
        ).items():
            if value is None:
                require(wanted[field] == "", f"{key} {field} expected empty")
            else:
                close(value, wanted[field], f"{key} {field}")


def replay(db, folder, exe, sport, paths):
    groups = schedule(db, sport, paths)
    expected = unique(read("alerts", sport=sport), "game", "age", "screen")
    checkpoints = unique(read("checkpoints", sport=sport), "game", "ms")
    n, p = len(expected), len(checkpoints)
    sizes = Counter()
    tape_file = folder / "quotes.bin"
    for i, (path, games) in enumerate(sorted(groups.items()), 1):
        ids = {gid: (game, kick) for gid, game, kick in games}
        tape = board_rows(db, sport, path, games, sizes)
        tape.tofile(tape_file)
        first = first_choices(output(exe, tape_file))
        for (gid, age, screen), signal in first.items():
            ts, kind, cut, a, b, side, spare = signal
            game, kick = ids[gid]
            key = (game, str(age), ("plain", "zero")[screen])
            original = expected.pop(key)
            row = dict(
                ts=ts,
                market=MARKETS[kind],
                first_side="ab"[side],
                left=BOOKS[a],
                right=BOOKS[b],
                spare=BOOKS[spare] if spare >= 0 else "",
            )
            for field, value in row.items():
                require(
                    original[field] == str(value), f"{sport} {key} differs in {field}"
                )
            require(2 * float(original["points"]) == cut, f"{key} line differs")
            if age == 60 and screen == 1:
                follow(tape, gid, Contract(game, kick, kind, cut), signal, checkpoints)
        del tape
        if i % 10 == 0:
            print(f"{sport} {i}/{len(groups)} partitions", flush=True)
    require(not expected and not checkpoints, f"{sport} missed decisions or paths")
    for row in read("sizes", sport=sport):
        for name in ("rows", "priced", "missing", "zero", "positive"):
            require(
                sizes[row["book"], name] == int(row[name]),
                f"{sport} {row['book']} {name} differs",
            )
    count = sum(sizes[book, "rows"] for book in BOOKS)
    print(
        f"{sport} {count:,} rows, {n} decisions across eight rules, {p} checkpoints verified",
        flush=True,
    )


def run(root, sports):
    import duckdb

    root = root.resolve(strict=True)
    _, errors = audit(MANIFEST, root, [s + "-mainlines" for s in sports])
    require(not errors, "\n".join(errors))
    with (
        TemporaryDirectory() as temp,
        duckdb.connect(
            config={
                "threads": 3,
                "memory_limit": "1800MB",
                "autoinstall_known_extensions": False,
                "preserve_insertion_order": False,
            }
        ) as db,
    ):
        folder = Path(temp)
        db.execute("SET temp_directory = ?", [str(folder / "spill")])
        db.execute("CREATE TEMP TABLE ids(gid INTEGER, game VARCHAR, start_ms BIGINT)")
        exe = build("screen", folder)
        output(exe, "--selftest")
        for sport in sports:
            files = [
                root / r["path"] for r in read("files", dataset=sport + "-mainlines")
            ]
            replay(db, folder, exe, sport, files)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "root", type=Path, help="Local directory with the paths in ledger/files.csv"
    )
    cli.add_argument(
        "--sport",
        action="append",
        choices=SPORTS,
        help="Select one sport. Repeat for more.",
    )
    args = cli.parse_args()
    run(args.root, tuple(dict.fromkeys(args.sport or SPORTS)))
