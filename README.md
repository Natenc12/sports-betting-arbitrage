# The second price

**Can you buy both sides of a sports bet before the profit disappears?**

I ran **9,368,825 sportsbook comparisons across 12 competitions** in football, basketball, baseball, hockey and soccer. The 71 cases that passed my checks earned a simulated **+$93.15 before data costs**. In a separate NBA exchange test, every open position was covered and the strategy still lost **$2.03**.

**I wouldn’t fund a trading system on this evidence.** The sportsbook result assumes the first purchase succeeds. The exchange replay shows what can go wrong on the second. I used historical recordings and placed no orders.

[Research guide](investigation/README.md) · [Every NBA decision](investigation/orders/README.md) · [75 evidence tables](investigation/ledger/README.md) · [66 study designs](investigation/protocols/README.md) · [Methods](investigation/methods.md)

## What the second purchase cost

Buy the cheaper side first. Once it’s confirmed, buy the cheapest contract that guarantees at least one payout, even if that locks in a loss.

I developed the rule on 115 NBA games, where it earned a simulated **+$6.97**. Two dates with no recorded fee accounted for $5.15. I fixed the settings before examining exchange prices for **62 different games**. The repeat produced 22 signals in 13 games on 10 dates. Three opening orders failed. The other 19 positions cost $134.37 and paid $133, for **−$2.03 after the reserve**.

![Three of 22 simulated openings failed. Twelve first-try covers earned $1.11. Seven positions needing retries lost $3.15. The unrounded total was a $2.03 loss.](investigation/figures/retries.svg)

The result depends on a few games. Resampling whole dates 10,000 times gave a central 95% range of **−$6.26 to +$1.08**. That includes zero. The two samples shared some dates but no games. This is too little evidence to predict a long-run loss.

I assumed five milliseconds each way, up to eight cover attempts, no added venue delay, all-or-nothing purchases and a reserve of half a cent per dollar of intended payout. Even at zero travel time the result was −$0.20. At 100 ms it was +$5.41, driven by one game. Real acceptance times and partial fills remain unknown.

