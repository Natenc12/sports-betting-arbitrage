# The second price

**Can you buy every side of a sports bet before the profit disappears?** This study tests that question across football, basketball, baseball, hockey and soccer, with smaller tests in combat sports and esports.

**The evidence doesn’t justify funding a live system.** Buying the cheaper side first earned a simulated **+$6.97** in the original 115 NBA games. In [62 different games](investigation/basketball.md#the-repeat-test) at the same assumed five milliseconds each way, every opening was covered. The 19 positions cost $134.37 and paid $133. After a small cost reserve, **the result was −$2.03**.

[Research guide](investigation/README.md) · [Data and sources](investigation/sources.md) · [75 evidence tables](investigation/ledger/README.md) · [Code and replication](investigation/replication.md)

![1,251,154,157 SmartStake source rows and 2,368,166,294 exchange recording rows. Separate tests made 9,368,825 sportsbook comparisons and 4,931,317,180 pair checks per NBA benchmark pass.](investigation/figures/scale.svg)

The [source inventory](investigation/archive.md) counts rows **before filtering**. For example, the exchange recordings span all markets. The main extracts kept [72,530,789 book and price updates](investigation/archive.md#full-hour-exchange-recordings). A single game can generate millions of updates.

Browse [the research by question](investigation/README.md#the-research-record), compare [66 study designs](investigation/protocols/README.md) with the results, or inspect the [1,510 inputs and 574 result files](investigation/archive.md#the-wider-project-files) tracked in the final stage.

## What survived the tests?

| Test | What happened |
| --- | --- |
| [Sportsbooks across 12 competitions](investigation/retail.md) | Of **5,893 game IDs**, 712 showed a gap after a cost allowance. Requiring repeat prices and a break-even backup left 78 decisions. 71 passed schedule checks. |
| [112,407,210 pregame rows](investigation/timing.md) | In a separate three-league replay, **19 of 21** pairs still looked good after five seconds. **Zero** had new qualifying reports on both prices. |
| [Paying for the data](investigation/costs.md) | After searching 114 overlapping monthly starts, the best paid month at the original size made **+$12.05** after a $30 bill. Raising the cost allowance from half a cent to one cent per dollar of payout left **−$15.36** on the same purchases. |
| [Three soccer outcomes](investigation/exchanges.md) | In 167 matches after scheduled kickoff, **+$29.53** on paper became **−$54.46** using final scores. Thirty positions remained exposed. Possible outcomes ranged from −$124.46 to +$25.54. |
| [Searching every possible score](investigation/scores.md) | Across **22,375,273** price intervals (941 empty) in 252 NBA and NHL games, only two games offered a way to cover all scores when no pair worked. Both were hockey games. |
| [What other people bought](investigation/receipts.md) | **43 of 47** matched address–signal pairs had a positive minimum after fees. At recorded sizes, individual minima summed to **−$42.48**. Trimming excess shares in hindsight gave +$18.48. |
| [Checking the box scores](investigation/lineups.md) | **2,291 of 2,302** disputed player statistics matched the next local day. Independent box scores supplied the grades for the lineup study. |

## How every position got covered and the strategy lost

Buying the cheaper side first limits what is at risk if the second purchase fails. In the repeat test, 13 games produced 22 signals. Three never opened. Twelve covered on the first try. The seven that needed another attempt cost more than those twelve earned.

![Three of 22 simulated openings failed. Twelve first-try covers earned $1.11. Seven positions needing retries lost $3.15. The unrounded total was a $2.03 loss.](investigation/figures/retries.svg)

Each retry used the price visible after the previous attempt failed. [Six of the seven](investigation/ledger/retries.csv) cost more than one payout before the reserve. All seven did after it. [Fifteen pairs could have paid twice](investigation/ledger/nba_scores.csv) at some scores. None did.

[Full NBA replay](investigation/basketball.md) · [Date-by-date results](investigation/ledger/nba_dates.csv) · [Order simulation](investigation/sequence.py)

## Follow one decision

- **[Vegas at Montreal](investigation/scores.md#the-four-ticket-hockey-case)** shows why the parity of the final score matters. Four prices covered every result for 22 milliseconds. After a modeled one-second hold, only one simulated purchase succeeded.
- **[Cincinnati at Seattle](cases/reds-mariners.md)** shows a price falling and recovering inside one second. Follow the [MLB replay](docs/baseball.md) through [all 12 games](cases/README.md).
- **[NFL player markets](investigation/players.md)** explain why a book that repeats its prices more often can look unusually profitable. The [record-by-record check](investigation/players.md#the-1729-million-nfl-records) used 172.9 million NFL updates.

## Check the work

The [single-threaded C++ benchmark](investigation/compute.md) processed **324,975,834 normalized rows** and checked **4,931,317,180 pairs** per pass. Median processing time was **23.77 seconds** over five runs. This excludes feed and order delays.

Historical analysis only. No bets were placed. The [methods](investigation/methods.md) distinguish observations, simulated purchases and assumptions. The [replication guide](investigation/replication.md) separates checks that run on the included evidence from those that need source data.

```sh
python3 -m investigation
```

The standard-library check recomputes the headline arithmetic from the included tables. The [public-file replay](investigation/mainlines.py) reconstructs decisions from 101 source files. Restricted recordings and individual transaction histories stay out of this repository.

[Explore the complete investigation →](investigation/README.md)
