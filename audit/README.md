# One ID, two games

[Labels & Fills](../README.md) · [Reproduce the audit](methods.md) · [55 game pairs](games.csv) · [10,407 hitter-games](hits.csv) · [Scoring code](score.py)

The [SmartStake MLB player props guide](https://huggingface.co/datasets/SmartStake/mlb-player-props) recommends using `game_id` to group and grade records. In the 2026 release I checked, a single ID sometimes covered two games. If you trusted that ID, a prediction could earn credit even when the player did the opposite.

> The information used here was obtained free of charge from and is copyrighted by Retrosheet. Interested parties may contact Retrosheet at "www.retrosheet.org".

## Two games in Arlington

Seattle played at Texas on [April 7](https://www.baseball-almanac.com/box-scores/boxscore.php?boxid=202604070TEX) and [April 8](https://www.baseball-almanac.com/box-scores/boxscore.php?boxid=202604080TEX). The linked Baseball Almanac pages provide an independent cross-check. Both games started on April 8 in UTC, at 00:05 and 18:35. Retrosheet identifies them as `TEX202604070` and `TEX202604080`. The archive lists both under `m~019f63ae`.

The [matching rules](methods.md#primary-file) retained six hitters who started both games. Each cell shows **April 7 → April 8** in hits.

| Hitter | Archive | Box scores |
| --- | ---: | ---: |
| Brandon Nimmo | 0 → 0 | **0 → 2** |
| Brendan Donovan | 2 → 2 | **2 → 0** |
| Evan Carter | 1 → 1 | **1 → 0** |
| Joc Pederson | 1 → 1 | **1 → 0** |
| Julio Rodríguez | 0 → 0 | **1 → 0** |
| Wyatt Langford | 0 → 0 | **1 → 0** |

For Nimmo, the archive agrees with the first game. For Rodríguez, it agrees with the second. Shifting every result by one day would leave some hitters graded incorrectly. Search [the matched rows](hits.csv) for `m~019f63ae` to see both starts and the saved win flags (1 if the archive recorded at least one hit, 0 otherwise).

## Score the same forecasts twice

One *hitter-game* is one starting hitter in one game. Of 24,611 graded groups of quotes, 10,407 matched a hitter-game under the [exact-start rules](methods.md#primary-file).

I paired starts on consecutive local dates for the same hitter, team and opponent. That gave 3,306 pairs. I then split the pairs by whether the archive reused the game ID. The question in both groups was whether the hitter got a hit in the second game.

- **Repeat yesterday** predicts yes if the hitter got a hit in the first game, according to Retrosheet.
- **Always predict a hit** predicts yes for everyone.

Hold those predictions fixed. Score them against the archive’s second-game win flag, then against Retrosheet’s second-game box score. Each entry below counts correct calls.

| Sample and grader | Repeat | Always hit |
| --- | ---: | ---: |
| Same ID (441) · Archive | **333** | 287 |
| Same ID (441) · Retrosheet | 243 | **283** |
| Different IDs (2,865) · Archive | 1,542 | **1,728** |
| Different IDs (2,865) · Retrosheet | 1,544 | **1,734** |
| All 3,306 · Archive | 1,875 | **2,015** |
| All 3,306 · Retrosheet | 1,787 | **2,017** |

![Accuracy in the 441 cases with reused IDs. Repeat yesterday falls from 75.5% to 55.1%. Always predict a hit changes from 65.1% to 64.2%.](reversal.svg)

The repeat rule went from winning by 46 calls to losing by 40 in the repeated-ID group. **Across all cases, always predicting a hit won both times.**

### Why the repeat rule benefits

All 441 archive pairs showed the same hit count on both days. The repeat rule gets credit whenever yesterday’s box score agrees with that duplicated yes-or-no label. It disagreed 108 times, giving **441 − 108 = 333** correct calls under archive grading.

The independent box scores show a change in hit totals in 292 cases. In 198, a hitter went from a hit to no hit or vice versa. So repeating yesterday was actually right **441 − 198 = 243** times. The two sources disagreed on the second game in 90 cases.

This rule was chosen to expose a known problem. Its apparent advantage follows directly from the repeated labels. It gives no estimate of how much a particular prediction model or published study would change.

## Where the problem appeared

The 441 comparisons came from 204 players in [55 pairs of games](games.csv) across 24 second-game dates. **Every one of those game pairs shared a UTC date.** None of the 2,865 different-ID player comparisons did. A date mix-up would fit. The provider’s internal process is unknown, and the groups differ in scheduling and time zones.

This check uses quotes exactly one minute before scheduled start. The ranking also reversed within the repeated-ID group at [five and fifteen minutes](methods.md#sensitivities-and-earlier-work). The samples overlap. Exact time matching, graded quotes and exclusions such as doubleheaders limit what these counts say about the rest of the archive.

## A check to run before training a model

1. **Inspect identifiers.** The [SQL query](starts.sql) flags a game ID when its earliest and latest listed start times differ by more than six hours. That marked 165 of 1,168 IDs for review. The 55 known pairs started between 17 hours 25 minutes and 23 hours apart, so the rule catches them automatically. The 110 other flags need separate checks.
2. **Match games independently.** Confirm clubs, local date and start time against another game identifier. Handle doubleheaders and suspended games separately.
3. **Regrade outcomes.** A check that the archive’s win flag agrees with its own hit total passed for every graded group here. An independent box score can still disagree with both.

| Start times under one ID | Different hit/no-hit grades | Rate |
| --- | ---: | ---: |
| More than 6 hours apart | 331 of 2,362 | **14.0%** |
| Up to 6 hours apart | 134 of 8,045 | **1.7%** |
| All matched hitter-games | 465 of 10,407 | **4.5%** |

These rates describe the matched sample. The six-hour rule is an exploratory way to prioritize review. It cannot tell you how a sportsbook settled a wager.

## What the time check missed

I looked at neighboring dates after finding the disagreements. In **all 134** cases the screen missed, the archive’s hit total exactly matched that player’s total on the following local date. Among the 98 with records on both neighboring dates, 98 matched the next day and 35 matched the day before. Requiring a plate appearance on the next day left 131 exact matches out of 131.

The direction depended on the start time among the 331 flagged disagreements.

| Game date in UTC | Exact match to the archive |
| --- | --- |
| One day later than local | All 175 matched the next local day |
| Same as local | All 156 matched the previous local day |

Zero and one are common hit totals, and one value can agree with both dates. The pattern calls for an independent check of game identity. The archive doesn’t tell us how it assigned the result. [Counts and denominators](nearby.csv) · [Matching rules](methods.md#checking-neighboring-dates)

## Follow the evidence

Run these commands from the repository root with Python 3.9 or later. They use the included files and the standard library.

```sh
python3 -m audit
python3 -m audit.index
```

[How to rebuild from the original data](methods.md) · [Raw match code](rebuild.py) · [The original lineup study](../investigation/lineups.md) · [Arbitrage research](../investigation/README.md)

Adapted from [SmartStake (2026), MLB Player Props](https://huggingface.co/datasets/SmartStake/mlb-player-props), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and [Retrosheet](https://www.retrosheet.org/downloads/csvdownloads.html). The [methods](methods.md) identify the exact files, filters, joins and derived tables.