[Full NBA study](investigation/basketball.md) · [Trace all 22 signals](investigation/orders/README.md#all-22-decisions) · [Replay code](investigation/nba.py) · [Reproduce the result](investigation/orders/README.md#run-the-replay)

### Lakers at Spurs, November 27

Two signals worth **+$0.34** after the reserve at their opening prices ended at **−$1.64**, with both positions covered.

| Simulated step | Total-points position | Winning-margin position |
| --- | --- | --- |
| Opening purchase at 5 ms | 7 shares | 5 shares |
| Cover attempt at 15 ms | Price held, only 4 of 7 shares available | Price rose from 62¢ to 88.9¢ |
| Substitute cover at 50 ms | 92.9¢ a share | 86¢ a share |
| Net after reserve | −$0.68 | −$0.96 |

A price chart alone would miss the first failure. I chose this game after seeing the results because it accounts for most of the loss. [Work through the two trades](investigation/basketball.md#one-game-two-failures)

## Some buyers did get both sides

I matched the NBA signals to [completed purchases by other traders](investigation/receipts.md). In **35 buyer–signal pairs**, the buyer took equal quantities on both sides. Each pair had a positive minimum after recorded fees, **+$9.77 in total**. The 12 unequal pairs had individual minimums totaling −$52.24. Across all 47 pairs, the individual minimums summed to **−$42.48** before rounding the groups.

Giving my simulation the [first successful buyers’ prices](investigation/receipts.md#could-the-replay-have-received-their-prices) would shrink the $2.03 loss to five cents. That assumes I could take their place in line. Failed attempts are invisible, so the chance of success is unknown.

## What five seconds of silence means

In a [three-league replay](investigation/timing.md), 19 of 21 alerts still met both price limits after five seconds. None had a fresh qualifying report on both prices.

Look at the [12 baseball alerts](docs/baseball.md). Only 2 of 24 prices had any message within five seconds. Among the 22 that updated within five minutes, the median wait was **60.07 seconds**. In 75 earlier five-second windows from six of those games, both prices never reported together. The other six games had no comparable window. Silence alone can’t tell us whether a price was still available.

[Reporting cadence](docs/cadence.md) · [12 MLB game histories](cases/README.md) · [Seattle drops and recovers within a second](cases/reds-mariners.md)

## The scale behind the decisions

![1,251,154,157 SmartStake source rows and 2,368,166,294 exchange recording rows. Separate tests made 9,368,825 sportsbook comparisons and 4,931,317,180 pair checks per NBA benchmark pass.](investigation/figures/scale.svg)

Those counts overlap. They measure the data and the work of searching it. In the [sportsbook screen](investigation/retail.md), 5,893 game IDs yielded 712 with a price gap, 78 with a qualifying backup and **71** that also passed a separate schedule check.

The three-league replay screened **112,407,210** pregame records. A separate 22-hour exchange sample yielded **72,530,789** messages for the baseball and soccer tests. A search for portfolios covering every final score examined 22,375,273 exchange price states. In the [C++ benchmark](investigation/compute.md), 4.93 billion pair checks took a median 23.77 seconds on one laptop thread. That measures search speed. It says nothing about when a venue would accept an order.

[Source audit](investigation/archive.md) · [1,510 inputs (43.6 GB) and 574 result files](investigation/archive.md#the-wider-project-files)

<details>
<summary>All 12 sportsbook competitions, including the zeros</summary>

| Competition | Game IDs | Comparisons | With a gap | Checked decisions |
| --- | ---: | ---: | ---: | ---: |
| Men’s college basketball | 1,789 | 1,556,389 | 308 | 34 |
| MLB | 1,155 | 737,996 | 205 | 13 |
| College football | 946 | 3,469,211 | 4 | 0 |
| NHL | 514 | 402,402 | 42 | 6 |
| NBA | 385 | 706,438 | 94 | 8 |
| Korean baseball (KBO) | 343 | 128,722 | 17 | 5 |
| NFL | 224 | 1,431,802 | 0 | 0 |
| WNBA | 179 | 382,794 | 39 | 5 |
| English Premier League | 160 | 299,347 | 0 | 0 |
| World Cup | 104 | 33,429 | 3 | 0 |
| Champions League | 54 | 152,689 | 0 | 0 |
| La Liga | 40 | 67,606 | 0 | 0 |
| **All 12** | **5,893** | **9,368,825** | **712** | **71** |

[Every period and competition](investigation/ledger/competitions.csv)

</details>

## What each study found

| Study | For the strategy | Against it |
| --- | --- | --- |
| [Sportsbooks across 12 competitions](investigation/retail.md) | 71 checked decisions earned **+$93.15** before data costs, or +$57.00 with twice the reserve | Men’s college basketball supplied $52.56 of the $93.15. On a separate, looser 95-case screen, forcing the next cover turned +$61.63 into −$31.33 |
| [Paying for the data](investigation/costs.md) | The best of 114 monthly windows, picked in hindsight, kept **+$12.05** after a $30 bill | A one-cent reserve turned it into −$15.36 |
| [Every possible score](investigation/scores.md) | Four Vegas–Montreal prices covered every score for **+$13.93** if all settled on the same final score including overtime and shootout | The recorder showed those prices for 22 ms. With a one-second hold only one order filled, leaving a −$1.42 minimum |
| [Exchanges and soccer](investigation/exchanges.md) | The loosest quote-age check left **+$3.40** on 25 cross-exchange cases | Stricter versions gave −$0.63 and −$0.71. In a separate test, 167 soccer matches turned +$29.53 on paper into **−$54.46** |
| [Combat sports and esports](investigation/exchanges.md#other-directions-worth-checking) | Five MMA fights gave +$4.02 at the next observation | Two fights rechecked six hours later gave −$2.21. In 15 categories, 106 of 107 buy gaps had warning signs |
| [NFL player markets](investigation/players.md) | Receptions earned +$26.03 on $2,200 in weeks 10–18 | The rule came from season-wide summaries I had already seen |

[Checking 42,655 MLB player statistics against box scores](investigation/lineups.md) exposed 2,302 disagreements. Of these, **2,291 matched the next local day**, suggesting a date or game-key mismatch.

## Optional checks

These commands use only local files. Run them from the repository root with Python 3.9 or newer.

- `python3 -m investigation` checks the headline arithmetic.
- `python3 -m investigation.nba` replays all 22 repeat NBA signals. Add `--signal S16` to follow the Lakers example order by order.
- `python3 -m investigation.montreal` proves the hockey payout with exact fractions.
- `python3 replay.py` recovers the 12 MLB alerts from 810,060 messages. `python3 -m study.cadence` checks the earlier windows.
- `python3 -m unittest discover -s tests` runs the suite. Tests needing DuckDB, NumPy or a C++17 compiler skip without them.

Restricted recordings and individual transaction histories stay outside this repository. [Replication guide](investigation/replication.md) · [Offline baseball replay with a time slider](docs/interactive/README.md)
