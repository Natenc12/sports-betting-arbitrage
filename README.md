# The Second Price

**In 465 of 10,407 matched MLB records (4.5%), a betting archive and independent box scores disagreed on whether a hitter got a hit.**

I found this while testing sports arbitrage. Before trusting a simulated profit, I wanted to know whether the bet really won and whether I could have bought it at that price. Here’s how to check both.

[Baseball data audit](audit/README.md) · [NBA order replay](investigation/orders/README.md) · [Full multi-sport study](investigation/README.md)

## A night game and a day game with the same ID

[SmartStake’s MLB archive](https://huggingface.co/datasets/SmartStake/mlb-player-props) lists two Seattle–Texas games under `m~019f63ae`. Here’s how it recorded Brandon Nimmo’s hits compared with [Retrosheet’s box scores](audit/methods.md#primary-file). The dates link to a second check at Baseball Almanac.

| Game in Texas | Archive | Retrosheet |
| --- | ---: | ---: |
| [April 7, 2026](https://www.baseball-almanac.com/box-scores/boxscore.php?boxid=202604070TEX) | 0 | 0 |
| [April 8, 2026](https://www.baseball-almanac.com/box-scores/boxscore.php?boxid=202604080TEX) | 0 | **2** |

A forecast of “no hit” on April 8 gets credit in the archive. Nimmo had two hits.

Both games started on April 8 in UTC. I found [55 pairs of games](audit/games.csv) on consecutive local dates with the same UTC date and the same archive ID. The data doesn’t reveal why.

**A check you can run.** [This SQL query](audit/starts.sql) flags IDs whose listed starts span more than six hours. In the matched sample, the sources disagreed on **14.0%** of flagged records (331 of 2,362) and **1.7%** of the rest (134 of 8,045). In [all 134 it missed](audit/README.md#what-the-time-check-missed), the archive’s hit count matched the player’s total the next local day. I’d verify outcomes against an independent game ID even when the check passes.

## When the grader changes the winner

Across those 55 game pairs, 204 players started on both days at least once. That gave me **441 comparisons**. The archive repeated the exact hit total every time. Retrosheet showed a different total in 292.

I chose a forecast that would benefit from repeated results. **Repeat yesterday** predicts a hit if the player got one yesterday according to Retrosheet, and no hit otherwise. **Always predict a hit** says yes every time. Only the source used to score today changes.

![In 441 comparisons with a reused game ID, repeating yesterday scored 75.5% with archive grades and 55.1% with independent box scores. Always predicting a hit scored 65.1% and 64.2% respectively.](audit/reversal.svg)

**The ranking reversed only in that group.** Across [all 3,306 comparisons](audit/README.md#score-the-same-forecasts-twice), always predicting a hit won under both scoring methods.

[10,407 matched records](audit/hits.csv) · [Rebuild from source](audit/methods.md) · [Earlier audit of 42,655 statistics](investigation/lineups.md)

> The information used here was obtained free of charge from and is copyrighted by Retrosheet. Interested parties may contact Retrosheet at "www.retrosheet.org".

## Could I actually buy the second bet?

I looked for pairs of bets that would pay more than they cost whichever team won. In a Lakers–Spurs replay, the second price held steady, but [only four of seven shares remained](investigation/basketball.md#one-game-two-failures). A retry turned a projected **13¢ gain into a 68¢ loss**.

A rule chosen on 115 NBA games produced 22 alerts in 13 of 62 different games. The simulator opened 19 positions. I kept those positions, the fees and a reserve of half a cent per dollar of payout fixed.

| Same 19 NBA positions | Simulated net |
| --- | ---: |
| Buy both sides at the prices shown at the alert | **+$2.29** |
| Buy one side, wait for confirmation, then buy the other | **−$2.03** |

The replay assumed five milliseconds each way and required each order to fill in full. Resampling whole dates gave a central 95% range of −$6.26 to +$1.08 for the second row. **I wouldn’t fund a trading system on this evidence.** No live orders were placed.

[Trace all 22 alerts](investigation/orders/README.md) · [What other traders bought](investigation/receipts.md) · [NBA study](investigation/basketball.md)

## The wider investigation

The sportsbook search narrowed **9,368,825 comparisons across 12 competitions** to [71 decisions that passed a schedule check](investigation/retail.md). The [source inventory](investigation/archive.md) covers 1.25 billion SmartStake rows and 2.37 billion exchange records across studies. Many describe the same events and prices.

| Question | Evidence |
| --- | --- |
| Did any strategy hold up? | [Research guide](investigation/README.md) · [Sportsbook search](investigation/retail.md) · [Data costs](investigation/costs.md) |
| Did both prices survive five seconds? | [Three-league replay](investigation/timing.md) · [Baseball results](docs/baseball.md) · [12 game histories](cases/README.md) |
| Would a different approach help? | [Hockey payout proof](investigation/scores.md) · [Soccer and exchange tests](investigation/exchanges.md) · [C++ speed test](investigation/compute.md) |
| How was the research done? | [Methods](investigation/methods.md) · [66 study designs](investigation/protocols/README.md) · [75 evidence tables](investigation/ledger/README.md) |

## Run the two examples

These commands use the included files and Python 3.9 or later. Run them from the repository root.

```sh
python3 -m audit
python3 -m audit.index
python3 -m investigation.nba --signal S16
```

[Reproduction guide](investigation/replication.md) · [How to check the timing data](docs/cadence.md) · [All sources and terms](investigation/sources.md)

Baseball grades adapted from [SmartStake (2026), MLB Player Props](https://huggingface.co/datasets/SmartStake/mlb-player-props), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Checked December 16, 2026, at [revision `7cedfd3`](audit/methods.md).
