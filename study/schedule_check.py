"""Optional schedule sensitivity. Read a local MLB schedule and publish aggregate checks only."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from replay import DATA, formatted, read

from study.archive import csv_out, sha256

SCHEDULE_HASH = "14860f7fe58508b884b7edf0eb89c7cb3c9ef05ef1deede82a62e95c8e2e8ec1"
ALIASES = {
    "oakland athletics": "athletics",
    "american league": "american league all-stars",
    "national league": "national league all-stars",
}


def key(game):
    home, away = (game[name] for name in ("home", "away"))
    return game["date"], ALIASES.get(home, home), ALIASES.get(away, away)


def league_index(snapshot):
    by_day = defaultdict(list)
    for day in snapshot["dates"]:
        for game in day["games"]:
            home, away = (game["teams"][k]["team"]["name"].lower() for k in ("home", "away"))
            utc = datetime.fromisoformat(game["gameDate"].replace("Z", "+00:00"))
            by_day[day["date"], home, away].append(
                (int(utc.timestamp()) * 1000, game["status"]["detailedState"])
            )
    return by_day


def subsets(games, schedule=None):
    screened = {g["game"]: g for g in games if int(g["screened_rows"] or 0) > 0}
    counts = Counter(key(g) for g in screened.values())
    unique = {i for i, g in screened.items() if counts[key(g)] == 1}
    yield "screened", set(screened)
    yield "unique_matchup", unique
    if schedule is not None:
        yield (
            "single_final_exact",
            {
                i
                for i in unique
                if schedule.get(key(screened[i])) == [(int(screened[i]["start_ms"]), "Final")]
            },
        )


def summary(schedule, folder=DATA):
    paths = [r for r in read("paths.csv", folder) if int(r["delay_ms"]) == 5000]
    for label, keys in subsets(read("games.csv", folder), schedule):
        subset = [r for r in paths if r["game"] in keys]
        yield dict(
            sample=label,
            ids=len(keys),
            alerts=len(subset),
            held=sum(r["held"] == "True" for r in subset),
            uninterrupted=sum(r["uninterrupted"] == "True" for r in subset),
            refreshed=sum(r["refreshed"] == "True" for r in subset),
            margin=sum(float(r["net"]) for r in subset),
        )


def load_schedule(path):
    if sha256(path) != SCHEDULE_HASH:
        print("Different schedule snapshot. This checks aggregate agreement only.")
    return league_index(json.loads(path.read_text(encoding="utf-8")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schedule", type=Path, help="MLB schedule JSON, see docs/replication.md")
    parser.add_argument("--out", type=Path, help="Write a new CSV instead of comparing")
    args = parser.parse_args()
    if not args.schedule.is_file():
        parser.error("Schedule not found")
    if args.out and args.out.exists():
        parser.error("Use a new output file")
    rows = formatted(summary(load_schedule(args.schedule)))
    if args.out:
        csv_out(args.out, rows)
    elif rows != read("identity.csv", DATA):
        raise ValueError("Schedule sensitivity differs from the recorded result")
    for row in rows:
        print(row["sample"], row["ids"], "IDs,", row["alerts"], "alerts")


if __name__ == "__main__":
    main()
