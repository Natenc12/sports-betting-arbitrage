# Methods for the repeated-ID audit

[Audit chapter](README.md) · [Primary file](hits.csv) · [Game pairs](games.csv) · [Listed starts](starts.csv) · [Adjacent dates](nearby.csv) · [Input digests](inputs.sha256)

> The information used here was obtained free of charge from and is copyrighted by Retrosheet. Interested parties may contact Retrosheet at "www.retrosheet.org".

SmartStake (2026). [*MLB Player Props*](https://huggingface.co/datasets/SmartStake/mlb-player-props). Hugging Face, revision `7cedfd3fe29f2de4f675039410a48160739323fc`. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Box scores come from the [Retrosheet 2026 CSV files](https://www.retrosheet.org/downloads/csvdownloads.html). The derived files filter, join and count these sources, and the source terms still apply.

## Run it

**Choose what to verify.** The included rows are enough to check the forecast rankings and the six-hour rule. To check which players made the sample or which date a hit count matched, use the original files.

From the repository root, these commands need only Python 3.9 or later.

```sh
python3 -m audit                 # scores and the Nimmo case
python3 -m audit.index           # starts.csv and games.csv against hits.csv
python3 -m audit.figure --check  # reversal.svg matches figure.py
```

The optional raw rebuild needs Python 3.11 or later, system time zone data and the DuckDB version in [requirements.txt](../requirements.txt). The [rebuild](rebuild.py) verifies the 19 SHA-256 digests, compares `starts.csv`, `hits.csv`, `games.csv` and `nearby.csv` byte for byte, then checks the five- and fifteen-minute results. The run reads only local files. Download the 18 Parquet partitions at the revision above and save the Retrosheet regular-season 2026 CSV archive as `retrosheet2026.zip`. A later source revision may differ from the published hashes.

```sh
python3 -m audit.rebuild DIRECTORY
```

```text
DIRECTORY/
  retrosheet2026.zip
  mon=2026-03/part-000.parquet
  mon=2026-04/part-000.parquet … part-004.parquet
  mon=2026-05/part-000.parquet … part-006.parquet
  mon=2026-06/part-000.parquet … part-003.parquet
  mon=2026-07/part-000.parquet
```

## Terms

| Term | Meaning |
| --- | --- |
| Hitter-game | One matched starting hitter in one game, one row of `hits.csv` |
| Binary disagreement | Archive win flag differs from Retrosheet hit versus no hit |
| Player pair | One Retrosheet player with hitter-games on consecutive local dates, same club, same opponent |
| Same-ID pair | Player pair whose two games share an archive `game_id` |

A player can appear in several comparisons. Hitters in the same game share conditions, and adjacent comparisons can share a game. The counts below are descriptive. They do not represent independent trials.

## Primary file

**Archive.** Take quotes whose `ts` is exactly one minute before `start_time`, with `market = 'player hits'`, `line = 0.5`, `side = 'over'` and non-null `result` and `won`. Collapse books to one row per `game_id`, player and `start_time`. The build stops if books disagree or a flag contradicts its hit count.

**Retrosheet.** Regular season, March 24 to June 24, 2026. Keep game number 0, drop suspended games and require one game for the two clubs that local date, which removes doubleheaders. Convert local starts to UTC by park time zone. Keep starters (`b_seq` 1) with a plate appearance whose normalized name maps to one Retrosheet ID and who appear once that date.

**Match the games.** Lowercase names, decompose accented letters and keep only ASCII letters and digits. Match this name and the exact UTC start. Among graded groups, exclude ambiguous matches in four cases.

- Two archive rows point to the same player in the same game.
- Two archive IDs point to the same Retrosheet game.
- One archive ID at one start time points to two Retrosheet games.
- The matched starting hitters come from just one club.

One archive ID can still point to two games **at different starts**. Keeping the starts separate lets the audit detect that reuse.

The one-minute snapshot produced 26,652 groups across books. Of these, 2,041 lacked a usable grade, leaving 24,611 graded groups. Matching and exclusions retained 10,407 hitter-games in 761 games. Of those 10,407, 465 had different hit/no-hit grades.

Of the 2,041 ungraded groups, 194 matched a starter and start. Seven of the 10,407 hitter-games had both a graded and an ungraded match. A [stricter check](rebuild.py) removes those seven as well. It leaves 10,400 hitter-games, all 465 disagreements and the same 441 repeated-ID comparisons and scores.

| Column of `hits.csv` | Content |
| --- | --- |
| `local_date`, `start_utc` | Retrosheet local date, listed start in UTC |
| `game_id`, `box_id` | Archive ID, Retrosheet `gid` |
| `team`, `opponent`, `player_id` | Retrosheet codes |
| `player` | Archive name |
| `archive_hits`, `archive_won` | Archive hit count and 0/1 flag |
| `box_hits` | Retrosheet hits |

UTF-8, LF, sorted by `local_date`, `box_id`, `player_id`. [`games.csv`](games.csv) has one row per same-ID game pair with `game_id`, `first_game`, `second_game`, `teams`, `players`, `different_hits` and `different_hit_status`. The last three count matched hitters, hitters whose independent totals changed, and hitters whose independent hit/no-hit outcome changed.

## Scoring

The [comparison](score.py) looks for the same hitter, team and opponent on the previous **local** date. It groups pairs by whether the archive ID repeats only after forming them. Neither forecast uses an archive result as an input. One uses yesterday’s box score and the other always predicts a hit. Today’s archive win flag and today’s box score supply the two answer keys.

Of the 3,306 pairs, 441 have the same ID and 2,865 have different IDs. In the different-ID group the archive and box score disagree 72 times on day one and 92 times on day two. The aggregate scores can look almost identical because errors in opposite directions offset each other. [Compare the scores](README.md#score-the-same-forecasts-twice).

## Sensitivities and earlier work

The five- and fifteen-minute snapshots come from the raw rebuild and overlap the primary sample. The second column counts hitter-games where the sources disagree on whether the hitter got a hit.

| Snapshot | Disagreements | Same-ID pairs |
| --- | ---: | ---: |
| 1 min | 465 of 10,407 | 441 |
| 5 min | 476 of 10,668 | 465 |
| 15 min | 473 of 10,948 | 498 |

For the same-ID pairs only, each cell gives correct calls for **repeat yesterday / always predict a hit**. The winner changes at all three timings.

| Snapshot | Archive | Retrosheet |
| --- | ---: | ---: |
| 1 min | **333** / 287 | 243 / **283** |
| 5 min | **354** / 298 | 257 / **297** |
| 15 min | **378** / 318 | 271 / **321** |

The [earlier lineup audit](../investigation/lineups.md) compared 42,655 statistics with local-date and team matching. It is a separate sample with different rules, and its figures stand as published.

## Two uses of start times

The listed start determines which quotes enter the snapshot. The span of starts under one `game_id` also provides a separate warning before grading. The rebuild runs [this query](starts.sql) on all 18 files, including ungraded markets, and checks its output against [starts.csv](starts.csv). `starts` counts distinct times. `review` is 1 when the earliest and latest UTC times differ by more than six hours. To use the same screen with your own DuckDB table called `props`, run

```sql
-- props(game_id, start_time) from all 18 partitions
SELECT game_id
FROM props
GROUP BY game_id
HAVING max(start_time) - min(start_time) > INTERVAL '6 hours';
```

Of 1,168 IDs, 977 carry more than one listed start. For 577 the entire span is just one minute. In the Texas example, the archive lists 00:05, 00:06, 18:35 and 18:36 UTC. Only 00:05 and 18:35 match Retrosheet exactly. The snapshot is one minute before the listed time. It cannot establish when play actually began.

The query flags 165 IDs. Flagged IDs cover 2,362 of 10,407 hitter-games, 331 of 465 binary disagreements and all 55 same-ID game pairs. It misses the remaining 134 disagreements. An ID reused within six hours could also escape detection. The threshold is exploratory, carried over from earlier grading work. A flag marks fixtures to check against an independent source. It neither repairs a result nor names the fixture a result belongs to.

## Checking neighboring dates

After selecting the 465 binary disagreements I compared the archive’s **exact** hit count to the same player’s Retrosheet total on each neighboring local calendar date. This step does not affect the matches or the forecasts. It uses the Retrosheet player ID across teams, keeps the game and identity restrictions above, and allows substitutes and appearances with no trip to the plate. A missing record stays missing.

[The table](nearby.csv) splits disagreements by the six-hour flag (`review`) and whether UTC fell one calendar day later than the local start (`utc_day_later`). Each row gives the number of disputed hitter-games, the number of distinct games and three comparisons.

- `prev` and `next` count available records and exact matches separately for each neighboring date.
- `both` compares the directions on the same set of players and dates. A value can match on both days.
- `with_pa` requires at least one plate appearance on the neighboring date being checked.

The [earlier lineup audit](../investigation/lineups.md) assigned a statistic using the teams and local date. Here each exact start is matched separately. For a duplicated value, the disagreement can fall on the night game or on the following day game, as the [six Texas hitters](README.md#two-games-in-arlington) show. The studies overlap and use different units. Their counts cannot be added together.
