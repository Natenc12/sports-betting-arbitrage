"""Print the two grades of each forecast and a row-level example."""

import argparse
from pathlib import Path

from .score import DEFAULT, groups, pairs, read, summarize

NOTICE = (
    "The information used here was obtained free of charge from and is copyrighted by\n"
    'Retrosheet. Interested parties may contact Retrosheet at "www.retrosheet.org".\n'
    "SmartStake (2026) MLB Player Props, CC BY 4.0."
)


def correct(count, n):
    return f"{count:,} ({100 * count / n:.1f}%)" if n else "no cases"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, nargs="?", default=DEFAULT)
    args = parser.parse_args()
    try:
        rows = read(args.file)
        samples = groups(pairs(rows))
    except (ValueError, OSError) as error:
        parser.error(str(error))
    disagreements = sum(row.archive_won != (row.box_hits > 0) for row in rows)
    print(f"{len(rows):,} matched hitter-games, {disagreements:,} different hit/no-hit grades.")
    for a, b in samples["Same ID"]:
        if a.game_id == "m~019f63ae" and a.player_id == "nimmb001":
            print(f"\n{a.player.title()}  /  {a.game_id}  /  {a.team} vs {a.opponent}")
            for h in (a, b):
                print(f"  {h.local_date}  {h.box_id}  {h.start_utc:%b %d %H:%M} UTC"
                      f"    hits   archive {h.archive_hits}, box score {h.box_hits}")
    print("\nRepeat uses yesterday's box score. Only the grade for today changes.")
    print(f"{'Sample':<15}{'Cases':>6}   {'Graded by':<12}{'Repeat':>15}{'Always hit':>17}")
    for label, sample in samples.items():
        s = summarize(sample)
        grades = [("Archive", s.repeat_archive, s.yes_archive),
                  ("Retrosheet", s.repeat_box, s.yes_box)]
        for source, repeat, yes in grades:
            print(f"{label:<15}{s.n:>6,}   {source:<12}"
                  f"{correct(repeat, s.n):>15}{correct(yes, s.n):>17}")

    print("\nCases with the same archive ID on both days")
    same = samples["Same ID"]
    players = len({b.player_id for a, b in same})
    games = len({(a.box_id, b.box_id) for a, b in same})
    dates = len({b.local_date for a, b in same})
    print(f"  {players} players, {games} pairs of games, {dates} second-game dates")
    for label, sample in list(samples.items())[:2]:
        common = sum(a.start_utc.date() == b.start_utc.date() for a, b in sample)
        print(f"  {label}: {common:,} of {len(sample):,} pairs on one UTC date")
    for name, field in [("Archive", "archive_hits"), ("Retrosheet", "box_hits")]:
        outcomes = [(getattr(a, field), getattr(b, field)) for a, b in same]
        totals = sum(x != y for x, y in outcomes)
        binary = sum((x > 0) != (y > 0) for x, y in outcomes)
        print(f"  {name} shows {totals} different totals and {binary} changes in hit status")
    for i in (0, 1):
        misses = sum(p[i].archive_won != (p[i].box_hits > 0) for p in same)
        print(f"  Day {i + 1} disagreements: {misses}")
    print("\n" + NOTICE)


if __name__ == "__main__":
    main()
