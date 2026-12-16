# Labels & Fills

*Two ways sports betting backtests can mislead*

- **Did the bet win?** A [study of baseball lineup news](investigation/lineups.md) led me to check a betting archive against independent box scores. In **465 of 10,407** matched records (4.5%), they disagreed on whether a player got a hit.
- **Could I buy both sides?** I tested NBA arbitrage on Polymarket, looking for pairs of bets that would pay more than they cost whichever team won. Seven of 19 simulated positions needed a retry, erasing a small paper profit.

**I wouldn’t fund a trading system on this evidence.** All tests used historical data. No live orders were placed.

[Baseball audit](audit/README.md) · [NBA replay](investigation/basketball.md) · [Full multi-sport study](investigation/README.md)

## Labels · One ID, two games

A *label* is the answer used to score a prediction. [SmartStake’s baseball archive](https://huggingface.co/datasets/SmartStake/mlb-player-props) lists two Seattle–Texas games under `m~019f63ae`. Here are Brandon Nimmo’s hits.

| Game in Texas | Archive | Retrosheet |
| --- | ---: | ---: |
| [April 7, 2026](https://www.baseball-almanac.com/box-scores/boxscore.php?boxid=202604070TEX) | 0 | 0 |
| [April 8, 2026](https://www.baseball-almanac.com/box-scores/boxscore.php?boxid=202604080TEX) | 0 | **2** |

The archive would reward a prediction of “no hit” on April 8. Nimmo had two. The dates link to Baseball Almanac for a second check.

I found [55 pairs of games](audit/games.csv) where the archive reused an ID. Each pair started on consecutive local dates but shared the same UTC date. Across **441 comparisons** of the same hitter on both days, the archive repeated the exact hit total every time. Retrosheet showed a change in 292.

I chose a forecast designed to expose repeated results. **Repeat yesterday** predicts the previous day’s hit or no-hit outcome from Retrosheet. Its rival always predicts a hit. Only the source used to score the forecasts changes.

![In 441 comparisons with reused IDs, repeat yesterday fell from 75.5% to 55.1% when scored against Retrosheet. Always predicting a hit went from 65.1% to 64.2%.](audit/reversal.svg)

The ranking flipped **only in the repeated-ID group**. Across [all 3,306 player comparisons](audit/README.md#score-the-same-forecasts-twice), always predicting a hit won either way.

I [flagged IDs with start times more than six hours apart](audit/starts.sql). The disagreement rate was 14.0% for flagged records and 1.7% for the rest. The check [missed 134 disagreements](audit/README.md#what-the-time-check-missed), so I’d still verify each game independently.

[Matched records](audit/hits.csv) · [Matching rules and rebuild](audit/methods.md) · [Earlier audit of 42,655 statistics](investigation/lineups.md)

> The information used here was obtained free of charge from and is copyrighted by Retrosheet. Interested parties may contact Retrosheet at "www.retrosheet.org".

## Fills · Same price, too few contracts

An order *fills* when a purchase goes through. In [Lakers at Spurs](investigation/basketball.md#one-game-two-failures) the simulator needed seven contracts for the second bet. Each would pay $1 if it won. The price held at 80.9¢, but only four remained. Buying a different contract turned a projected 13¢ gain into a 68¢ loss.

A rule chosen on 115 NBA games produced 22 signals in 13 of 62 different games. Three opening orders failed. I compared the 19 positions that opened, a group I could identify only after the replay.

| Same 19 positions | Simulated net |
| --- | ---: |
| Assume both orders fill at the displayed prices | **+$2.29** |
| Buy the cheaper side, wait for confirmation, then buy the other | **−$2.03** |

Both rows include fees and a reserve of half a cent per dollar of payout. The replay required full orders and assumed five milliseconds each way. It lost **1.51% on $134.37 spent**. Resampling whole dates gave a central 95% range of −$6.26 to +$1.08.

**Was the wait to blame?** Even with [zero added delay](investigation/ledger/retries.csv), two signals never opened and four needed retries. [Sending both orders at once](investigation/basketball.md#the-repeat-test) at the five-millisecond setting opened positions on all 22 signals and lost $2.99. The screen alone couldn’t tell me which orders would go through.

[Trace every order](investigation/orders/README.md) · [What other traders bought](investigation/receipts.md)

## The wider search

The [sportsbook search](investigation/retail.md) narrowed **9,368,825 price comparisons across 12 competitions** to 71 decisions that passed a schedule check. Assuming both purchases succeeded, they gained $93.15 after the half-cent reserve and before [data costs](investigation/costs.md). [Why I still passed](investigation/methods.md#why-pass-when-some-results-were-positive)

- **Timing** · [Three leagues](investigation/timing.md) · [MLB five-second replay](docs/baseball.md) · [12 game histories](cases/README.md)
- **Other approaches** · [Hockey payoff proof](investigation/scores.md) · [Exchanges and soccer](investigation/exchanges.md) · [C++ speed test](investigation/compute.md)
- **Research record** · [Source inventory](investigation/archive.md) · [Internal research plans](investigation/protocols/README.md) · [Evidence tables](investigation/ledger/README.md)

## Run the checks

Run these commands from the repository root with Python 3.9 or later. They use only the included files.

```sh
python3 -m audit
python3 -m audit.index
python3 -m investigation.nba --signal S16
```

[Reproduction guide](investigation/replication.md) · [Research process](investigation/methods.md#implementation-and-review) · [All sources and terms](investigation/sources.md)

Baseball data adapted from [SmartStake (2026), MLB Player Props](https://huggingface.co/datasets/SmartStake/mlb-player-props), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [revision `7cedfd3`](audit/methods.md) checked December 16, 2026. NBA replay adapted from [pendulumflow’s Polymarket Orderbook Archive](https://archive.pendulumflow.com/), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
