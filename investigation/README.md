# The sports arbitrage investigation

[Labels & Fills](../README.md) · [Baseball data audit](../audit/README.md) · [Methods](methods.md) · [Data sources](sources.md) · [Evidence tables](ledger/README.md) · [NBA decisions](orders/README.md) · [Reproduction guide](replication.md)

Sports arbitrage means buying bets that together pay more than they cost whichever outcome occurs. The first purchase leaves you exposed until the other one goes through. I tested what happens in between, using historical prices from sportsbooks and exchanges.

**I would pass on funding a system.** Some price gaps survived the tests, but the case for repeatable profit depends on orders I can’t confirm. I placed no orders. The [completed purchases](receipts.md) study examines transactions by other traders.

## What the work showed

A rule chosen on 115 NBA games produced 22 signals in 13 of 62 different games. Three opening orders failed. The simulator eventually covered all 19 positions it opened by buying a second contract that guaranteed a payout.

| NBA simulation | Positions | Net after costs |
| --- | ---: | ---: |
| Both sides bought at the prices seen at the alert | 19 | +$2.29 |
| Order by order, covered on the first try | 12 | +$1.11 |
| Order by order, cover needed a retry | 7 | −$3.15 |
| **Order by order, all positions** | **19** | **−$2.03** |

The seven retries explain the full **$4.33 shortfall**. Those positions would have gained $1.18 at the displayed prices. They lost $3.15 instead. All totals use unrounded amounts, so the displayed numbers can differ by one cent.

Both scenarios include fees and a reserve of half a cent per dollar of payout. The replay assumes five milliseconds each way and requires the whole order to fill at one price. A separate test [sent both orders at once](basketball.md#the-repeat-test). It opened 22 positions and lost $2.99. The difference between displayed prices and simulated purchases reflects more than sequencing.

In [Lakers at Spurs](basketball.md#one-game-two-failures), signal S16 found its cover price unchanged with only four of the seven shares left. The retry on a substitute line turned a 13-cent gain into a 68-cent loss. A price chart alone would show nothing wrong.

The result is conditional on the assumed delay and all-or-nothing fills. Resampling whole dates gave a central 95% range of −$6.26 to +$1.08, which includes zero. The test describes these simulated orders and leaves the sign of live returns open.

[Trace all 22 signals](orders/README.md#all-22-decisions) · [Full NBA chapter](basketball.md) · [Recompute the alert-price row from `a_limit` and `b_limit`](orders/signals.csv)

### The case for and against

Each row has its own sample, rules and costs. The amounts do not add.

| Study | What held up and what changed |
| --- | --- |
| [NBA order replay](basketball.md) | A rule chosen on 115 games earned **+$6.97** there. On 62 different games it returned **−$2.03**. Every planned stress test at 5 ms stayed negative. |
| [Sportsbooks across 12 competitions](retail.md) | 71 checked decisions earned **+$93.15** before data costs, or +$57.00 at twice the reserve. Men’s college basketball supplied $52.56. On a looser 95-case screen, forcing the next cover turned +$61.63 into −$31.33. |
| [Five seconds later](timing.md) | 19 of 21 alerts still met both price limits after five seconds. None had a fresh qualifying report on both prices. |
| [Paying for the data](costs.md) | Across 114 monthly windows, I tried 27,542 combinations of subscription list, window and backup rule. The best kept **+$12.05** after a $30 bill. A one-cent reserve turned it into −$15.36. |
| [Every possible score](scores.md) | Four Vegas–Montreal prices covered every final score for **+$13.93**. The recorder showed them together for 22 ms. With a one-second hold only one order filled, leaving a −$1.42 minimum. |
| [Completed purchases](receipts.md) | 35 equal-size buyer–signal pairs had positive minimums totaling **+$9.77**. 12 unequal pairs totaled −$52.24. Failed attempts are invisible. |
| [Exchanges and soccer](exchanges.md) | The loosest quote-age check left **+$3.40** on 25 cross-exchange cases. Stricter checks gave −$0.63 and −$0.71. In 167 soccer matches, +$29.53 on paper became **−$54.46**. |
| [Combat sports and esports](exchanges.md#other-directions-worth-checking) | Five MMA fights gave +$4.02 at the next observation. Two fights rechecked six hours later gave −$2.21. In 15 categories, 106 of 107 buy gaps had warning signs. |
| [NFL player markets](players.md) | Receptions earned +$26.03 on $2,200 in weeks 10–18. The rule came from season-wide summaries I had already seen. |

The positive results depend on assumed purchases, hindsight choices or other traders’ successful orders. Small samples and assumed delays also limit what the losses tell us. [Why pass when some results were positive?](methods.md#why-pass-when-some-results-were-positive)

## From price gaps to a baseball data problem

I also tested a different idea. If a hitter moved up in the batting order, could I use that news to predict a price change? Those bets depended on the hitter’s actual result, so I checked the archived grades against independent box scores. Of [42,655 player statistics](lineups.md), 2,302 disagreed with the box scores and 2,291 of those matched the player’s statistic on the next local day. Regrading 181 May–June entries changed seven outcomes and moved the return from −7.56% to −5.94%. Both versions lost money.

A [follow-up audit](../audit/README.md) kept different start times separate. The archive sometimes grouped two games under one ID. Scoring against the archive reversed two forecasts’ ranking in that group alone. [Check the 55 pairs](../audit/games.csv) or run `python3 -m audit` from the repository root.

> The information used here was obtained free of charge from and is copyrighted by Retrosheet. Interested parties may contact Retrosheet at "www.retrosheet.org".

## Three places to start

- [Vegas at Montreal](scores.md#the-four-ticket-hockey-case) shows why a four-ticket payoff covers every score. Eight total goals and a one-goal margin cannot happen together.
- [The NBA replication](basketball.md) follows a rule chosen on 115 games into 62 different games. Three signals never opened. The other 19 ended covered at a combined loss.
- [The best billing month](costs.md) gives the strategy the benefit of hindsight. Its best $100 month could absorb about 22 more cents per $100 of payout.

```sh
python3 -m investigation.montreal
python3 -m investigation.nba
python3 -m investigation.costs --bps 100 --fee 30
```

The NBA command replays [all 22 signals](orders/README.md), including the three failed openings. Add `--signal S16` to follow the Lakers example order by order. The [reproduction guide](replication.md#start-here) explains what each command prints and where its evidence stops.

## The research record

The chapters run in study order. Each ends with a link to the next.

| Research question | Evidence to inspect |
| --- | --- |
| How much of each archive entered the tests? [Source files, exclusions and overlaps](archive.md) | [127 SmartStake files](ledger/files.csv) · [22 exchange hours](ledger/recordings.csv) |
| Did the first NFL signal repeat? [Player thresholds, timing and repeated messages](players.md) | [Matched early and late lines](ledger/player_pairs.csv) |
| Which sports produced a price gap? [Periodic scans across 12 competitions](retail.md) | [Every competition and window](ledger/competitions.csv) |
| Were both prices still there? [College football, NFL and MLB replay](timing.md) | [972 rule-specific decisions](ledger/alerts.csv) |
| Did a single snapshot hide changes? [Baseball case study](../docs/baseball.md) | [12 game histories](../cases/README.md) · [810,060 messages](../evidence/README.md) |
| Is five seconds of silence unusual in baseball? [Reporting intervals around the 12 MLB alerts](../docs/cadence.md) | [Selected messages](../evidence/README.md) |
| What would pay for the data? [Billing dates, adverse refunds, scale and a free allowance](costs.md) | [Monthly choices](ledger/subscriptions.csv) · [Doubled stakes](ledger/scaling.csv) |
| What if we used exchanges? [Novig and ProphetX, soccer, standing orders and other sports](exchanges.md) | [Three-way outcomes with YES and NO sets](ledger/soccer.csv) |
| What if we bought the cheaper side first? [Basketball and the cost of retries](basketball.md) | [Order and delay comparisons](ledger/basketball.csv) · [All 22 repeat decisions](orders/README.md) |
| Did anyone get both sides? [Completed purchases, unequal sizes and a $36,511 exception](receipts.md) | [Matched pairs](ledger/balanced.csv) · [Temporary exposure](ledger/timing_risk.csv) |
| Did searching only for pairs miss a better portfolio? [NFL ties, NHL parity and all-score tests](scores.md) | [Football prices](ledger/ticket_prices.csv) · [Exchange states](ledger/states.csv) |
| Could news predict a move? [Baseball lineups and an independent check of recorded results](lineups.md) | [Date offsets](ledger/grade_dates.csv) |
| Would faster hardware rescue the strategy? [One pass on an M1 Pro](compute.md) | [Hourly work and queue times](ledger/benchmark.csv) |

The five-second question has two separate samples. The baseball cadence check covers the 12 MLB alerts only. The [three-league replay](timing.md) covers 21 primary alerts across college football, the NFL and MLB. The NFL screen produced none of them.

The baseball replay has its own companion pages. [How the MLB replay works](../docs/README.md) · [Sensitivity tests](../docs/sensitivity.md) · [Baseball reproduction](../docs/replication.md) · [Offline replay with a time slider](../docs/interactive/README.md)

<details>
<summary>All 12 sportsbook competitions, including the zeros</summary>

Four competitions never showed a price gap. Two more showed gaps that never became a decision. The last column counts decisions that passed the schedule check. [See each step for every competition](retail.md#same-rule-on-other-dates).

| League or cup | Comparisons | Passed |
| --- | ---: | ---: |
| Men’s college basketball | 1,556,389 | 34 |
| MLB | 737,996 | 13 |
| College football | 3,469,211 | 0 |
| NHL | 402,402 | 6 |
| NBA | 706,438 | 8 |
| Korean baseball (KBO) | 128,722 | 5 |
| NFL | 1,431,802 | 0 |
| WNBA | 382,794 | 5 |
| English Premier League | 299,347 | 0 |
| World Cup | 33,429 | 0 |
| Champions League | 152,689 | 0 |
| La Liga | 67,606 | 0 |
| **All 12** | **9,368,825** | **71** |

[Every period and competition](ledger/competitions.csv) · [How a decision qualified](retail.md#what-had-to-happen)

</details>

## The scale behind the decisions

![1,251,154,157 SmartStake source rows and 2,368,166,294 exchange recording rows. Separate tests made 9,368,825 sportsbook comparisons and 4,931,317,180 pair checks per NBA benchmark pass.](figures/scale.svg)

The 127 SmartStake files hold **1,251,154,157** rows and 22 full exchange hours hold **2,368,166,294**. From those, the three-league replay screened 112,407,210 pregame records and the exchange tests used 72,530,789 messages. A search for portfolios covering every final score examined 22,375,273 exchange price states. One C++ benchmark pass made 4.93 billion pair checks in a median 23.77 seconds on one laptop thread. That measures search speed and says nothing about when a venue would accept an order.

These counts overlap. They measure the data and the work of searching it. The evidence about whether a strategy travels sits in games, dates and outcomes. In the sportsbook screen, 5,893 game IDs yielded 712 with a gap, 78 with a qualifying backup and **71** that passed a separate schedule check.

[Source audit](archive.md) · [1,510 inputs (43.6 GB) and 574 result files](archive.md#the-wider-project-files) · [75 evidence tables](ledger/README.md)

## What counts as evidence

**Recorded** means a source contains a price, a message, a published trade or a score. The source can still be incomplete or wrong. **Simulated** means the study applied an assumed rule for timing, quantity, fees or acceptance. **Inferred** means a judgment about causes or whether to fund a system.

Every dollar figure in this investigation is simulated or derived from other people’s recorded purchases. The simulations assume a travel time, an all-or-nothing fill at one price and no competing buyers. Real acceptance times, queue position and partial fills remain unknown. Some rules were chosen after earlier results were seen, and each chapter marks where hindsight entered. Restricted recordings and individual transaction histories stay outside this repository.

## How the design evolved

Read the [66 original research designs](protocols/README.md) in study order. They are historical plans and keep their original wording, including proposed purchases that were only ever simulated. The [MLB decision record](../docs/design.md) shows which baseball rules were fixed in advance and which came after the first replay. The [methods chapter](methods.md) explains what was selected with hindsight, which games were held apart and what would change the decision.

## Check it yourself

These commands use only local files. Run them from the repository root with Python 3.9 or newer.

```sh
python3 -m investigation
python3 -m investigation.nba --signal S16
python3 -m investigation.montreal
python3 replay.py
python3 -m study.cadence
python3 -m unittest discover -s tests
```

The first checks the headline arithmetic against the evidence tables and replays the NBA repeat test. `replay.py` recovers the 12 MLB alerts from 810,060 messages. Tests needing DuckDB, NumPy or a C++17 compiler skip without them. The [replication guide](replication.md#what-is-reproducible) says which results can be rebuilt from source and which can be checked only from summaries.

[Return to the main page](../README.md)
